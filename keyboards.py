# -*- coding: utf-8 -*-
"""
ملف لوحات المفاتيح (Inline Keyboards) الخاصة بواجهة LouayBot.
كل الأزرار تُبنى هنا لضمان توحيد التسمية مع ملفات الـ handlers.
"""

from telebot import types


def back_button(target="menu_main", text="🔙 رجوع"):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton(text, callback_data=target))
    return kb


def main_menu(is_owner=False):
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("👤 الملف الشخصي", callback_data="menu_profile"),
        types.InlineKeyboardButton("🏦 البنك", callback_data="menu_bank"),
    )
    kb.add(
        types.InlineKeyboardButton("💸 تحويل", callback_data="menu_transfer"),
        types.InlineKeyboardButton("📈 التداول", callback_data="menu_trading"),
    )
    kb.add(
        types.InlineKeyboardButton("💰 الاستثمار", callback_data="menu_investment"),
        types.InlineKeyboardButton("🎲 الحظ", callback_data="menu_gamble"),
    )
    kb.add(
        types.InlineKeyboardButton("📊 المضاربة", callback_data="menu_speculation"),
        types.InlineKeyboardButton("🎁 الدعوات", callback_data="menu_referrals"),
    )
    kb.add(
        types.InlineKeyboardButton("🏆 الترتيب", callback_data="menu_ranking"),
        types.InlineKeyboardButton("📜 سجل العمليات", callback_data="menu_history"),
    )
    kb.add(types.InlineKeyboardButton("❓ المساعدة", callback_data="menu_help"))
    if is_owner:
        kb.add(types.InlineKeyboardButton("🛠️ لوحة الإدارة", callback_data="menu_admin"))
    return kb


def profile_menu():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return kb


def bank_menu():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("⬇️ إيداع", callback_data="bank_deposit"),
        types.InlineKeyboardButton("⬆️ سحب", callback_data="bank_withdraw"),
    )
    kb.add(types.InlineKeyboardButton("💳 عرض الرصيد", callback_data="bank_balance"))
    kb.add(types.InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return kb


def trading_menu(stocks):
    kb = types.InlineKeyboardMarkup(row_width=1)
    for stock in stocks:
        label = f"{stock['name']} ({stock['symbol']}) — {stock['price']:,.2f}$"
        kb.add(types.InlineKeyboardButton(label, callback_data=f"trade_stock_{stock['symbol']}"))
    kb.add(types.InlineKeyboardButton("💼 محفظتي", callback_data="trade_portfolio"))
    kb.add(types.InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return kb


def stock_actions_menu(symbol):
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("🟢 شراء", callback_data=f"trade_buy_{symbol}"),
        types.InlineKeyboardButton("🔴 بيع", callback_data=f"trade_sell_{symbol}"),
    )
    kb.add(types.InlineKeyboardButton("🔙 رجوع للسوق", callback_data="menu_trading"))
    return kb


def investment_menu():
    kb = types.InlineKeyboardMarkup(row_width=1)
    from config import INVESTMENT_PLANS
    for key, plan in INVESTMENT_PLANS.items():
        percent = int(plan["profit_rate"] * 100)
        label = f"{plan['label']} — ربح {percent}%"
        kb.add(types.InlineKeyboardButton(label, callback_data=f"invest_plan_{key}"))
    kb.add(types.InlineKeyboardButton("📋 استثماراتي النشطة", callback_data="invest_list"))
    kb.add(types.InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return kb


def investment_list_menu(investments, ready_ids):
    kb = types.InlineKeyboardMarkup(row_width=1)
    for inv in investments:
        inv_id = inv["id"]
        status = "✅ جاهز للاستلام" if inv_id in ready_ids else "⏳ لم يحن بعد"
        label = f"استثمار #{inv_id} — {inv['amount']:,.2f}$ ({status})"
        if inv_id in ready_ids:
            kb.add(types.InlineKeyboardButton(f"💵 استلام #{inv_id}", callback_data=f"invest_claim_{inv_id}"))
        else:
            kb.add(types.InlineKeyboardButton(label, callback_data="invest_noop"))
    kb.add(types.InlineKeyboardButton("🔙 رجوع", callback_data="menu_investment"))
    return kb


def gamble_menu():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🎲 ابدأ اللعب", callback_data="gamble_start"))
    kb.add(types.InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return kb


def speculation_menu():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("📊 ابدأ المضاربة", callback_data="spec_start"))
    kb.add(types.InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return kb


def referrals_menu():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return kb


def ranking_menu():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("💰 الأغنى", callback_data="rank_wealth"),
        types.InlineKeyboardButton("🎁 الأكثر دعوة", callback_data="rank_referrals"),
    )
    kb.add(types.InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return kb


def history_menu():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return kb


def help_menu():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return kb


def admin_menu():
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(types.InlineKeyboardButton("📢 رسالة جماعية", callback_data="admin_broadcast"))
    kb.add(types.InlineKeyboardButton("➕ إضافة أموال", callback_data="admin_add_money"))
    kb.add(types.InlineKeyboardButton("➖ خصم أموال", callback_data="admin_sub_money"))
    kb.add(types.InlineKeyboardButton("✏️ تعديل سعر سهم", callback_data="admin_edit_stock"))
    kb.add(types.InlineKeyboardButton("📊 إحصائيات البوت", callback_data="admin_stats"))
    kb.add(types.InlineKeyboardButton("🧾 آخر الأخطاء", callback_data="admin_errors"))
    kb.add(types.InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="menu_main"))
    return kb


def open_menu_button():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("📋 فتح القائمة", callback_data="menu_main"))
    return kb


def cancel_button():
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("❌ إلغاء", callback_data="menu_main"))
    return kb
