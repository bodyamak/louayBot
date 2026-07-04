# -*- coding: utf-8 -*-
"""
معالج لوحة الإدارة: يعمل فقط لصالح OWNER_ID.
"""

import config
import keyboards
from modules import trading, utils


def register(bot, db):

    def is_owner(user_id):
        return user_id == config.OWNER_ID

    def safe_edit(call, text, reply_markup=None):
        try:
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=reply_markup)
        except Exception:
            bot.send_message(call.message.chat.id, text, reply_markup=reply_markup)

    def deny(call):
        bot.answer_callback_query(call.id, "🚫 هذه اللوحة مخصصة للمالك فقط.")

    # -----------------------------------------------------------
    # أمر /admin
    # -----------------------------------------------------------
    @bot.message_handler(commands=['admin'])
    def handle_admin_command(message):
        if not is_owner(message.from_user.id):
            bot.send_message(message.chat.id, "🚫 هذا الأمر مخصص لمالك البوت فقط.")
            return
        bot.send_message(message.chat.id, "🛠️ لوحة الإدارة", reply_markup=keyboards.admin_menu())

    # -----------------------------------------------------------
    # عرض لوحة الإدارة عبر الزر
    # -----------------------------------------------------------
    def show_admin_menu(call):
        if not is_owner(call.from_user.id):
            deny(call)
            return
        safe_edit(call, "🛠️ لوحة الإدارة", keyboards.admin_menu())
        bot.answer_callback_query(call.id)

    # -----------------------------------------------------------
    # رسالة جماعية
    # -----------------------------------------------------------
    def ask_broadcast(call):
        if not is_owner(call.from_user.id):
            deny(call)
            return
        msg = bot.send_message(call.message.chat.id, "📢 أرسل النص الذي تريد إرساله لجميع المستخدمين:")
        bot.register_next_step_handler(msg, process_broadcast)
        bot.answer_callback_query(call.id)

    def process_broadcast(message):
        if not is_owner(message.from_user.id):
            return
        text = message.text or ""
        user_ids = db.get_all_user_ids()
        sent_count = 0
        failed_count = 0
        for uid in user_ids:
            try:
                bot.send_message(uid, f"📢 رسالة من الإدارة:\n\n{text}")
                sent_count += 1
            except Exception as e:
                failed_count += 1
                utils.safe_log_error(db, "broadcast", e)
        bot.send_message(
            message.chat.id,
            f"✅ تم إرسال الرسالة إلى {sent_count} مستخدم.\n❌ فشل الإرسال إلى {failed_count} مستخدم.",
            reply_markup=keyboards.admin_menu()
        )

    # -----------------------------------------------------------
    # إضافة أموال
    # -----------------------------------------------------------
    def ask_add_money(call):
        if not is_owner(call.from_user.id):
            deny(call)
            return
        msg = bot.send_message(
            call.message.chat.id,
            "➕ أرسل معرف المستخدم والمبلغ مفصولين بمسافة\nمثال: 123456789 500"
        )
        bot.register_next_step_handler(msg, process_add_money)
        bot.answer_callback_query(call.id)

    def process_add_money(message):
        if not is_owner(message.from_user.id):
            return
        parts = (message.text or "").split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "⚠️ صيغة غير صحيحة.", reply_markup=keyboards.admin_menu())
            return
        try:
            target_id = int(parts[0])
            amount = float(parts[1])
        except ValueError:
            bot.send_message(message.chat.id, "⚠️ الرجاء إرسال أرقام صحيحة.", reply_markup=keyboards.admin_menu())
            return

        user = db.get_user(target_id)
        if user is None or amount <= 0:
            bot.send_message(message.chat.id, "❌ المستخدم غير موجود أو المبلغ غير صحيح.", reply_markup=keyboards.admin_menu())
            return

        db.update_wallet(target_id, round(user["wallet"] + amount, 2))
        db.add_transaction(target_id, "admin_add", amount, "إضافة أموال من الإدارة")
        bot.send_message(
            message.chat.id,
            f"✅ تم إضافة {utils.format_money(amount)} لرصيد المستخدم {target_id}",
            reply_markup=keyboards.admin_menu()
        )
        try:
            bot.send_message(target_id, f"🎁 تم إضافة {utils.format_money(amount)} لمحفظتك من قبل الإدارة.")
        except Exception:
            pass

    # -----------------------------------------------------------
    # خصم أموال
    # -----------------------------------------------------------
    def ask_sub_money(call):
        if not is_owner(call.from_user.id):
            deny(call)
            return
        msg = bot.send_message(
            call.message.chat.id,
            "➖ أرسل معرف المستخدم والمبلغ مفصولين بمسافة\nمثال: 123456789 200"
        )
        bot.register_next_step_handler(msg, process_sub_money)
        bot.answer_callback_query(call.id)

    def process_sub_money(message):
        if not is_owner(message.from_user.id):
            return
        parts = (message.text or "").split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "⚠️ صيغة غير صحيحة.", reply_markup=keyboards.admin_menu())
            return
        try:
            target_id = int(parts[0])
            amount = float(parts[1])
        except ValueError:
            bot.send_message(message.chat.id, "⚠️ الرجاء إرسال أرقام صحيحة.", reply_markup=keyboards.admin_menu())
            return

        user = db.get_user(target_id)
        if user is None or amount <= 0:
            bot.send_message(message.chat.id, "❌ المستخدم غير موجود أو المبلغ غير صحيح.", reply_markup=keyboards.admin_menu())
            return

        new_wallet = user["wallet"] - amount
        if new_wallet < 0:
            new_wallet = 0
        db.update_wallet(target_id, round(new_wallet, 2))
        db.add_transaction(target_id, "admin_sub", -amount, "خصم أموال من الإدارة")
        bot.send_message(
            message.chat.id,
            f"✅ تم خصم {utils.format_money(amount)} من رصيد المستخدم {target_id}",
            reply_markup=keyboards.admin_menu()
        )
        try:
            bot.send_message(target_id, f"⚠️ تم خصم {utils.format_money(amount)} من محفظتك من قبل الإدارة.")
        except Exception:
            pass

    # -----------------------------------------------------------
    # تعديل سعر سهم
    # -----------------------------------------------------------
    def ask_edit_stock(call):
        if not is_owner(call.from_user.id):
            deny(call)
            return
        msg = bot.send_message(
            call.message.chat.id,
            "✏️ أرسل رمز السهم والسعر الجديد مفصولين بمسافة\nمثال: AAPL 200"
        )
        bot.register_next_step_handler(msg, process_edit_stock)
        bot.answer_callback_query(call.id)

    def process_edit_stock(message):
        if not is_owner(message.from_user.id):
            return
        parts = (message.text or "").split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "⚠️ صيغة غير صحيحة.", reply_markup=keyboards.admin_menu())
            return
        symbol = parts[0].upper()
        try:
            new_price = float(parts[1])
        except ValueError:
            bot.send_message(message.chat.id, "⚠️ الرجاء إرسال سعر صحيح.", reply_markup=keyboards.admin_menu())
            return

        stock = trading.get_stock(db, symbol)
        if stock is None or new_price <= 0:
            bot.send_message(message.chat.id, "❌ السهم غير موجود أو السعر غير صحيح.", reply_markup=keyboards.admin_menu())
            return

        db.update_stock_price(symbol, round(new_price, 4))
        bot.send_message(
            message.chat.id,
            f"✅ تم تحديث سعر {stock['name']} ({symbol}) إلى {utils.format_money(new_price)}",
            reply_markup=keyboards.admin_menu()
        )

    # -----------------------------------------------------------
    # إحصائيات البوت
    # -----------------------------------------------------------
    def show_stats(call):
        if not is_owner(call.from_user.id):
            deny(call)
            return
        total_users = db.count_users()
        total_transfers = db.count_transactions_by_type("transfer_out")
        total_investments = db.count_investments()
        total_gamble = db.count_transactions_by_type("gamble")
        total_speculation = db.count_transactions_by_type("speculation")
        total_games = total_gamble + total_speculation

        text = (
            "📊 إحصائيات البوت\n\n"
            f"👥 عدد المستخدمين: {total_users}\n"
            f"💸 عدد التحويلات: {total_transfers}\n"
            f"💰 عدد الاستثمارات: {total_investments}\n"
            f"🎲 عدد الألعاب (حظ + مضاربة): {total_games}"
        )
        safe_edit(call, text, keyboards.admin_menu())
        bot.answer_callback_query(call.id)

    # -----------------------------------------------------------
    # آخر الأخطاء
    # -----------------------------------------------------------
    def show_errors(call):
        if not is_owner(call.from_user.id):
            deny(call)
            return
        errors = db.get_last_errors(limit=10)
        if not errors:
            text = "✅ لا توجد أي أخطاء مسجلة."
        else:
            lines = ["🧾 آخر الأخطاء المسجلة:\n"]
            for err in errors:
                lines.append(f"• [{err['timestamp']}] {err['error_text']}")
            text = "\n".join(lines)
        safe_edit(call, text, keyboards.admin_menu())
        bot.answer_callback_query(call.id)

    # -----------------------------------------------------------
    # المُوزّع الرئيسي لأزرار الإدارة
    # -----------------------------------------------------------
    @bot.callback_query_handler(func=lambda call: call.data == "menu_admin" or call.data.startswith("admin_"))
    def handle_admin_callback(call):
        data = call.data
        try:
            if data == "menu_admin":
                show_admin_menu(call)
            elif data == "admin_broadcast":
                ask_broadcast(call)
            elif data == "admin_add_money":
                ask_add_money(call)
            elif data == "admin_sub_money":
                ask_sub_money(call)
            elif data == "admin_edit_stock":
                ask_edit_stock(call)
            elif data == "admin_stats":
                show_stats(call)
            elif data == "admin_errors":
                show_errors(call)
            else:
                bot.answer_callback_query(call.id, "⚠️ أمر غير معروف.")
        except Exception as e:
            utils.safe_log_error(db, "admin_callback", e)
            try:
                bot.answer_callback_query(call.id, "⚠️ حدث خطأ غير متوقع.")
            except Exception:
                pass
