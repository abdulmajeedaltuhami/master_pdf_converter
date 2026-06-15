"""
إعداد نظام التسجيل (Logging Configuration)
يستخدم Loguru مع Rich لتسجيل ملون وواضح

الكاتب: الأب الروحي ورفيق الدرب
"""

import sys
from pathlib import Path
from loguru import logger


def setup_logger():
    """
    إعداد وتكوين نظام التسجيل
    
    الميزات:
    - تسجيل في الملف للتفاصيل الكاملة
    - تسجيل في الشاشة مع ألوان وتنسيق غني
    - تجنب التكرار
    """
    
    # إزالة المعالج الافتراضي
    logger.remove()
    
    # إنشاء مجلد السجلات إذا لم يكن موجوداً
    log_dir = Path(__file__).parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)
    
    # مسار ملف السجل اليومي
    log_file = log_dir / "app_{time:YYYY-MM-DD}.log"
    
    # إضافة تسجيل للملف (مستوى DEBUG - شامل)
    logger.add(
        log_file,
        level="DEBUG",
        format=(
            "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
            "{level: <8} | "
            "{module}:{function}:{line} | "
            "{message}"
        ),
        rotation="1 day",  # تدوير يومي
        retention="7 days",  # الاحتفاظ لمدة 7 أيام
        compression="zip",  # ضغط الملفات القديمة
        encoding="utf-8",
        enqueue=True,  # استخدام قائمة انتظار للكتابة غير المتزامنة
    )
    
    # إضافة تسجيل للشاشة (مستوى INFO - ملخص واضح)
    logger.add(
        sys.stderr,
        level="INFO",
        format=(
            "<green>{time:HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{message}</cyan>"
        ),
        colorize=True,
    )
    
    logger.debug("تم تهيئة نظام التسجيل بنجاح")


# يمكن استدعاء هذه الدالة مباشرة عند استيراد الوحدة
# setup_logger()
