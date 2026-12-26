from aiogram import F, Router
from aiogram.filters import StateFilter
from aiogram.types import Message, CallbackQuery
from keyboards import kinds_kb, toys_kb, toy_kb
from database.toys_repo import get_kinds, get_toys, get_toy

router = Router()
router.message.filter(StateFilter(None))
router.callback_query.filter(StateFilter(None))


@router.message(F.text == "Catalog")
async def catalog(message: Message, pool):
    kinds = await get_kinds(pool)
    await message.answer(
        "Choose a kind:", reply_markup=kinds_kb(kinds) if kinds else None
    )


@router.callback_query(F.data.regexp("^kind_[0-9]+$"))
async def kind(callback: CallbackQuery, pool):
    toys = await get_toys(pool, int(callback.data.split("_")[1]))
    if not toys:
        await callback.answer("Nothing here yet.")
        return
    await callback.answer()
    await callback.message.answer("Choose a toy:", reply_markup=toys_kb(toys))

@router.callback_query(F.data.regexp("^toy_[0-9]+$"))
async def card(callback: CallbackQuery, pool):
    toy = await get_toy(pool, int(callback.data.split("_")[1]))
    if not toy:
        await callback.answer("This button does not work now.")
        return
    await callback.answer()
    rating = "no ratings yet"
    if toy["ratings_count"]:
        rating = f"{toy['rating']:.1f} ({toy['ratings_count']})"
    text = f"{toy['title']}\nKind: {toy['kind']}\nPrice: {toy['price']} somoni\nRating: {rating}"
    await callback.message.answer(text, reply_markup=toy_kb(toy["id"]))
