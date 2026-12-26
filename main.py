import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.fsm.storage.memory import SimpleEventIsolation
from config import BOT_TOKEN, DATABASE_URL
from database.db import create_pool, create_tables
from handlers import common, catalog, orders, ratings, profile, reports, other


def create_dispatcher():
    dp = Dispatcher(events_isolation=SimpleEventIsolation())
    dp.message.filter(F.chat.type == "private")
    dp.callback_query.filter(F.message.chat.type == "private")
    dp.include_routers(common.router, catalog.router)
    dp.include_routers(orders.router, ratings.router, profile.router)
    dp.include_router(reports.router)
    dp.include_router(other.router)
    return dp


async def main():
    if not BOT_TOKEN or not DATABASE_URL:
        raise SystemExit("Set BOT_TOKEN and DATABASE_URL in .env")
    dp = create_dispatcher()
    async with Bot(BOT_TOKEN) as bot:
        pool = await create_pool(DATABASE_URL)
        try:
            async with pool.acquire() as conn:
                await create_tables(conn)
            await dp.start_polling(bot, pool=pool, close_bot_session=False)
        finally:
            await pool.close()


if __name__ == "__main__":
    asyncio.run(main())
