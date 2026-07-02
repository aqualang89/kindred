import asyncio
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from . import memory, agent, alerts, config


def start(bot):
    sch = AsyncIOScheduler()
    sch.add_job(_sweep, "interval", hours=1, args=[bot])
    sch.add_job(_morning, "cron", minute=0, args=[bot])
    sch.start()
    return sch


async def _sweep(bot):
    for u in memory.gone_silent(config.SILENCE_ALERT_DAYS):
        await alerts.silence(bot, u)
        # bump last_seen so we don't re-alert every hour until they reply
        memory.seen(u["chat_id"])


async def _morning(bot):
    hour = datetime.now().hour
    for u in memory.all_users():
        if u["checkin_hour"] == hour:
            line = await asyncio.to_thread(agent.morning, u["chat_id"])
            await bot.send_message(u["chat_id"], line)