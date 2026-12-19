import os
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from telegram.constants import ChatType
from telegram.error import BadRequest

from bot.handlers import commands


def game_buttons(markup):
    return [button for row in markup.inline_keyboard for button in row if button.web_app]


class GameMenuTest(unittest.IsolatedAsyncioTestCase):
    url = 'https://blitz.example.test/'
    defense_url = 'https://defense.example.test/'

    def setUp(self):
        self.verified = self.enterContext(patch.object(commands.auth_service, 'is_user_verified', return_value=True))
        self.enterContext(patch.object(commands.auth_service, 'get_user_email', return_value='student@example.test'))
        self.enterContext(patch.object(commands, '_module_row', return_value=[]))
        self.enterContext(patch.object(commands.feedback, 'enabled', return_value=True))
        self.enterContext(patch.dict(os.environ, {'ML_BLITZ_URL': '', 'MODEL_DEFENSE_URL': ''}))
        self.update = SimpleNamespace(
            effective_chat=SimpleNamespace(id=1, type=ChatType.PRIVATE),
            effective_user=SimpleNamespace(id=1, first_name='Студент'),
            callback_query=None,
        )
        self.context = SimpleNamespace(
            bot=SimpleNamespace(send_message=AsyncMock(return_value=SimpleNamespace(message_id=7))),
            chat_data={},
        )

    def test_only_verified_private_users_see_game(self):
        expected = commands._build_main_menu_keyboard(1, ChatType.PRIVATE).inline_keyboard
        os.environ['ML_BLITZ_URL'] = self.url
        keyboard = commands._build_main_menu_keyboard(1, ChatType.PRIVATE)
        game, = game_buttons(keyboard)
        self.assertEqual((game.text, game.web_app.url), ('🎮 Игра', self.url))
        self.assertEqual(keyboard.inline_keyboard[:2] + keyboard.inline_keyboard[3:], expected)
        self.assertEqual(commands._build_main_menu_keyboard(1, ChatType.GROUP).inline_keyboard, expected)
        self.verified.return_value = False
        self.assertEqual(commands._build_main_menu_keyboard(1, ChatType.PRIVATE)
                         .inline_keyboard[0][0].callback_data, 'login')

    def test_missing_and_invalid_urls(self):
        for value in (None, '', 'http://example.test', 'https://', 'https://user@site.test',
                      'https://-bad.test', 'https://example.test..', 'https://example.test:99999',
                      'https://example.test/a b', 'https://example.test\\path'):
            with self.subTest(value=value):
                if value is None:
                    os.environ.pop('ML_BLITZ_URL', None)
                else:
                    os.environ['ML_BLITZ_URL'] = value
                self.assertFalse(game_buttons(commands._build_main_menu_keyboard(1, ChatType.PRIVATE)))

    def make_callback(self, data):
        self.update.callback_query = SimpleNamespace(
            id='1', data=data, message=SimpleNamespace(message_id=9),
            answer=AsyncMock(), edit_message_text=AsyncMock(), edit_message_reply_markup=AsyncMock(),
        )
        return self.update.callback_query

    async def test_unreachable_site_does_not_prevent_start(self):
        os.environ['ML_BLITZ_URL'] = 'https://example.invalid/'
        await commands.start(self.update, self.context)
        send = self.context.bot.send_message
        send.assert_awaited_once()
        self.assertEqual(len(game_buttons(send.call_args.kwargs['reply_markup'])), 1)

    async def test_start_retries_without_game_on_button_error(self):
        os.environ['ML_BLITZ_URL'] = self.url
        send = self.context.bot.send_message
        send.side_effect = [BadRequest('BUTTON_URL_INVALID'), send.return_value]
        await commands.start(self.update, self.context)
        first, retry = send.await_args_list
        self.assertEqual(len(game_buttons(first.kwargs['reply_markup'])), 1)
        self.assertEqual(game_buttons(retry.kwargs['reply_markup']), [])
        self.assertEqual(self.context.chat_data['screen_msg_id'], 7)

    async def test_back_retries_edit_without_game(self):
        os.environ['ML_BLITZ_URL'] = self.url
        query = self.make_callback('back_to_menu')
        query.edit_message_text.side_effect = [BadRequest('BUTTON_TYPE_INVALID'), None]
        await commands.button_callback(self.update, self.context)
        first, retry = query.edit_message_text.await_args_list
        self.assertEqual(len(game_buttons(first.kwargs['reply_markup'])), 1)
        self.assertEqual(game_buttons(retry.kwargs['reply_markup']), [])
        self.context.bot.send_message.assert_not_awaited()
        self.assertEqual(self.context.chat_data['screen_msg_id'], 9)

    async def test_reminder_ok_retries_without_game(self):
        os.environ['ML_BLITZ_URL'] = self.url
        query = self.make_callback('reminder_ok')
        send = self.context.bot.send_message
        send.side_effect = [BadRequest('BUTTON_TYPE_INVALID'), send.return_value]
        await commands.button_callback(self.update, self.context)
        query.edit_message_reply_markup.assert_awaited_once_with(reply_markup=None)
        first, retry = send.await_args_list
        self.assertEqual(len(game_buttons(first.kwargs['reply_markup'])), 1)
        self.assertEqual(game_buttons(retry.kwargs['reply_markup']), [])

    async def test_unrelated_error_is_not_retried(self):
        os.environ['ML_BLITZ_URL'] = self.url
        self.context.bot.send_message.side_effect = BadRequest('Chat not found')
        with self.assertRaises(BadRequest):
            await commands.start(self.update, self.context)
        self.context.bot.send_message.assert_awaited_once()

    def test_defense_display_and_independent_setting(self):
        os.environ['ML_BLITZ_URL'] = self.url
        os.environ['MODEL_DEFENSE_URL'] = self.defense_url
        keyboard = commands._build_main_menu_keyboard(1, ChatType.PRIVATE)
        self.assertEqual([(button.text, button.web_app.url) for button in game_buttons(keyboard)],
                         [('🎮 Игра', self.url), ('🛡 Оборона модели', self.defense_url)])
        self.assertEqual(keyboard.inline_keyboard[-2][0].web_app.url, self.defense_url)
        self.assertEqual(game_buttons(commands._build_main_menu_keyboard(1, ChatType.GROUP)), [])
        self.verified.return_value = False
        self.assertEqual(game_buttons(commands._build_main_menu_keyboard(1, ChatType.PRIVATE)), [])
        self.verified.return_value = True
        for value in (None, '', 'http://example.test', 'https://', 'https://example.test:99999'):
            with self.subTest(value=value):
                if value is None:
                    os.environ.pop('MODEL_DEFENSE_URL', None)
                else:
                    os.environ['MODEL_DEFENSE_URL'] = value
                games = game_buttons(commands._build_main_menu_keyboard(1, ChatType.PRIVATE))
                self.assertEqual([button.web_app.url for button in games], [self.url])
        os.environ['ML_BLITZ_URL'] = ''
        os.environ['MODEL_DEFENSE_URL'] = self.defense_url
        games = game_buttons(commands._build_main_menu_keyboard(1, ChatType.PRIVATE))
        self.assertEqual([button.web_app.url for button in games], [self.defense_url])

    async def test_start_keeps_blitz_when_defense_is_rejected(self):
        os.environ.update(ML_BLITZ_URL=self.url, MODEL_DEFENSE_URL=self.defense_url)
        send = self.context.bot.send_message
        send.side_effect = [BadRequest('BUTTON_URL_INVALID'), send.return_value]
        await commands.start(self.update, self.context)
        first, retry = send.await_args_list
        self.assertEqual([b.web_app.url for b in game_buttons(first.kwargs['reply_markup'])],
                         [self.url, self.defense_url])
        self.assertEqual([b.web_app.url for b in game_buttons(retry.kwargs['reply_markup'])], [self.url])

    async def test_back_falls_back_to_menu_when_both_games_are_rejected(self):
        os.environ.update(ML_BLITZ_URL=self.url, MODEL_DEFENSE_URL=self.defense_url)
        query = self.make_callback('back_to_menu')
        query.edit_message_text.side_effect = [BadRequest('BUTTON_TYPE_INVALID'), BadRequest('BUTTON_TYPE_INVALID'), None]
        await commands.button_callback(self.update, self.context)
        attempts = [game_buttons(call.kwargs['reply_markup']) for call in query.edit_message_text.await_args_list]
        self.assertEqual([[b.web_app.url for b in buttons] for buttons in attempts],
                         [[self.url, self.defense_url], [self.url], []])
        self.context.bot.send_message.assert_not_awaited()

    async def test_reminder_ok_keeps_blitz_when_defense_is_rejected(self):
        os.environ.update(ML_BLITZ_URL=self.url, MODEL_DEFENSE_URL=self.defense_url)
        query = self.make_callback('reminder_ok')
        send = self.context.bot.send_message
        send.side_effect = [BadRequest('BUTTON_URL_INVALID'), send.return_value]
        await commands.button_callback(self.update, self.context)
        query.edit_message_reply_markup.assert_awaited_once_with(reply_markup=None)
        self.assertEqual([b.web_app.url for b in game_buttons(send.call_args.kwargs['reply_markup'])], [self.url])

    async def test_unreachable_defense_does_not_prevent_start(self):
        os.environ['MODEL_DEFENSE_URL'] = 'https://defense.invalid/'
        await commands.start(self.update, self.context)
        send = self.context.bot.send_message
        send.assert_awaited_once()
        self.assertEqual([b.web_app.url for b in game_buttons(send.call_args.kwargs['reply_markup'])],
                         ['https://defense.invalid/'])
