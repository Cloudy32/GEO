from aiogram.types import ReplyKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder


def main_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="/latest")
    builder.button(text="/run_all")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)
