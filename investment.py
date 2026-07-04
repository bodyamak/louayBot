# -*- coding: utf-8 -*-
"""
موديول الاستثمار: يدير خطط الاستثمار، بدء الاستثمار، واستلام الأرباح.
"""

from datetime import datetime, timedelta

import config


def get_plan(plan_key):
    return config.INVESTMENT_PLANS.get(plan_key)


def start_investment(db, user_id, plan_key, amount):
    """بدء استثمار جديد للمستخدم. يرجع (نجاح، رسالة)."""
    plan = get_plan(plan_key)
    if plan is None:
        return False, "⚠️ خطة الاستثمار غير موجودة."

    user = db.get_user(user_id)
    if user is None:
        return False, "⚠️ المستخدم غير مسجل."

    if amount > user["wallet"]:
        return False, "❌ رصيدك في المحفظة غير كافٍ لبدء هذا الاستثمار."

    start_time = datetime.now()
    end_time = start_time + timedelta(seconds=plan["duration_seconds"])

    db.update_wallet(user_id, round(user["wallet"] - amount, 2))
    db.create_investment(
        user_id, amount, plan_key, plan["profit_rate"],
        start_time.strftime("%Y-%m-%d %H:%M:%S"),
        end_time.strftime("%Y-%m-%d %H:%M:%S"),
    )
    db.add_transaction(user_id, "invest", amount, f"استثمار في خطة {plan['label']}")

    return True, (
        f"✅ تم بدء الاستثمار بنجاح!\n"
        f"📦 الخطة: {plan['label']}\n"
        f"💵 المبلغ المستثمر: {amount:,.2f}{config.CURRENCY}\n"
        f"📈 نسبة الربح: {int(plan['profit_rate'] * 100)}%\n"
        f"⏰ يمكنك الاستلام بعد انتهاء المدة."
    )


def get_ready_investment_ids(db, user_id):
    """إرجاع قائمة معرفات الاستثمارات التي حان وقت استلامها."""
    investments = db.get_user_investments(user_id)
    now = datetime.now()
    ready_ids = []
    for inv in investments:
        end_time = datetime.strptime(inv["end_time"], "%Y-%m-%d %H:%M:%S")
        if now >= end_time:
            ready_ids.append(inv["id"])
    return ready_ids


def claim_investment(db, user_id, investment_id):
    """استلام أرباح استثمار معين بعد انتهاء مدته. يرجع (نجاح، رسالة)."""
    investment = db.get_investment(investment_id)
    if investment is None or investment["user_id"] != user_id:
        return False, "⚠️ لم يتم العثور على هذا الاستثمار."

    if investment["claimed"] == 1:
        return False, "⚠️ لقد قمت باستلام أرباح هذا الاستثمار مسبقًا."

    end_time = datetime.strptime(investment["end_time"], "%Y-%m-%d %H:%M:%S")
    if datetime.now() < end_time:
        return False, "⏳ لم تنتهِ مدة هذا الاستثمار بعد."

    profit = investment["amount"] * investment["profit_rate"]
    total_return = investment["amount"] + profit

    user = db.get_user(user_id)
    db.update_wallet(user_id, round(user["wallet"] + total_return, 2))
    db.claim_investment(investment_id)
    db.add_transaction(user_id, "invest_claim", total_return, f"استلام أرباح استثمار #{investment_id}")

    return True, (
        f"✅ تم استلام أرباح الاستثمار #{investment_id}\n"
        f"💵 رأس المال: {investment['amount']:,.2f}{config.CURRENCY}\n"
        f"📈 الربح: {profit:,.2f}{config.CURRENCY}\n"
        f"💰 الإجمالي المستلم: {total_return:,.2f}{config.CURRENCY}"
    )


def format_investments_list(db, user_id):
    """تنسيق نص قائمة الاستثمارات النشطة للمستخدم."""
    investments = db.get_user_investments(user_id)
    if not investments:
        return "📭 لا توجد استثمارات نشطة حاليًا."

    ready_ids = get_ready_investment_ids(db, user_id)
    lines = ["📋 استثماراتك النشطة:\n"]
    for inv in investments:
        plan = get_plan(inv["plan_key"])
        plan_label = plan["label"] if plan else inv["plan_key"]
        status = "✅ جاهز للاستلام" if inv["id"] in ready_ids else f"⏳ ينتهي في {inv['end_time']}"
        lines.append(
            f"• استثمار #{inv['id']} — {plan_label} — {inv['amount']:,.2f}{config.CURRENCY} — {status}"
        )
    return "\n".join(lines)
