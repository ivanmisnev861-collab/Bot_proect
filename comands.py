from aiogram.filters import Command
from aiogram.types.bot_command import BotCommand

ADD_DESIRED_PURCHASE_BOT_COMMAND = BotCommand(command='add_purchase', description="Додати бажану покупку")
START_BOT_COMMAND = BotCommand(command='start', description="Почати розмову")
HELP_BOT_COMMAND = BotCommand(command='help', description="Мої можливості")
DESIRED_PURCHASE_BOT_COMMAND = BotCommand(command='purchases',description="Показати список моїх покупок")
FIND_PURCHASE_BOT_COMMAND = BotCommand(command='find_purchase',description="Показати данні про бажану покупку")