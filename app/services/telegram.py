from telegram import Bot
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class TelegramService:
    def __init__(self):
        self.bot = Bot(token=settings.TELEGRAM_BOT_TOKEN) if settings.TELEGRAM_BOT_TOKEN else None

    async def send_job_alert(self, chat_id: str, job_data: dict):
        if not self.bot:
            return
        
        message = (
            f"🚀 *New Job Match!*\n\n"
            f"*Role:* {job_data['role']}\n"
            f"*Company:* {job_data['company']}\n"
            f"*Match Score:* {job_data['match_score']:.1f}%\n"
            f"[Apply Here]({job_data['apply_link']})"
        )
        try:
            await self.bot.send_message(chat_id=chat_id, text=message, parse_mode="Markdown")
        except Exception as e:
            logger.error(f"Telegram alert error: {str(e)}")
