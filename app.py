import os
import html
import logging
from flask import Flask, render_template, request
import requests

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024  # limit form submissions to 32 KB
logging.basicConfig(level=logging.INFO)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
OWNER_PHONE = os.getenv("OWNER_PHONE", "89870156589").strip()

@app.get("/")
def index():
    return render_template("index.html", owner_phone=OWNER_PHONE)

@app.post("/order")
def order():
    fields = {
        "functionality": request.form.get("functionality", "").strip(),
        "colors": request.form.get("colors", "").strip(),
        "design": request.form.get("design", "").strip(),
        "extra": request.form.get("extra", "").strip(),
        "contact": request.form.get("contact", "").strip(),
    }

    if not fields["functionality"] or not fields["design"] or not fields["contact"]:
        return render_template(
            "index.html",
            owner_phone=OWNER_PHONE,
            error="Заполни функционал, оформление и контакт для связи.",
            form_data=fields,
        ), 400

    if len(fields["functionality"]) > 3000 or len(fields["design"]) > 3000 or len(fields["extra"]) > 2000:
        return render_template(
            "index.html",
            owner_phone=OWNER_PHONE,
            error="Слишком длинное сообщение. Сократи описание и отправь ещё раз.",
            form_data=fields,
        ), 400

    # No fake success: if Telegram is not configured or delivery fails, tell the user.
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        app.logger.warning("Telegram is not configured; order was not delivered.")
        return render_template(
            "index.html",
            owner_phone=OWNER_PHONE,
            error="Приём заявок ещё не подключён. Владелец должен настроить Telegram-бота на сервере.",
            form_data=fields,
        ), 503

    message = (
        "🆕 НОВАЯ ЗАЯВКА НА САЙТ\n\n"
        "💰 Цена: 1 000 ₽\n"
        "💳 Предоплата: 500 ₽ (проверяется вручную)\n\n"
        f"🧩 Функционал:\n{fields['functionality']}\n\n"
        f"🎨 Цвета:\n{fields['colors'] or 'Не выбраны'}\n\n"
        f"🖥 Оформление:\n{fields['design']}\n\n"
        f"➕ Дополнительные просьбы:\n{fields['extra'] or 'Нет'}\n\n"
        f"📨 Контакт покупателя:\n{fields['contact']}"
    )

    try:
        response = requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            json={"chat_id": TELEGRAM_CHAT_ID, "text": message},
            timeout=10,
        )
        response.raise_for_status()
        result = response.json()
        if not result.get("ok"):
            raise RuntimeError("Telegram API returned ok=false")
    except Exception:
        app.logger.exception("Failed to deliver order to Telegram")
        return render_template(
            "index.html",
            owner_phone=OWNER_PHONE,
            error="Не удалось отправить заявку в Telegram. Попробуй позже или свяжись с владельцем напрямую.",
            form_data=fields,
        ), 502

    return render_template("index.html", owner_phone=OWNER_PHONE, success=True)

if __name__ == "__main__":
    # For local testing only. Use a production WSGI server for a public deployment.
    app.run(host="127.0.0.1", port=5000, debug=False)
