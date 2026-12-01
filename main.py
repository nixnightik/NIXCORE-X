import asyncio
import os
from datetime import datetime, timedelta, timezone

from aiogram import Bot, Dispatcher, Router
from aiogram.filters import Command
from aiogram.types import Message, ChatPermissions
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
router = Router()

async def admin(message):
    member = await message.bot.get_chat_member(
        message.chat.id, message.from_user.id
    )
    return member.status in ("creator", "administrator")

@router.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "⚡ <b>NIXCORE X</b>\n\n"
        "Система управления Telegram-сообществами.\n"
        "Напиши /help для списка команд."
    )

@router.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(
        "<b>Команды NIXCORE X</b>\n"
        "/panel — управление\n"
        "/warn — предупреждение\n"
        "/mute — мут на 10 минут\n"
        "/unmute — снять мут\n"
        "/ban — заблокировать\n"
        "/rules — правила"
    )

@router.message(Command("panel"))
async def panel(message: Message):
    await message.answer(
        "🛡 <b>NIXCORE CONTROL</b>\n"
        "Система модерации активна."
    )

@router.message(Command("warn"))
async def warn(message: Message):
    if not message.reply_to_message:
        return await message.answer("Ответь на сообщение нарушителя.")
    if not await admin(message):
        return await message.answer("Недостаточно прав.")
    await message.answer("⚠️ Предупреждение выдано.")

@router.message(Command("mute"))
async def mute(message: Message):
    if not message.reply_to_message:
        return await message.answer("Ответь на сообщение участника.")
    if not await admin(message):
        return await message.answer("Недостаточно прав.")
    user = message.reply_to_message.from_user
    until = datetime.now(timezone.utc) + timedelta(minutes=10)
    await message.bot.restrict_chat_member(
        message.chat.id,
        user.id,
        permissions=ChatPermissions(can_send_messages=False),
        until_date=until
    )
    await message.answer("🔇 Участник замьючен на 10 минут.")

@router.message(Command("unmute"))
async def unmute(message: Message):
    if not message.reply_to_message:
        return await message.answer("Ответь на сообщение участника.")
    if not await admin(message):
        return await message.answer("Недостаточно прав.")
    user = message.reply_to_message.from_user
    await message.bot.restrict_chat_member(
        message.chat.id,
        user.id,
        permissions=ChatPermissions(can_send_messages=True)
    )
    await message.answer("🔊 Мут снят.")

@router.message(Command("ban"))
async def ban(message: Message):
    if not message.reply_to_message:
        return await message.answer("Ответь на сообщение участника.")
    if not await admin(message):
        return await message.answer("Недостаточно прав.")
    user = message.reply_to_message.from_user
    await message.bot.ban_chat_member(message.chat.id, user.id)
    await message.answer("⛔ Участник заблокирован.")

@router.message(Command("rules"))
async def rules(message: Message):
    await message.answer("📜 Правила сообщества пока не настроены.")

@router.message()
async def welcome(message: Message):
    if message.new_chat_members:
        for user in message.new_chat_members:
            if not user.is_bot:
                await message.answer(
                    f"Добро пожаловать, {user.full_name}! ⚡"
                )

async def main():
    if not TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN")
    bot = Bot(TOKEN, default=DefaultBotProperties(
        parse_mode=ParseMode.HTML
    ))
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
