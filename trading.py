# -*- coding: utf-8 -*-
"""
موديول التداول: يدير سوق الأسهم، الأسعار، الشراء، البيع، والمحفظة.
"""

import random
import threading
import time

import config
from modules.utils import safe_log_error


def init_stocks(db):
    """تهيئة جدول الأسهم بالقيم الابتدائية إذا لم تكن موجودة."""
    for symbol, name, price in config.INITIAL_STOCKS:
        db.insert_stock_if_not_exists(symbol, name, price)


def get_all_stocks(db):
    return db.get_all_stocks()


def get_stock(db, symbol):
    return db.get_stock(symbol)


def format_stock_line(stock):
    return f"{stock['name']} ({stock['symbol']}) — {stock['price']:,.2f}{config.CURRENCY}"


def update_all_prices(db):
    """تحديث جميع أسعار الأسهم بنسبة تغيّر عشوائية معقولة."""
    stocks = db.get_all_stocks()
    for stock in stocks:
        change_percent = random.uniform(-config.STOCK_MAX_CHANGE_PERCENT, config.STOCK_MAX_CHANGE_PERCENT)
        new_price = stock["price"] * (1 + change_percent / 100)
        if new_price < 0.01:
            new_price = 0.01
        db.update_stock_price(stock["symbol"], round(new_price, 4))


def price_update_loop(db):
    """حلقة تعمل في خيط منفصل لتحديث الأسعار دوريًا."""
    while True:
        time.sleep(config.STOCK_PRICE_UPDATE_INTERVAL_SECONDS)
        try:
            update_all_prices(db)
        except Exception as e:
            safe_log_error(db, "price_update_loop", e)


def start_price_updater(db):
    """تشغيل خيط تحديث الأسعار في الخلفية."""
    thread = threading.Thread(target=price_update_loop, args=(db,), daemon=True)
    thread.start()


def buy_stock(db, user_id, symbol, quantity):
    """شراء كمية من سهم معين. يرجع (نجاح، رسالة)."""
    stock = db.get_stock(symbol)
    if stock is None:
        return False, "⚠️ هذا السهم غير موجود."

    user = db.get_user(user_id)
    if user is None:
        return False, "⚠️ المستخدم غير مسجل."

    total_cost = stock["price"] * quantity
    if total_cost > user["wallet"]:
        return False, "❌ رصيدك في المحفظة غير كافٍ لإتمام عملية الشراء."

    db.update_wallet(user_id, round(user["wallet"] - total_cost, 2))
    db.add_or_update_holding(user_id, symbol, quantity)
    db.add_transaction(user_id, "buy", total_cost, f"شراء {quantity} من {stock['name']} ({symbol})")

    return True, (
        f"✅ تم شراء {quantity} من {stock['name']}\n"
        f"💵 التكلفة الإجمالية: {total_cost:,.2f}{config.CURRENCY}"
    )


def sell_stock(db, user_id, symbol, quantity):
    """بيع كمية من سهم معين. يرجع (نجاح، رسالة)."""
    stock = db.get_stock(symbol)
    if stock is None:
        return False, "⚠️ هذا السهم غير موجود."

    holding = db.get_holding(user_id, symbol)
    if holding is None or holding["quantity"] < quantity:
        return False, "❌ لا تملك كمية كافية من هذا السهم لبيعها."

    user = db.get_user(user_id)
    total_value = stock["price"] * quantity

    db.update_wallet(user_id, round(user["wallet"] + total_value, 2))
    db.add_or_update_holding(user_id, symbol, -quantity)
    db.add_transaction(user_id, "sell", total_value, f"بيع {quantity} من {stock['name']} ({symbol})")

    return True, (
        f"✅ تم بيع {quantity} من {stock['name']}\n"
        f"💵 القيمة المستلمة: {total_value:,.2f}{config.CURRENCY}"
    )


def get_portfolio_value(db, user_id):
    """حساب القيمة الحالية لكل الأسهم التي يملكها المستخدم."""
    portfolio = db.get_portfolio(user_id)
    total = 0.0
    for row in portfolio:
        stock = db.get_stock(row["symbol"])
        if stock:
            total += stock["price"] * row["quantity"]
    return total


def format_portfolio(db, user_id):
    """تنسيق نص محفظة الأسهم الخاصة بالمستخدم."""
    portfolio = db.get_portfolio(user_id)
    if not portfolio:
        return "📭 محفظتك فارغة، لا تملك أي أسهم حاليًا."

    lines = ["💼 محفظة الأسهم الخاصة بك:\n"]
    total_value = 0.0
    for row in portfolio:
        stock = db.get_stock(row["symbol"])
        if stock is None:
            continue
        value = stock["price"] * row["quantity"]
        total_value += value
        lines.append(
            f"• {stock['name']} ({row['symbol']}): {row['quantity']} سهم = {value:,.2f}{config.CURRENCY}"
        )
    lines.append(f"\n💰 القيمة الإجمالية: {total_value:,.2f}{config.CURRENCY}")
    return "\n".join(lines)
