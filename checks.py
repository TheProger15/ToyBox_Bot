from datetime import datetime, timezone, timedelta


def is_phone(text):
    return len(text) == 9 and text.isascii() and text.isdigit()

def delivery_days():
    today = datetime.now(timezone(timedelta(hours=5))).date()
    return [today + timedelta(days=i) for i in range(1, 4)]


def read_number(text):
    digits = text.strip().lstrip("0")
    if digits.isdecimal() and len(digits) <= 6:
        value = int(digits)
        if 1 <= value <= 100000:
            return value
    return None
