from aiogram.fsm.state import State, StatesGroup


class Register(StatesGroup):
    name = State()
    city = State()

class Order(StatesGroup):
    pieces = State()
    confirm = State()
