import logging
import functools

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("bot_logger.log", mode="a", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

def async_log_function_call(func):
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        user_info = ""
        for arg in args:
            if hasattr(arg, "from_user"):
                user_info = f"user_id={arg.from_user.id}, username={arg.from_user.username}"
                break
        logging.info(f"Calling function: {func.__name__} {user_info}")
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            logging.exception(f"Error in function {func.__name__}: {e}")
            raise
    return wrapper