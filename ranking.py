# -*- coding: utf-8 -*-
"""
موديول الترتيب: يعرض قوائم أغنى اللاعبين وأكثر الداعين.
"""

import config


def format_richest_list(db, limit=10):
    users = db.get_richest_users(limit)
    if not users:
        return "📭 لا يوجد مستخدمون مسجلون حتى الآن."

    lines = ["🏆 قائمة أغنى اللاعبين:\n"]
    medals = ["🥇", "🥈", "🥉"]
    for index, user in enumerate(users):
        prefix = medals[index] if index < len(medals) else f"{index + 1}."
        name = user["name"] or "مستخدم"
        lines.append(f"{prefix} {name} — {user['total_wealth']:,.2f}{config.CURRENCY}")
    return "\n".join(lines)


def format_top_referrers_list(db, limit=10):
    rows = db.get_top_referrers(limit)
    if not rows:
        return "📭 لا يوجد أي دعوات مسجلة حتى الآن."

    lines = ["🎁 قائمة الأكثر دعوة:\n"]
    medals = ["🥇", "🥈", "🥉"]
    for index, row in enumerate(rows):
        inviter = db.get_user(row["inviter_id"])
        name = inviter["name"] if inviter and inviter["name"] else "مستخدم"
        prefix = medals[index] if index < len(medals) else f"{index + 1}."
        lines.append(f"{prefix} {name} — {row['total']} دعوة")
    return "\n".join(lines)
