from aiogram.dispatcher.filters.state import State, StatesGroup


class LanguageState(StatesGroup):
    name = State()
    code = State()
    flag = State()
