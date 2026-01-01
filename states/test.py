from aiogram.dispatcher.filters.state import State, StatesGroup


class TestState(StatesGroup):
    tests = State()
    test = State()
    test_result = State()
    answer = State()
    upload_file = State()
