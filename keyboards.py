import logging 
logger = logging.getLogger(__name__)
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiogram.types import KeyboardButton

purchase_periods = ["Week", "Month", "Year"]
purchase_categories = ["Food", "Perfume", "Tech", "Other"]

def create_period_keyboard():
    builder = ReplyKeyboardBuilder()
    for period in purchase_periods:
        builder.add(KeyboardButton(text=period))
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)

def create_category_keyboard():
    builder = ReplyKeyboardBuilder()
    for category in purchase_categories:
        builder.add(KeyboardButton(text=category))
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True) 

