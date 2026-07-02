from . import memory


async def notify(bot, chat_id, reason):
    u = memory.ensure_user(chat_id)
    if not u["contact_chat_id"]:
        return
    name = u["name"] or "your family member"
    await bot.send_message(
        u["contact_chat_id"],
        f"Kindred here. Something {name} just said made me want to flag it for you:\n\n"
        f"\"{reason}\"\n\n"
        "It may well be nothing, but a quick call could mean a lot.",
    )


async def silence(bot, u):
    name = u["name"] or "your family member"
    await bot.send_message(
        u["contact_chat_id"],
        f"Kindred here. I haven't heard from {name} in a few days - they usually chat "
        "every day. It might be worth a call to check in.",
    )