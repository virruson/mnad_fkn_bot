"""
Базовые команды бота
"""
import logging
import os
import re
from urllib.parse import urlsplit

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.constants import ChatType
from telegram.error import BadRequest
from telegram.ext import ContextTypes

from bot.handlers.auth import auth_service, login_start, logout as auth_logout, logout_confirm
from bot.services import feedback
from bot.utils.ui import answer, send_with_markup_fallback, show_screen

logger = logging.getLogger(__name__)
HTTPS_AUTHORITY = re.compile(r'(?:\[[0-9a-f:.]+\]|[\w.-]+)(?::[0-9]+)?', re.IGNORECASE)
MODEL_DEFENSE_BUTTON = '🛡 Оборона модели'

def _module_row(user_id: int) -> list:
    """[ 🗂 5 модуль · архив ] — первой строкой, если модулей больше одного."""
    from bot.services.deadlines import now_msk
    from bot.services.modules import get_view_by_telegram_id, menu_label
    from bot.utils.database import SessionLocal

    db = SessionLocal()
    try:
        v = get_view_by_telegram_id(db, user_id, now_msk().date())
        if len(v.modules) < 2 or v.view is None:
            return []
        return [[InlineKeyboardButton(menu_label(v.view, v.current, v.today), callback_data="module")]]
    except Exception as e:  # меню должно открываться, даже если с модулями что-то не так
        logger.error(f"module row: {e}")
        return []
    finally:
        db.close()


def _game_url(setting: str) -> str | None:
    url = os.getenv(setting, '').strip()
    if not url or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url) or '\\' in url:
        return None
    try:
        parts = urlsplit(url)
        if (parts.scheme != 'https' or not parts.hostname or parts.username is not None
                or parts.password is not None or not HTTPS_AUTHORITY.fullmatch(parts.netloc) or parts.port == 0):
            return None
        if not parts.netloc.startswith('['):
            labels = parts.hostname.removesuffix('.').encode('idna').decode('ascii').split('.')
            if any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', label) for label in labels):
                return None
    except ValueError:
        return None
    return url


def _build_main_menu_keyboard(user_id: int, chat_type=None) -> InlineKeyboardMarkup:
    if auth_service.is_user_verified(user_id):
        rows = _module_row(user_id) + [
            [
                InlineKeyboardButton("📅 Расписание", callback_data="schedule"),
                InlineKeyboardButton("🔔 Уведомления", callback_data="notify"),
            ],
            [
                InlineKeyboardButton("⏳ Дедлайны", callback_data="deadlines"),
                InlineKeyboardButton("📈 Мой прогресс", callback_data="progress"),
            ],
        ]
        if chat_type == ChatType.PRIVATE:
            for setting, label in (('ML_BLITZ_URL', '🎮 Игра'), ('MODEL_DEFENSE_URL', MODEL_DEFENSE_BUTTON)):
                if url := _game_url(setting):
                    rows.append([InlineKeyboardButton(label, web_app=WebAppInfo(url))])
        last_row = [InlineKeyboardButton('💬 Обратная связь', callback_data='fb')] if feedback.enabled() else []
        rows.append(last_row + [InlineKeyboardButton('🚪 Выйти', callback_data='logout')])
        return InlineKeyboardMarkup(rows)
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔐 Авторизоваться", callback_data="login")]])


def _menu_markup_fallback(error: BadRequest, markup: InlineKeyboardMarkup) -> InlineKeyboardMarkup | None:
    reason = str(error).casefold().replace('_', ' ').replace('webapp', 'web app')
    if not (reason.startswith(('button url invalid', 'button type invalid', 'button web app invalid'))
            or ('web app' in reason and ('invalid' in reason or 'https' in reason))):
        return None
    defense_present = any(button.web_app and button.text == MODEL_DEFENSE_BUTTON
                          for row in markup.inline_keyboard for button in row)
    rows = [row for row in markup.inline_keyboard
            if not any(button.web_app and (not defense_present or button.text == MODEL_DEFENSE_BUTTON)
                       for button in row)]
    if len(rows) == len(markup.inline_keyboard):
        return None
    logger.warning('Telegram отклонил кнопку Mini App, повторяю показ меню без нее')
    return InlineKeyboardMarkup(rows)


async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать главное меню"""
    user_id = update.effective_user.id
    first_name = update.effective_user.first_name

    if auth_service.is_user_verified(user_id):
        email = auth_service.get_user_email(user_id)
        text = f"👋 С возвращением, {first_name}!\n✅ Авторизован: {email}\n\nВыберите действие:"
    else:
        text = (
            f"👋 Привет, {first_name}!\n\n"
            "Я бот расписания МНАД ФКН ВШЭ.\n"
            "Для доступа к функциям авторизуйтесь через корпоративную почту."
        )

    reply_markup = _build_main_menu_keyboard(user_id, update.effective_chat.type)

    await answer(update, context)

    # show_screen: правит текущее сообщение (кнопка) или удаляет предыдущий
    # экран и шлёт новое (команда /start) — в чате остаётся один активный экран
    await show_screen(update, context, text, reply_markup=reply_markup, markup_fallback=_menu_markup_fallback)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    await show_main_menu(update, context)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Справка"""
    help_text = (
        "/start - Начать\n"
        "/schedule - Расписание\n"
        "/today - Расписание на сегодня\n"
        "/deadlines - Дедлайны\n"
        "/progress - Мой прогресс\n"
        "/feedback - Обратная связь\n"
        "/login - Авторизация\n"
        "/logout - Выйти\n\n"
        "📅 **Доступные периоды расписания:**\n"
        "• Сегодня\n"
        "• Завтра\n"
        "• Текущая неделя\n"
        "• Следующая неделя\n"
        "• Месяц"
    )
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопок"""
    query = update.callback_query
    await answer(update, context)
    
    user_id = update.effective_user.id
    logger.info(f"🔘 Нажата кнопка: {query.data}")
    
    # Кнопки, не требующие авторизации
    if query.data == "login":
        await login_start(update, context)
        return
    
    if query.data == "logout":            # сначала подтверждение
        await auth_logout(update, context)
        return

    if query.data == "logout_confirm":
        await logout_confirm(update, context)
        return
    
    # Кнопка возврата в главное меню
    if query.data == "back_to_menu":
        await show_main_menu(update, context)
        return

    # OK на уведомлении — убираем кнопку и отправляем меню новым сообщением вниз
    if query.data == "reminder_ok":
        await query.edit_message_reply_markup(reply_markup=None)
        await send_with_markup_fallback(
            context.bot.send_message,
            _menu_markup_fallback,
            chat_id=update.effective_chat.id,
            text="Выберите действие:",
            reply_markup=_build_main_menu_keyboard(user_id, update.effective_chat.type),
        )
        return
    
    # Проверка авторизации для остальных кнопок
    if not auth_service.is_user_verified(user_id):
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="🔐 Сначала авторизуйтесь через кнопку выше"
        )
        return
    
    # кнопки разделов ловят свои обработчики в main.py — сюда доходит только неизвестное
    await query.edit_message_text(text=f"⚙️ Функция {query.data} в разработке")
