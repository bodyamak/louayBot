# -*- coding: utf-8 -*-
"""
موديول الدعوات: يدير معالجة أكواد الدعوة والمكافآت.
"""

import config


def process_referral(db, new_user_id, invite_code):
    """
    معالجة كود الدعوة عند تسجيل مستخدم جديد.
    يرجع inviter_id إذا كانت الدعوة صالحة، أو None إذا لم تكن كذلك.
    """
    if not invite_code:
        return None

    inviter = db.get_user_by_invite_code(invite_code)
    if inviter is None:
        return None

    inviter_id = inviter["user_id"]

    # منع دعوة النفس
    if inviter_id == new_user_id:
        return None

    return inviter_id


def apply_referral_rewards(db, inviter_id, invited_id):
    """تطبيق مكافآت الدعوة على الداعي والمدعو بعد التسجيل الناجح."""
    inviter = db.get_user(inviter_id)
    invited = db.get_user(invited_id)

    if inviter is None or invited is None:
        return

    db.update_wallet(inviter_id, round(inviter["wallet"] + config.REFERRAL_BONUS_INVITER, 2))
    db.update_wallet(invited_id, round(invited["wallet"] + config.REFERRAL_BONUS_INVITED, 2))

    db.add_transaction(inviter_id, "referral", config.REFERRAL_BONUS_INVITER,
                        f"مكافأة دعوة المستخدم {invited_id}")
    db.add_transaction(invited_id, "referral", config.REFERRAL_BONUS_INVITED,
                        "مكافأة الانضمام عبر رابط دعوة")

    db.add_referral(inviter_id, invited_id)


def build_invite_link(bot_username, invite_code):
    return f"https://t.me/{bot_username}?start={invite_code}"


def format_referral_stats(db, user_id, bot_username):
    user = db.get_user(user_id)
    if user is None:
        return "⚠️ المستخدم غير مسجل."

    total_invites = db.count_referrals(user_id)
    link = build_invite_link(bot_username, user["invite_code"])

    return (
        f"🎁 نظام الدعوات\n\n"
        f"🔗 رابط الدعوة الخاص بك:\n{link}\n\n"
        f"👥 عدد الأشخاص الذين قمت بدعوتهم: {total_invites}\n\n"
        f"💵 عند كل دعوة ناجحة تحصل أنت على {config.REFERRAL_BONUS_INVITER:,.2f}{config.CURRENCY}\n"
        f"🎉 والمدعو يحصل على {config.REFERRAL_BONUS_INVITED:,.2f}{config.CURRENCY}"
    )
