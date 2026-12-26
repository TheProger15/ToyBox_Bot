from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.types import Message, CallbackQuery
from database.reports_repo import (
    get_top_3,
    get_no_orders,
    get_expensive,
    get_best_clients,
)
from keyboards import reports_kb

router = Router()


@router.message(StateFilter(None), F.text == "Reports")
async def reports(message: Message):
    await message.answer("Choose a report:", reply_markup=reports_kb)


@router.callback_query(
    StateFilter(None), F.data.in_({"top", "none", "expensive", "best"})
)
async def show_report(callback: CallbackQuery, pool):
    await callback.answer()
    if callback.data == "top":
        title = "Top 3:"
        rows = await get_top_3(pool)
        lines = [
            f"{i}. {r['title']} - {r['pieces']} pieces" for i, r in enumerate(rows, 1)
        ]
    elif callback.data == "none":
        title = "No orders:"
        rows = await get_no_orders(pool)
        lines = [f"{r['title']} ({r['kind']})" for r in rows]
    elif callback.data == "expensive":
        title = "Expensive:"
        rows = await get_expensive(pool)
        lines = [f"{r['title']} - {r['price']} somoni ({r['kind']})" for r in rows]
    else:
        title = "Best clients:"
        rows = await get_best_clients(pool)
        lines = [f"{r['name']} - {r['spent']} somoni" for r in rows]
    if not lines:
        await callback.message.answer("No data yet.")
        return
    text = title
    for line in lines:
        if len(text) + len(line) > 4000:
            await callback.message.answer(text)
            text = title
        text += "\n" + line
    await callback.message.answer(text)
