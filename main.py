
import logging
import asyncio

from telegram.ext import ApplicationBuilder

from config import BOT_TOKEN, validate_config
from database import db
from handlers import get_handlers


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger("EMPEROR_CALLER")


async def post_init(application):

    logger.info("Connecting to PostgreSQL...")

    await db.connect()
    await db.create_tables()

    logger.info("Database initialized successfully.")
    logger.info("EMPEROR CALLER V4 is ready!")


async def post_shutdown(application):

    logger.info("Closing database connection...")

    await db.close()


def main():

    validate_config()

    app = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    for handler in get_handlers():
        app.add_handler(handler)

    logger.info("Starting EMPEROR CALLER V4...")

    app.run_polling(
        drop_pending_updates=True,
        allowed_updates=["message", "callback_query"]
    )


if __name__ == "__main__":
    main()
