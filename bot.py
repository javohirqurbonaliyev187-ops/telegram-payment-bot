import asyncio
import random
import string

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery
)

TOKEN = "8833103277:AAFwHVrDUIA5G3S78TBE3AuZBBzMjJ6fOJ4"
ADMIN_GROUP_ID = -1003775762874

bot = Bot(token=TOKEN)
dp = Dispatcher()

user_plans = {}
waiting_for_screenshot = set()


def generate_premium_code():
    chars = string.ascii_uppercase + string.digits
    return "PREM-" + "".join(random.choice(chars) for _ in range(8))


@dp.message(Command("start"))
async def start(message: Message):
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Monthly")],
            [KeyboardButton(text="Yearly")]
        ],
        resize_keyboard=True
    )
    await message.answer("Subscription tanlang:", reply_markup=keyboard)


@dp.message(F.text.in_(["Monthly", "Yearly"]))
async def choose_plan(message: Message):
    user_plans[message.from_user.id] = message.text

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Click")],
            [KeyboardButton(text="Payme")],
            [KeyboardButton(text="Paynet")]
        ],
        resize_keyboard=True
    )

    await message.answer("Payment method tanlang:", reply_markup=keyboard)


@dp.message(F.text.in_(["Click", "Payme", "Paynet"]))
async def choose_payment(message: Message):
    plan = user_plans.get(message.from_user.id)
    price = "49,990 so'm" if plan == "Monthly" else "559,990 so'm"

    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="✅ To'lov qildim")]],
        resize_keyboard=True
    )

    await message.answer(
        f"Payment: {message.text}\n"
        f"Plan: {plan}\n"
        f"Narx: {price}\n\n"
        "Karta: 8600 1234 5678 9999\n"
        "Ism: Abdulloh F",
        reply_markup=keyboard
    )


@dp.message(F.text == "✅ To'lov qildim")
async def paid(message: Message):
    waiting_for_screenshot.add(message.from_user.id)
    await message.answer("Screenshot yuboring 📸")


@dp.message(F.photo)
async def photo_handler(message: Message):
    user_id = message.from_user.id

    if user_id not in waiting_for_screenshot:
        return

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Tasdiqlayman",
                    callback_data=f"approve:{user_id}"
                ),
                InlineKeyboardButton(
                    text="❌ Tasdiqlamayman",
                    callback_data=f"reject:{user_id}"
                )
            ]
        ]
    )

    await bot.send_photo(
        ADMIN_GROUP_ID,
        message.photo[-1].file_id,
        caption=(
            f"💳 New Payment\n"
            f"User ID: {user_id}\n"
            f"Username: @{message.from_user.username}"
        ),
        reply_markup=keyboard
    )

    waiting_for_screenshot.remove(user_id)
    await message.answer(
        "Adminlarga yuborildi ✅",
        reply_markup=ReplyKeyboardRemove()
    )


@dp.callback_query(F.data.startswith("approve:"))
async def approve_payment(callback: CallbackQuery):
    user_id = int(callback.data.split(":")[1])
    premium_code = generate_premium_code()

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Tushunarli", callback_data="understood_ok")]
        ]
    )

    await bot.send_message(
        user_id,
        f"✅ Sizga premium olish huquqi berildi!\n\n"
        f"Premium code: {premium_code}\n\n"
        f"Shu kodni kiriting va premiumni oling.",
        reply_markup=keyboard
    )

    await callback.message.edit_caption(
        caption=callback.message.caption + "\n\n✅ TASDIQLANDI"
    )

    await callback.answer("Tasdiqlandi")


@dp.callback_query(F.data.startswith("reject:"))
async def reject_payment(callback: CallbackQuery):
    user_id = int(callback.data.split(":")[1])

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Tushunarli", callback_data="understood_retry")]
        ]
    )

    await bot.send_message(
        user_id,
        "❌ Uzr, to'lovingizda qandaydir xato bor.",
        reply_markup=keyboard
    )

    await callback.message.edit_caption(
        caption=callback.message.caption + "\n\n❌ RAD ETILDI"
    )

    await callback.answer("Rad etildi")


@dp.callback_query(F.data == "understood_ok")
async def understood_ok(callback: CallbackQuery):
    await callback.message.answer("❤️ Haridingiz uchun rahmat!")
    await callback.answer()


@dp.callback_query(F.data == "understood_retry")
async def understood_retry(callback: CallbackQuery):
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Monthly")],
            [KeyboardButton(text="Yearly")]
        ],
        resize_keyboard=True
    )

    await callback.message.answer(
        "Qaytadan urinib ko'ring.\nSubscription methodni tanlang:",
        reply_markup=keyboard
    )
    await callback.answer()


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())