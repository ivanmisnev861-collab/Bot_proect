import logging
import asyncio
import random
from functools import wraps

from models import Purchase
from aiogram.fsm.context import FSMContext
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardRemove

from data import read_data, add_purchase_to_file
from state import SearchTaskForm, PurchaseForm
from cfg import TOKEN
from keyboards import create_period_keyboard, create_category_keyboard

from comands import (
    ADD_DESIRED_PURCHASE_BOT_COMMAND,
    START_BOT_COMMAND,
    HELP_BOT_COMMAND,
    DESIRED_PURCHASE_BOT_COMMAND,
    FIND_PURCHASE_BOT_COMMAND,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)

def async_log_function_call(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        logger.info(f"Відбувся виклик функції '{func.__name__}'")
        return await func(*args, **kwargs)
    return wrapper

def sync_log_function_call(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        logger.info(f"Відбувся виклик функції '{func.__name__}'")
        return func(*args, **kwargs)
    return wrapper


purchase_periods = ["Week", "Month", "Year"]
purchase_categories = ["Food", "Perfume", "Tech", "Other"]

dp = Dispatcher()


@dp.message(Command("start"))
@async_log_function_call
async def command_start_handler(message: Message):
    logger.info(f"User {message.from_user.id} executed /start")
    await message.answer("Привіт, я Redl1nes bot, і я готовий працювати")


@dp.message(Command("help"))
@async_log_function_call
async def cmd_help(message: Message):
    logger.info(f"User {message.from_user.id} executed /help")
    await message.answer(
        "Команди Redl1nes_bot:\n"
        "/start - запускає бота\n"
        "/help - показує команди бота\n"
        "/random - випадкове число\n"
        "/add_purchase - додати покупку\n"
        "/purchases - список покупок\n"
        "/find_purchase - знайти покупку"
    )


@dp.message(Command("random"))
@async_log_function_call
async def cmd_random(message: Message):
    number = random.randint(1, 1000)
    logger.info(f"Generated random number {number} for user {message.from_user.id}")
    await message.answer(f"Випадкове число: {number}")


@dp.message(Command("purchases"))
@async_log_function_call
async def purchases_handler(message: Message):
    user_id = str(message.from_user.id)
    logger.info(f"User {user_id} requested purchases list")

    data = read_data(user_id)

    if not data:
        logger.info(f"User {user_id} has empty purchase list")
        await message.answer("Список порожній")
        return

    text = ""
    for purchase in data:
        text += (
            f"<b>{purchase['name']}</b>\n"
            f"Категорія: {purchase['category']}\n"
            f"Період: {purchase['period']}\n"
            f"Ціна: {purchase.get('price', '')}\n"
            f"Нотатка: {purchase.get('note', '')}\n\n"
        )

    logger.info(f"Sent {len(data)} purchases to user {user_id}")
    await message.answer(text)


@dp.message(Command("add_purchase"))
@async_log_function_call
async def start_add_purchase(message: Message, state: FSMContext):
    logger.info(f"User {message.from_user.id} started adding purchase")
    await message.answer("Оберіть період покупки:", reply_markup=create_period_keyboard())
    await state.set_state(PurchaseForm.waiting_for_period)


@dp.message(PurchaseForm.waiting_for_period)
@async_log_function_call
async def process_period(message: Message, state: FSMContext):
    if message.text not in purchase_periods:
        logger.warning(f"Invalid period '{message.text}' from user {message.from_user.id}")
        await message.answer("Оберіть за допомогою кнопок", reply_markup=create_period_keyboard())
        return

    logger.info(f"User {message.from_user.id} selected period {message.text}")

    await state.update_data(period=message.text)
    await message.answer("Оберіть категорію покупки:", reply_markup=create_category_keyboard())
    await state.set_state(PurchaseForm.waiting_for_category)


@dp.message(PurchaseForm.waiting_for_category)
@async_log_function_call
async def process_category(message: Message, state: FSMContext):
    if message.text not in purchase_categories:
        logger.warning(f"Invalid category '{message.text}' from user {message.from_user.id}")
        await message.answer("Оберіть за допомогою кнопок", reply_markup=create_category_keyboard())
        return

    logger.info(f"User {message.from_user.id} selected category {message.text}")

    await state.update_data(category=message.text)
    await message.answer("Введіть назву покупки:", reply_markup=ReplyKeyboardRemove())
    await state.set_state(PurchaseForm.waiting_for_name)


@dp.message(PurchaseForm.waiting_for_name)
@async_log_function_call
async def process_name(message: Message, state: FSMContext):
    logger.info(f"User {message.from_user.id} entered purchase name '{message.text}'")
    await state.update_data(name=message.text)
    await message.answer("Введіть ціну:")
    await state.set_state(PurchaseForm.waiting_for_price)


@dp.message(PurchaseForm.waiting_for_price)
@async_log_function_call
async def process_price(message: Message, state: FSMContext):
    logger.info(f"User {message.from_user.id} entered price '{message.text}'")
    await state.update_data(price=message.text)
    await message.answer("Введіть нотатку:")
    await state.set_state(PurchaseForm.waiting_for_note)


@dp.message(PurchaseForm.waiting_for_note)
@async_log_function_call
async def process_note(message: Message, state: FSMContext):
    logger.info(f"User {message.from_user.id} entered note '{message.text}'")

    await state.update_data(note=message.text)

    user_id = str(message.from_user.id)
    data = await state.get_data()

    purchase = Purchase(
        name=data["name"],
        category=data["category"],
        period=data["period"],
        price=data["price"],
        note=data["note"]
    )

    logger.info(f"Saving purchase for user {user_id}: {purchase.name}")

    add_purchase_to_file(user_id, purchase)

    await message.answer("Покупку збережено")
    await state.clear()

    logger.info(f"Purchase saved successfully for user {user_id}")


@dp.message(Command("find_purchase"))
@async_log_function_call
async def start_search(message: Message, state: FSMContext):
    logger.info(f"User {message.from_user.id} started purchase search")
    await message.answer("Введіть назву покупки:")
    await state.set_state(SearchTaskForm.subject_query)


@dp.message(SearchTaskForm.subject_query)
@async_log_function_call
async def show_search_results(message: Message, state: FSMContext):
    query = message.text.lower().strip()

    user_id = str(message.from_user.id)
    logger.info(f"User {user_id} searching for '{query}'")

    data = read_data(user_id)

    results = [p for p in data if query in p["name"].lower()]

    if not results:
        logger.info(f"No purchases found for query '{query}' from user {user_id}")
        await message.answer("Покупку не знайдено")
        await state.clear()
        return

    text = ""

    for purchase in results:
        text += (
            f"<b>{purchase['name']}</b>\n"
            f"Категорія: {purchase['category']}\n"
            f"Період: {purchase['period']}\n"
            f"Ціна: {purchase.get('price', '')}\n"
            f"Нотатка: {purchase.get('note', '')}\n\n"
        )

    logger.info(f"Found {len(results)} purchases for user {user_id}")

    await message.answer(text)
    await state.clear()


async def main():
    logger.info("Bot started")

    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    await bot.set_my_commands([
        ADD_DESIRED_PURCHASE_BOT_COMMAND,
        START_BOT_COMMAND,
        HELP_BOT_COMMAND,
        DESIRED_PURCHASE_BOT_COMMAND,
        FIND_PURCHASE_BOT_COMMAND,
    ])

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())