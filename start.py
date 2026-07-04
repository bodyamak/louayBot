# -*- coding: utf-8 -*-
"""
معالج أمر /start: يقوم بتسجيل المستخدمين الجدد ومعالجة أكواد الدعوة
وعرض القائمة الرئيسية.
"""

import config
import keyboards
from modules import utils, referrals


def register(bot, db):

    @bot.message_handler(commands=['start'])
    def handle_start(message):
        user_id = message.from_user.id
        name = message.from_user.first_name or "مستخدم"
        username = message.from_user.username or ""

        text = message.text or ""
        parts = text.split(maxsplit=1)
        invite_code_param = parts[1].strip() if len(parts) > 1 else None

        if not db.user_exists(user_id):
            account_number = utils.generate_account_number(db)
            invite_code = utils.generate_invite_code(db)

            inviter_id = referrals.process_referral(db, user_id, invite_code_param)

            db.create_user(
                user_id, name, username, account_number, invite_code,
                inviter_id, config.STARTING_WALLET, config.STARTING_BANK
            )

            if inviter_id is not None:
                referrals.apply_referral_rewards(db, inviter_id, user_id)
                try:
                    bot.send_message(
                        inviter_id,
                        (
                            f"🎉 مبروك! قام {name} بالانضمام عبر رابط دعوتك\n"
                            f"💰 حصلت على مكافأة {utils.format_money(config.REFERRAL_BONUS_INVITER)}"
                        )
                    )
                except Exception as e:
                    utils.safe_log_error(db, "notify_inviter", e)

            welcome_text = (
                f"👋 أهلًا بك {name} في LouayBot!\n\n"
                f"💳 رقم حسابك البنكي: {account_number}\n"
                f"👛 رصيدك الابتدائي في المحفظة: {utils.format_money(config.STARTING_WALLET)}\n\n"
                f"استخدم الأزرار أدناه للتنقل داخل البوت 👇"
            )
        else:
            welcome_text = (
                f"👋 أهلًا بعودتك {name}!\n\n"
                f"استخدم الأزرار أدناه للتنقل داخل البوت 👇"
            )

        is_owner = (user_id == config.OWNER_ID)
        bot.send_message(message.chat.id, welcome_text, reply_markup=keyboards.main_menu(is_owner))
