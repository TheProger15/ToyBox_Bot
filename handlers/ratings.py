from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.types import CallbackQuery
from database.ratings_repo import save_rating

router = Router()


@router.callback_query(StateFilter(None), F.data.regexp("^rate_[0-9]+_[1-5]$"))
async def rate(callback: CallbackQuery, pool):
    _, toy_id, stars = callback.data.split("_")
    result = await save_rating(pool, callback.from_user.id, int(toy_id), int(stars))
    if result is None:
        await callback.answer("You can't rate it: you have no order.")
    else:
        await callback.answer(f"Your rating: {result}")
