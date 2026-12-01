
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def main_keyboard(is_admin=False):
    buttons = [
        [
            InlineKeyboardButton(
                "🔍 بحث عن رقم",
                callback_data="search"
            ),
            InlineKeyboardButton(
                "📞 تسجيل رقم",
                callback_data="register"
            )
        ],
        [
            InlineKeyboardButton(
                "🚨 الإبلاغ عن رقم",
                callback_data="report"
            ),
            InlineKeyboardButton(
                "⭐ حسابي",
                callback_data="profile"
            )
        ],
        [
            InlineKeyboardButton(
                "💎 VIP",
                callback_data="vip"
            ),
            InlineKeyboardButton(
                "🏆 المتصدرين",
                callback_data="leaderboard"
            )
        ],
        [
            InlineKeyboardButton(
                "📊 إحصائيات",
                callback_data="stats"
            )
        ],
        [
            InlineKeyboardButton(
                "📖 المساعدة",
                callback_data="help"
            )
        ]
    ]

    if is_admin:
        buttons.append([
            InlineKeyboardButton(
                "👑 لوحة الإمبراطور",
                callback_data="admin"
            )
        ])

    return InlineKeyboardMarkup(buttons)


def back_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "🏠 الرئيسية",
                callback_data="home"
            )
        ]
    ])


def confirm_keyboard(action):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "✅ تأكيد",
                callback_data=f"confirm_{action}"
            ),
            InlineKeyboardButton(
                "❌ إلغاء",
                callback_data="home"
            )
        ]
    ])


def admin_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "📊 الإحصائيات",
                callback_data="stats"
            )
        ],
        [
            InlineKeyboardButton(
                "👥 إدارة المستخدمين",
                callback_data="admin_users"
            )
        ],
        [
            InlineKeyboardButton(
                "📢 الإذاعة",
                callback_data="admin_broadcast"
            )
        ],
        [
            InlineKeyboardButton(
                "🏠 الرئيسية",
                callback_data="home"
            )
        ]
    ])
