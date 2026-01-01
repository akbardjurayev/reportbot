from aiogram.dispatcher.filters.state import State, StatesGroup


class AdminState(StatesGroup):
    admin = State()
