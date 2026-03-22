import asyncio
import os
from datetime import datetime

from aiogram import Bot, Dispatcher
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command, CommandStart
from aiogram.client.default import DefaultBotProperties
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv('TOKEN')

bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode="HTML")
)

dp = Dispatcher()

users = {}

# ---------------- BUTTONS ----------------
main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🟢 Income"), KeyboardButton(text="🔴 Expense")],
        [KeyboardButton(text="💳 Balance"), KeyboardButton(text="📜 History")]
    ],
    resize_keyboard=True
)

# ---------------- START ----------------
@dp.message(CommandStart())
async def start_handler(message: Message):
    user_id = message.from_user.id

    users[user_id] = {
        "balance": None,
        "history": [],
        "mode": None
    }

    await message.answer(
        "💰 <b>Welcome!</b>\n\n"
        "👉 Enter your starting balance:",
        reply_markup=main_keyboard
    )

# ---------------- MAIN ----------------
@dp.message()
async def handler(message: Message):
    user_id = message.from_user.id
    text = message.text.strip()

    if user_id not in users:
        await message.answer("⚠️ Use /start first")
        return

    user = users[user_id]

    # 🟡 SET BALANCE
    if user["balance"] is None:
        try:
            user["balance"] = int(text)
            await message.answer(
                f"✅ Balance set: <b>{user['balance']}</b>",
                reply_markup=main_keyboard
            )
        except ValueError:
            await message.answer("⚠️ Enter a number")
        return

    # 🟢 BUTTONS
    if text == "🟢 Income":
        user["mode"] = "income"
        await message.answer("💵 Enter: amount + description\nExample: 100 salary")
        return

    if text == "🔴 Expense":
        user["mode"] = "expense"
        await message.answer("💸 Enter: amount + description\nExample: 50 food")
        return

    if text == "💳 Balance":
        await message.answer(f"💰 <b>{user['balance']}</b>")
        return

    if text == "📜 History":
        if not user["history"]:
            await message.answer("📭 No history")
            return

        text_out = "📜 <b>History</b>\n\n"

        for item in user["history"]:
            emoji = "🟢" if item["amount"] > 0 else "🔴"

            text_out += (
                f"🕒 {item['date']}\n"
                f"{emoji} <b>{abs(item['amount'])}</b> - {item['desc']}\n\n"
            )

        await message.answer(text_out)
        return

    # 🟢 HANDLE INPUT AFTER BUTTON
    if user["mode"] in ["income", "expense"]:
        parts = text.split()

        if len(parts) < 2:
            await message.answer("❗ Example: 100 salary")
            return

        try:
            amount = int(parts[0])
            desc = " ".join(parts[1:])
            now = datetime.now().strftime("%Y-%m-%d %H:%M")

            if user["mode"] == "income":
                user["balance"] += amount
                stored_amount = amount
                emoji = "🟢"

            else:
                user["balance"] -= amount
                stored_amount = -amount
                emoji = "🔴"

            user["history"].append({
                "amount": stored_amount,
                "desc": desc,
                "date": now
            })

            await message.answer(
                f"{emoji} Saved!\n"
                f"💰 Balance: {user['balance']}",
                reply_markup=main_keyboard
            )

            user["mode"] = None

        except ValueError:
            await message.answer("⚠️ Enter valid number")

# ---------------- MAIN ----------------
async def main():
    print("✅ Bot running...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())