from aiogram.dispatcher.filters.state import State, StatesGroup


class ExitTypeState(StatesGroup):
    type = State()


class ImageTypeState(StatesGroup):
    image = State()
    data = State()

class NumberTypeState(StatesGroup):
    number = State()
    data = State()


