import asyncio
import logging
import sys
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiohttp import web

TOKEN = os.getenv("BOT_TOKEN")
GROUP_ID = int(os.getenv("GROUP_ID", "0"))

logging.basicConfig(level=logging.INFO, stream=sys.stdout)

class Form(StatesGroup):
    fio = State()
    city = State()
    age = State()
    status = State()
    source = State()
    contact = State()

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await message.answer("Привет! Давай заполним анкету.\n\nВведите ваше ФИО:")
    await state.set_state(Form.fio)

@dp.message(Form.fio)
async def process_fio(message: types.Message, state: FSMContext):
    await state.update_data(fio=message.text)
    await message.answer("Из какого вы города?")
    await state.set_state(Form.city)

@dp.message(Form.city)
async def process_city(message: types.Message, state: FSMContext):
    await state.update_data(city=message.text)
    await message.answer("Сколько вам лет? (Только цифры, 18+)")
    await state.set_state(Form.age)

@dp.message(Form.age)
async def process_age(message: types.Message, state: FSMContext):
    if not message.text.isdigit() or int(message.text) < 18:
        await message.answer("Нужно быть старше 18. Введите возраст цифрами:")
        return
    await state.update_data(age=message.text)
    await message.answer("Вы работаете или учитесь?")
    await state.set_state(Form.status)

@dp.message(Form.status)
async def process_status(message: types.Message, state: FSMContext):
    await state.update_data(status=message.text)
    await message.answer("Откуда вы о нас узнали?")
    await state.set_state(Form.source)

@dp.message(Form.source)
async def process_source(message: types.Message, state: FSMContext):
    await state.update_data(source=message.text)
    await message.answer("Оставьте контакт для связи (телефон или ник):")
    await state.set_state(Form.contact)

@dp.message(Form.contact)
async def process_contact(message: types.Message, state: FSMContext):
    data = await state.get_data()
    user_mention = f"@{message.from_user.username}" if message.from_user.username else f"ID: {message.from_user.id}"
    
    report = (
        f"📝 **Новая анкета!**\n\n"
        f"👤 **Аккаунт:** {user_mention}\n"
        f"1️⃣ **ФИО:** {data['fio']}\n"
        f"2️⃣ **Город:** {data['city']}\n"
        f"3️⃣ **Возраст:** {data['age']}\n"
        f"4️⃣ **Занятость:** {data['status']}\n"
        f"5️⃣ **Источник:** {data['source']}\n"
        f"📞 **Связь:** {message.text}"
    )

    try:
        await bot.send_message(GROUP_ID, report, parse_mode="Markdown")
        await message.answer("Готово! Анкета улетела к администраторам.")
    except Exception as e:
        logging.error(f"Ошибка отправки в группу: {e}")
        await message.answer("Произошла ошибка при отправке в группу. Но я тебя запомнил!")
    
    await state.clear()

async def handle(request):
    return web.Response(text="Bot is alive!")

async def main():
    # Запуск веб-сервера для Render (порт 10000 по умолчанию)
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    asyncio.create_task(site.start())

    print(f"!!! СЕРВЕР ЗАПУЩЕН НА ПОРТУ {port} !!!")
    
    try:
        user = await bot.get_me()
        print(f"!!! УСПЕХ: БОТ {user.full_name} (@{user.username}) НА СВЯЗИ !!!")
        await dp.start_polling(bot)
    except Exception as e:
        print(f"!!! КРИТИЧЕСКАЯ ОШИБКА: {e} !!!")

if __name__ == "__main__":
    asyncio.run(main())
