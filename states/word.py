from aiogram.dispatcher.filters.state import State, StatesGroup


class WordState(StatesGroup):
    from_lang = State()
    to_lang = State()
    name = State()
    word_type = State()
