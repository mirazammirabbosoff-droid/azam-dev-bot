import asyncio
import os
from dotenv import load_dotenv # Установите командой: pip install python-dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile

# Загружаем переменные из файла .env (нужно для локального запуска)
load_dotenv()

# --- КОНФИГУРАЦИЯ ---
TOKEN = os.getenv("TOKEN") # Берет токен из переменной окружения
ADMIN_ID = 5867885595 

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- СОСТОЯНИЯ ---
class ContactForm(StatesGroup):
    name = State()
    telegram = State()
    text = State()

# --- КЛАВИАТУРЫ ---
def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛠 Навыки", callback_data="skills")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="stats")],
        [InlineKeyboardButton(text="📂 Проекты", callback_data="projects")],
        [InlineKeyboardButton(text="📩 Связаться", callback_data="contact")]
    ])

def back_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="start_menu")]
    ])

# --- ХЕНДЛЕРЫ ---

@dp.message(Command("start"))
@dp.callback_query(F.data == "start_menu")
async def start_cmd(message: types.Message | types.CallbackQuery, state: FSMContext = None):
    if state: await state.clear()
    
    photo = FSInputFile("welcome.png")
    text = (
        "💻 <b>Azam.Dev</b>\n\n"
        "Python Backend Developer. Создаю высокопроизводительные решения для вашего бизнеса.\n\n"
        "Выберите интересующий раздел:"
    )
    
    if isinstance(message, types.CallbackQuery):
        await message.message.answer_photo(photo=photo, caption=text, parse_mode="HTML", reply_markup=main_menu())
        await message.message.delete()
    else:
        await message.answer_photo(photo=photo, caption=text, parse_mode="HTML", reply_markup=main_menu())

@dp.callback_query(F.data == "skills")
async def show_skills(callback: types.CallbackQuery):
    text = (
        "🛠 <b>ТЕХНОЛОГИЧЕСКИЙ СТЕК</b>\n\n"
        "💻 <b>БЭКЕНД:</b> <code>FastAPI, PostgreSQL, Redis</code>\n"
        "🤖 <b>БОТЫ:</b> <code>aiogram 3.x, Webhooks</code>\n"
        "🚀 <b>DEVOPS:</b> <code>Docker, Linux, Nginx</code>"
    )
    await callback.message.edit_caption(caption=text, parse_mode="HTML", reply_markup=back_menu())

@dp.callback_query(F.data == "stats")
async def show_stats(callback: types.CallbackQuery):
    text = (
        "📊 <b>DASHBOARD: AZAM.DEV</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "🚀 <b>ПРОЕКТЫ:</b> <code>10+ выполненных</code>\n"
        "📜 <b>КОД:</b> <code>5,000+ строк</code>\n"
        "⚡ <b>UPTIME:</b> <code>100% стабильность</code>\n"
        "🌐 <b>ENGLISH:</b> <code>Pre-IELTS</code>\n\n"
        "🔗 <a href='https://mirazammirabbosoff-droid.github.io/premium-portfolio/'>Перейти на полный дашборд</a>\n"
        "━━━━━━━━━━━━━━━━━━━━━"
    )
    await callback.message.edit_caption(caption=text, parse_mode="HTML", reply_markup=back_menu())

@dp.callback_query(F.data == "projects")
async def show_projects(callback: types.CallbackQuery):
    text = (
        "📂 <b>ПОРТФОЛИО ПРОЕКТОВ</b>\n\n"
        "1️⃣ <b>CloudBudget</b>\n🔗 <a href='https://mirazammirabbosoff-droid.github.io/cloudbudget/'>Открыть проект</a>\n\n"
        "2️⃣ <b>Konstruct</b>\n🔗 <a href='https://mirazammirabbosoff-droid.github.io/konstruct/'>Открыть проект</a>"
    )
    await callback.message.edit_caption(caption=text, parse_mode="HTML", reply_markup=back_menu(), disable_web_page_preview=True)

@dp.callback_query(F.data == "contact")
async def contact_form(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_caption(caption="👤 Как я могу к вам обращаться?", reply_markup=back_menu())
    await state.set_state(ContactForm.name)

@dp.message(ContactForm.name)
async def get_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("💬 Укажите ваш Telegram-никнейм (@username):", reply_markup=back_menu())
    await state.set_state(ContactForm.telegram)

@dp.message(ContactForm.telegram)
async def get_tg(message: types.Message, state: FSMContext):
    await state.update_data(tg=message.text)
    await message.answer("📝 Кратко опишите суть проекта:", reply_markup=back_menu())
    await state.set_state(ContactForm.text)

@dp.message(ContactForm.text)
async def get_text(message: types.Message, state: FSMContext):
    data = await state.get_data()
    await bot.send_message(ADMIN_ID, 
        f"📩 <b>Новая заявка:</b>\n\n"
        f"Имя: {data['name']}\n"
        f"Telegram: {data['tg']}\n"
        f"Суть: {message.text}", parse_mode="HTML")
    
    await message.answer("✅ Спасибо! Заявка принята, скоро свяжусь с вами.", reply_markup=back_menu())
    await state.clear()

async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())