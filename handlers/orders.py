from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from database.users_repo import get_user
from database.toys_repo import get_toy
from database.orders_repo import (
    get_order_preview,
    create_order,
    get_user_orders,
    cancel_order,
)
from states import Order
from keyboards import cancel_kb, main_kb, confirm_kb, cancel_order_kb

router = Router()


@router.callback_query(StateFilter(None), F.data.regexp("^order_[0-9]+$"))
async def start_order(callback: CallbackQuery, state: FSMContext, pool):
    if not await get_user(pool, callback.from_user.id):
        await callback.answer("Please register first: /start")
        return
    toy_id = int(callback.data.split("_")[1])
    if not await get_toy(pool, toy_id):
        await callback.answer("This button does not work now.")
        return
    await state.update_data(toy_id=toy_id)
    await state.set_state(Order.pieces)
    await callback.answer()
    await callback.message.answer("How many pieces?", reply_markup=cancel_kb)


@router.message(Order.pieces, F.text)
async def pieces(message: Message, state: FSMContext, pool):
    value = message.text.strip().lstrip("0")
    if not value.isdecimal() or len(value) > 2 or not 1 <= int(value) <= 15:
        await message.answer("Please write a number from 1 to 15.")
        return
    data = await state.get_data()
    preview = await get_order_preview(pool, data["toy_id"], int(value))
    if not preview:
        await state.clear()
        await message.answer("Nothing here yet.", reply_markup=main_kb)
        return
    text = f"{preview['title']}\nPieces: {preview['pieces']}\nTotal: {preview['total']} somoni"
    prompt = await message.answer(text, reply_markup=confirm_kb)
    await state.update_data(pieces=int(value), prompt=prompt.message_id)
    await state.set_state(Order.confirm)


@router.callback_query(Order.confirm, F.data == "confirm")
async def confirm(callback: CallbackQuery, state: FSMContext, pool):
    data = await state.get_data()
    if callback.message.message_id != data["prompt"]:
        await callback.answer("This button does not work now.")
        return
    number = await create_order(
        pool, callback.from_user.id, data["toy_id"], data["pieces"]
    )
    await state.clear()
    await callback.answer()
    await callback.message.answer(
        f"Your order {number} is saved.", reply_markup=main_kb
    )

@router.message(StateFilter(None), F.text == "My orders")
async def history(message: Message, pool):
    orders = await get_user_orders(pool, message.from_user.id)
    if not orders:
        await message.answer("You have no orders.")
    for order in orders:
        text = (
            f"Order {order['id']}: {order['title']}\n"
            f"Pieces: {order['pieces']}\nTotal: {order['total']} somoni\nStatus: {order['status']}"
        )
        kb = cancel_order_kb(order["id"]) if order["status"] == "new" else None
        await message.answer(text, reply_markup=kb)


@router.callback_query(StateFilter(None), F.data.regexp("^cancel_[0-9]+$"))
async def cancel_saved_order(callback: CallbackQuery, pool):
    number = int(callback.data.split("_")[1])
    if not await cancel_order(pool, number, callback.from_user.id):
        await callback.answer("This order is not new.")
        return
    await callback.answer()
    await callback.message.edit_text(f"Order {number} is canceled.")
