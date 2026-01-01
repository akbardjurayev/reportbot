import datetime
from re import split

from aiogram.dispatcher import FSMContext
from aiogram.types import Message, ReplyKeyboardRemove, CallbackQuery

from helpers import qr_generate, generate_unique_code
from loader import dp, bot
from message.button_text.btn_text import short_day_btn_txt, check_btn_txt, cancel_btn_txt, main_btn_txt
from message.function.get_keyboard_default import get_markup_default
from message.function.get_keyboard_inline import get_markup_inline
from states.report import ReportVehicleState


@dp.message_handler(text='Uzoq', chat_type='private', state=ReportVehicleState.transfer)
async def bot_start(message: Message, state: FSMContext):
    await state.update_data(income_type='long')
    await message.answer('Transport raqamini kiriting:', reply_markup=await get_markup_default('uz', cancel_btn_txt))
    await ReportVehicleState.car_number.set()


# qisqa


@dp.message_handler(text='Qisqa', chat_type='private', state=ReportVehicleState.transfer)
async def bot_start(message: Message, state: FSMContext):
    await state.update_data(income_type='short')
    await message.answer('Transport raqamini kiriting:', reply_markup=await get_markup_default('uz', cancel_btn_txt))
    await ReportVehicleState.car_number.set()


@dp.message_handler(chat_type='private', state=ReportVehicleState.car_number)
async def bot_start(message: Message, state: FSMContext):
    await state.update_data(car_number=message.text)
    await message.answer('Haydovchi ismini kiriting:', reply_markup=await get_markup_default('uz', cancel_btn_txt))
    await ReportVehicleState.driver_name.set()


@dp.message_handler(chat_type='private', state=ReportVehicleState.driver_name)
async def bot_start(message: Message, state: FSMContext):
    await state.update_data(driver_name=message.text)
    await message.answer('Kompaniya nomini kiriting:', reply_markup=await get_markup_default('uz', cancel_btn_txt))
    await ReportVehicleState.company_name.set()


@dp.message_handler(chat_type='private', state=ReportVehicleState.company_name)
async def bot_start(message: Message, state: FSMContext):
    await state.update_data(company_name=message.text)
    data = await state.get_data()
    if (data['income_type'] == 'short'):
        await message.answer('Chiqish vaqtini kiriting:', reply_markup=await get_markup_inline('uz', short_day_btn_txt))
        await ReportVehicleState.short_time.set()
    if (data['income_type'] == 'long'):
        await message.answer('Nima maqsadda ?', reply_markup=await get_markup_default('uz', cancel_btn_txt))
        await ReportVehicleState.goal.set()


@dp.message_handler(chat_type='private', state=ReportVehicleState.short_time)
async def bot_start(message: Message, state: FSMContext):
    await state.update_data(goal=message.text)
    await message.answer('Nima maqsadda ?', reply_markup=await get_markup_default('uz', cancel_btn_txt))
    await ReportVehicleState.goal.set()


@dp.callback_query_handler(lambda c: c.data and ("kun" in c.data or "hafta" in c.data),
                           state=ReportVehicleState.short_time)
async def bot_start(callback_data: CallbackQuery, state: FSMContext):
    await callback_data.answer()
    date = split(' ', callback_data.data)
    if (date[1] == 'kun'):
        today = datetime.datetime.today()
        out_date = today + datetime.timedelta(days=int(date[0]))
        await state.update_data(out_date=out_date.strftime("%Y-%m-%d %H:%M"))
    if (date[1] == 'hafta'):
        today = datetime.datetime.today()
        out_date = today + datetime.timedelta(days=7)
        await state.update_data(out_date=out_date.strftime("%Y-%m-%d %H:%M"))
    await callback_data.message.answer('Nima maqsadda ?', reply_markup=await get_markup_default('uz', cancel_btn_txt))
    await ReportVehicleState.goal.set()


@dp.message_handler(chat_type='private', state=ReportVehicleState.goal)
async def bot_start(message: Message, state: FSMContext):
    await state.update_data(goal=message.text)
    data = await state.get_data()
    await message.answer("Ma'lumotlar to'g'rimi ?", reply_markup=await get_markup_default('uz', cancel_btn_txt))
    if (data['income_type'] == 'long'):
        await message.answer(f"Haydovchi ismi: {data['driver_name']}\n"
                             f"Mashina raqami: {data['car_number']}\n"
                             f"Kompaniya nomi: {data['company_name']}\n"
                             f"Maqsad: {data['goal']}\n"
                             f"Kirgan vaqti: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}",
                             reply_markup=await get_markup_inline('uz', check_btn_txt))
    if (data['income_type'] == 'short'):
        await message.answer(f"Haydovchi ismi: {data['driver_name']}\n"
                             f"Mashina raqami: {data['car_number']}\n"
                             f"Kompaniya nomi: {data['company_name']}\n"
                             f"Maqsad: {data['goal']}\n"
                             f"Kirgan vaqti: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
                             f"Chiqish vaqti: {data['out_date']}\n",
                             reply_markup=await get_markup_inline('uz', check_btn_txt))

    await ReportVehicleState.check.set()


@dp.callback_query_handler(state=ReportVehicleState.check)
async def check(callback_query: CallbackQuery, state: FSMContext):
    if (callback_query.data == '✅ Ha'):
        pass_code = generate_unique_code()
        await state.update_data(pass_code=pass_code)
        data = await state.get_data()
        await callback_query.answer()
        if 'out_date' in data:
            qr_generate(
                str({
                    'paas_code': pass_code,
                    'name': {data['driver_name']},
                    'car_number': {data['car_number']},
                    'company_name': {data['company_name']},
                    'goal': {data['goal']},
                    'income_time': {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')},
                    'out_date': data['out_date']
                })
            )
            with open("wide_border_qrcode.png", "rb") as photo:
                await bot.send_photo(
                    chat_id=callback_query.message.chat.id,
                    photo=photo,
                    caption=f"Haydovchi raqami: {pass_code}\n\n"
                            f"Haydovchi ismi {data['driver_name']}\n"
                            f"Mashina raqami {data['car_number']}\n"
                            f"Kompaniya nomi: {data['company_name']}\n"
                            f"Maqsad: {data['goal']}\n"
                            f"Kirgan vaqti: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
                            f"Chiqish vaqti: {data['out_date']}"
                    , reply_markup=await get_markup_default('uz', main_btn_txt)
                )
        else:
            qr_generate(
                str({
                    'paas_code': pass_code,
                    'name': {data['driver_name']},
                    'company_name': {data['company_name']},
                    'car_number': {data['car_number']},
                    'goal': {data['goal']},
                    'income_time': {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}
                })
            )
            with open("wide_border_qrcode.png", "rb") as photo:
                await bot.send_photo(
                    chat_id=callback_query.message.chat.id,
                    photo=photo,
                    caption=f"Haydovchi raqami: {pass_code}\n\n"
                            f"Haydovchi ismi: {data['driver_name']}\n"
                            f"Mashina raqami {data['car_number']}\n"
                            f"Kompaniya nomi: {data['company_name']}\n"
                            f"Maqsad: {data['goal']}\n"
                            f"Kirgan vaqti: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}"
                    , reply_markup=await get_markup_default('uz', main_btn_txt)
                )

    if (callback_query.data == "❌ Yo'q"):
        await callback_query.answer()
        await callback_query.message.answer('Transport raqamini kiriting:', reply_markup=ReplyKeyboardRemove())
        await ReportVehicleState.car_number.set()
