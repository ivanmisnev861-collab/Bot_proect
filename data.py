import logging 
logger = logging.getLogger(__name__)
import json
from pydantic import BaseModel
import logging
from models import Purchase

def read_data(user_id: str):
    def save_data(data, file_path="data.json"):


     with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def add_purchase(user_id: str, purchase: Purchase):
    data = read_data()

    if user_id not in data:
        data[user_id] = []

    data[user_id].append(purchase.model_dump())
    save_data(data)


def get_user_purchase(user_id: str):
    data = read_data()
    return data.get(user_id, [])



def get_user_file(user_id: str):
    return f"data_{user_id}.json"

def read_data(user_id: str):
    file_path = get_user_file(user_id)
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            logging.info(f"Reading data for user {user_id}")
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        logging.warning(f"No data file for user {user_id}")
        return []

def save_data(user_id: str, purchases):
    file_path = get_user_file(user_id)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(purchases, f, ensure_ascii=False, indent=4)
        logging.info(f"Saved data for user {user_id}")

def add_purchase_to_file(user_id: str, purchase: Purchase):
    data = read_data(user_id)

    data.append(purchase.model_dump())

    save_data(user_id, data)

    logging.info(f"Added purchase for user {user_id}: {purchase.name}")





import logging

logger = logging.getLogger(__name__)

print(__name__)
logging.info(__name__)