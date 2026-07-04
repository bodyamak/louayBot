# -*- coding: utf-8 -*-
"""
معالج الرسائل النصية العامة داخل المجموعات والدردشات الخاصة.
يستجيب فقط عند ذكر كلمة "لؤي" أو "يا لؤي".
"""

import keyboards


def register(bot, db):

    @bot.message_handler(func=lambda m: bool(m.text) and ("لؤي" in m.text))
    def handle_louay_mention(message):
        bot.send_message(
            message.chat.id,
            "تحت أمرك ❤️",
            reply_markup=keyboards.open_menu_button()
        )
