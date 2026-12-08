"""The free starter's question logic, checked without installing python-telegram-bot.

The starter imports Telegram at module level (it is a one-file bot), so this
test stands a minimal stub in sys.modules first and then imports the real file.
"""

import importlib.util
import pathlib
import random
import sys
import types
import unittest

STARTER = pathlib.Path(__file__).resolve().parent.parent / "telegram-captcha-bot" / "starter" / "captcha_starter.py"


class _Anything:
    """Accepts any constructor call and any attribute: enough for import-time use."""

    def __init__(self, *args, **kwargs):
        pass


def _stub_telegram() -> None:
    if "telegram" in sys.modules:
        return
    telegram = types.ModuleType("telegram")

    class ChatPermissions:  # noqa: D401 - mirrors the real signature loosely
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    telegram.ChatPermissions = ChatPermissions
    telegram.InlineKeyboardButton = _Anything
    telegram.InlineKeyboardMarkup = _Anything
    telegram.Update = _Anything

    constants = types.ModuleType("telegram.constants")

    class ChatMemberStatus:
        MEMBER = "member"
        RESTRICTED = "restricted"
        LEFT = "left"
        BANNED = "banned"

    constants.ChatMemberStatus = ChatMemberStatus

    error = types.ModuleType("telegram.error")
    error.TelegramError = Exception

    ext = types.ModuleType("telegram.ext")
    for name in ("ApplicationBuilder", "CallbackQueryHandler", "ChatMemberHandler", "ContextTypes"):
        setattr(ext, name, _Anything)

    telegram.constants = constants
    telegram.error = error
    telegram.ext = ext
    sys.modules["telegram"] = telegram
    sys.modules["telegram.constants"] = constants
    sys.modules["telegram.error"] = error
    sys.modules["telegram.ext"] = ext


def load_starter():
    _stub_telegram()
    spec = importlib.util.spec_from_file_location("captcha_starter", STARTER)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


starter = load_starter()


class TestMakeQuestion(unittest.TestCase):
    def test_operands_stay_single_digit_and_answerable(self):
        rng = random.Random(5)
        for _ in range(300):
            left, right = starter.make_question(rng)
            self.assertTrue(2 <= left <= 9)
            self.assertTrue(1 <= right <= 9)
            self.assertGreaterEqual(left + right, 3)

    def test_questions_vary(self):
        rng = random.Random(5)
        seen = {starter.make_question(rng) for _ in range(200)}
        self.assertGreater(len(seen), 5)


class TestAnswerOptions(unittest.TestCase):
    def test_four_unique_buttons_with_exactly_one_right_answer(self):
        rng = random.Random(9)
        for _ in range(300):
            left, right = starter.make_question(rng)
            options = starter.answer_options(left, right, rng)
            self.assertEqual(len(options), 4)
            self.assertEqual(len(set(options)), 4)
            self.assertEqual(options.count(left + right), 1)
            self.assertTrue(all(value >= 0 for value in options))

    def test_low_answers_still_fill_four_buttons(self):
        # 2 + 1 = 3: the near misses must not fall below zero
        options = starter.answer_options(2, 1, random.Random(2))
        self.assertEqual(len(set(options)), 4)
        self.assertIn(3, options)


class TestIsCorrect(unittest.TestCase):
    def test_button_text_is_compared_as_a_number(self):
        self.assertTrue(starter.is_correct(12, "12"))
        self.assertTrue(starter.is_correct(12, 12))
        self.assertFalse(starter.is_correct(12, "13"))
        self.assertFalse(starter.is_correct(12, None))
        self.assertFalse(starter.is_correct(12, "twelve"))


if __name__ == "__main__":
    unittest.main()
