# -*- coding: utf-8 -*-
"""
طبقة قاعدة البيانات الخاصة بـ LouayBot
تحتوي على Class Database الذي يدير جميع الجداول والعمليات على SQLite.
"""

import sqlite3
import threading
from datetime import datetime


class Database:
    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        self.conn = sqlite3.connect(self.path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()

    # ---------------------------------------------------------------
    # أدوات تنفيذ الاستعلامات
    # ---------------------------------------------------------------
    def execute(self, query, params=()):
        with self.lock:
            cur = self.conn.cursor()
            cur.execute(query, params)
            self.conn.commit()
            return cur

    def fetchone(self, query, params=()):
        with self.lock:
            cur = self.conn.cursor()
            cur.execute(query, params)
            return cur.fetchone()

    def fetchall(self, query, params=()):
        with self.lock:
            cur = self.conn.cursor()
            cur.execute(query, params)
            return cur.fetchall()

    # ---------------------------------------------------------------
    # إنشاء الجداول
    # ---------------------------------------------------------------
    def create_tables(self):
        self.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                name TEXT,
                username TEXT,
                account_number TEXT UNIQUE,
                invite_code TEXT UNIQUE,
                invited_by INTEGER,
                wallet REAL DEFAULT 0,
                bank REAL DEFAULT 0,
                created_at TEXT
            )
        """)

        self.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                type TEXT,
                amount REAL,
                details TEXT,
                timestamp TEXT
            )
        """)

        self.execute("""
            CREATE TABLE IF NOT EXISTS stocks (
                symbol TEXT PRIMARY KEY,
                name TEXT,
                price REAL,
                last_updated TEXT
            )
        """)

        self.execute("""
            CREATE TABLE IF NOT EXISTS portfolios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                symbol TEXT,
                quantity REAL DEFAULT 0,
                UNIQUE(user_id, symbol)
            )
        """)

        self.execute("""
            CREATE TABLE IF NOT EXISTS investments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                amount REAL,
                plan_key TEXT,
                profit_rate REAL,
                start_time TEXT,
                end_time TEXT,
                claimed INTEGER DEFAULT 0
            )
        """)

        self.execute("""
            CREATE TABLE IF NOT EXISTS referrals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                inviter_id INTEGER,
                invited_id INTEGER,
                timestamp TEXT
            )
        """)

        self.execute("""
            CREATE TABLE IF NOT EXISTS errors_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                error_text TEXT,
                timestamp TEXT
            )
        """)

    # ---------------------------------------------------------------
    # المستخدمون
    # ---------------------------------------------------------------
    def user_exists(self, user_id):
        row = self.fetchone("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
        return row is not None

    def create_user(self, user_id, name, username, account_number, invite_code,
                     invited_by, wallet, bank):
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.execute("""
            INSERT INTO users
            (user_id, name, username, account_number, invite_code, invited_by, wallet, bank, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, name, username, account_number, invite_code, invited_by, wallet, bank, created_at))

    def get_user(self, user_id):
        return self.fetchone("SELECT * FROM users WHERE user_id = ?", (user_id,))

    def get_user_by_account_number(self, account_number):
        return self.fetchone("SELECT * FROM users WHERE account_number = ?", (account_number,))

    def get_user_by_invite_code(self, invite_code):
        return self.fetchone("SELECT * FROM users WHERE invite_code = ?", (invite_code,))

    def update_wallet(self, user_id, new_wallet):
        self.execute("UPDATE users SET wallet = ? WHERE user_id = ?", (new_wallet, user_id))

    def update_bank(self, user_id, new_bank):
        self.execute("UPDATE users SET bank = ? WHERE user_id = ?", (new_bank, user_id))

    def account_number_exists(self, account_number):
        row = self.fetchone("SELECT user_id FROM users WHERE account_number = ?", (account_number,))
        return row is not None

    def invite_code_exists(self, invite_code):
        row = self.fetchone("SELECT user_id FROM users WHERE invite_code = ?", (invite_code,))
        return row is not None

    def count_users(self):
        row = self.fetchone("SELECT COUNT(*) as c FROM users")
        return row["c"] if row else 0

    def get_all_user_ids(self):
        rows = self.fetchall("SELECT user_id FROM users")
        return [r["user_id"] for r in rows]

    # ---------------------------------------------------------------
    # سجل العمليات
    # ---------------------------------------------------------------
    def add_transaction(self, user_id, ttype, amount, details):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.execute("""
            INSERT INTO transactions (user_id, type, amount, details, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, ttype, amount, details, timestamp))

    def get_user_transactions(self, user_id, limit=15):
        return self.fetchall("""
            SELECT * FROM transactions
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (user_id, limit))

    def count_transactions_by_type(self, ttype):
        row = self.fetchone("SELECT COUNT(*) as c FROM transactions WHERE type = ?", (ttype,))
        return row["c"] if row else 0

    # ---------------------------------------------------------------
    # الأسهم
    # ---------------------------------------------------------------
    def insert_stock_if_not_exists(self, symbol, name, price):
        existing = self.fetchone("SELECT symbol FROM stocks WHERE symbol = ?", (symbol,))
        if existing is None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.execute("""
                INSERT INTO stocks (symbol, name, price, last_updated)
                VALUES (?, ?, ?, ?)
            """, (symbol, name, price, timestamp))

    def get_all_stocks(self):
        return self.fetchall("SELECT * FROM stocks ORDER BY name ASC")

    def get_stock(self, symbol):
        return self.fetchone("SELECT * FROM stocks WHERE symbol = ?", (symbol,))

    def update_stock_price(self, symbol, new_price):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.execute("""
            UPDATE stocks SET price = ?, last_updated = ? WHERE symbol = ?
        """, (new_price, timestamp, symbol))

    # ---------------------------------------------------------------
    # محفظة الأسهم
    # ---------------------------------------------------------------
    def get_portfolio(self, user_id):
        return self.fetchall("""
            SELECT * FROM portfolios WHERE user_id = ? AND quantity > 0
        """, (user_id,))

    def get_holding(self, user_id, symbol):
        return self.fetchone("""
            SELECT * FROM portfolios WHERE user_id = ? AND symbol = ?
        """, (user_id, symbol))

    def add_or_update_holding(self, user_id, symbol, delta_quantity):
        holding = self.get_holding(user_id, symbol)
        if holding is None:
            new_quantity = delta_quantity if delta_quantity > 0 else 0
            self.execute("""
                INSERT INTO portfolios (user_id, symbol, quantity) VALUES (?, ?, ?)
            """, (user_id, symbol, new_quantity))
        else:
            new_quantity = holding["quantity"] + delta_quantity
            if new_quantity < 0:
                new_quantity = 0
            self.execute("""
                UPDATE portfolios SET quantity = ? WHERE user_id = ? AND symbol = ?
            """, (new_quantity, user_id, symbol))

    # ---------------------------------------------------------------
    # الاستثمار
    # ---------------------------------------------------------------
    def create_investment(self, user_id, amount, plan_key, profit_rate, start_time, end_time):
        self.execute("""
            INSERT INTO investments (user_id, amount, plan_key, profit_rate, start_time, end_time, claimed)
            VALUES (?, ?, ?, ?, ?, ?, 0)
        """, (user_id, amount, plan_key, profit_rate, start_time, end_time))

    def get_investment(self, investment_id):
        return self.fetchone("SELECT * FROM investments WHERE id = ?", (investment_id,))

    def get_user_investments(self, user_id):
        return self.fetchall("""
            SELECT * FROM investments WHERE user_id = ? AND claimed = 0
            ORDER BY id DESC
        """, (user_id,))

    def claim_investment(self, investment_id):
        self.execute("UPDATE investments SET claimed = 1 WHERE id = ?", (investment_id,))

    def count_investments(self):
        row = self.fetchone("SELECT COUNT(*) as c FROM investments")
        return row["c"] if row else 0

    # ---------------------------------------------------------------
    # الدعوات
    # ---------------------------------------------------------------
    def add_referral(self, inviter_id, invited_id):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.execute("""
            INSERT INTO referrals (inviter_id, invited_id, timestamp)
            VALUES (?, ?, ?)
        """, (inviter_id, invited_id, timestamp))

    def count_referrals(self, inviter_id):
        row = self.fetchone("SELECT COUNT(*) as c FROM referrals WHERE inviter_id = ?", (inviter_id,))
        return row["c"] if row else 0

    def get_top_referrers(self, limit=10):
        return self.fetchall("""
            SELECT inviter_id, COUNT(*) as total
            FROM referrals
            GROUP BY inviter_id
            ORDER BY total DESC
            LIMIT ?
        """, (limit,))

    # ---------------------------------------------------------------
    # الترتيب
    # ---------------------------------------------------------------
    def get_richest_users(self, limit=10):
        return self.fetchall("""
            SELECT user_id, name, (wallet + bank) as total_wealth
            FROM users
            ORDER BY total_wealth DESC
            LIMIT ?
        """, (limit,))

    # ---------------------------------------------------------------
    # سجل الأخطاء
    # ---------------------------------------------------------------
    def log_error(self, error_text):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.execute("""
            INSERT INTO errors_log (error_text, timestamp) VALUES (?, ?)
        """, (error_text, timestamp))

    def get_last_errors(self, limit=10):
        return self.fetchall("""
            SELECT * FROM errors_log ORDER BY id DESC LIMIT ?
        """, (limit,))
