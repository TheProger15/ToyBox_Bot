from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
)


def reply(rows):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=text) for text in row] for row in rows],
        resize_keyboard=True,
    )

def button(text, data):
    return InlineKeyboardButton(text=text, callback_data=data)
def inline(rows):
    return InlineKeyboardMarkup(inline_keyboard=rows)


main_kb = reply([["Catalog", "My orders"], ["Profile", "Reports"]])
cancel_kb = reply([["Cancel"]])
remove_kb = ReplyKeyboardRemove()
cities_kb = inline(
    [
        [button(city, f"city_{city}")]
        for city in ("Dushanbe", "Khujand", "Bokhtar", "Kulob")
    ]
)

def kinds_kb(kinds):
    return inline(
        [
            [button(f"{kind['title']} ({kind['toys_count']})", f"kind_{kind['id']}")]
            for kind in kinds
        ]
    )

def toys_kb(toys):
    return inline(
        [
            [button(f"{toy['title']} - {toy['price']} somoni", f"toy_{toy['id']}")]
            for toy in toys
        ]
    )

def toy_kb(toy_id):
    return inline(
        [
            [button("Order", f"order_{toy_id}")],
            [button(str(i), f"rate_{toy_id}_{i}") for i in range(1, 6)],
        ]
    )

confirm_kb = inline([[button("Confirm", "confirm")]])

def cancel_order_kb(number):
    return inline([[button("Cancel order", f"cancel_{number}")]])

reports_kb = inline(
    [
        [button("Top 3", "top")],
        [button("No orders", "none")],
        [button("Expensive", "expensive")],
        [button("Best clients", "best")],
    ]
)
