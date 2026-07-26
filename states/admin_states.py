"""
FSM states for multi-step admin operations.
"""
from aiogram.fsm.state import State, StatesGroup


class AddScript(StatesGroup):
    waiting_name = State()
    waiting_link = State()


class AddBotFile(StatesGroup):
    waiting_name = State()
    waiting_file = State()


class AddAPI(StatesGroup):
    waiting_name = State()
    waiting_link = State()


class EditItem(StatesGroup):
    waiting_new_value = State()


class BroadcastState(StatesGroup):
    waiting_content = State()
    waiting_confirmation = State()


class UserPointsAction(StatesGroup):
    waiting_input = State()
