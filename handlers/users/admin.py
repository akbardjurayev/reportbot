import datetime
from pprint import pprint
from re import split
from openpyxl import Workbook
from datetime import datetime
from aiogram.dispatcher import FSMContext
from aiogram.types import Message, ReplyKeyboardRemove, CallbackQuery, InputFile
from babel.dates import parse_time

from data.config import ADMINS
from helpers import report_xlx
from loader import dp, bot, db
from message.button_text.btn_text import report_time_btn_txt
from message.function.get_keyboard_default import get_markup_default
from message.function.get_keyboard_inline import get_markup_inline_insert
from states.admin import AdminState


@dp.message_handler(commands='admin', chat_type='private', state='*')
async def bot_start(message: Message, state: FSMContext):
    await state.finish()
    print('come')
    if str(message.from_user.id) in ADMINS:
        await message.answer(f"Assalomu aleykum, {message.from_user.full_name}! Siz adminsiz!",reply_markup=ReplyKeyboardRemove())
        await message.answer("Muddatni tanlang:", reply_markup=await get_markup_inline_insert('uz', report_time_btn_txt))
        await AdminState.admin.set()


@dp.callback_query_handler(lambda m: m.data and m.data.startswith("report"), state=AdminState.admin)
async def bot_start(callback_data: CallbackQuery, state: FSMContext):
    await callback_data.answer()
    data = split('_', callback_data.data)
    a1 = await db.select_all_users()
    pprint(a1)
    users = []

    if data[1] == 'Kunlik':
        users = await db.select_daily_users()
    elif data[1] == 'Haftalik':
        users = await db.select_weekly_users()
        # print(users)
    elif data[1] == 'Oylik':
        users = await db.select_monthly_users()
    elif data[1] == 'Yillik':
        users = await db.select_yearly_users()
    xlx_path = report_xlx(users, data[1])
    await bot.send_document(
        chat_id=callback_data.from_user.id,
        document=InputFile(xlx_path),
        caption=f"📊 Users report\n\n{datetime.today().strftime('%d.%m.%Y  %H:%M')}",
    )