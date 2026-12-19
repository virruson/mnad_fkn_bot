"""
Управление «экраном» бота — одно активное сообщение на чат.

Нажатие на инлайн-кнопку правит текст текущего сообщения (query.edit_message_text) —
новое сообщение не создаётся. Команда (/start, /schedule, /today) не имеет
сообщения для правки, поэтому предыдущий «экран» удаляется, а новый текст
отправляется новым сообщением — так в чате не копится история открытых экранов.

Утренний дайджест и напоминания за 15 минут (bot/services/scheduler.py) в этот
механизм не входят — это отдельные фоновые сообщения, они всегда остаются в чате.
"""
import logging

from telegram import Update
from telegram.ext import ContextTypes
from telegram.error import BadRequest

logger = logging.getLogger(__name__)

SCREEN_MSG_KEY = "screen_msg_id"
FORCE_NEW_KEY = "screen_force_new"  # кнопка под фоновым сообщением: следующий экран — новым сообщением


async def send_with_markup_fallback(send, markup_fallback, *args, **kwargs):
    while True:
        try:
            return await send(*args, **kwargs)
        except BadRequest as error:
            markup = kwargs.get('reply_markup')
            fallback = markup_fallback(error, markup) if markup_fallback and markup else None
            if fallback is None or len(fallback.inline_keyboard) >= len(markup.inline_keyboard):
                raise
            kwargs['reply_markup'] = fallback


async def show_screen(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str,
                      new_message: bool = False, *, markup_fallback=None, **kwargs):
    """
    Показывает «экран» пользователю.

    Если update пришёл от нажатия инлайн-кнопки — редактирует текущее сообщение.
    Если update пришёл от команды/текста — удаляет предыдущий экран (если он есть
    и ещё не удалён) и отправляет новое сообщение.

    new_message=True — даже при нажатии кнопки не править сообщение, а заменить
    текущий экран новым (кнопка под фоновым сообщением: его трогать нельзя).

    kwargs пробрасываются в edit_message_text/send_message
    (reply_markup, parse_mode, disable_web_page_preview и т.п.).
    """
    query = update.callback_query
    chat_id = update.effective_chat.id
    new_message = context.chat_data.pop(FORCE_NEW_KEY, False) or new_message

    if query is not None and not new_message:
        try:
            await send_with_markup_fallback(query.edit_message_text, markup_fallback, text, **kwargs)
            context.chat_data[SCREEN_MSG_KEY] = query.message.message_id
        except BadRequest as e:
            if "not modified" in str(e).lower():
                return
            # Сообщение нельзя отредактировать (слишком старое / фото графика) — заменяем новым
            try:
                await query.message.delete()
            except BadRequest:
                pass
            sent = await send_with_markup_fallback(context.bot.send_message, markup_fallback,
                                                   chat_id=chat_id, text=text, **kwargs)
            context.chat_data[SCREEN_MSG_KEY] = sent.message_id
        return

    # Пришли из команды/текстового сообщения
    old_id = context.chat_data.get(SCREEN_MSG_KEY)
    if old_id:
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=old_id)
        except BadRequest:
            pass  # уже удалено / слишком старое / нет доступа — не критично

    sent = await send_with_markup_fallback(context.bot.send_message, markup_fallback,
                                           chat_id=chat_id, text=text, **kwargs)
    context.chat_data[SCREEN_MSG_KEY] = sent.message_id


async def show_photo_screen(update: Update, context: ContextTypes.DEFAULT_TYPE, photo, **kwargs):
    """
    Экран-фото (график дедлайнов). Текст в фото через edit не превратить, поэтому
    текущий экран удаляется и отправляется фото; обратно на текст show_screen
    заменит фото тем же способом. Возвращает отправленное сообщение.
    """
    query = update.callback_query
    chat_id = update.effective_chat.id
    old_id = query.message.message_id if query is not None else context.chat_data.get(SCREEN_MSG_KEY)
    if old_id:
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=old_id)
        except BadRequest:
            pass
    sent = await context.bot.send_photo(chat_id=chat_id, photo=photo, **kwargs)
    context.chat_data[SCREEN_MSG_KEY] = sent.message_id
    return sent


ANSWERED_KEY = "answered_query_id"


async def answer(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str = None):
    """query.answer один раз на нажатие: подсказка «Открыт 6 модуль · текущий» и следом экран раздела,
    который тоже отвечает на нажатие, — второй ответ Telegram не принимает."""
    query = update.callback_query
    if query is None or context.chat_data.get(ANSWERED_KEY) == query.id:
        return
    context.chat_data[ANSWERED_KEY] = query.id
    try:
        await query.answer(text)
    except BadRequest as e:
        logger.warning(f"query.answer: {e}")
