# -*- coding: utf-8 -*-
"""
نقطة تشغيل بوت LouayBot.
يقوم بتهيئة قاعدة البيانات، تسجيل جميع المعالجات، وتشغيل البوت.
"""

import time

import telebot

import config
from database import Database
from modules import trading, utils
from handlers import start, messages, callbacks, admin


def create_bot():
    if not config.BOT_TOKEN:
        raise RuntimeError(
            "لم يتم ضبط BOT_TOKEN. الرجاء إضافة التوكن داخل ملف .env قبل تشغيل البوت."
        )
    return telebot.TeleBot(config.BOT_TOKEN, parse_mode=None)


def main():
    bot = create_bot()
    db = Database(config.DB_PATH)

    # تهيئة سوق الأسهم بالقيم الابتدائية إذا لم يكن موجودًا
    trading.init_stocks(db)

    # جلب اسم مستخدم البوت لاستخدامه في روابط الدعوة
    try:
        bot_info = bot.get_me()
        config.BOT_USERNAME = bot_info.username
    except Exception as e:
        utils.safe_log_error(db, "get_me", e)
        config.BOT_USERNAME = "LouayBot"

    # تشغيل خيط تحديث أسعار الأسهم في الخلفية
    trading.start_price_updater(db)

    # تسجيل جميع معالجات البوت
    start.register(bot, db)
    admin.register(bot, db)
    callbacks.register(bot, db)
    messages.register(bot, db)

    print("✅ LouayBot يعمل الآن...")

    while True:
        try:
            bot.infinity_polling(timeout=30, long_polling_timeout=30)
        except Exception as e:
            utils.safe_log_error(db, "main_polling_loop", e)
            time.sleep(5)


if __name__ == "__main__":
    main()
