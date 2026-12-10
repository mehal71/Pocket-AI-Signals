
import os
import time
import requests

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()

if not TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is not configured")

API = f"https://api.telegram.org/bot{TOKEN}"
session = requests.Session()


def telegram(method, data=None):
    response = session.post(
        f"{API}/{method}",
        json=data or {},
        timeout=40
    )
    response.raise_for_status()

    result = response.json()
    if not result.get("ok"):
        raise RuntimeError(result.get("description", "Telegram API error"))

    return result["result"]


def send_message(chat_id, text):
    telegram("sendMessage", {
        "chat_id": chat_id,
        "text": text
    })


def handle_message(message):
    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip()

    if text.startswith("/start"):
        send_message(
            chat_id,
            "👋 Привет! Это Pocket AI Signals.\n\n"
            "🤖 Наш бот успешно запущен!\n\n"
            "📊 Скоро здесь появится анализ рынка OTC.\n\n"
            "Доступные команды:\n"
            "/start — запуск\n"
            "/help — помощь\n"
            "/status — статус бота"
        )

    elif text.startswith("/help"):
        send_message(
            chat_id,
            "📘 Pocket AI Signals\n"
            "Используй /start для приветствия.\n"
            "Используй /status для проверки работы."
        )

    elif text.startswith("/status"):
        send_message(
            chat_id,
            "🟢 Pocket AI Signals работает!\n"
            "Модуль анализа рынка пока не подключён."
        )

    else:
        send_message(
            chat_id,
            "Я получил твоё сообщение! 🤖\n"
            "Пока доступные команды: /start, /help, /status"
        )


def main():
    print("Pocket AI Signals started")

    offset = None

    while True:
        try:
            data = {
                "timeout": 30,
                "allowed_updates": ["message"]
            }

            if offset is not None:
                data["offset"] = offset

            updates = telegram("getUpdates", data)

            for update in updates:
                offset = update["update_id"] + 1

                message = update.get("message")

                if message:
                    handle_message(message)

        except requests.RequestException as error:
            print("Connection error:", error)
            time.sleep(5)

        except Exception as error:
            print("Error:", error)
            time.sleep(5)


if __name__ == "__main__":
    main()
