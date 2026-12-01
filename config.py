
import os
from dotenv import load_dotenv

# تحميل متغيرات البيئة
load_dotenv()

# إعدادات البوت
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# إعدادات قاعدة البيانات
DATABASE_URL = os.getenv("DATABASE_URL", "")

# إعدادات الأدمن
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

# اسم البوت
BOT_NAME = "EMPEROR CALLER V4"

# حدود الاستخدام
MAX_SEARCH_PER_MINUTE = 10

# التحقق من الإعدادات
def validate_config():
    missing = []

    if not BOT_TOKEN:
        missing.append("BOT_TOKEN")

    if not DATABASE_URL:
        missing.append("DATABASE_URL")

    if not ADMIN_ID:
        missing.append("ADMIN_ID")

    if missing:
        raise RuntimeError(
            "Missing environment variables: "
            + ", ".join(missing)
        )
