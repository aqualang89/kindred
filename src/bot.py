import asyncio
import base64
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from aiogram.client.session.aiohttp import AiohttpSession
from . import config, agent, alerts, memory, scheduler, llm, ratelimit

logging.basicConfig(level=logging.INFO)

session = AiohttpSession(proxy=config.PROXY) if config.PROXY else AiohttpSession()
bot = Bot(config.BOT_TOKEN, session=session)
dp = Dispatcher()


@dp.message(CommandStart())
async def on_start(msg: Message):
    memory.ensure_user(msg.chat.id, msg.from_user.full_name)
    await msg.answer(
        "Hello, I'm Kindred. I'll be here to talk with you each day.\n\n"
        "What should I call you? You can just tell me with /iam Your Name."
    )


@dp.message(Command("iam"))
async def on_iam(msg: Message, command: Command):
    name = (command.args or "").strip()
    if not name:
        await msg.answer("Tell me like this: /iam Valentina")
        return
    memory.set_name(msg.chat.id, name)
    await msg.answer(f"Lovely to meet you, {name}. I'll remember that.")


@dp.message(Command("pin"))
async def on_pin(msg: Message, command: Command):
    text = (command.args or "").strip()
    if not text:
        await msg.answer("Tell me what I should always remember, like: /pin I take insulin every morning")
        return
    agent.pin(msg.chat.id, text)
    await msg.answer("I'll always keep that in mind.")


# demo wiring: connect who gets the gentle alerts. real onboarding will be conversational.
@dp.message(Command("guardian"))
async def on_guardian(msg: Message, command: Command):
    args = (command.args or "").split(maxsplit=1)
    if not args or not args[0].lstrip("-").isdigit():
        await msg.answer("Use: /guardian <chat_id> <name>")
        return
    contact_id = int(args[0])
    contact_name = args[1] if len(args) > 1 else "Family"
    memory.set_contact(msg.chat.id, contact_id, contact_name)
    await msg.answer(f"Okay, I'll let {contact_name} know if I'm ever worried about you.")


@dp.message(F.voice)
async def on_voice(msg: Message):
    if not await _gate(msg):
        return
    f = await bot.get_file(msg.voice.file_id)
    buf = await bot.download_file(f.file_path)
    text = await asyncio.to_thread(llm.transcribe, buf.read())
    await _handle(msg, text)


@dp.message(F.photo)
async def on_photo(msg: Message):
    if not await _gate(msg):
        return
    f = await bot.get_file(msg.photo[-1].file_id)
    buf = await bot.download_file(f.file_path)
    # send inline as base64 - Fireworks can't fetch remote urls
    url = "data:image/jpeg;base64," + base64.b64encode(buf.read()).decode()
    await _handle(msg, msg.caption or "", image_url=url)


@dp.message(F.text)
async def on_text(msg: Message):
    if not await _gate(msg):
        return
    await _handle(msg, msg.text)


async def _gate(msg: Message):
    if ratelimit.allow(msg.chat.id):
        return True
    await msg.answer("Let's take it a little slower - I am here with you. Write to me again in a moment.")
    return False


async def _handle(msg: Message, text, image_url=None):
    answer, concern = await asyncio.to_thread(agent.reply, msg.chat.id, text, image_url)
    await msg.answer(answer)
    if concern:
        await alerts.notify(bot, msg.chat.id, concern)


async def main():
    scheduler.start(bot)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())