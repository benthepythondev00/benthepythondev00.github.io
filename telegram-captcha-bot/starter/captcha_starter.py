"""Free starter, MIT licensed: mute a new member, ask one math question, kick if nobody answers.

One file, no database, no settings: enough to stop spam bots in a single group.
The paid bot adds per-group settings, join requests, image captchas, a link and
media gate, restart-safe state and deploy files.

Run it:
    pip install "python-telegram-bot[job-queue]"
    BOT_TOKEN=123:abc python captcha_starter.py

Then add the bot to your group as an administrator with the ban permission.
"""

from __future__ import annotations

import logging
import os
import random

from telegram import ChatPermissions, InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ChatMemberStatus
from telegram.error import TelegramError
from telegram.ext import ApplicationBuilder, CallbackQueryHandler, ChatMemberHandler, ContextTypes

TIMEOUT_SECONDS = int(os.environ.get("CAPTCHA_TIMEOUT", "90"))
MUTED = ChatPermissions(can_send_messages=False)
FREE = ChatPermissions(
    can_send_messages=True,
    can_send_polls=True,
    can_send_other_messages=True,
    can_add_web_page_previews=True,
    can_invite_users=True,
)

open_captchas: dict[tuple[int, int], int] = {}
log = logging.getLogger("starter")


def make_question(rng: random.Random | None = None) -> tuple[int, int]:
    """Two single-digit numbers a human can add at a glance."""
    rng = rng or random.Random()
    return rng.randint(2, 9), rng.randint(1, 9)


def answer_options(left: int, right: int, rng: random.Random | None = None) -> list[int]:
    """The right answer plus three near misses, shuffled: four unique buttons."""
    rng = rng or random.Random()
    answer = left + right
    options = {answer}
    while len(options) < 4:
        candidate = answer + rng.choice([1, -1, 2, -2, 3, -3, 10])
        if candidate >= 0:
            options.add(candidate)
    values = sorted(options)
    rng.shuffle(values)
    return values


def is_correct(answer: int, pressed: object) -> bool:
    """Telegram sends button data as text, so compare as integers."""
    try:
        return int(pressed) == answer
    except (TypeError, ValueError):
        return False


async def on_join(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    change = update.chat_member
    if not change or change.new_chat_member.user.is_bot:
        return
    joined = change.new_chat_member.status in (ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED)
    was_out = change.old_chat_member.status in (ChatMemberStatus.LEFT, ChatMemberStatus.BANNED)
    if not (joined and was_out):
        return
    chat_id, user_id = change.chat.id, change.new_chat_member.user.id
    left, right = make_question()
    open_captchas[(chat_id, user_id)] = left + right
    try:
        await context.bot.restrict_chat_member(chat_id, user_id, MUTED)
        await context.bot.send_message(
            chat_id,
            f"{change.new_chat_member.user.first_name}, answer to join the conversation: "
            f"{left} + {right} = ?",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton(str(value), callback_data=f"answer:{chat_id}:{user_id}:{value}")
                for value in answer_options(left, right)
            ]]),
        )
    except TelegramError as exc:
        log.warning("could not captcha %s in %s: %s", user_id, chat_id, exc)
    context.application.job_queue.run_once(kick_late, TIMEOUT_SECONDS, data=(chat_id, user_id))


async def kick_late(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Nobody answered in time: remove the member."""
    chat_id, user_id = context.job.data
    if open_captchas.pop((chat_id, user_id), None) is None:
        return
    try:
        await context.bot.ban_chat_member(chat_id, user_id)
        await context.bot.unban_chat_member(chat_id, user_id, only_if_banned=True)
    except TelegramError as exc:
        log.warning("could not remove %s in %s: %s", user_id, chat_id, exc)


async def on_answer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query or not query.data:
        return
    try:
        _, chat_id, user_id, value = query.data.split(":")
        chat_id, user_id = int(chat_id), int(user_id)
    except ValueError:
        await query.answer()
        return
    if query.from_user.id != user_id:
        await query.answer("This one is not yours.", show_alert=True)
        return
    answer = open_captchas.get((chat_id, user_id))
    if answer is None:
        await query.answer("Already answered.", show_alert=True)
        return
    if not is_correct(answer, value):
        await query.answer("Not right, try again.", show_alert=True)
        return
    open_captchas.pop((chat_id, user_id), None)
    await query.answer("Correct.")
    try:
        await context.bot.restrict_chat_member(chat_id, user_id, FREE)
    except TelegramError as exc:
        log.warning("could not release %s in %s: %s", user_id, chat_id, exc)


def main() -> None:
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("BOT_TOKEN is required")
    logging.basicConfig(level=logging.INFO)
    app = ApplicationBuilder().token(token).build()
    app.add_handler(ChatMemberHandler(on_join, ChatMemberHandler.CHAT_MEMBER))
    app.add_handler(CallbackQueryHandler(on_answer, pattern=r"^answer:-?\d+:\d+:\d+$"))
    app.run_polling(allowed_updates=["message", "callback_query", "chat_member"])


if __name__ == "__main__":
    main()
