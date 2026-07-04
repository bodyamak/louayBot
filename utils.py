# -*- coding: utf-8 -*-
"""
دوال مساعدة عامة يستخدمها أكثر من ملف داخل المشروع.
"""

import random
import string
from datetime import datetime

import config


def generate_account_number(db):
    """توليد رقم حساب بنكي فريد مكون من 8 أرقام."""
    while True:
        number = "".join(random.choices(string.digits, k=8))
        if number[0] == "0":
            continue
        if not db.account_number_exists(number):
            return number


def generate_invite_code(db):
    """توليد كود دعوة فريد مكون من 8 محارف (أحرف كبيرة وأرقام)."""
    while True:
        code = "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
        if not db.invite_code_exists(code):
            return code


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def format_money(amount):
    """تنسيق المبلغ المالي مع رمز العملة."""
    try:
        return f"{float(amount):,.2f}{config.CURRENCY}"
    except (ValueError, TypeError):
        return f"0.00{config.CURRENCY}"


def get_total_wealth(db, user_id, portfolio_value=0.0):
    """حساب إجمالي ثروة المستخدم: المحفظة + البنك + قيمة الأسهم."""
    user = db.get_user(user_id)
    if user is None:
        return 0.0
    return user["wallet"] + user["bank"] + portfolio_value


def is_valid_amount(text):
    """التحقق من أن النص المُدخل رقم موجب صالح."""
    try:
        value = float(text.strip())
        if value <= 0:
            return False, None
        return True, round(value, 2)
    except (ValueError, AttributeError):
        return False, None


def is_valid_quantity(text):
    """التحقق من أن النص المُدخل كمية أسهم موجبة صالحة."""
    try:
        value = float(text.strip())
        if value <= 0:
            return False, None
        return True, round(value, 4)
    except (ValueError, AttributeError):
        return False, None


def safe_log_error(db, context, exception):
    """تسجيل خطأ في قاعدة البيانات بدون إيقاف تنفيذ البرنامج."""
    try:
        db.log_error(f"[{context}] {type(exception).__name__}: {exception}")
    except Exception:
        pass
