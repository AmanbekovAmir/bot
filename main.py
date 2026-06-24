import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from g4f.client import AsyncClient # Используем бесплатный клиент

# --- КОНФИГУРАЦИЯ ---
TELEGRAM_TOKEN = "8643305900:AAHg1WTUXyqKO6GATx5Sk-uEESqKmUoGyLU"

bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()
client = AsyncClient()

SYSTEM_PROMPT = (
    "Ты — универсальный Telegram-бот. Отвечай на всё, даже на смайлы. "
    "Будь кратким, полезным и креативным. Пиши на языке пользователя."
)

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer("Привет! Я твой бесплатный ИИ-помощник. Спрашивай о чём угодно!")


import g4f

# Создаем простую базу данных в памяти для хранения истории
# {user_id: [messages]}
context_storage = {}


@dp.message()
async def handle_message(message: types.Message):
    user_id = message.from_user.id
    user_input = message.text if message.text else "Привет!"

    # 1. Работа с контекстом (Память)
    if user_id not in context_storage:
        context_storage[user_id] = [{"role": "system", "content": SYSTEM_PROMPT}]

    context_storage[user_id].append({"role": "user", "content": user_input})

    # Ограничиваем историю 6-ю сообщениями, чтобы бот не "тупил"
    if len(context_storage[user_id]) > 7:
        context_storage[user_id] = [context_storage[user_id][0]] + context_storage[user_id][-6:]

    try:
        await bot.send_chat_action(chat_id=message.chat.id, action="typing")

        # 2. Запрос к ИИ через g4f
        response = await g4f.ChatCompletion.create_async(
            model=g4f.models.gpt_4o,
            messages=context_storage[user_id],
            ignore_working=True,  # Игнорировать ошибки провайдеров
            ignore_stream=True,  # Отключить потоковую передачу
            # Добавь эту строку ниже:
            cookies_dir=None
        )

        # 3. Обработка ответа
        if response and len(response) > 0:
            # Сохраняем ответ бота в память
            context_storage[user_id].append({"role": "assistant", "content": response})
            await message.answer(response)
        else:
            await message.answer("Хм, что-то пошло не так. Попробуешь еще раз?")

    except Exception as e:
        logging.error(f"Ошибка G4F: {e}")
        await message.answer("Мои нейронные связи временно перегружены. Дай мне секунду!")
async def main():
    logging.basicConfig(level=logging.INFO)
    print("Бесплатный бот запущен...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())