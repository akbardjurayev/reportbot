from aiogram.dispatcher.filters.state import State, StatesGroup


class ReportState(StatesGroup):
    transfer_type = State()
    person_in = State()
    person_out = State()
    transfer = State()
    today = State()
    week = State()
    month = State()
    date_begin = State()
    date_end = State()

class ReportVisitorLongState(StatesGroup):
    car_number = State()
    name = State()
    company = State()
    goal = State()
    short_time = State()
    check = State()
    qr_code = State()

class ReportVehicleState(StatesGroup):
    car_number = State()
    driver_name = State()
    company_name = State()
    short_time = State()
    goal = State()
    transfer = State()
    check = State()


