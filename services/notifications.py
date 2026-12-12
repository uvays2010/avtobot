from datetime import datetime
from zoneinfo import ZoneInfo
from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import TIMEZONE
from database.engine import SessionFactory
from database.repositories.repository import Repository
from database.models import User


async def reminder_job(bot: Bot):
    now = datetime.now(ZoneInfo(TIMEZONE))
    async with SessionFactory() as session:
        repo = Repository(session)
        reminders = await repo.active_reminders()
        for reminder in reminders:
            due = reminder.due_date
            should_send = due is not None and due.date() <= now.date()
            if should_send:
                user = await session.get(User, reminder.user_id)
                if user:
                    try:
                        await bot.send_message(user.telegram_id, f"📅 <b>Eslatma</b>\n{reminder.title}\nBelgilangan sana: {due.strftime('%d.%m.%Y')}")
                        await repo.mark_notified(reminder)
                    except Exception:
                        continue


def start_scheduler(bot: Bot) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone=TIMEZONE)
    scheduler.add_job(reminder_job, "interval", hours=1, args=[bot], id="reminder_job", replace_existing=True)
    scheduler.start()
    return scheduler
