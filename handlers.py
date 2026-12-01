
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    ContextTypes,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters
)

from config import BOT_NAME, ADMIN_ID
from database import db
from keyboards import main_keyboard, back_keyboard, admin_keyboard

import phonenumbers


def analyze_phone(raw):
    try:
        raw = raw.strip().replace(" ", "").replace("-", "")

        if raw.startswith("00"):
            raw = "+" + raw[2:]

        if not raw.startswith("+"):
            return None

        number = phonenumbers.parse(raw, None)

        if not phonenumbers.is_valid_number(number):
            return None

        return phonenumbers.format_number(
            number,
            phonenumbers.PhoneNumberFormat.E164
        )

    except phonenumbers.NumberParseException:
        return None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    await db.register_user(
        user.id,
        user.username or "",
        user.first_name or ""
    )

    record = await db.get_user(user.id)

    if record["is_banned"]:
        await update.message.reply_text(
            "🚫 حسابك غير متاح حالياً."
        )
        return

    await update.message.reply_text(
        f"👑 أهلاً بك في <b>{BOT_NAME}</b>\n\n"
        "🔍 ابحث في سجلات الأرقام المسجلة بموافقة أصحابها.\n"
        "📞 يمكنك تسجيل رقمك بنفسك.\n"
        "🚨 يمكنك إرسال بلاغ لمراجعته.\n\n"
        "اختار الخدمة من القائمة:",
        parse_mode=ParseMode.HTML,
        reply_markup=main_keyboard(user.id == ADMIN_ID)
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 <b>أوامر EMPEROR CALLER</b>\n\n"
        "/start - القائمة الرئيسية\n"
        "/help - المساعدة\n"
        "/profile - حسابك\n\n"
        "ابعت /start لعرض جميع الخدمات.",
        parse_mode=ParseMode.HTML
    )


async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    record = await db.get_user(user_id)

    if not record:
        await update.message.reply_text("ابدأ باستخدام /start")
        return

    await update.message.reply_text(
        f"👑 <b>حسابك</b>\n\n"
        f"🆔 ID: <code>{user_id}</code>\n"
        f"⭐ النقاط: {record['points']}\n"
        f"🔍 عمليات البحث: {record['searches']}\n"
        f"💎 VIP: {'مفعل' if record['is_vip'] else 'غير مفعل'}",
        parse_mode=ParseMode.HTML
    )


async def handle_buttons(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data

    if data == "home":
        await query.edit_message_text(
            "👑 القائمة الرئيسية",
            reply_markup=main_keyboard(user_id == ADMIN_ID)
        )

    elif data == "search":
        context.user_data["action"] = "search"
        await query.edit_message_text(
            "🔍 ابعت الرقم بصيغته الدولية.\n"
            "مثال: +201000000000"
        )

    elif data == "register":
        context.user_data["action"] = "register"
        await query.edit_message_text(
            "📞 ابعت رقمك الذي تملكه بصيغته الدولية.\n"
            "مثال: +201000000000"
        )

    elif data == "report":
        context.user_data["action"] = "report"
        await query.edit_message_text(
            "🚨 ابعت الرقم الذي تريد الإبلاغ عنه."
        )

    elif data == "profile":
        record = await db.get_user(user_id)

        await query.edit_message_text(
            f"⭐ نقاطك: {record['points']}\n"
            f"🔍 عمليات البحث: {record['searches']}\n"
            f"💎 VIP: {'نعم' if record['is_vip'] else 'لا'}",
            reply_markup=back_keyboard()
        )

    elif data == "vip":
        await query.edit_message_text(
            "💎 <b>EMPEROR VIP</b>\n\n"
            "خدمات ومزايا إضافية قيد التجهيز.",
            parse_mode=ParseMode.HTML,
            reply_markup=back_keyboard()
        )

    elif data == "leaderboard":
        await query.edit_message_text(
            "🏆 لوحة المتصدرين قيد التجهيز.",
            reply_markup=back_keyboard()
        )

    elif data == "stats":
        async with db.pool.acquire() as conn:
            users = await conn.fetchval(
                "SELECT COUNT(*) FROM users"
            )
            records = await conn.fetchval(
                "SELECT COUNT(*) FROM phone_records"
            )
            reports = await conn.fetchval(
                "SELECT COUNT(*) FROM reports"
            )

        await query.edit_message_text(
            f"📊 <b>إحصائيات البوت</b>\n\n"
            f"👥 المستخدمون: {users}\n"
            f"📞 السجلات: {records}\n"
            f"🚨 البلاغات: {reports}",
            parse_mode=ParseMode.HTML,
            reply_markup=back_keyboard()
        )

    elif data == "help":
        await query.edit_message_text(
            "📖 استخدم /help لمعرفة الأوامر.",
            reply_markup=back_keyboard()
        )

    elif data == "admin":
        if user_id != ADMIN_ID:
            await query.edit_message_text("🚫 غير مسموح.")
            return

        await query.edit_message_text(
            "👑 لوحة الإمبراطور",
            reply_markup=admin_keyboard()
        )


async def handle_text(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    text = update.message.text.strip()

    record = await db.get_user(user.id)

    if not record or record["is_banned"]:
        return

    action = context.user_data.get("action")

    if not action:
        await update.message.reply_text(
            "استخدم /start لعرض القائمة."
        )
        return

    phone = analyze_phone(text)

    if not phone:
        await update.message.reply_text(
            "❌ الرقم غير صالح.\n"
            "استخدم الصيغة الدولية مثل +201000000000"
        )
        return

    context.user_data.pop("action", None)

    if action == "search":
        async with db.pool.acquire() as conn:
            result = await conn.fetchrow(
                """
                SELECT display_name, country, operator, category
                FROM phone_records
                WHERE phone = $1
                """,
                phone
            )

            await conn.execute(
                """
                UPDATE users
                SET searches = searches + 1
                WHERE user_id = $1
                """,
                user.id
            )

            await conn.execute(
                """
                INSERT INTO search_history(user_id, phone)
                VALUES($1, $2)
                """,
                user.id,
                phone
            )

        if result:
            await update.message.reply_text(
                f"📞 الرقم: <code>{phone}</code>\n"
                f"👤 الاسم المعروض: {result['display_name']}\n"
                f"🌍 الدولة: {result['country'] or 'غير محددة'}\n"
                f"📶 الشبكة: {result['operator'] or 'غير محددة'}\n"
                f"🏷️ التصنيف: {result['category']}",
                parse_mode=ParseMode.HTML
            )
        else:
            await update.message.reply_text(
                "ℹ️ الرقم غير موجود في قاعدة البيانات."
            )

    elif action == "register":
        await update.message.reply_text(
            "🔐 تسجيل الأرقام يحتاج إلى خطوة تحقق من ملكية الرقم.\n"
            "هذه الخطوة ستتم إضافتها قبل حفظ أي سجل."
        )

    elif action == "report":
        await update.message.reply_text(
            "🚨 اكتب سبب البلاغ باستخدام /help لمعرفة طريقة الإبلاغ.\n"
            "لن يتم تصنيف أي رقم كمحتال قبل مراجعة البلاغ."
        )


def get_handlers():
    return [
        CommandHandler("start", start),
        CommandHandler("help", help_command),
        CommandHandler("profile", profile),
        CallbackQueryHandler(handle_buttons),
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_text
        )
    ]
