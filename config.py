# -*- coding: utf-8 -*-
"""
ملف الإعدادات العام لبوت LouayBot
يحتوي على التوكن، معرف المالك، وكل الثوابت الاقتصادية للعبة.
"""

import os
from dotenv import load_dotenv

# تحميل المتغيرات من ملف .env
load_dotenv()

# إعدادات البوت الأساسية
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))
DB_PATH = os.getenv("DB_PATH", "game.db")

# رصيد البداية عند التسجيل
STARTING_WALLET = 1000.0
STARTING_BANK = 0.0

# نسبة رسوم التحويل بين الحسابات
TRANSFER_FEE_PERCENT = 1.0

# خطط الاستثمار المتاحة: المدة بالثواني ونسبة الربح لكل خطة
INVESTMENT_PLANS = {
    "hour_1": {"label": "ساعة واحدة", "duration_seconds": 3600, "profit_rate": 0.05},
    "hour_6": {"label": "6 ساعات", "duration_seconds": 21600, "profit_rate": 0.15},
    "hour_12": {"label": "12 ساعة", "duration_seconds": 43200, "profit_rate": 0.30},
    "hour_24": {"label": "24 ساعة", "duration_seconds": 86400, "profit_rate": 0.70},
}

# إعدادات لعبة الحظ
GAMBLE_WIN_CHANCE = 0.5
GAMBLE_MIN_AMOUNT = 10.0

# إعدادات المضاربة
SPECULATION_MIN_PERCENT = 5.0
SPECULATION_MAX_PERCENT = 30.0
SPECULATION_MIN_AMOUNT = 10.0

# مكافآت نظام الدعوات
REFERRAL_BONUS_INVITER = 50.0
REFERRAL_BONUS_INVITED = 30.0

# إعدادات سوق الأسهم
STOCK_PRICE_UPDATE_INTERVAL_SECONDS = 300
STOCK_MAX_CHANGE_PERCENT = 3.0

# قائمة الأسهم الأولية: الرمز - الاسم - السعر الابتدائي
INITIAL_STOCKS = [
    ("AAPL", "Apple", 195.0),
    ("MSFT", "Microsoft", 415.0),
    ("GOOGL", "Google", 175.0),
    ("AMZN", "Amazon", 185.0),
    ("NVDA", "NVIDIA", 120.0),
    ("TSLA", "Tesla", 250.0),
    ("META", "Meta", 500.0),
    ("NFLX", "Netflix", 650.0),
    ("AMD", "AMD", 155.0),
    ("INTC", "Intel", 32.0),
    ("ORCL", "Oracle", 145.0),
    ("IBM", "IBM", 180.0),
    ("SONY", "Sony", 90.0),
    ("SSNLF", "Samsung", 55.0),
    ("TM", "Toyota", 210.0),
    ("KO", "Coca-Cola", 62.0),
    ("PEP", "Pepsi", 170.0),
    ("DIS", "Disney", 105.0),
    ("NKE", "Nike", 78.0),
    ("MCD", "McDonald's", 265.0),
    ("V", "Visa", 275.0),
    ("MA", "Mastercard", 460.0),
    ("GOLD", "الذهب", 2350.0),
    ("OIL", "النفط", 82.0),
    ("SILVER", "الفضة", 29.5),
    ("GAS", "الغاز الطبيعي", 2.8),
    ("WHEAT", "القمح", 6.2),
    ("BTC", "البيتكوين", 68000.0),
    ("ETH", "الإيثريوم", 3500.0),
]

# رمز العملة المستخدم في كل رسائل البوت
CURRENCY = "$"
