from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from states import Register
from keyboards import cancel_kb, main_kb, cities_kb, remove_kb
from database.users_repo import get_user, add_user

router = Router()


@router.message(CommandStart())
async def start(message: Message, state: FSMContext, pool):
    await state.clear()
    user = await get_user(pool, message.from_user.id)
    if user:
        await message.answer(f"Welcome back, {user['name']}!", reply_markup=main_kb)
        return
    await state.set_state(Register.name)
    await message.answer(
        "Welcome to Toy Box! What is your name?", reply_markup=cancel_kb
    )


@router.message(F.text == "Cancel")
async def cancel(message: Message, state: FSMContext, pool):
    await state.clear()
    if await get_user(pool, message.from_user.id):
        await message.answer("Canceled.", reply_markup=main_kb)
    else:
        await message.answer(
            "Canceled. Send /start to register.", reply_markup=remove_kb
        )


@router.message(Register.name, F.text)
async def name(message: Message, state: FSMContext):
    value = message.text.strip()
    if len(value) > 50:
        await message.answer("Too long. Maximum 50 letters.")
        return
    if not value:
        await message.answer("Please answer the question above or press Cancel.")
        return
    prompt = await message.answer("Choose your city:", reply_markup=cities_kb)
    await state.update_data(name=value, prompt=prompt.message_id)
    await state.set_state(Register.city)


@router.callback_query(
    Register.city, F.data.regexp("^city_(Dushanbe|Khujand|Bokhtar|Kulob)$")
)
async def city(callback: CallbackQuery, state: FSMContext, pool):
    data = await state.get_data()
    if callback.message.message_id != data["prompt"]:
        await callback.answer("This button does not work now.")
        return
    await add_user(
        pool, callback.from_user.id, data["name"], callback.data.split("_")[1]
    )
    await state.clear()
    await callback.answer()
    await callback.message.answer(
        f"Nice to meet you, {data['name']}!", reply_markup=main_kb
    )
