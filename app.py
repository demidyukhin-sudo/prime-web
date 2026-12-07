
import os
import logging
from flask import Flask, render_template, request
import requests

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024
logging.basicConfig(level=logging.INFO)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
OWNER_PHONE = os.getenv("OWNER_PHONE", "89870156589").strip()

TIERS = {
    "light": ("Лёгкий", 1000, 500),
    "medium": ("Средний", 1500, 750),
    "complex": ("Сложный", 2000, 1000),
}

@app.get("/")
def index():
    return render_template("index.html", owner_phone=OWNER_PHONE)


@app.post("/order")
def order():
    fields = {
        "tier": request.form.get("tier", "").strip(),
        "functionality": request.form.get("functionality", "").strip(),
        "colors": request.form.get("colors", "").strip(),
        "design": request.form.get("design", "").strip(),
        "extra": request.form.get("extra", "").strip(),
        "contact": request.form.get("contact", "").strip(),
    }

    if fields["tier"] not in TIERS:
        return render_template(
            "index.html",
            owner_phone=OWNER_PHONE,
            error="Выбери тариф перед отправкой заявки.",
            form_data=fields,
        ), 400

    if not fields["functionality"] or not fields["design"] or not fields["contact"]:
        return render_template(
            "index.html",
            owner_phone=OWNER_PHONE,
            error="Заполни функционал, оформление и контакт для связи.",
            form_data=fields,
        ), 400

    if (
        len(fields["functionality"]) > 3000
        or len(fields["design"]) > 3000
        or len(fields["extra"]) > 2000
        or len(fields["contact"]) > 200
    ):
        return render_template(
            "index.html",
            owner_phone=OWNER_PHONE,
            error="Слишком длинное сообщение. Проверь поля и попробуй снова.",
            form_data=fields,
        ), 400

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        app.logger.warning("Telegram is not configured.")
        return render_template(
            "index.html",
            owner_phone=OWNER_PHONE,
            error="Приём заявок временно не настроен. Свяжись с владельцем напрямую.",
            form_data=fields,
        ), 503

    tier_name, price, prepayment = TIERS[fields["tier"]]

    message = (
        "🆕 НОВАЯ ЗАЯВКА — PRIME WEB STUDIO\n\n"
        f"📦 Тариф: {tier_name}\n"
        f"💰 Полная стоимость: {price:,} ₽\n"
f"💳 Предоплата: {prepayment} ₽\n"
f"💵 Остаток: {price - prepayment} ₽\n\n"
        f"🧩 Функционал:\n{fields['functionality']}\n\n"
        f"🎨 Цвета:\n{fields['colors'] or 'Не выбраны'}\n\n"
        f"🖥 Оформление:\n{fields['design']}\n\n"
        f"➕ Дополнительно:\n{fields['extra'] or 'Нет'}\n\n"
        f"📨 Контакт:\n{fields['contact']}\n\n"
        "⚠️ Акцию и итоговую стоимость нужно подтвердить вручную."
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
            error="Не удалось отправить заявку. Попробуй позже.",
            form_data=fields,
        ), 502

    return render_template(
        "index.html",
        owner_phone=OWNER_PHONE,
        success=True,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
