from aiogram.fsm.state import State, StatesGroup

class PurchaseForm(StatesGroup):
    waiting_for_period = State()
    waiting_for_category = State()
    waiting_for_name = State()
    waiting_for_price = State()
    waiting_for_note = State()
    confirm = State()

class SearchTaskForm(StatesGroup):
    subject_query = State()