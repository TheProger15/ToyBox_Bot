from aiogram import Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

router = Router()


@router.message()
async def unknown(message: Message, state: FSMContext):
    if await state.get_state():
        await message.answer("Please answer the question above or press Cancel.")
    else:
        await message.answer("I do not understand. Send /start")


@router.callback_query()
async def old_button(callback: CallbackQuery):
    await callback.answer("This button does not work now.")
