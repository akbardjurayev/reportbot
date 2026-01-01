from aiogram.dispatcher import FSMContext
from aiogram.types import *

from loader import dp, db
from message.button_text.btn_text import menu_btn_txt, cancel_btn_txt
from message.function.get_keyboard_default import get_markup_default
from states.language import LanguageState


@dp.message_handler(text=['➕Til qo\'shish'])
async def add_language(message: Message):
    languages = await db.get_languages()
    text = '<b>Mavjud tillar:</b>\n\n'
    for language in languages:
        text += f"{language['flag']} - {language['name']} - {language['code']}\n"
    await message.answer(text)
    await message.answer('Tilni kiriting:', reply_markup=await get_markup_default('uz', cancel_btn_txt))
    await LanguageState.name.set()


@dp.message_handler(state=LanguageState.name)
async def add_language_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer('Til kodini kiriting:')
    await LanguageState.code.set()


@dp.message_handler(state=LanguageState.code)
async def add_language_code(message: Message, state: FSMContext):
    await state.update_data(code=message.text)
    await message.answer('Til belgisini kiriting:')
    await LanguageState.flag.set()


@dp.message_handler(state=LanguageState.flag)
async def add_language_flag(message: Message, state: FSMContext):
    await state.update_data(flag=message.text)
    data = await state.get_data()
    await db.add_language(data['name'], data['code'], data['flag'])
    await message.answer('Til qo\'shildi!', reply_markup=await get_markup_default('uz', menu_btn_txt))
    await state.finish()
