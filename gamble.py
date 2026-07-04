# -*- coding: utf-8 -*-
"""
موديول الحظ: لعبة 50% ربح - 50% خسارة.
"""

import random

import config


def play_gamble(db, user_id, amount):
    """تنفيذ لعبة الحظ. يرجع (نجاح، رسالة)."""
    user = db.get_user(user_id)
    if user is None:
        return False, "⚠️ المستخدم غير مسجل."

    if amount > user["wallet"]:
        return False, "❌ رصيدك في المحفظة غير كافٍ لهذا المبلغ."

    if amount < config.GAMBLE_MIN_AMOUNT:
        return False, f"⚠️ الحد الأدنى للعب هو {config.GAMBLE_MIN_AMOUNT:,.2f}{config.CURRENCY}"

    won = random.random() < config.GAMBLE_WIN_CHANCE

    if won:
        winnings = amount * 2
        new_wallet = user["wallet"] - amount + winnings
        db.update_wallet(user_id, round(new_wallet, 2))
        db.add_transaction(user_id, "gamble", winnings, f"ربح في الحظ (المبلغ: {amount})")
        message = (
            f"🎉 مبروك! لقد ربحت!\n"
            f"💵 المبلغ الذي راهنت به: {amount:,.2f}{config.CURRENCY}\n"
            f"💰 حصلت على: {winnings:,.2f}{config.CURRENCY}"
        )
    else:
        new_wallet = user["wallet"] - amount
        db.update_wallet(user_id, round(new_wallet, 2))
        db.add_transaction(user_id, "gamble", -amount, f"خسارة في الحظ (المبلغ: {amount})")
        message = (
            f"💔 للأسف خسرت!\n"
            f"💵 المبلغ الذي خسرته: {amount:,.2f}{config.CURRENCY}\n"
            f"🍀 حظ أوفر في المرة القادمة!"
        )

    return True, message


def play_speculation(db, user_id, amount):
    """تنفيذ لعبة المضاربة: ربح أو خسارة بنسبة عشوائية بين 5% و30%."""
    user = db.get_user(user_id)
    if user is None:
        return False, "⚠️ المستخدم غير مسجل."

    if amount > user["wallet"]:
        return False, "❌ رصيدك في المحفظة غير كافٍ لهذا المبلغ."

    if amount < config.SPECULATION_MIN_AMOUNT:
        return False, f"⚠️ الحد الأدنى للمضاربة هو {config.SPECULATION_MIN_AMOUNT:,.2f}{config.CURRENCY}"

    percent = random.uniform(config.SPECULATION_MIN_PERCENT, config.SPECULATION_MAX_PERCENT)
    won = random.random() < config.GAMBLE_WIN_CHANCE

    change_value = amount * (percent / 100)

    if won:
        new_wallet = user["wallet"] + change_value
        db.update_wallet(user_id, round(new_wallet, 2))
        db.add_transaction(user_id, "speculation", change_value, f"ربح مضاربة بنسبة {percent:.1f}%")
        message = (
            f"📈 مضاربة ناجحة!\n"
            f"🔺 نسبة الربح: {percent:.1f}%\n"
            f"💰 ربحت: {change_value:,.2f}{config.CURRENCY}"
        )
    else:
        new_wallet = user["wallet"] - change_value
        db.update_wallet(user_id, round(new_wallet, 2))
        db.add_transaction(user_id, "speculation", -change_value, f"خسارة مضاربة بنسبة {percent:.1f}%")
        message = (
            f"📉 مضاربة خاسرة!\n"
            f"🔻 نسبة الخسارة: {percent:.1f}%\n"
            f"💸 خسرت: {change_value:,.2f}{config.CURRENCY}"
        )

    return True, message
