# -*- coding: utf-8 -*-
"""
معالج الأزرار (Callback Query) الرئيسي.
يغطي كل قوائم البوت ما عدا لوحة الإدارة (موجودة في handlers/admin.py).
"""

import config
import keyboards
from modules import trading, investment, gamble, referrals, ranking, utils

# قاموس مؤقت لحفظ مبلغ التحويل بين خطوة إدخال المبلغ وخطوة إدخال رقم الحساب
pending_transfers = {}

# قاموس مؤقت لحفظ خطة الاستثمار المختارة بين خطوة الاختيار وخطوة إدخال المبلغ
pending_investment_plan = {}

# قاموس مؤقت لحفظ رمز السهم المختار بين خطوة الاختيار وخطوة إدخال الكمية
pending_stock_action = {}

TRANSACTION_LABELS = {
    "deposit": "⬇️ إيداع",
    "withdraw": "⬆️ سحب",
    "transfer_out": "💸 تحويل صادر",
    "transfer_in": "💸 تحويل وارد",
    "buy": "🟢 شراء سهم",
    "sell": "🔴 بيع سهم",
    "invest": "💰 استثمار",
    "invest_claim": "💵 استلام أرباح",
    "gamble": "🎲 الحظ",
    "speculation": "📊 المضاربة",
    "referral": "🎁 مكافأة دعوة",
}


def register(bot, db):

    def is_admin_data(data):
        return data == "menu_admin" or data.startswith("admin_")

    def safe_edit(call, text, reply_markup=None):
        try:
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=reply_markup)
        except Exception:
            bot.send_message(call.message.chat.id, text, reply_markup=reply_markup)

    def ensure_registered(call):
        user = db.get_user(call.from_user.id)
        if user is None:
            bot.answer_callback_query(call.id, "⚠️ الرجاء إرسال /start أولاً")
            return None
        return user

    # -----------------------------------------------------------
    # القائمة الرئيسية
    # -----------------------------------------------------------
    def show_main_menu(call):
        is_owner = (call.from_user.id == config.OWNER_ID)
        text = "📋 القائمة الرئيسية\n\nاختر من الأزرار أدناه:"
        safe_edit(call, text, keyboards.main_menu(is_owner))

    # -----------------------------------------------------------
    # الملف الشخصي
    # -----------------------------------------------------------
    def show_profile(call):
        user = ensure_registered(call)
        if user is None:
            return
        portfolio_value = trading.get_portfolio_value(db, user["user_id"])
        total_wealth = utils.get_total_wealth(db, user["user_id"], portfolio_value)
        invites_count = db.count_referrals(user["user_id"])
        text = (
            f"👤 الملف الشخصي\n\n"
            f"📛 الاسم: {user['name']}\n"
            f"💳 رقم الحساب: {user['account_number']}\n"
            f"👛 المحفظة: {utils.format_money(user['wallet'])}\n"
            f"🏦 البنك: {utils.format_money(user['bank'])}\n"
            f"📈 قيمة الأسهم: {utils.format_money(portfolio_value)}\n"
            f"💎 إجمالي الثروة: {utils.format_money(total_wealth)}\n"
            f"🎁 عدد الدعوات: {invites_count}"
        )
        safe_edit(call, text, keyboards.profile_menu())

    # -----------------------------------------------------------
    # البنك
    # -----------------------------------------------------------
    def show_bank(call):
        user = ensure_registered(call)
        if user is None:
            return
        text = (
            f"🏦 البنك\n\n"
            f"👛 المحفظة: {utils.format_money(user['wallet'])}\n"
            f"🏦 رصيد البنك: {utils.format_money(user['bank'])}\n\n"
            f"اختر العملية التي تريدها:"
        )
        safe_edit(call, text, keyboards.bank_menu())

    def show_bank_balance(call):
        user = ensure_registered(call)
        if user is None:
            return
        text = (
            f"💳 رصيدك الحالي\n\n"
            f"👛 المحفظة: {utils.format_money(user['wallet'])}\n"
            f"🏦 البنك: {utils.format_money(user['bank'])}"
        )
        safe_edit(call, text, keyboards.bank_menu())

    def ask_bank_deposit(call):
        user = ensure_registered(call)
        if user is None:
            return
        msg = bot.send_message(call.message.chat.id, "💰 أرسل المبلغ الذي تريد إيداعه في البنك:")
        bot.register_next_step_handler(msg, process_bank_deposit)

    def process_bank_deposit(message):
        user_id = message.from_user.id
        valid, amount = utils.is_valid_amount(message.text)
        if not valid:
            bot.send_message(message.chat.id, "⚠️ الرجاء إرسال مبلغ صحيح.", reply_markup=keyboards.bank_menu())
            return
        user = db.get_user(user_id)
        if user is None or amount > user["wallet"]:
            bot.send_message(message.chat.id, "❌ رصيدك في المحفظة غير كافٍ.", reply_markup=keyboards.bank_menu())
            return
        db.update_wallet(user_id, round(user["wallet"] - amount, 2))
        db.update_bank(user_id, round(user["bank"] + amount, 2))
        db.add_transaction(user_id, "deposit", amount, "إيداع في البنك")
        bot.send_message(
            message.chat.id,
            f"✅ تم إيداع {utils.format_money(amount)} في البنك بنجاح.",
            reply_markup=keyboards.bank_menu()
        )

    def ask_bank_withdraw(call):
        user = ensure_registered(call)
        if user is None:
            return
        msg = bot.send_message(call.message.chat.id, "💸 أرسل المبلغ الذي تريد سحبه من البنك:")
        bot.register_next_step_handler(msg, process_bank_withdraw)

    def process_bank_withdraw(message):
        user_id = message.from_user.id
        valid, amount = utils.is_valid_amount(message.text)
        if not valid:
            bot.send_message(message.chat.id, "⚠️ الرجاء إرسال مبلغ صحيح.", reply_markup=keyboards.bank_menu())
            return
        user = db.get_user(user_id)
        if user is None or amount > user["bank"]:
            bot.send_message(message.chat.id, "❌ رصيدك في البنك غير كافٍ.", reply_markup=keyboards.bank_menu())
            return
        db.update_bank(user_id, round(user["bank"] - amount, 2))
        db.update_wallet(user_id, round(user["wallet"] + amount, 2))
        db.add_transaction(user_id, "withdraw", amount, "سحب من البنك")
        bot.send_message(
            message.chat.id,
            f"✅ تم سحب {utils.format_money(amount)} من البنك بنجاح.",
            reply_markup=keyboards.bank_menu()
        )

    # -----------------------------------------------------------
    # التحويل
    # -----------------------------------------------------------
    def ask_transfer_amount(call):
        user = ensure_registered(call)
        if user is None:
            return
        msg = bot.send_message(call.message.chat.id, "💸 أرسل المبلغ الذي تريد تحويله:")
        bot.register_next_step_handler(msg, process_transfer_amount)

    def process_transfer_amount(message):
        user_id = message.from_user.id
        valid, amount = utils.is_valid_amount(message.text)
        if not valid:
            bot.send_message(message.chat.id, "⚠️ الرجاء إرسال مبلغ صحيح.", reply_markup=keyboards.main_menu())
            return
        user = db.get_user(user_id)
        if user is None or amount > user["wallet"]:
            bot.send_message(message.chat.id, "❌ رصيدك في المحفظة غير كافٍ.", reply_markup=keyboards.main_menu())
            return
        pending_transfers[user_id] = amount
        msg = bot.send_message(message.chat.id, "🔢 أرسل الآن رقم الحساب البنكي المستلم:")
        bot.register_next_step_handler(msg, process_transfer_account)

    def process_transfer_account(message):
        user_id = message.from_user.id
        account_number = (message.text or "").strip()

        amount = pending_transfers.pop(user_id, None)
        if amount is None:
            bot.send_message(message.chat.id, "⚠️ انتهت الجلسة، الرجاء البدء من جديد.", reply_markup=keyboards.main_menu())
            return

        sender = db.get_user(user_id)
        receiver = db.get_user_by_account_number(account_number)

        if receiver is None:
            bot.send_message(message.chat.id, "❌ رقم الحساب غير موجود.", reply_markup=keyboards.main_menu())
            return

        if receiver["user_id"] == user_id:
            bot.send_message(message.chat.id, "❌ لا يمكنك التحويل لنفس حسابك.", reply_markup=keyboards.main_menu())
            return

        if amount > sender["wallet"]:
            bot.send_message(message.chat.id, "❌ رصيدك في المحفظة غير كافٍ.", reply_markup=keyboards.main_menu())
            return

        fee = round(amount * (config.TRANSFER_FEE_PERCENT / 100), 2)
        amount_after_fee = round(amount - fee, 2)

        db.update_wallet(user_id, round(sender["wallet"] - amount, 2))
        db.update_wallet(receiver["user_id"], round(receiver["wallet"] + amount_after_fee, 2))

        db.add_transaction(user_id, "transfer_out", amount, f"تحويل إلى {account_number} (رسوم {fee})")
        db.add_transaction(receiver["user_id"], "transfer_in", amount_after_fee, f"تحويل من {sender['account_number']}")

        bot.send_message(
            message.chat.id,
            (
                f"✅ تم التحويل بنجاح!\n"
                f"💵 المبلغ المرسل: {utils.format_money(amount)}\n"
                f"💸 رسوم التحويل (1%): {utils.format_money(fee)}\n"
                f"📥 المبلغ الذي وصل للمستلم: {utils.format_money(amount_after_fee)}"
            ),
            reply_markup=keyboards.main_menu()
        )
        try:
            bot.send_message(
                receiver["user_id"],
                f"📥 استلمت تحويلاً بقيمة {utils.format_money(amount_after_fee)} من الحساب {sender['account_number']}"
            )
        except Exception as e:
            utils.safe_log_error(db, "notify_receiver_transfer", e)

    # -----------------------------------------------------------
    # التداول
    # -----------------------------------------------------------
    def show_trading(call):
        user = ensure_registered(call)
        if user is None:
            return
        stocks = trading.get_all_stocks(db)
        text = "📈 سوق التداول\n\nاختر السهم الذي تريد عرضه:"
        safe_edit(call, text, keyboards.trading_menu(stocks))

    def show_stock_detail(call, symbol):
        user = ensure_registered(call)
        if user is None:
            return
        stock = trading.get_stock(db, symbol)
        if stock is None:
            bot.answer_callback_query(call.id, "⚠️ السهم غير موجود.")
            return
        holding = db.get_holding(user["user_id"], symbol)
        quantity_owned = holding["quantity"] if holding else 0
        text = (
            f"📊 {stock['name']} ({stock['symbol']})\n\n"
            f"💵 السعر الحالي: {utils.format_money(stock['price'])}\n"
            f"🕓 آخر تحديث: {stock['last_updated']}\n"
            f"💼 تملك حاليًا: {quantity_owned}"
        )
        safe_edit(call, text, keyboards.stock_actions_menu(symbol))

    def show_portfolio(call):
        user = ensure_registered(call)
        if user is None:
            return
        text = trading.format_portfolio(db, user["user_id"])
        safe_edit(call, text, keyboards.trading_menu(trading.get_all_stocks(db)))

    def ask_buy_quantity(call, symbol):
        user = ensure_registered(call)
        if user is None:
            return
        pending_stock_action[user["user_id"]] = ("buy", symbol)
        msg = bot.send_message(call.message.chat.id, "🔢 أرسل الكمية التي تريد شراءها:")
        bot.register_next_step_handler(msg, process_stock_quantity)

    def ask_sell_quantity(call, symbol):
        user = ensure_registered(call)
        if user is None:
            return
        pending_stock_action[user["user_id"]] = ("sell", symbol)
        msg = bot.send_message(call.message.chat.id, "🔢 أرسل الكمية التي تريد بيعها:")
        bot.register_next_step_handler(msg, process_stock_quantity)

    def process_stock_quantity(message):
        user_id = message.from_user.id
        action_data = pending_stock_action.pop(user_id, None)
        if action_data is None:
            bot.send_message(message.chat.id, "⚠️ انتهت الجلسة، الرجاء البدء من جديد.", reply_markup=keyboards.main_menu())
            return

        action, symbol = action_data
        valid, quantity = utils.is_valid_quantity(message.text)
        if not valid:
            bot.send_message(message.chat.id, "⚠️ الرجاء إرسال كمية صحيحة.", reply_markup=keyboards.main_menu())
            return

        if action == "buy":
            success, result_text = trading.buy_stock(db, user_id, symbol, quantity)
        else:
            success, result_text = trading.sell_stock(db, user_id, symbol, quantity)

        bot.send_message(message.chat.id, result_text, reply_markup=keyboards.main_menu())

    # -----------------------------------------------------------
    # الاستثمار
    # -----------------------------------------------------------
    def show_investment(call):
        user = ensure_registered(call)
        if user is None:
            return
        text = "💰 الاستثمار\n\nاختر الخطة المناسبة لك:"
        safe_edit(call, text, keyboards.investment_menu())

    def ask_investment_amount(call, plan_key):
        user = ensure_registered(call)
        if user is None:
            return
        plan = investment.get_plan(plan_key)
        if plan is None:
            bot.answer_callback_query(call.id, "⚠️ خطة غير موجودة.")
            return
        pending_investment_plan[user["user_id"]] = plan_key
        msg = bot.send_message(
            call.message.chat.id,
            f"💵 أرسل المبلغ الذي تريد استثماره في خطة ({plan['label']}):"
        )
        bot.register_next_step_handler(msg, process_investment_amount)

    def process_investment_amount(message):
        user_id = message.from_user.id
        plan_key = pending_investment_plan.pop(user_id, None)
        if plan_key is None:
            bot.send_message(message.chat.id, "⚠️ انتهت الجلسة، الرجاء البدء من جديد.", reply_markup=keyboards.main_menu())
            return

        valid, amount = utils.is_valid_amount(message.text)
        if not valid:
            bot.send_message(message.chat.id, "⚠️ الرجاء إرسال مبلغ صحيح.", reply_markup=keyboards.main_menu())
            return

        success, result_text = investment.start_investment(db, user_id, plan_key, amount)
        bot.send_message(message.chat.id, result_text, reply_markup=keyboards.main_menu())

    def show_investment_list(call):
        user = ensure_registered(call)
        if user is None:
            return
        investments = db.get_user_investments(user["user_id"])
        ready_ids = investment.get_ready_investment_ids(db, user["user_id"])
        text = investment.format_investments_list(db, user["user_id"])
        safe_edit(call, text, keyboards.investment_list_menu(investments, ready_ids))

    def process_investment_claim(call, investment_id):
        user = ensure_registered(call)
        if user is None:
            return
        success, result_text = investment.claim_investment(db, user["user_id"], investment_id)
        bot.answer_callback_query(call.id, result_text[:190])
        investments = db.get_user_investments(user["user_id"])
        ready_ids = investment.get_ready_investment_ids(db, user["user_id"])
        text = investment.format_investments_list(db, user["user_id"])
        safe_edit(call, text, keyboards.investment_list_menu(investments, ready_ids))

    # -----------------------------------------------------------
    # الحظ
    # -----------------------------------------------------------
    def show_gamble(call):
        user = ensure_registered(call)
        if user is None:
            return
        text = (
            "🎲 لعبة الحظ\n\n"
            "50% فرصة ربح مضاعف المبلغ\n"
            "50% فرصة خسارة المبلغ بالكامل\n\n"
            "اضغط ابدأ اللعب للمتابعة."
        )
        safe_edit(call, text, keyboards.gamble_menu())

    def ask_gamble_amount(call):
        user = ensure_registered(call)
        if user is None:
            return
        msg = bot.send_message(call.message.chat.id, "💵 أرسل المبلغ الذي تريد المراهنة به:")
        bot.register_next_step_handler(msg, process_gamble_amount)

    def process_gamble_amount(message):
        user_id = message.from_user.id
        valid, amount = utils.is_valid_amount(message.text)
        if not valid:
            bot.send_message(message.chat.id, "⚠️ الرجاء إرسال مبلغ صحيح.", reply_markup=keyboards.main_menu())
            return
        success, result_text = gamble.play_gamble(db, user_id, amount)
        bot.send_message(message.chat.id, result_text, reply_markup=keyboards.main_menu())

    # -----------------------------------------------------------
    # المضاربة
    # -----------------------------------------------------------
    def show_speculation(call):
        user = ensure_registered(call)
        if user is None:
            return
        text = (
            "📊 المضاربة\n\n"
            "ربح أو خسارة عشوائية بنسبة تتراوح بين 5% و30% من المبلغ.\n\n"
            "اضغط ابدأ المضاربة للمتابعة."
        )
        safe_edit(call, text, keyboards.speculation_menu())

    def ask_speculation_amount(call):
        user = ensure_registered(call)
        if user is None:
            return
        msg = bot.send_message(call.message.chat.id, "💵 أرسل المبلغ الذي تريد المضاربة به:")
        bot.register_next_step_handler(msg, process_speculation_amount)

    def process_speculation_amount(message):
        user_id = message.from_user.id
        valid, amount = utils.is_valid_amount(message.text)
        if not valid:
            bot.send_message(message.chat.id, "⚠️ الرجاء إرسال مبلغ صحيح.", reply_markup=keyboards.main_menu())
            return
        success, result_text = gamble.play_speculation(db, user_id, amount)
        bot.send_message(message.chat.id, result_text, reply_markup=keyboards.main_menu())

    # -----------------------------------------------------------
    # الدعوات
    # -----------------------------------------------------------
    def show_referrals(call):
        user = ensure_registered(call)
        if user is None:
            return
        bot_username = config.BOT_USERNAME or "LouayBot"
        text = referrals.format_referral_stats(db, user["user_id"], bot_username)
        safe_edit(call, text, keyboards.referrals_menu())

    # -----------------------------------------------------------
    # الترتيب
    # -----------------------------------------------------------
    def show_ranking(call):
        user = ensure_registered(call)
        if user is None:
            return
        text = "🏆 الترتيب\n\nاختر نوع الترتيب الذي تريد عرضه:"
        safe_edit(call, text, keyboards.ranking_menu())

    def show_ranking_wealth(call):
        text = ranking.format_richest_list(db)
        safe_edit(call, text, keyboards.ranking_menu())

    def show_ranking_referrals(call):
        text = ranking.format_top_referrers_list(db)
        safe_edit(call, text, keyboards.ranking_menu())

    # -----------------------------------------------------------
    # سجل العمليات
    # -----------------------------------------------------------
    def show_history(call):
        user = ensure_registered(call)
        if user is None:
            return
        transactions = db.get_user_transactions(user["user_id"], limit=15)
        if not transactions:
            text = "📭 لا توجد أي عمليات مسجلة حتى الآن."
        else:
            lines = ["📜 آخر عملياتك:\n"]
            for t in transactions:
                label = TRANSACTION_LABELS.get(t["type"], t["type"])
                lines.append(f"• {label} — {utils.format_money(t['amount'])} — {t['timestamp']}")
            text = "\n".join(lines)
        safe_edit(call, text, keyboards.history_menu())

    # -----------------------------------------------------------
    # المساعدة
    # -----------------------------------------------------------
    def show_help(call):
        text = (
            "❓ المساعدة\n\n"
            "🔹 كل شيء داخل البوت يعتمد على الأزرار.\n"
            "🔹 عند التسجيل تحصل على محفظة وبنك ورقم حساب فريد.\n"
            "🔹 يمكنك التحويل، التداول بالأسهم، الاستثمار، وتجربة حظك.\n"
            "🔹 ادعُ أصدقاءك عبر رابط الدعوة واحصل على مكافآت.\n"
            "🔹 استخدم /start لإعادة فتح القائمة الرئيسية في أي وقت.\n"
        )
        safe_edit(call, text, keyboards.help_menu())

    # -----------------------------------------------------------
    # المُوزّع الرئيسي للأزرار
    # -----------------------------------------------------------
    @bot.callback_query_handler(func=lambda call: not is_admin_data(call.data))
    def handle_callback(call):
        data = call.data

        try:
            if data == "menu_main":
                show_main_menu(call)
            elif data == "menu_profile":
                show_profile(call)
            elif data == "menu_bank":
                show_bank(call)
            elif data == "bank_deposit":
                ask_bank_deposit(call)
            elif data == "bank_withdraw":
                ask_bank_withdraw(call)
            elif data == "bank_balance":
                show_bank_balance(call)
            elif data == "menu_transfer":
                ask_transfer_amount(call)
            elif data == "menu_trading":
                show_trading(call)
            elif data == "trade_portfolio":
                show_portfolio(call)
            elif data == "trade_back":
                show_trading(call)
            elif data.startswith("trade_stock_"):
                symbol = data.replace("trade_stock_", "", 1)
                show_stock_detail(call, symbol)
            elif data.startswith("trade_buy_"):
                symbol = data.replace("trade_buy_", "", 1)
                ask_buy_quantity(call, symbol)
            elif data.startswith("trade_sell_"):
                symbol = data.replace("trade_sell_", "", 1)
                ask_sell_quantity(call, symbol)
            elif data == "menu_investment":
                show_investment(call)
            elif data == "invest_list":
                show_investment_list(call)
            elif data == "invest_noop":
                bot.answer_callback_query(call.id, "⏳ لم تنتهِ مدة هذا الاستثمار بعد.")
            elif data.startswith("invest_plan_"):
                plan_key = data.replace("invest_plan_", "", 1)
                ask_investment_amount(call, plan_key)
            elif data.startswith("invest_claim_"):
                investment_id = int(data.replace("invest_claim_", "", 1))
                process_investment_claim(call, investment_id)
            elif data == "menu_gamble":
                show_gamble(call)
            elif data == "gamble_start":
                ask_gamble_amount(call)
            elif data == "menu_speculation":
                show_speculation(call)
            elif data == "spec_start":
                ask_speculation_amount(call)
            elif data == "menu_referrals":
                show_referrals(call)
            elif data == "menu_ranking":
                show_ranking(call)
            elif data == "rank_wealth":
                show_ranking_wealth(call)
            elif data == "rank_referrals":
                show_ranking_referrals(call)
            elif data == "menu_history":
                show_history(call)
            elif data == "menu_help":
                show_help(call)
            else:
                bot.answer_callback_query(call.id, "⚠️ أمر غير معروف.")
                return

            bot.answer_callback_query(call.id)
        except Exception as e:
            utils.safe_log_error(db, "callbacks_handler", e)
            try:
                bot.answer_callback_query(call.id, "⚠️ حدث خطأ غير متوقع.")
            except Exception:
                pass
