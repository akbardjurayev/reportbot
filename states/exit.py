from aiogram.dispatcher.filters.state import State, StatesGroup


class ExitState(StatesGroup):
    exit_state = State()
