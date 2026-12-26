from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.types import Message
from database.users_repo import get_profile

router = Router()


@router.message(StateFilter(None), F.text == "Profile")
async def profile(message: Message, pool):
    user = await get_profile(pool, message.from_user.id)
    if not user:
        await message.answer("Please register first: /start")
        return
    await message.answer(
        f"Name: {user['name']}\nCity: {user['city']}\n"
        f"Orders: {user['orders_count']}\nSpent: {user['spent']} somoni"
    )
