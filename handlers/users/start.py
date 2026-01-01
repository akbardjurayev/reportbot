import base64
import datetime
import os
from linecache import cache
from re import split
from time import sleep

from PIL import Image
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.builtin import CommandStart
from aiogram.types import *
from pyzbar.pyzbar import decode
from pyzxing import BarCodeReader

from data.config import ADMINS
from helpers import qr_generate, qr_read, generate_unique_code
from loader import dp, bot, db
from message.button_text.btn_text import *
from message.function.get_keyboard_default import get_markup_default
from message.function.get_keyboard_inline import get_markup_inline
from states.report import ReportState, ReportVisitorLongState, ReportVehicleState

@dp.message_handler(CommandStart(), chat_type='private', state='*')
async def bot_start(message: Message, state: FSMContext):
    await state.finish()
    pass_numbers = await db.get_pass_number()
    print(pass_numbers)
    print(type(pass_numbers))
    await message.answer(f"Assalomu aleykum, {message.from_user.full_name}!\n",
                         reply_markup=await get_markup_default('uz', transfer_btn_txt))
    await ReportState.transfer_type.set()


@dp.message_handler(content_types=ContentType.PHOTO, state='*')
async def read_qr_code(message: Message):
    print('come')
    photo = message.photo[-1]
    file = await photo.download()
    # try:
    sleep(3)
    print('evoke')
    img = Image.open(file.name)
    results = decode(img)
    print(results)
    if not results:
        print('come')
        await message.answer("QR code topilmadi ❌. Rasmni  qaytadan aniqroq qilib yuboring")
        qr_text = results[0].data.decode("utf-8")
        data = (base64.b64decode(qr_text).decode('utf-8'))
        print(data[0])
        data1 = {
            "Ismi": {data['name']},
            "Kompaniya": {data['company_name']},
            "Mashina": {data.get('car_number', 'Mavjud emas')},
            "Maqsad": {data['goal']},
            "Kirgan": {data['income_time']}
        }
        await message.answer(
            f"Ismi:{data['name']}\nKompaniya: {data['company_name']}\nMashina raqami: {data.get('car_number', 'Mavjud emas')}\nMaqsad: {data['goal']}\nKirgan vaqti: {data['income_time']}")
        # except Exception as e:
        #     await message.answer(f"Xatolik yuz berdi: {e}\n\nRasmni  qaytadan aniqroq qilib yuboring")


@dp.message_handler(text=['❌ Bekor qilish', '🏠 Asosiy menu'], state='*')
async def cancel(message: Message, state: FSMContext):
    await state.finish()
    await message.answer('Asosiy menu', reply_markup=await get_markup_default('uz', transfer_btn_txt))
    await ReportState.transfer_type.set()


@dp.message_handler(text='🟩 Kirish', chat_type='private', state=ReportState.transfer_type)
async def bot_start(message: Message, state: FSMContext):
    await message.answer('Tanlang', reply_markup=await get_markup_default('uz', type_btn_txt))
    await ReportState.person_in.set()


@dp.message_handler(text='🧍 Mehmon', chat_type='private', state=ReportState.person_in)
async def bot_start(message: Message, state: FSMContext):
    await message.answer('Uzoq muddatgami yoki qisqa ?', reply_markup=await get_markup_default('uz', term_btn_txt))
    await ReportState.transfer.set()


@dp.message_handler(text='🚗 Transport', chat_type='private', state=ReportState.person_in)
async def bot_start(message: Message, state: FSMContext):
    await message.answer('Uzoq muddatgami yoki qisqa ?', reply_markup=await get_markup_default('uz', term_btn_txt))
    await ReportVehicleState.transfer.set()


@dp.message_handler(text='Uzoq', chat_type='private', state=ReportState.transfer)
async def bot_start(message: Message, state: FSMContext):
    await state.update_data(income_type='long')
    await message.answer('Mehmon ismini kiriting', reply_markup=ReplyKeyboardRemove())
    await ReportVisitorLongState.name.set()


# qisqa

@dp.message_handler(text='Qisqa', chat_type='private', state=ReportState.transfer)
async def bot_start(message: Message, state: FSMContext):
    await state.update_data(income_type='short')
    await message.answer('Mehmon ismini kiriting', reply_markup=await get_markup_default('uz', cancel_btn_txt))
    await ReportVisitorLongState.name.set()


@dp.message_handler(chat_type='private', state=ReportVisitorLongState.name)
async def bot_start(message: Message, state: FSMContext):
    await state.update_data(visitor_name=message.text)
    await message.answer('Kompaniya nomini kiriting', reply_markup=await get_markup_default('uz', cancel_btn_txt))
    await ReportVisitorLongState.company.set()


@dp.message_handler(chat_type='private', state=ReportVisitorLongState.company)
async def bot_start(message: Message, state: FSMContext):
    await state.update_data(company_name=message.text)
    data = await state.get_data()
    if (data['income_type'] == 'short'):
        await message.answer('Chiqish vaqtini kiriting:',
                             reply_markup=await get_markup_inline('uz', short_day_btn_txt))
        await ReportVisitorLongState.short_time.set()
    if (data['income_type'] == 'long'):
        await message.answer('Nima maqsadda ?', reply_markup=await get_markup_default('uz', cancel_btn_txt))
        await ReportVisitorLongState.goal.set()


@dp.callback_query_handler(lambda c: c.data and ("kun" in c.data or "hafta" in c.data),
                           state=ReportVisitorLongState.short_time)
async def bot_start(callback_data: CallbackQuery, state: FSMContext):
    await callback_data.answer()
    date = split(' ', callback_data.data)
    if (date[1] == 'kun'):
        today = datetime.datetime.today()
        out_date = today + datetime.timedelta(days=int(date[0]))
        await state.update_data(out_date=out_date.strftime("%Y-%m-%d %H:%M"),
                                out_date_day=date[0])
    if (date[1] == 'hafta'):
        today = datetime.datetime.today()
        out_date = today + datetime.timedelta(days=7)
        await state.update_data(out_date=out_date.strftime("%Y-%m-%d %H:%M"),
                                out_date_day='7')
    await callback_data.message.answer('Nima maqsadda ?')
    await ReportVisitorLongState.goal.set()


@dp.message_handler(chat_type='private', state=ReportVisitorLongState.goal)
async def bot_start(message: Message, state: FSMContext):
    await state.update_data(goal=message.text)
    data = await state.get_data()
    await message.answer("Ma'lumotlar to'g'rimi ?")
    if (data['income_type'] == 'long'):
        await message.answer(f"Ism: {data['visitor_name']}\n"
                             f"Kompaniya nomi: {data['company_name']}\n"
                             f"Maqsad: {data['goal']}\n"
                             f"Kirgan vaqti: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}",
                             reply_markup=await get_markup_inline('uz', check_btn_txt))
    if (data['income_type'] == 'short'):
        await message.answer(f"Ism: {data['visitor_name']}\n"
                             f"Kompaniya nomi: {data['company_name']}\n"
                             f"Maqsad: {data['goal']}\n"
                             f"Kirgan vaqti: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
                             f"Chiqish vaqti: {data['out_date']}\n",
                             reply_markup=await get_markup_inline('uz', check_btn_txt))

    await ReportVisitorLongState.check.set()


@dp.callback_query_handler(state=ReportVisitorLongState.check)
async def check(callback_query: CallbackQuery, state: FSMContext):
    if (callback_query.data == '✅ Ha'):
        await callback_query.answer()
        data = await state.get_data()
        car_number = data.get("car_number")
        out_date = data.get("out_date_day")
        pass_code = generate_unique_code()
        await state.update_data(pass_code=pass_code)
        # try:
        await db.create_user(
            username=callback_query.message.chat.username,
            name=data['visitor_name'],
            car_number=car_number,
            company_name=data['company_name'],
            goal=data['goal'],
            term=data['income_type'],
            period=out_date,
            pass_number=str(pass_code),
            created_at=datetime.datetime.now(),
            updated_at=datetime.datetime.now()
        )
        # except Exception as e:
        #     await callback_query.message.answer(f"User saqlanmadi xatolik:  {e}")
        if 'out_date' in data:
            qr_generate(
                str({
                    'name': {data['visitor_name']},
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
                    caption=f"Kod: {pass_code}\n\n"
                            f"Ism: {data['visitor_name']}\n"
                            f"Kompaniya nomi: {data['company_name']}\n"
                            f"Maqsad: {data['goal']}\n"
                            f"Kirgan vaqti: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
                            f"Chiqish vaqti: {data['out_date']}"
                    , reply_markup=await get_markup_default('uz', main_btn_txt)
                )
        else:
            qr_generate(
                str({
                    'name': {data['visitor_name']},
                    'company_name': {data['company_name']},
                    'goal': {data['goal']},
                    'income_time': {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}
                })
            )
            with open("wide_border_qrcode.png", "rb") as photo:
                await bot.send_photo(
                    chat_id=callback_query.message.chat.id,
                    photo=photo,
                    caption=f"Kod: {pass_code}\n\n"
                            f"Ism: {data['visitor_name']}\n"
                            f"Kompaniya nomi: {data['company_name']}\n"
                            f"Maqsad: {data['goal']}\n"
                            f"Kirgan vaqti: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}"
                    , reply_markup=await get_markup_default('uz', main_btn_txt)
                )
    if (callback_query.data == "❌ Yo'q"):
        await callback_query.answer()
        await callback_query.message.answer("Mehmon ismini kiriting:",
                                            reply_markup=await get_markup_default('uz', cancel_btn_txt))
        await ReportVisitorLongState.name.set()
