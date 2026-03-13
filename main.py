import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import ReplyKeyboardBuilder

# Твой рабочий токен
TOKEN = '8667339375:AAGHz6IuRXV5mVJdufvOxBSYJvrUq9belqQ'
bot = Bot(token=TOKEN)
dp = Dispatcher()

# База данных игроков в памяти
users = {}

def get_user(user_id):
    if user_id not in users:
        users[user_id] = {"balance": 0, "inventory": [], "business": False}
    return users[user_id]

# Функция начисления миллиардов (работает каждую секунду)
async def income_loop():
    while True:
        await asyncio.sleep(1)
        for user_id in users:
            if users[user_id]["business"]:
                users[user_id]["balance"] += 1000000000

# Кнопки меню
def main_kb():
    builder = ReplyKeyboardBuilder()
    builder.button(text="💰 Клик!")
    builder.button(text="🎒 Инвентарь")
    builder.button(text="🛒 Магазин")
    builder.adjust(1, 2)
    return builder.as_markup(resize_keyboard=True)

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        "👋 Привет! Я твой бот-кликер.\n"
        "Нажимай кнопку, чтобы заработать.\n"
        "🤫 Есть секретная команда: +малой", 
        reply_markup=main_kb()
    )

# СЕКРЕТКА: +малой
@dp.message(F.text.lower() == "+малой")
async def secret_menu(message: types.Message):
    kb = ReplyKeyboardBuilder()
    kb.button(text="🚀 Купить Бизнес Малой (50)")
    kb.button(text="⬅️ Назад")
    await message.answer(
        "🔥 СЕКРЕТНЫЙ БИЗНЕС ОТКРЫТ!\n"
        "Цена: 50 монет.\n"
        "Доход: 1 000 000 000 коинов в секунду!", 
        reply_markup=kb.as_markup(resize_keyboard=True)
    )

@dp.message(F.text == "🚀 Купить Бизнес Малой (50)")
async def buy_business(message: types.Message):
    user = get_user(message.from_user.id)
    if user["business"]:
        await message.answer("У тебя уже есть этот бизнес!")
    elif user["balance"] >= 50:
        user["balance"] -= 50
        user["business"] = True
        await message.answer("✅ Готово! Ты теперь миллиардер. Проверь инвентарь через 5 секунд!")
    else:
        await message.answer(f"Нужно 50 монет, а у тебя {user['balance']}")

@dp.message(F.text == "💰 Клик!")
async def click(message: types.Message):
    user = get_user(message.from_user.id)
    user["balance"] += 1
    await message.answer(f"Клик! Баланс: {user['balance']}")

@dp.message(F.text == "🛒 Магазин")
async def shop(message: types.Message):
    kb = ReplyKeyboardBuilder()
    kb.button(text="📱 iPhone (100)")
    kb.button(text="💎 iPhone Pro (200)")
    kb.button(text="👑 Pro Max (500)")
    kb.button(text="✈️ Самолет (100000)")
    kb.button(text="⬅️ Назад")
    kb.adjust(2, 2, 1)
    await message.answer("Магазин товаров:", reply_markup=kb.as_markup(resize_keyboard=True))

@dp.message(F.text.startswith(("📱", "💎", "👑", "✈️")))
async def buy_item(message: types.Message):
    user = get_user(message.from_user.id)
    prices = {"📱 iPhone (100)": 100, "💎 iPhone Pro (200)": 200, "👑 Pro Max (500)": 500, "✈️ Самолет (100000)": 100000}
    price = prices.get(message.text)
    
    if user["balance"] >= price:
        user["balance"] -= price
        user["inventory"].append(message.text.split(" (")[0])
        await message.answer(f"✅ Ты купила {message.text}!")
    else:
        await message.answer("Недостаточно средств!")

@dp.message(F.text == "🎒 Инвентарь")
async def show_inv(message: types.Message):
    user = get_user(message.from_user.id)
    status = "✅ ВКЛ (1 млрд/сек)" if user["business"] else "❌ ВЫКЛ"
    items = ", ".join(user["inventory"]) if user["inventory"] else "Пусто"
    await message.answer(
        f"💰 Баланс: {user['balance']}\n"
        f"🚀 Бизнес Малой: {status}\n"
        f"🎒 Твои вещи: {items}"
    )

@dp.message(F.text == "⬅️ Назад")
async def go_back(message: types.Message):
    await message.answer("Главное меню:", reply_markup=main_kb())

async def main():
    asyncio.create_task(income_loop())
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
