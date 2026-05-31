import telebot
from telebot import types

# Твой личный токен бота
TOKEN = "8905225147:AAEp_bXOnGbxW0rkFjiTzXGOF2B0uqPa9Ds" 
bot = telebot.TeleBot(TOKEN)

# Твой личный Telegram ID (чеки будут приходить сюда)
ADMIN_ID = 7795782744 

# ВРЕМЕННАЯ ССЫЛКА (Когда создашь GitHub Pages — замени её здесь)
WEBAPP_URL = "https://google.com"

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton("⚔️ Запустить Brawl Prime", web_app=types.WebAppInfo(url=WEBAPP_URL))
    markup.add(btn)
    bot.send_message(
        message.chat.id, 
        f"Привет! Это закрытая система аналитики <b>Brawl Prime Pro</b>.\n"
        f"Нажми на кнопку ниже, чтобы открыть панель.",
        reply_markup=markup, parse_mode="HTML"
    )

# ЛОВИМ СИГНАЛЫ ИЗ WEBAPP
@bot.message_handler(content_types=['web_app_data'])
def handle_web_app_data(message):
    data = message.web_app_data.data
    
    # 1. Telegram Stars
    if data == "action_pay_stars":
        bot.send_invoice(
            chat_id=message.chat.id, title="Brawl Prime Premium",
            description="Доступ ко всем скрытым картам и логам скримов.",
            invoice_payload="premium_stars", provider_token="",
            currency="XTR", prices=[types.LabeledPrice(label="Premium", amount=150)]
        )
        
    # 2. Оплата на карту UAH
    elif data == "pay_manual_uah":
        bot.send_message(
            message.chat.id,
            "💳 <b>Оплата на карту (UAH):</b>\n\n"
            "1. Переведи <b>120 UAH</b> на карту:\n"
            "<code>5168 7451 9161 0531</code>\n\n"
            "2. Сделай скриншот квитанции (чека) об оплате.\n"
            "3. <b>Отправь скриншот прямо сюда, в этот чат с ботом.</b>",
            parse_mode="HTML"
        )

    # 3. Оплата через CryptoBot
    elif data == "pay_manual_crypto":
        bot.send_message(
            message.chat.id,
            "⚡ <b>Оплата через CryptoBot:</b>\n\n"
            "1. Переведи <b>$3</b>, активировав этот многоразовый чек:\n"
            "👉 https://t.me/send?start=IVkuFapg271f\n\n"
            "2. Сделай скриншот экрана после успешной активации чека.\n"
            "3. <b>Отправь скриншот прямо сюда, в этот чат с ботом.</b>",
            parse_mode="HTML"
        )

# АВТО-ВЫДАЧА ПРИ ОПЛАТЕ ЗВЕЗДАМИ
@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout(pre_checkout_query):
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

@bot.message_handler(content_types=['successful_payment'])
def got_payment(message):
    send_premium_button(message.chat.id, "Оплата через Telegram Stars прошла успешно!")

# СИСТЕМА ПЕРЕСЫЛКИ ЧЕКОВ ТЕБЕ В ЛС
@bot.message_handler(content_types=['photo', 'document', 'text'])
def handle_receipts(message):
    if message.from_user.id == ADMIN_ID:
        return 

    username = f"@{message.from_user.username}" if message.from_user.username else "Нет юзернейма"
    user_id = message.from_user.id

    bot.send_message(message.chat.id, "⏳ Твой чек отправлен на проверку администратору. Ожидай активации (обычно 5-10 минут).")

    admin_text = (
        f"📩 <b>Новая заявка на Премиум!</b>\n"
        f"👤 От: {username} (ID: <code>{user_id}</code>)\n\n"
        f"Проверь баланс карты или CryptoBot. Если деньги пришли, отправь боту команду:\n"
        f"<code>/pay_ok {user_id}</code>"
    )

    if message.content_type == 'photo':
        bot.send_photo(ADMIN_ID, message.photo[-1].file_id, caption=admin_text, parse_mode="HTML")
    elif message.content_type == 'document':
        bot.send_document(ADMIN_ID, message.document.file_id, caption=admin_text, parse_mode="HTML")
    else:
        bot.send_message(ADMIN_ID, f"{admin_text}\n\n📝 Текст от юзера: {message.text}", parse_mode="HTML")

# КОМАНДА ДЛЯ ТЕБЯ: АКТИВАЦИЯ ПРЕМИУМА В 1 КЛИК
@bot.message_handler(commands=['pay_ok'])
def admin_approve_payment(message):
    if message.from_user.id != ADMIN_ID:
        return 

    try:
        target_user_id = message.text.split()[1]
        send_premium_button(target_user_id, "Менеджер подтвердил твою оплату!")
        bot.send_message(ADMIN_ID, f"✅ Премиум для юзера {target_user_id} успешно активирован!")
    except Exception as e:
        bot.send_message(ADMIN_ID, "❌ Ошибка. Формат команды: `/pay_ok ИД_ЮЗЕРА`")

def send_premium_button(chat_id, text_reason):
    markup = types.InlineKeyboardMarkup()
    btn_premium = types.InlineKeyboardButton("👑 ВОЙТИ В PREMIUM ПАНЕЛЬ", web_app=types.WebAppInfo(url=f"{WEBAPP_URL}?premium=1"))
    markup.add(btn_premium)
    bot.send_message(
        chat_id, 
        f"🎉 <b>{text_reason}</b>\n\n"
        f"Тебе предоставлен вечный Premium-статус со всеми скрытыми сетапами и аналитикой.\n"
        f"Нажми на золотую кнопку для входа:",
        reply_markup=markup, parse_mode="HTML"
    )

bot.infinity_polling()
