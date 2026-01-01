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
from message.function.get_keyboard_inline import get_markup_inline, get_answer_btn
from states.exit import ExitState
from states.report import ReportState, ReportVisitorLongState, ReportVehicleState
from states.type import *


@dp.message_handler(text=['❌ Bekor qilish', '🏠 Asosiy menu'], state='*')
async def cancel(message: Message, state: FSMContext):
    await state.finish()
    await message.answer('Asosiy menu', reply_markup=await get_markup_default('uz', transfer_btn_txt))
    await ReportState.transfer_type.set()


@dp.message_handler(text=['🟥 Chiqish'], chat_type='private', state='*')
async def bot_start(message: Message, state: FSMContext):
    await state.finish()
    # QR code rasmini yuboring yoki mehmon idsini kiriting
    await message.answer(f"Mehmon qaysi usulda chiqadi ?",
                         reply_markup=await get_markup_default('uz', exit_btn_txt))
    await ExitTypeState.type.set()


@dp.message_handler(text=['🆔 ID Raqam'], chat_type='private', state=ExitTypeState.type)
async def bot_start(message: Message, state: FSMContext):
    await message.answer('Mehmon ID sini yuboring')
    await NumberTypeState.number.set()


@dp.message_handler(chat_type='private', state=NumberTypeState.number)
async def bot_start(message: Message, state: FSMContext):
    if len(message.text) == 4:
        user = {}
        try:
            user = await db.select_user_by_number(message.text)
        except:
            await  message.answer("Bunday mehmon yo'q!")
            await message.answer('Qayta kiriting')
            await NumberTypeState.number.set()
        await message.answer(f"ID: {user['pass_number']}\n\nIsm: {user['name']}\nMashina raqami: {user['car_number']}\nKompaniya nomi: {user['company_name']}\nMaqsad: {user['goal']}\nChiqish vaqti: {user['departure_time']}", reply_markup=await get_answer_btn(message.text,'uz', status_btn_txt))
        await ExitState.exit_state.set()


@dp.callback_query_handler(lambda m: m.data and m.data.startswith("Chiqarish_"),state=ExitState.exit_state)
async def bot_start(callback_data: CallbackQuery, state: FSMContext):
    await callback_data.answer()
    data = split('_', callback_data.data)
    user_exit = await db.update_user_status(data[1])
    await callback_data.message.answer(f'🚶‍♂️‍➡️ Mehmon chiqdi chiqarildi', reply_markup=await get_markup_default('uz', transfer_btn_txt))
    await ReportState.transfer_type.set()

@dp.message_handler(text=['📷 QR scan'], chat_type='private', state=ExitTypeState.type)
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
