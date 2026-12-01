import flet as ft
import sqlite3
import sys
import io
try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
except Exception:
    pass
from datetime import datetime
import calendar
import os
import re
from pathlib import Path
from functools import partial
import json
try:
    import arabic_reshaper as _arabic_reshaper
    arabic_reshaper = _arabic_reshaper  # type: ignore[assignment]
    from bidi.algorithm import get_display
    HAS_BIDI = True
except ImportError:
    HAS_BIDI = False
    class arabic_reshaper:
        @staticmethod
        def reshape(t): return t
    def get_display(str_or_bytes, *a, **kw): return str_or_bytes
import time
import hashlib


# ==================== Platform Helpers ====================
import platform as _platform_module

def _is_mobile(page):
    """هل الجهاز موبايل (Android/iOS)؟"""
    try:
        return page.platform in (ft.PagePlatform.ANDROID, ft.PagePlatform.IOS)
    except Exception:
        return sys.platform == 'android'

def _get_font(page):
    """خط مناسب لكل منصة"""
    try:
        p = page.platform
        if p == ft.PagePlatform.ANDROID:  return "Roboto"
        if p == ft.PagePlatform.WINDOWS:  return "Segoe UI"
        if p == ft.PagePlatform.LINUX:    return "DejaVu Sans"
    except Exception:
        pass
    if sys.platform == 'win32':   return "Segoe UI"
    if sys.platform == 'linux':   return "DejaVu Sans"
    return "Arial"

def _card_width(page, mobile=300, desktop=420):
    """عرض البطاقة حسب حجم النافذة"""
    try:
        return mobile if (page.window.width or 400) < 600 else desktop
    except Exception:
        return mobile

# ==================== Language System ====================
TRANSLATIONS = {
    "ar": {
        # Login
        "app_title": "📦 نظام إدارة المبيعات والمخزون",

        "login_title": "🔐 تسجيل الدخول",
        "username": "👤 اسم المستخدم",
        "password": "🔒 كلمة المرور",
        "login_btn": "🔑 تسجيل الدخول",
        "login_success": "مرحباً",
        "login_error": "عذرا اسم المستخدم أو كلمة المرور غير صحيحة",
        "logout": "🚪 تسجيل الخروج",
        # Main Menu
        "welcome": "👋 مرحباً",
        "inventory_btn": "📦 المخزون",
        "add_item_btn": "➕ إضافة صنف",
        "debts_btn": "💰 الديون",
        "invoices_btn": "🧾 الفواتير",
        "reports_btn": "📊 التقارير",
        # Inventory
        "inventory_title": "📦 المخزون الحالي",
        "items_list": "📋 قائمة الأصناف",
        "refresh": "🔄 تحديث",
        "quick_search": "🔍 بحث سريع",
        "search_hint": "ابحث عن منتج...",
        "search_product": "ابحث عن منتج...",
        "search_product_label": "🔍 بحث عن منتج",
        "results_count": "📊 عدد النتائج:",
        "search_label": "البحث:",
        "no_items": "📭 لا توجد أصناف",
        "col_name": "📦 الاسم",
        "col_price": "💰 السعر",
        "col_qty": "📦 الكمية",
        "col_value": "💵 القيمة",
        "col_actions": "⚙️ الإجراءات",
        "add_qty": "➕ إضافة كمية",
        "withdraw_qty": "📤 سحب كمية",
        "edit_item": "✏️ تعديل الصنف",
        "delete_item": "🗑️ حذف الصنف",
        "qty_added": "تمت إضافة الكمية",
        "qty_withdrawn": "تم سحب الكمية",
        "item_edited": "تم تعديل الصنف بنجاح",
        "item_deleted": "تم حذف الصنف",
        "available_qty": "الكمية المتاحة:",
        "only": "فقط",
        "confirm_delete": "🗑️ تأكيد الحذف",
        "delete_confirm_text": "هل تريد حذف هذا الصنف؟",
        "delete_warning": "سيتم حذف جميع الحركات المرتبطة به.",
        "delete_btn": "🗑️ حذف",
        "cancel": "❌ إلغاء",
        "save": "💾 حفظ",
        "add": "➕ إضافة",
        "withdraw": "📤 سحب",
        "total_items": "📦 عدد الأصناف",
        "low_stock": "⚠️ مخزون منخفض",
        "total_value": "💰 القيمة الإجمالية",
        # Add Item
        "add_item_title": "➕ إضافة صنف جديد",
        "item_name": "📦 اسم الصنف",
        "price": "💰 السعر",
        "initial_qty": "📦 الكمية الأولية",
        "qty_hint": "اتركه فارغاً إذا كان 0",
        "add_continue": "➕ إضافة والمتابعة",
        "item_added": "تم إضافة الصنف بنجاح",
        "item_exists": "هذا الصنف موجود بالفعل",
        "enter_name": "أدخل اسم الصنف",
        "enter_valid_price": "أدخل سعراً صحيحاً",
        "price_positive": "السعر يجب أن يكون أكبر من صفر",
        "enter_valid_qty": "أدخل كمية صحيحة",
        "enter_valid_num": "أدخل رقماً صحيحاً",
        "enter_valid_nums": "أدخل أرقاماً صحيحة",
        "paidInvoice": "✅ فواتير مسددة",
        # Debts
        "debts_title": "💰 إدارة الديون",
        "add_debt": "➕ إضافة دين جديد",
        "customer_name": "👤 اسم العميل",
        "amount": "💰 المبلغ",
        "description": "📝 الوصف (اختياري)",
        "debt_added": "تم إضافة الدين بنجاح",
        "mark_paid": "تأكيد السداد",
        "paid_success": "تم تسجيل السداد بنجاح",
        "enter_customer": "أدخل اسم العميل",
        "enter_amount": "أدخل المبلغ",
        "amount_positive": "المبلغ يجب أن يكون أكبر من صفر",
        "no_debts": "لا توجد ديون",
        "total_debts": "إجمالي الديون:",
        "pending": "قيد الانتظار",
        "paid": "مدفوع",
        "paid_label": "✅ مدفوع",
        "unpaid_label": "⏳ غير مكتمل",
        "late_label": "⚠️ متأخر",
        "debt_phone": "📞 رقم الهاتف",
        "total_amount_label": "💰 المبلغ الكلي",
        "paid_amount_label": "✅ المبلغ المدفوع",
        "remaining_amount_label": "🔴 المبلغ المتبقي",
        "next_payment_date": "📅 تاريخ الدفع القادم",
        "debt_status": "📊 حالة الدين",
        "status_paid": "✅ مدفوع",
        "status_incomplete": "⏳ غير مكتمل",
        "status_late": "⚠️ متأخر",
        "debt_image": "📷 صورة الهوية/العميل",
        "upload_image": "📤 رفع صورة",
        "late_alert": "⚠️ تنبيه: هناك ديون متأخرة!",
        "enter_phone": "أدخل رقم الهاتف",
        "enter_next_date": "أدخل تاريخ الدفع (YYYY-MM-DD)",
        "debt_details": "تفاصيل الدين",
        # Invoices
        "invoices_title": "🧾 فاتورة جديدة",
        "new_invoice": "🧾 فاتورة جديدة",
        "invoice_history": "📋 سجل الفواتير",
        "customer": "👤 العميل",
        "phone": "📱 الهاتف",
        "add_item_to_inv": "➕ إضافة صنف للفاتورة",
        "select_item": "اختر صنفاً",
        "quantity": "الكمية",
        "subtotal": "المجموع الجزئي",
        "total": "الإجمالي",
        "discount": "الخصم %",
        "paid_amount": "المبلغ المدفوع",
        "remaining": "المتبقي",
        "save_invoice": "💾 حفظ الفاتورة",
        "invoice_saved": "تم حفظ الفاتورة بنجاح",
        "no_invoices": "لا توجد فواتير",
        # Reports
        "reports_title": "📊 التقارير",
        "daily_report": "📅 يومي",
        "monthly_report": "📆 شهري",
        "date_range": "📅 فترة زمنية",
        "generate_report": "📊 إنشاء تقرير",
        "total_sales": "💰 إجمالي المبيعات",
        "total_invoices": "🧾 عدد الفواتير",
        "SalesChart":"📊 المخطط البياني للمبيعات",
        "top10":"أعلى 10 أصناف مبيعاً",
        "TotalSales":"إجمالي المبيعات",
        "NumberOfItemsSold":"عدد الأصناف المباعة",
        "SalesDetails":"تفاصيل المبيعات:",
        # Common
        "back": "🔙 رجوع",
        "yes": "نعم",
        "no": "لا",
        "error_num": "أدخل رقماً صحيحاً",
        "name_exists": "هذا الاسم موجود بالفعل",
        "lang_ar": "🇩🇿 عربي",
        "lang_fr": "🇫🇷 Français",
        "lang_en": "🇬🇧 English",
        "searching_for": "جار البحث عن:",
        "add_qty_title": "➕ إضافة كمية",
        "withdraw_qty_title": "📤 سحب كمية",
        "edit_item_title": "✏️ تعديل الصنف",
        "price_zero": "السعر يجب أن يكون أكبر من صفر",
        "months_list": ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"],
        "search_btn": "🔍 بحث",
        "date_from": "📅 تاريخ البداية",
        "date_to": "📅 تاريخ النهاية",
        "month_label": "الشهر",
        "year_label": "السنة",

        # الفواتير 
        "notPayed":"🔄 فواتير غير مسددة",
        "totelNotPayed":"💰  إجمالي غير مدفوع",
        "restPayed" : 'المتبقي للدفع',
        'TotalPaid': "💰 إجمالي المدفوع",
       "PaidFull": "💰 مدفوع فعلياً",
       "Total": "الإجمالي",
        "Invoice":"فاتورة",
        "Remaning": "متبقية",
       "new_invoice": "➕ فاتورة جديدة",
       "UpDate": "🔄 تحديث",
       "ConfusedCustomer": "👤 اختر عميل",
       "NewCustomer": "👤 عميل جديد",
       "PhoneNumber": "📞 رقم هاتف ",
       "RedutionRate": "🏷️ نسبة التخفيض (%)",
       "ReductionOptional": "🏷️ التخفيض (اختياري)",
       "lookingForItem": "🔍 ابحث عن صنف...",
       "lookingFor": "🔍 ابحث عن صنف...",
       "ItemsAvailable": "📦 الأصناف المتاحة",
       "Price": "💰 السعر:",
       "Stock1": "📦 المخزون:",
        "CreateAnInvoice":"🧾 إنشاء الفاتورة",
        "confirm_report_delete": "🗑️ تأكيد الحذف من التقرير",
        "report_delete_text": "هل تريد حذف هذا العنصر من تقرير المبيعات؟",
        "delete_customer_title": "🗑️ حذف العميل",
        "pay_debt_title": "💰 سداد الدين",
        "debt_total": "📋 إجمالي الدين:",
        "remaining_short": "المتبقي",
        "discount_additional": "🏷️ خصم إضافي (%)",
        "discount_amount_label": "💰 مبلغ الخصم:",
        "amount_after_discount": "💰 المبلغ بعد الخصم:",
        "confirm_payment_btn": "✅ تأكيد الدفع",
        "pay_invoice_title": "💰 دفع الفاتورة",
        "confirm_discount_title": "⚠️ تأكيد التخفيض",
        "customer_asked_discount": "هل طلب الزبون التخفيض؟",
        "discount_pct_label": "نسبة التخفيض:",
        "discount_value_label": "قيمة التخفيض:",
        "confirm_yes": "✅ نعم، الزبون طلب التخفيض",
        "confirm_no": "❌ لا، إلغاء التخفيض",
        "create_new_invoice":("create_new_invoice"),
        "finalize": "✅ تأكيد",
        "delete_invoice_title": "🗑️ تأكيد حذف الفاتورة",
        "delete_invoice_text": "هل تريد حذف فاتورة #",
        "for_customer": "للعميل",
        "paid_partial": "مدفوع جزئي",
        "debt_paid_full": "✅ تم سداد الدين كاملاً —",
        "payment_registered": "✅ تم تسجيل دفعة",
        "remaining_after": "— المتبقي:",
        "chart_title": "المبيعات حسب الصنف",
        "chart_xlabel": "الصنف",
        "chart_ylabel": "القيمة",
        "sales_tooltip": "سداد الدين",
        "edit_debt_tooltip": "تعديل الدين",
        "delete_debt_tooltip": "حذف الدين",
        "delete_report_tooltip": "حذف من التقرير",
        "delete_customer_tooltip": "حذف العميل",
        "add_qty_tooltip": "إضافة كمية",
        "withdraw_qty_tooltip": "سحب كمية",
        "edit_item_tooltip": "تعديل الصنف",
        "delete_item_tooltip": "حذف الصنف",
        "enter_valid_amount": "⚠️ أدخل مبلغاً صحيحاً",
        "amount_too_large": "⚠️ المبلغ أكبر من المطلوب",
        "discount_confirmation": "يجب التأكد من موافقة الزبون قبل تطبيق التخفيض",
        "error_prefix": "⚠️ خطأ:",
        "invoice_paid_msg": "✅ تم دفع",
        "discount_applied": "💰 تم تطبيق تخفيض",
        "item_updated": "✅ تمت إضافة/تحديث الصنف",
        "remaining_label": "المتبقي:",
        "total_debt_label": "📋 إجمالي الدين:",
        "remaining_after_pay": "📊 سيبقى بعد الدفع:",
        "fully_paid_msg": "✅ الدين مسدد بالكامل",
        "debt_registered": "✅ تم تسجيل الدفعة",
        "debt_remaining": "— المتبقي:",
        "amount_field_label": "💰 المبلغ المدفوع",
        "amount_after_label": "💰 بعد الخصم",
        "invoice_id_label": "🧾 فاتورة #",
        "total_label": "💰 الإجمالي:",
        "remaining_label2": "💰 المتبقي:",
        "paidInvoice": "✅ فواتير مسددة",
        "add_update": "✅ تمت الإضافة/التحديث",
        "invoice_draft": "📝 فاتورة مبدئية",
        "invoice_final": "🔒 فاتورة نهائية",
        "discount_rate": "نسبة التخفيض",
        "discount_rate_pct": "نسبة التخفيض (%)",
        "discount_value": "قيمة التخفيض",
        "total_after_discount_label": "الإجمالي بعد التخفيض",
        "original_total_label": "💰 الإجمالي الأصلي",
        "invoice_status_label": "📊 حالة الفاتورة",

        # ── مستخدمون / حسابات ──
        "user_mgmt_title": "👥 إدارة المستخدمين",
        "add_user": "➕ إضافة مستخدم",
        "edit_user": "✏️ تعديل المستخدم",
        "delete_user": "🗑️ حذف المستخدم",
        "full_name_label": "👤 الاسم الكامل",
        "username_label": "🔑 اسم المستخدم",
        "password_label": "🔒 كلمة المرور",
        "new_password_label": "🔒 كلمة مرور جديدة (فارغ=بدون تغيير)",
        "role_label": "🎭 الدور",
        "role_admin": "🔴 مدير",
        "role_sales": "🟡 مدير مبيعات",
        "role_customer": "🔵 عميل",
        "account_active": "✅ حساب مفعّل",
        "confirm_delete_user": "هل تريد حذف المستخدم",
        "user_added": "✅ تم إضافة المستخدم",
        "user_updated": "✅ تم تحديث المستخدم",
        "user_deleted": "✅ تم حذف المستخدم",
        "username_exists": "⚠️ اسم المستخدم موجود مسبقاً",
        "fields_required": "⚠️ اسم المستخدم وكلمة المرور مطلوبان",
        # ── تسجيل / واجهة عميل ──
        "create_account": "📝 إنشاء حساب جديد",
        "register_link": "👤 إنشاء حساب | Register",
        "all_fields_required": "⚠️ يرجى ملء جميع الحقول",
        "passwords_mismatch": "⚠️ كلمتا المرور غير متطابقتين",
        "account_created": "✅ تم إنشاء الحساب بنجاح",
        "back_to_login": "🔙 العودة لتسجيل الدخول",
        "customer_account": "حساب العميل",
        "order_products": "🛒 طلب منتجات",
        "request_debt": "💳 طلب دين ",
        "my_invoices_btn": "🧾 فواتيري",
        "my_debts_btn": "💰 ديوني",
        "cart_title": "🛒 السلة",
        "cart_empty": "السلة فارغة",
        "cart_total": "💰 الإجمالي:",
        "submit_order": "📤 إرسال الطلب",
        "order_sent": "✅ تم إرسال طلبك — في انتظار المراجعة",
        "zero_qty_warn": "⚠️ أدخل كمية أكبر من صفر",
        "stock_warn": "⚠️ الكمية المتاحة فقط",
        "request_debt_title": "💳 طلب دين ",
        "debt_amount_label": "💰 المبلغ المطلوب",
        "debt_reason_label": "📝 سبب الطلب (اختياري)",
        "debt_sent": "✅ تم إرسال طلب الدين — في انتظار موافقة الإدارة",
        "available_label": "مخزون:",
        "sales_manager_label": "مدير المبيعات",
        "out_of_stock": "❌ نفذ",
        "in_stock": "✅ متوفر",
        "item_added_to_cart": "✅ تمت إضافة",
        "products_available_title": "🛒 المنتجات المتاحة",
        "col_product": "📦 المنتج",
        "col_status_header": "📊 الحالة",
        "invoice_finalized_label": "🔒 نهائي",
        "invoice_draft_label": "📝 مبدئي",
        "no_users": "لا يوجد مستخدمون",
        "role_dropdown_label": "🎭 الدور",
        "cannot_delete_invoice": "🔒 لا يمكن حذف فاتورة معتمدة أو مدفوعة",
        "cannot_edit_invoice": "🔒 لا يمكن تعديل فاتورة معتمدة أو مدفوعة",
        "enter_debt_details_hint": "أدخل تفاصيل طلب الدين",
        "default_debt_desc": "طلب دين من العميل",
        "edit_tooltip": "تعديل",
        "delete_tooltip": "حذف",
        "national_id_label": "🪪 رقم الهوية",
        "city_label": "🏙️ المدينة",
        "country_label": "🌍 الدولة",
        "address_label": "📍 العنوان",
        "backup_btn": "💾 نسخ احتياطي",
        "restore_btn": "📂 استعادة البيانات",
        "db_info_btn": "🗄️ معلومات قاعدة البيانات",
        "backup_success": "✅ تم حفظ النسخة الاحتياطية بنجاح",
        "backup_error": "⚠️ خطأ في إنشاء النسخة الاحتياطية",
        "restore_success": "✅ تم استعادة البيانات بنجاح — أعد تشغيل التطبيق",
        "restore_error": "⚠️ خطأ في استعادة البيانات",
        "restore_confirm": "⚠️ تأكيد الاستعادة",
        "restore_warning": "سيتم استبدال البيانات الحالية بالكامل بالنسخة الاحتياطية. هل أنت متأكد؟",
        "db_path_label": "📂 مسار قاعدة البيانات:",
        "db_size_label": "📦 حجم قاعدة البيانات:",
        "db_stats_title": "📊 إحصائيات البيانات",
        "stat_items": "📦 الأصناف",
        "stat_invoices": "🧾 الفواتير",
        "stat_debts": "💰 الديون",
        "stat_users": "👥 المستخدمون",
        "stat_customers": "👤 العملاء",
        "stat_transactions": "🔄 الحركات",
        "backup_title": "💾 النسخ الاحتياطي والاستعادة",
        "no_backup_file": "لا توجد نسخ احتياطية",
        "select_backup_file": "اختر نسخة احتياطية للاستعادة:",
        "backup_saved_at": "✅ تم الحفظ في:",
        "phone_label": "📞 رقم الهاتف",
        "email_label": "📧 البريد الإلكتروني (اختياري)",
        "account_type_label": "🎭 نوع الحساب",
        "created_at_label": "📅 تاريخ الإنشاء",
        "created_by_label": "👤 أُنشئ بواسطة:",
        "activity_log_title": "📋 سجل النشاطات",
        "admin_dashboard_btn": "🏠 لوحة المدير",
        "admin_dashboard_title": "🏠 لوحة التحكم",
        "new_users_title": "👥 المستخدمون الجدد",
        "recent_orders_title": "🧾 آخر الطلبات",
        "recent_activities_title": "📋 آخر النشاطات",
        "action_created": "أنشأ",
        "action_edited": "عدّل",
        "action_deleted": "حذف",
        "action_paid": "سدّد",
        "action_login": "سجّل دخول",
        "profile_title": "👤 الملف الشخصي",
        "user_profile_btn": "👤 ملفي الشخصي",
        "no_activity": "لا توجد نشاطات",
        "created_by_label2": "🧾 تم إنشاؤه بواسطة:",
        "total_users": "👥 المستخدمون",
        "today_invoices": "🧾 فواتير اليوم",
        "today_sales": "💰 مبيعات اليوم",

        # ── الأقسام ──
        "categories_title": "🗂️ الأقسام",
        "all_categories": "📦 الكل",
        "cat_electronics": "📱 معدات إلكترونية",
        "cat_fruits": "🍎 فواكه",
        "cat_clothes": "👕 ملابس",
        "cat_sandals": "👡 نعال رجالية",
        "cat_food": "🥫 مواد غذائية",
        "cat_other": "📦 أخرى",
        "category_label": "🗂️ القسم",
        "select_category": "اختر القسم",
        "add_category": "➕ إضافة قسم جديد",
        "category_name": "اسم القسم",
        "category_added": "✅ تم إضافة القسم",
        "category_exists": "⚠️ القسم موجود بالفعل",
        "enter_category_name": "أدخل اسم القسم",
        "items_in_category": "أصناف",
        "manage_categories": "⚙️ إدارة الأقسام",
        "no_category": "بدون قسم",
        "filter_by_category": "🗂️ تصفية حسب القسم",
        "category_name_ar": "🇩🇿 اسم القسم (عربي)",
        "category_name_fr": "🇫🇷 اسم القسم (فرنسي)",
        "category_name_en": "🇬🇧 اسم القسم (إنجليزي)",
        "enter_category_name_ar": "أدخل الاسم بالعربية",
        "enter_category_name_fr": "Entrez le nom en français",
        "enter_category_name_en": "Enter name in English",
        "multilang_hint": "💡 يمكنك ترك الفرنسية/الإنجليزية فارغة",
        "edit_category": "✏️ تعديل القسم",
        "delete_category": "🗑️ حذف القسم",
        "category_updated": "✅ تم تعديل القسم بنجاح",
        "category_deleted": "✅ تم حذف القسم بنجاح",
        "confirm_delete_category": "🗑️ تأكيد حذف القسم",
        "delete_category_warn": "سيتم إزالة هذا القسم من جميع الأصناف المرتبطة به.",
        "cannot_delete_default": "⚠️ لا يمكن حذف قسم افتراضي",
        # ── خدمة العملاء ──
        "customer_service_btn": "💬 خدمة العملاء",
        "customer_service_title": "💬 خدمة العملاء",
        "new_message": "✉️ رسالة جديدة",
        "send_message": "📤 إرسال",
        "reply": "↩️ رد",
        "message_placeholder": "اكتب رسالتك هنا...",
        "no_messages": "لا توجد رسائل",
        "unread_messages": "📩 رسائل غير مقروءة",
        "all_conversations": "💬 جميع المحادثات",
        "search_conversations": "🔍 بحث في المحادثات",
        "mark_read": "✅ تعليم كمقروء",
        "customer_order_status": "📦 حالة الطلب",
        "from_customer": "👤 من العميل",
        "from_admin": "🏢 من الإدارة",
        "conversation_history": "📋 سجل المحادثة",
        "msg_sent": "✅ تم إرسال الرسالة",
        # ── المساعد الذكي ──
        "ai_assistant_btn": "🤖 المساعد الذكي",
        "ai_assistant_title": "🤖 المساعد الذكي للمخزون",
        "ask_assistant": "اسأل عن أي منتج...",
        "assistant_greeting": "مرحباً! أنا المساعد الذكي. يمكنني مساعدتك في استفسارات المخزون.",
        "product_available": "المنتج متوفر حالياً",
        "product_unavailable": "المنتج غير متوفر حالياً وسيتم توفيره قريباً",
        "product_qty": "الكمية المتوفرة:",
        "product_price": "السعر:",
        "suggest_alternative": "هل تريد بديلاً؟",
        "no_alternative": "لا يوجد بديل متاح حالياً",
        # ── البحث المتقدم ──
        "advanced_search_btn": "🔍 بحث متقدم",
        "advanced_search_title": "🔍 البحث المتقدم",
        "search_by_customer": "👤 اسم العميل",
        "search_by_phone": "📞 رقم الهاتف",
        "search_by_invoice": "🧾 رقم الفاتورة",
        "search_by_product": "📦 اسم المنتج",
        "search_by_date_range": "📅 التاريخ",
        "search_results": "📊 نتائج البحث",
        "no_results": "لا توجد نتائج",
        "search_all": "🔍 بحث في الكل",
        "clear_search": "🗑️ مسح البحث",
        # ── PDF ──
        "download_pdf": "📄 تحميل PDF",
        "invoice_notes": "ملاحظات",
        "invoice_notes_placeholder": "أي ملاحظات إضافية على الفاتورة...",
        "company_name_setting": "اسم الشركة",
        "company_address_setting": "العنوان",
        "company_phone_setting": "الهاتف",
        "company_email_setting": "البريد الإلكتروني",
        "signature_label": "التوقيع والختم",
        "pdf_generated": "✅ تم إنشاء PDF بنجاح",
        "pdf_error": "⚠️ خطأ في إنشاء PDF",
        "pdf_saved_at": "✅ تم حفظ الـ PDF في:",
        # ── فلاتر الفواتير ──
        "filter_all": "الكل",
        "filter_draft": "مبدئية",
        "filter_final": "نهائية",
        "filter_paid": "مدفوعة",
        "filter_unpaid": "غير مدفوعة",
        "filter_by_date_btn": "حسب التاريخ",
        "tax_label": "الضريبة",
        "tax_percent": "نسبة الضريبة (%)",
        "total_with_tax": "الإجمالي مع الضريبة",
        # ── تقارير إضافية ──
        "weekly_report": "📅 أسبوعي",
        "quarterly_report": "📅 ربع سنوي",
        "semi_annual_report": "📅 نصف سنوي",
        "annual_report": "📅 سنوي",
        "week_label": "الأسبوع",
        "quarter_label": "الربع",
        "quarter_q1": "Q1 (يناير-مارس)",
        "quarter_q2": "Q2 (أبريل-يونيو)",
        "quarter_q3": "Q3 (يوليو-سبتمبر)",
        "quarter_q4": "Q4 (أكتوبر-ديسمبر)",
        "half_h1": "H1 (يناير-يونيو)",
        "half_h2": "H2 (يوليو-ديسمبر)",
        "export_pdf": "📄 تصدير PDF",
        "export_excel": "📊 تصدير Excel",
        "print_report": "🖨️ طباعة",
        "report_exported": "✅ تم تصدير التقرير",
        "report_export_error": "⚠️ خطأ في التصدير",
        # ── رسائل العميل ──
        "my_messages_btn": "💬 رسائلي",
        "send_msg_to_admin": "📤 إرسال رسالة للإدارة",
        "msg_from_admin": "🏢 رد الإدارة",
        "no_reply_yet": "لم يتم الرد بعد",
    },
    "fr": {
        # Login
        "app_title": "📦 Système de gestion des ventes et du stock",
        "login_title": "🔐 Connexion",
        "username": "👤 Nom d'utilisateur",
        "password": "🔒 Mot de passe",
        "login_btn": "🔑 Se connecter",
        "login_success": "Bienvenue",
        "login_error": "Nom d'utilisateur ou mot de passe incorrect",
        "logout": "🚪 Déconnexion",
        # Main Menu
        "welcome": "👋 Bonjour",
        "inventory_btn": "📦 Inventaire",
        "add_item_btn": "➕ Ajouter article",
        "debts_btn": "💰 Dettes",
        "invoices_btn": "🧾 Factures",
        "reports_btn": "📊 Rapports",
        # Inventory
        "inventory_title": "📦 Stock actuel",
        "items_list": "📋 Liste des articles",
        "refresh": "🔄 Actualiser",
        "quick_search": "🔍 Recherche rapide",
        "search_hint": "Rechercher un produit...",
        "search_product": "Rechercher un produit...",
        "search_product_label": "🔍 Rechercher un produit",
        "results_count": "📊 Résultats:",
        "search_label": "Recherche:",
        "no_items": "📭 Aucun article",
        "col_name": "📦 Nom",
        "col_price": "💰 Prix",
        "col_qty": "📦 Quantité",
        "col_value": "💵 Valeur",
        "col_actions": "⚙️ Actions",
        "add_qty": "➕ Ajouter quantité",
        "withdraw_qty": "📤 Retirer quantité",
        "edit_item": "✏️ Modifier article",
        "delete_item": "🗑️ Supprimer article",
        "qty_added": "Quantité ajoutée",
        "qty_withdrawn": "Quantité retirée",
        "item_edited": "Article modifié avec succès",
        "item_deleted": "Article supprimé",
        "available_qty": "Quantité disponible:",
        "only": "seulement",
        "confirm_delete": "🗑️ Confirmer la suppression",
        "delete_confirm_text": "Voulez-vous supprimer cet article?",
        "delete_warning": "Toutes les transactions associées seront supprimées.",
        "delete_btn": "🗑️ Supprimer",
        "cancel": "❌ Annuler",
        "save": "💾 Enregistrer",
        "add": "➕ Ajouter",
        "withdraw": "📤 Retirer",
        "total_items": "📦 Nombre d'articles",
        "low_stock": "⚠️ Stock faible",
        "total_value": "💰 Valeur totale",
        # Add Item
        "add_item_title": "➕ Ajouter nouvel article",
        "item_name": "📦 Nom de l'article",
        "price": "💰 Prix",
        "initial_qty": "📦 Quantité initiale",
        "qty_hint": "Laisser vide si 0",
        "add_continue": "➕ Ajouter et continuer",
        "item_added": "Article ajouté avec succès",
        "item_exists": "Cet article existe déjà",
        "enter_name": "Entrez le nom de l'article",
        "enter_valid_price": "Entrez un prix valide",
        "price_positive": "Le prix doit être supérieur à zéro",
        "enter_valid_qty": "Entrez une quantité valide",
        "enter_valid_num": "Entrez un nombre valide",
        "enter_valid_nums": "Entrez des nombres valides",

        # Debts
        "debts_title": "💰 Gestion des dettes",
        "add_debt": "➕ Ajouter une dette",
        "customer_name": "👤 Nom du client",
        "amount": "💰 Montant",
        "description": "📝 Description (optionnel)",
        "debt_added": "Dette ajoutée avec succès",
        "mark_paid": "Confirmer le paiement",
        "paid_success": "Paiement enregistré avec succès",
        "enter_customer": "Entrez le nom du client",
        "enter_amount": "Entrez le montant",
        "amount_positive": "Le montant doit être supérieur à zéro",
        "no_debts": "Aucune dette",
        "total_debts": "Total des dettes:",
        "pending": "En attente",
        "paid": "Payé",
        "paid_label": "✅ Payé",
        "unpaid_label": "⏳ Incomplet",
        "late_label": "⚠️ En retard",
        "debt_phone": "📞 Numéro de téléphone",
        "total_amount_label": "💰 Montant total",
        "paid_amount_label": "✅ Montant payé",
        "remaining_amount_label": "🔴 Montant restant",
        "next_payment_date": "📅 Date du prochain paiement",
        "debt_status": "📊 Statut de la dette",
        "status_paid": "✅ Payé",
        "status_incomplete": "⏳ Incomplet",
        "status_late": "⚠️ En retard",
        "debt_image": "📷 Photo d'identité/client",
        "upload_image": "📤 Télécharger une photo",
        "late_alert": "⚠️ Alerte: Des dettes sont en retard!",
        "enter_phone": "Entrez le numéro de téléphone",
        "enter_next_date": "Entrez la date (YYYY-MM-DD)",
        "debt_details": "Détails de la dette",
        # Invoices
        "invoices_title": "🧾 Nouvelle facture",
        "new_invoice": "🧾 Nouvelle facture",
        "invoice_history": "📋 Historique des factures",
        "customer": "👤 Client",
        "phone": "📱 Téléphone",
        "add_item_to_inv": "➕ Ajouter article à la facture",
        "select_item": "Choisir un article",
        "quantity": "Quantité",
        "subtotal": "Sous-total",
        "total": "Total",
        "discount": "Remise %",
        "paid_amount": "Montant payé",
        "remaining": "Reste",
        "save_invoice": "💾 Enregistrer facture",
        "invoice_saved": "Facture enregistrée avec succès",
        "no_invoices": "Aucune facture",
        # Reports
        "reports_title": "📊 Rapports",
        "daily_report": "📅 Quotidien",
        "monthly_report": "📆 Mensuel",
        "date_range": "📅 Période",
        "generate_report": "📊 Générer rapport",
        "total_sales": "💰 Total des ventes",
        "total_invoices": "🧾 Nombre de factures",
        "SalesChart":"📊 Graphique des ventes",
        "top10":"Top 10 des articles les plus vendus ",
        "TotalSales":" Ventes total",
        "NumberOfItemsSold":"Nombre d articles vendus ",
        "SalesDetails":"Details des Ventes",
        # Common
        "back": "🔙 Retour",
        "yes": "Oui",
        "no": "Non",
        "error_num": "Entrez un nombre valide",
        "name_exists": "Ce nom existe déjà",
        "lang_ar": "🇩🇿 AR",
        "lang_fr": "🇫🇷 FR",
        "lang_en": "🇬🇧 EN",
        "searching_for": "Recherche en cours:",
        "add_qty_title": "➕ Ajouter quantité",
        "withdraw_qty_title": "📤 Retirer quantité",
        "edit_item_title": "✏️ Modifier article",
        "price_zero": "Le prix doit être supérieur à zéro",
        "months_list": ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"],
        "search_btn": "🔍 Chercher",
        "date_from": "📅 Date début",
        "date_to": "📅 Date fin",
        "month_label": "Mois",
        "year_label": "Année",

         # الفواتير 
        "notPayed":"🔄 Factures impayées",
        "totelNotPayed":"💰 Total impayé",
        "restPayed" : 'Paiement restant',
       "paidInvoice" : "✅ Factures Payees",
        'TotalPaid': "💰 Total Payee",
        "PaidFull": "💰 Paye integralemant ",
        "Invoice":"Facture", 
        "Total": "total",
        "Remaning": "restant",
        "new_invoice": "➕ Nouvlle Facture",
        "UpDate": "🔄 Mise a jour",
        "ConfusedCustomer": "👤 Selectionnnez un client existant ",
        "NewCustomer": "👤 Nouveau client ",
        "PhoneNumber": "📞 Numero de telephone",
        "RedutionRate": "🏷️taux de redaction (%)",
        "ReductionOptional": "🏷️ Reduction (Facultatif)",
        "lookingForItem": "🔍 Cherch une classe...",
        "lookingFor": "🔍Cherch une classe...",
        "ItemsAvailable": "📦 Articles disponibls",
        "Price": "💰 Prix:",
        "Stock1": "📦 Stock:",
         "CreateAnInvoice":"🧾 Créer une facture",
        "confirm_report_delete": "🗑️ Confirmer la suppression",
        "report_delete_text": "Voulez-vous supprimer cet élément du rapport des ventes?",
        "delete_customer_title": "🗑️ Supprimer le client",
        "pay_debt_title": "💰 Payer la dette",
        "debt_total": "📋 Total de la dette:",
        "remaining_short": "Restant",
        "discount_additional": "🏷️ Remise supplémentaire (%)",
        "discount_amount_label": "💰 Montant de la remise:",
        "amount_after_discount": "💰 Montant après remise:",
        "confirm_payment_btn": "✅ Confirmer le paiement",
        "pay_invoice_title": "💰 Payer la facture",
        "confirm_discount_title": "⚠️ Confirmer la remise",
        "customer_asked_discount": "Le client a-t-il demandé la remise?",
        "discount_pct_label": "Taux de remise:",
        "discount_value_label": "Valeur de la remise:",
        "confirm_yes": "✅ Oui, appliquer la remise",
        "confirm_no": "❌ Non, annuler la remise",
        "create_new_invoice": "➕ Créer nouvelle facture",
        "finalize": "✅ Confirmer",
        "delete_invoice_title": "🗑️ Supprimer la facture",
        "delete_invoice_text": "Voulez-vous supprimer la facture",
        "for_customer": "pour le client",
        "paid_partial": "Payé partiel",
        "debt_paid_full": "✅ Dette soldée pour",
        "payment_registered": "✅ Paiement de",
        "remaining_after": "- Restant:",
        "chart_title": "Ventes par article",
        "chart_xlabel": "Article",
        "chart_ylabel": "Valeur",
        "sales_tooltip": "Payer le dette",
        "edit_debt_tooltip": "Modifier la dette",
        "delete_debt_tooltip": "Supprimer la dette",
        "delete_report_tooltip": "Supprimer du rapport",
        "delete_customer_tooltip": "Supprimer le client",
        "add_qty_tooltip": "Ajouter quantité",
        "withdraw_qty_tooltip": "Retirer quantité",
        "edit_item_tooltip": "Modifier article",
        "delete_item_tooltip": "Supprimer article",
        "enter_valid_amount": "⚠️ Entrez un montant valide",
        "amount_too_large": "⚠️ Montant supérieur au requis",
        "discount_confirmation": "Assurez-vous d'avoir l'accord du client avant d'appliquer la remise",
        "error_prefix": "⚠️ Erreur:",
        "invoice_paid_msg": "✅ Paiement de",
        "discount_applied": "💰 Remise de",
        "item_updated": "✅ Article ajouté/mis à jour",
        "remaining_label": "Restant:",
        "total_debt_label": "📋 Total de la dette:",
        "remaining_after_pay": "📊 Restera après paiement:",
        "fully_paid_msg": "✅ Dette entièrement soldée",
        "debt_registered": "✅ Paiement enregistré",
        "debt_remaining": "- Restant:",
        "amount_field_label": "💰 Montant payé",
        "amount_after_label": "💰 Après remise",
        "invoice_id_label": "🧾 Facture #",
        "total_label": "💰 Total:",
        "remaining_label2": "💰 Restant:",
        "paidInvoice": "✅ Factures Payées",
        "add_update": "✅ Mise à jour réussie",
        "invoice_draft": "📝 Facture provisoire",
        "invoice_final": "🔒 Facture finale",
        "discount_rate": "Taux de remise",
        "discount_rate_pct": "Taux de remise (%)",
        "discount_value": "Valeur de la remise",
        "total_after_discount_label": "Total après remise",
        "original_total_label": "💰 Total original",
        "invoice_status_label": "📊 Statut de la facture",

        # ── Utilisateurs / Comptes ──
        "user_mgmt_title": "👥 Gestion des utilisateurs",
        "add_user": "➕ Ajouter utilisateur",
        "edit_user": "✏️ Modifier utilisateur",
        "delete_user": "🗑️ Supprimer utilisateur",
        "full_name_label": "👤 Nom complet",
        "username_label": "🔑 Nom d'utilisateur",
        "password_label": "🔒 Mot de passe",
        "new_password_label": "🔒 Nouveau mot de passe (vide=inchangé)",
        "role_label": "🎭 Rôle",
        "role_admin": "🔴 Administrateur",
        "role_sales": "🟡 Responsable des ventes",
        "role_customer": "🔵 Client",
        "account_active": "✅ Compte actif",
        "confirm_delete_user": "Voulez-vous supprimer l'utilisateur",
        "user_added": "✅ Utilisateur ajouté",
        "user_updated": "✅ Utilisateur mis à jour",
        "user_deleted": "✅ Utilisateur supprimé",
        "username_exists": "⚠️ Ce nom d'utilisateur existe déjà",
        "fields_required": "⚠️ Nom d'utilisateur et mot de passe requis",
        # ── Inscription / Interface client ──
        "create_account": "📝 Créer un compte",
        "register_link": "👤 Créer un compte | Register",
        "all_fields_required": "⚠️ Veuillez remplir tous les champs",
        "passwords_mismatch": "⚠️ Les mots de passe ne correspondent pas",
        "account_created": "✅ Compte créé avec succès",
        "back_to_login": "🔙 Retour à la connexion",
        "customer_account": "Compte client",
        "order_products": "🛒 Commander des produits",
        "request_debt": "💳 Demande de crédit",
        "my_invoices_btn": "🧾 Mes factures",
        "my_debts_btn": "💰 Mes dettes",
        "cart_title": "🛒 Panier",
        "cart_empty": "Panier vide",
        "cart_total": "💰 Total:",
        "submit_order": "📤 Envoyer la commande",
        "order_sent": "✅ Commande envoyée — en attente de validation",
        "zero_qty_warn": "⚠️ Entrez une quantité supérieure à zéro",
        "stock_warn": "⚠️ Stock disponible seulement",
        "request_debt_title": "💳 Demande de crédit",
        "debt_amount_label": "💰 Montant demandé",
        "debt_reason_label": "📝 Motif (optionnel)",
        "debt_sent": "✅ Demande de crédit envoyée — en attente d'approbation",
        "available_label": "Stock:",
        "sales_manager_label": "Responsable des ventes",
        "out_of_stock": "❌ Épuisé",
        "in_stock": "✅ Disponible",
        "item_added_to_cart": "✅ Ajouté :",
        "products_available_title": "🛒 Produits disponibles",
        "col_product": "📦 Produit",
        "col_status_header": "📊 Statut",
        "invoice_finalized_label": "🔒 Finalisé",
        "invoice_draft_label": "📝 Brouillon",
        "no_users": "Aucun utilisateur",
        "role_dropdown_label": "🎭 Rôle",
        "cannot_delete_invoice": "🔒 Impossible de supprimer une facture confirmée ou payée",
        "cannot_edit_invoice": "🔒 Impossible de modifier une facture confirmée ou payée",
        "enter_debt_details_hint": "Entrez les détails de la demande",
        "default_debt_desc": "Demande de crédit client",
        "edit_tooltip": "Modifier",
        "delete_tooltip": "Supprimer",
        "national_id_label": "🪪 N° d'identité",
        "city_label": "🏙️ Ville",
        "country_label": "🌍 Pays",
        "address_label": "📍 Adresse",
        "backup_btn": "💾 Sauvegarde",
        "restore_btn": "📂 Restaurer",
        "db_info_btn": "🗄️ Infos base de données",
        "backup_success": "✅ Sauvegarde créée avec succès",
        "backup_error": "⚠️ Erreur lors de la sauvegarde",
        "restore_success": "✅ Données restaurées — redémarrez l'application",
        "restore_error": "⚠️ Erreur lors de la restauration",
        "restore_confirm": "⚠️ Confirmer la restauration",
        "restore_warning": "Les données actuelles seront remplacées. Confirmer?",
        "db_path_label": "📂 Chemin de la base:",
        "db_size_label": "📦 Taille de la base:",
        "db_stats_title": "📊 Statistiques des données",
        "stat_items": "📦 Articles",
        "stat_invoices": "🧾 Factures",
        "stat_debts": "💰 Dettes",
        "stat_users": "👥 Utilisateurs",
        "stat_customers": "👤 Clients",
        "stat_transactions": "🔄 Transactions",
        "backup_title": "💾 Sauvegarde et Restauration",
        "no_backup_file": "Aucune sauvegarde trouvée",
        "select_backup_file": "Choisir une sauvegarde à restaurer:",
        "backup_saved_at": "✅ Enregistré dans:",
        "phone_label": "📞 Numéro de téléphone",
        "email_label": "📧 Email (optionnel)",
        "account_type_label": "🎭 Type de compte",
        "created_at_label": "📅 Date de création",
        "created_by_label": "👤 Créé par:",
        "activity_log_title": "📋 Journal d'activités",
        "admin_dashboard_btn": "🏠 Tableau de bord",
        "admin_dashboard_title": "🏠 Tableau de bord admin",
        "new_users_title": "👥 Nouveaux utilisateurs",
        "recent_orders_title": "🧾 Dernières commandes",
        "recent_activities_title": "📋 Dernières activités",
        "action_created": "a créé",
        "action_edited": "a modifié",
        "action_deleted": "a supprimé",
        "action_paid": "a payé",
        "action_login": "s'est connecté",
        "profile_title": "👤 Mon profil",
        "user_profile_btn": "👤 Mon profil",
        "no_activity": "Aucune activité",
        "created_by_label2": "🧾 Créé par:",
        "total_users": "👥 Utilisateurs",
        "today_invoices": "🧾 Factures du jour",
        "today_sales": "💰 Ventes du jour",

        # ── Catégories ──
        "categories_title": "🗂️ Catégories",
        "all_categories": "📦 Tout",
        "cat_electronics": "📱 Électronique",
        "cat_fruits": "🍎 Fruits",
        "cat_clothes": "👕 Vêtements",
        "cat_sandals": "👡 Sandales hommes",
        "cat_food": "🥫 Alimentation",
        "cat_other": "📦 Autres",
        "category_label": "🗂️ Catégorie",
        "select_category": "Choisir une catégorie",
        "add_category": "➕ Ajouter une catégorie",
        "category_name": "Nom de la catégorie",
        "category_added": "✅ Catégorie ajoutée",
        "category_exists": "⚠️ Catégorie déjà existante",
        "enter_category_name": "Entrez le nom de la catégorie",
        "items_in_category": "articles",
        "manage_categories": "⚙️ Gérer les catégories",
        "no_category": "Sans catégorie",
        "filter_by_category": "🗂️ Filtrer par catégorie",
        "category_name_ar": "🇩🇿 Nom (Arabe)",
        "category_name_fr": "🇫🇷 Nom (Français)",
        "category_name_en": "🇬🇧 Nom (Anglais)",
        "enter_category_name_ar": "أدخل الاسم بالعربية",
        "enter_category_name_fr": "Entrez le nom en français",
        "enter_category_name_en": "Enter name in English",
        "multilang_hint": "💡 Vous pouvez laisser vide le FR/EN",
        "edit_category": "✏️ Modifier catégorie",
        "delete_category": "🗑️ Supprimer catégorie",
        "category_updated": "✅ Catégorie modifiée avec succès",
        "category_deleted": "✅ Catégorie supprimée avec succès",
        "confirm_delete_category": "🗑️ Confirmer la suppression",
        "delete_category_warn": "Cette catégorie sera retirée de tous les articles associés.",
        "cannot_delete_default": "⚠️ Impossible de supprimer une catégorie par défaut",
        # ── Service Client ──
        "customer_service_btn": "💬 Service Client",
        "customer_service_title": "💬 Service Client",
        "new_message": "✉️ Nouveau message",
        "send_message": "📤 Envoyer",
        "reply": "↩️ Répondre",
        "message_placeholder": "Écrivez votre message ici...",
        "no_messages": "Aucun message",
        "unread_messages": "📩 Messages non lus",
        "all_conversations": "💬 Toutes les conversations",
        "search_conversations": "🔍 Rechercher dans les conversations",
        "mark_read": "✅ Marquer comme lu",
        "customer_order_status": "📦 Statut de la commande",
        "from_customer": "👤 Du client",
        "from_admin": "🏢 De l\'administration",
        "conversation_history": "📋 Historique de la conversation",
        "msg_sent": "✅ Message envoyé",
        # ── Assistant IA ──
        "ai_assistant_btn": "🤖 Assistant IA",
        "ai_assistant_title": "🤖 Assistant IA du stock",
        "ask_assistant": "Posez une question sur un produit...",
        "assistant_greeting": "Bonjour! Je suis l\'assistant IA. Je peux vous aider avec les stocks.",
        "product_available": "Le produit est disponible",
        "product_unavailable": "Le produit n\'est pas disponible actuellement",
        "product_qty": "Quantité disponible:",
        "product_price": "Prix:",
        "suggest_alternative": "Voulez-vous une alternative?",
        "no_alternative": "Aucune alternative disponible",
        # ── Recherche avancée ──
        "advanced_search_btn": "🔍 Recherche avancée",
        "advanced_search_title": "🔍 Recherche avancée",
        "search_by_customer": "👤 Nom du client",
        "search_by_phone": "📞 Numéro de téléphone",
        "search_by_invoice": "🧾 Numéro de facture",
        "search_by_product": "📦 Nom du produit",
        "search_by_date_range": "📅 Date",
        "search_results": "📊 Résultats",
        "no_results": "Aucun résultat trouvé",
        "search_all": "🔍 Tout rechercher",
        "clear_search": "🗑️ Effacer la recherche",
        # ── PDF ──
        "download_pdf": "📄 Télécharger PDF",
        "invoice_notes": "Notes",
        "invoice_notes_placeholder": "Notes supplémentaires sur la facture...",
        "company_name_setting": "Nom de l\'entreprise",
        "company_address_setting": "Adresse",
        "company_phone_setting": "Téléphone",
        "company_email_setting": "Email",
        "signature_label": "Signature et cachet",
        "pdf_generated": "✅ PDF créé avec succès",
        "pdf_error": "⚠️ Erreur lors de la création du PDF",
        "pdf_saved_at": "✅ PDF enregistré dans:",
        # ── Filtres Factures ──
        "filter_all": "Tout",
        "filter_draft": "Provisoire",
        "filter_final": "Finale",
        "filter_paid": "Payée",
        "filter_unpaid": "Impayée",
        "filter_by_date_btn": "Par date",
        "tax_label": "Taxe",
        "tax_percent": "Taux de taxe (%)",
        "total_with_tax": "Total avec taxe",

    },
    "en": {
        # Login
        "app_title": "📦 Sales and Inventory Management System",
        "login_title": "🔐 Login",
        "username": "👤 Username",
        "password": "🔒 Password",
        "login_btn": "🔑 Login",
        "login_success": "Welcome",
        "login_error": "Incorrect username or password",
        "logout": "🚪 Logout",
       
        # Main Menu
        "welcome": "👋 Hello",
        "inventory_btn": "📦 Inventory",
        "add_item_btn": "➕ Add Item",
        "debts_btn": "💰 Debts",
        "invoices_btn": "🧾 Invoices",
        "reports_btn": "📊 Reports",
        # Inventory
        "inventory_title": "📦 Current Inventory",
        "items_list": "📋 Items List",
        "refresh": "🔄 Refresh",
        "quick_search": "🔍 Quick Search",
        "search_hint": "Search product...",
        "search_product": "Search product...",
        "search_product_label": "🔍 Search Product",
        "results_count": "📊 Results:",
        "search_label": "Search:",
        "no_items": "📭 No items found",
        "col_name": "📦 Name",
        "col_price": "💰 Price",
        "col_qty": "📦 Quantity",
        "col_value": "💵 Value",
        "col_actions": "⚙️ Actions",
        "add_qty": "➕ Add quantity",
        "withdraw_qty": "📤 Withdraw quantity",
        "edit_item": "✏️ Edit item",
        "delete_item": "🗑️ Delete item",
        "qty_added": "Quantity added",
        "qty_withdrawn": "Quantity withdrawn",
        "item_edited": "Item edited successfully",
        "item_deleted": "Item deleted",
        "available_qty": "Available quantity:",
        "only": "only",
        "confirm_delete": "🗑️ Confirm Delete",
        "delete_confirm_text": "Do you want to delete this item?",
        "delete_warning": "All associated transactions will be deleted.",
        "delete_btn": "🗑️ Delete",
        "cancel": "❌ Cancel",
        "save": "💾 Save",
        "add": "➕ Add",
        "withdraw": "📤 Withdraw",
        "total_items": "📦 Total Items",
        "low_stock": "⚠️ Low Stock",
        "total_value": "💰 Total Value",
        # Add Item
        "add_item_title": "➕ Add New Item",
        "item_name": "📦 Item Name",
        "price": "💰 Price",
        "initial_qty": "📦 Initial Quantity",
        "qty_hint": "Leave empty if 0",
        "add_continue": "➕ Add and Continue",
        "item_added": "Item added successfully",
        "item_exists": "This item already exists",
        "enter_name": "Enter item name",
        "enter_valid_price": "Enter a valid price",
        "price_positive": "Price must be greater than zero",
        "enter_valid_qty": "Enter a valid quantity",
        "enter_valid_num": "Enter a valid number",
        "enter_valid_nums": "Enter valid numbers",
        # Debts
        "debts_title": "💰 Debt Management",
        "add_debt": "➕ Add New Debt",
        "customer_name": "👤 Customer Name",
        "amount": "💰 Amount",
        "description": "📝 Description (optional)",
        "debt_added": "Debt added successfully",
        "mark_paid": "Confirm Payment",
        "paid_success": "Payment recorded successfully",
        "enter_customer": "Enter customer name",
        "enter_amount": "Enter amount",
        "amount_positive": "Amount must be greater than zero",
        "no_debts": "No debts found",
        "total_debts": "Total debts:",
        "pending": "Pending",
        "paid": "Paid",
        "paid_label": "✅ Paid",
        "unpaid_label": "⏳ Incomplete",
        "late_label": "⚠️ Late",
        "debt_phone": "📞 Phone Number",
        "total_amount_label": "💰 Total Amount",
        "paid_amount_label": "✅ Amount Paid",
        "remaining_amount_label": "🔴 Remaining Amount",
        "next_payment_date": "📅 Next Payment Date",
        "debt_status": "📊 Debt Status",
        "status_paid": "✅ Paid",
        "status_incomplete": "⏳ Incomplete",
        "status_late": "⚠️ Late",
        "debt_image": "📷 ID/Customer Photo",
        "upload_image": "📤 Upload Photo",
        "late_alert": "⚠️ Alert: Some debts are overdue!",
        "enter_phone": "Enter phone number",
        "enter_next_date": "Enter date (YYYY-MM-DD)",
        "debt_details": "Debt Details",
        # Invoices
        "invoices_title": "🧾 New Invoice",
        "new_invoice": "🧾 New Invoice",
        "invoice_history": "📋 Invoice History",
        "customer": "👤 Customer",
        "phone": "📱 Phone",
        "add_item_to_inv": "➕ Add Item to Invoice",
        "select_item": "Select an item",
        "quantity": "Quantity",
        "subtotal": "Subtotal",
        "total": "Total",
        "discount": "Discount %",
        "paid_amount": "Paid Amount",
        "remaining": "Remaining",
        "save_invoice": "💾 Save Invoice",
        "invoice_saved": "Invoice saved successfully",
        "no_invoices": "No invoices found",
        "paidInvoice": "✅ Paid bills",
        # Reports
        "reports_title": "📊 Reports",
        "daily_report": "📅 Daily",
        "monthly_report": "📆 Monthly",
        "date_range": "📅 Date Range",
        "generate_report": "📊 Generate Report",
        "total_sales": "💰 Total Sales",
        "total_invoices": "🧾 Total Invoices",
        "SalesChart":"📊 Sales chart ",
        "top10":" Top 10 best-selling items ",
        "TotalSales":"Total sales ",
        "NumberOfItemsSold":"Number of items sold ",
        "SalesDetails":"Sales details",
        # Common
        "back": "🔙 Back",
        "yes": "Yes",
        "no": "No",
        "error_num": "Enter a valid number",
        "name_exists": "This name already exists",
        "lang_ar": "🇩🇿 AR",
        "lang_fr": "🇫🇷 FR",
        "lang_en": "🇬🇧 EN",
        "searching_for": "Searching for:",
        "add_qty_title": "➕ Add Quantity",
        "withdraw_qty_title": "📤 Withdraw Quantity",
        "edit_item_title": "✏️ Edit Item",
        "price_zero": "Price must be greater than zero",
        "months_list": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
        "search_btn": "🔍 Search",
        "date_from": "📅 Start Date",
        "date_to": "📅 End Date",
        "month_label": "Month",
        "year_label": "Year",
          # الفواتير 
        "notPayed":"🔄 Unpaid bills",
        "totelNotPayed":"💰 Unpaid total",
        "restPayed" : 'Remaining payment',
       'TotalPaid': "💰 Total Payee",
        "PaidFull": "💰 Paid in full ",
       "Invoice":"Invoice", 
       "Total": "total",
      "Remaning": "remaning",
      "new_invoice": "➕ New Invoice",
      "UpDate": "🔄 update",
      "ConfusedCustomer": "👤 select existing customr",
      "NewCustomer": "👤  New customer",
      "PhoneNumber": "📞 phone number",
      "RedutionRate": "🏷️ Reduction rate (%)",
      "ReductionOptional": "🏷️ Reduction (Optional)",
      "lookingForItem": "🔍 Looking for classe...",
     "lookingFor": "🔍 Looking for classe...",
     "ItemsAvailable": "📦 Items available",
     "Price": "💰 Price:",
     "Stock1": "📦 Stock:",
      "CreateAnInvoice":"🧾 Create an invoice",
        "confirm_report_delete": "🗑️ Confirm Delete",
        "report_delete_text": "Do you want to delete this item from the sales report?",
        "delete_customer_title": "🗑️ Delete Customer",
        "pay_debt_title": "💰 Pay Debt",
        "debt_total": "📋 Total debt:",
        "remaining_short": "Remaining",
        "discount_additional": "🏷️ Additional discount (%)",
        "discount_amount_label": "💰 Discount amount:",
        "amount_after_discount": "💰 Amount after discount:",
        "confirm_payment_btn": "✅ Confirm Payment",
        "pay_invoice_title": "💰 Pay Invoice",
        "confirm_discount_title": "⚠️ Confirm Discount",
        "customer_asked_discount": "Did the customer ask for a discount?",
        "discount_pct_label": "Discount rate:",
        "discount_value_label": "Discount value:",
        "confirm_yes": "✅ Yes, apply discount",
        "confirm_no": "❌ No, cancel discount",
        "create_new_invoice": "➕ Create New Invoice",
        "finalize": "✅ Confirm",
        "delete_invoice_title": "🗑️ Delete Invoice",
        "delete_invoice_text": "Do you want to delete invoice",
        "for_customer": "for customer",
        "paid_partial": "Partially paid",
        "debt_paid_full": "✅ Debt fully paid for",
        "payment_registered": "✅ Payment of",
        "remaining_after": "- Remaining:",
        "chart_title": "Sales by Item",
        "chart_xlabel": "Item",
        "chart_ylabel": "Value",
        "sales_tooltip": "Pay debt",
        "edit_debt_tooltip": "Edit debt",
        "delete_debt_tooltip": "Delete debt",
        "delete_report_tooltip": "Delete from report",
        "delete_customer_tooltip": "Delete customer",
        "add_qty_tooltip": "Add quantity",
        "withdraw_qty_tooltip": "Withdraw quantity",
        "edit_item_tooltip": "Edit item",
        "delete_item_tooltip": "Delete item",
        "enter_valid_amount": "⚠️ Enter a valid amount",
        "amount_too_large": "⚠️ Amount exceeds required",
        "discount_confirmation": "Make sure customer agreed to discount before applying",
        "error_prefix": "⚠️ Error:",
        "invoice_paid_msg": "✅ Payment of",
        "discount_applied": "💰 Discount of",
        "item_updated": "✅ Item added/updated",
        "remaining_label": "Remaining:",
        "total_debt_label": "📋 Total debt:",
        "remaining_after_pay": "📊 Will remain after payment:",
        "fully_paid_msg": "✅ Debt fully paid",
        "debt_registered": "✅ Payment registered",
        "debt_remaining": "- Remaining:",
        "amount_field_label": "💰 Amount paid",
        "amount_after_label": "💰 After discount",
        "invoice_id_label": "🧾 Invoice #",
        "total_label": "💰 Total:",
        "remaining_label2": "💰 Remaining:",
        "paidInvoice": "✅ Paid Invoices",
        "add_update": "✅ Updated successfully",
        "invoice_draft": "📝 Draft Invoice",
        "invoice_final": "🔒 Invoice",
        "discount_rate": "Discount Rate",
        "discount_rate_pct": "Discount Rate (%)",
        "discount_value": "Discount Value",
        "total_after_discount_label": "Total After Discount",
        "original_total_label": "💰 Original Total",
        "invoice_status_label": "📊 Invoice Status",

        # ── Users / Accounts ──
        "user_mgmt_title": "👥 User Management",
        "add_user": "➕ Add User",
        "edit_user": "✏️ Edit User",
        "delete_user": "🗑️ Delete User",
        "full_name_label": "👤 Full Name",
        "username_label": "🔑 Username",
        "password_label": "🔒 Password",
        "new_password_label": "🔒 New Password (leave blank to keep)",
        "role_label": "🎭 Role",
        "role_admin": "🔴 Admin",
        "role_sales": "🟡 Sales Manager",
        "role_customer": "🔵 Customer",
        "account_active": "✅ Account Active",
        "confirm_delete_user": "Do you want to delete user",
        "user_added": "✅ User added",
        "user_updated": "✅ User updated",
        "user_deleted": "✅ User deleted",
        "username_exists": "⚠️ Username already exists",
        "fields_required": "⚠️ Username and password are required",
        # ── Register / Customer Interface ──
        "create_account": "📝 Create Account",
        "register_link": "👤 Create Account | Register",
        "all_fields_required": "⚠️ Please fill all fields",
        "passwords_mismatch": "⚠️ Passwords do not match",
        "account_created": "✅ Account created successfully",
        "back_to_login": "🔙 Back to Login",
        "customer_account": "Customer Account",
        "order_products": "🛒 Order Products",
        "request_debt": "💳 Request Credit",
        "my_invoices_btn": "🧾 My Invoices",
        "my_debts_btn": "💰 My Debts",
        "cart_title": "🛒 Cart",
        "cart_empty": "Cart is empty",
        "cart_total": "💰 Total:",
        "submit_order": "📤 Submit Order",
        "order_sent": "✅ Order submitted — awaiting review",
        "zero_qty_warn": "⚠️ Enter a quantity greater than zero",
        "stock_warn": "⚠️ Available stock only",
        "request_debt_title": "💳 Request Credit",
        "debt_amount_label": "💰 Amount Requested",
        "debt_reason_label": "📝 Reason (optional)",
        "debt_sent": "✅ Credit request sent — awaiting approval",
        "available_label": "Stock:",
        "sales_manager_label": "Sales Manager",
        "out_of_stock": "❌ Out of stock",
        "in_stock": "✅ Available",
        "item_added_to_cart": "✅ Added:",
        "products_available_title": "🛒 Available Products",
        "col_product": "📦 Product",
        "col_status_header": "📊 Status",
        "invoice_finalized_label": "🔒 Finalized",
        "invoice_draft_label": "📝 Draft",
        "no_users": "No users",
        "role_dropdown_label": "🎭 Role",
        "cannot_delete_invoice": "🔒 Cannot delete a confirmed or paid invoice",
        "cannot_edit_invoice": "🔒 Cannot edit a confirmed or paid invoice",
        "enter_debt_details_hint": "Enter debt request details",
        "default_debt_desc": "Customer credit request",
        "edit_tooltip": "Edit",
        "delete_tooltip": "Delete",
        "national_id_label": "🪪 National ID",
        "city_label": "🏙️ City",
        "country_label": "🌍 Country",
        "address_label": "📍 Address",
        "backup_btn": "💾 Backup",
        "restore_btn": "📂 Restore Data",
        "db_info_btn": "🗄️ Database Info",
        "backup_success": "✅ Backup created successfully",
        "backup_error": "⚠️ Error creating backup",
        "restore_success": "✅ Data restored — please restart the app",
        "restore_error": "⚠️ Error restoring data",
        "restore_confirm": "⚠️ Confirm Restore",
        "restore_warning": "All current data will be replaced by the backup. Are you sure?",
        "db_path_label": "📂 Database path:",
        "db_size_label": "📦 Database size:",
        "db_stats_title": "📊 Data Statistics",
        "stat_items": "📦 Items",
        "stat_invoices": "🧾 Invoices",
        "stat_debts": "💰 Debts",
        "stat_users": "👥 Users",
        "stat_customers": "👤 Customers",
        "stat_transactions": "🔄 Transactions",
        "backup_title": "💾 Backup & Restore",
        "no_backup_file": "No backups found",
        "select_backup_file": "Select a backup to restore:",
        "backup_saved_at": "✅ Saved at:",
        "phone_label": "📞 Phone Number",
        "email_label": "📧 Email (optional)",
        "account_type_label": "🎭 Account Type",
        "created_at_label": "📅 Created At",
        "created_by_label": "👤 Created by:",
        "activity_log_title": "📋 Activity Log",
        "admin_dashboard_btn": "🏠 Admin Dashboard",
        "admin_dashboard_title": "🏠 Admin Dashboard",
        "new_users_title": "👥 New Users",
        "recent_orders_title": "🧾 Recent Orders",
        "recent_activities_title": "📋 Recent Activities",
        "action_created": "created",
        "action_edited": "edited",
        "action_deleted": "deleted",
        "action_paid": "paid",
        "action_login": "logged in",
        "profile_title": "👤 My Profile",
        "user_profile_btn": "👤 My Profile",
        "no_activity": "No activity",
        "created_by_label2": "🧾 Created by:",
        "total_users": "👥 Users",
        "today_invoices": "🧾 Today's Invoices",
        "today_sales": "💰 Today's Sales",

        # ── Categories ──
        "categories_title": "🗂️ Categories",
        "all_categories": "📦 All",
        "cat_electronics": "📱 Electronics",
        "cat_fruits": "🍎 Fruits",
        "cat_clothes": "👕 Clothing",
        "cat_sandals": "👡 Men's Sandals",
        "cat_food": "🥫 Food Items",
        "cat_other": "📦 Other",
        "category_label": "🗂️ Category",
        "select_category": "Select a category",
        "add_category": "➕ Add New Category",
        "category_name": "Category name",
        "category_added": "✅ Category added",
        "category_exists": "⚠️ Category already exists",
        "enter_category_name": "Enter category name",
        "items_in_category": "items",
        "manage_categories": "⚙️ Manage Categories",
        "no_category": "No category",
        "filter_by_category": "🗂️ Filter by category",
        "category_name_ar": "🇩🇿 Name (Arabic)",
        "category_name_fr": "🇫🇷 Name (French)",
        "category_name_en": "🇬🇧 Name (English)",
        "enter_category_name_ar": "أدخل الاسم بالعربية",
        "enter_category_name_fr": "Entrez le nom en français",
        "enter_category_name_en": "Enter name in English",
        "multilang_hint": "💡 Leave French/English empty if not needed",
        "edit_category": "✏️ Edit Category",
        "delete_category": "🗑️ Delete Category",
        "category_updated": "✅ Category updated successfully",
        "category_deleted": "✅ Category deleted successfully",
        "confirm_delete_category": "🗑️ Confirm Category Deletion",
        "delete_category_warn": "This category will be removed from all linked items.",
        "cannot_delete_default": "⚠️ Cannot delete a default category",
        # ── Customer Service ──
        "customer_service_btn": "💬 Customer Service",
        "customer_service_title": "💬 Customer Service",
        "new_message": "✉️ New Message",
        "send_message": "📤 Send",
        "reply": "↩️ Reply",
        "message_placeholder": "Write your message here...",
        "no_messages": "No messages",
        "unread_messages": "📩 Unread Messages",
        "all_conversations": "💬 All Conversations",
        "search_conversations": "🔍 Search Conversations",
        "mark_read": "✅ Mark as Read",
        "customer_order_status": "📦 Order Status",
        "from_customer": "👤 From Customer",
        "from_admin": "🏢 From Admin",
        "conversation_history": "📋 Conversation History",
        "msg_sent": "✅ Message Sent",
        # ── AI Assistant ──
        "ai_assistant_btn": "🤖 AI Assistant",
        "ai_assistant_title": "🤖 Inventory AI Assistant",
        "ask_assistant": "Ask about any product...",
        "assistant_greeting": "Hello! I am the AI Assistant. I can help with inventory queries.",
        "product_available": "Product is available",
        "product_unavailable": "Product is currently unavailable and will be available soon",
        "product_qty": "Available quantity:",
        "product_price": "Price:",
        "suggest_alternative": "Would you like an alternative?",
        "no_alternative": "No alternative available currently",
        # ── Advanced Search ──
        "advanced_search_btn": "🔍 Advanced Search",
        "advanced_search_title": "🔍 Advanced Search",
        "search_by_customer": "👤 Customer Name",
        "search_by_phone": "📞 Phone Number",
        "search_by_invoice": "🧾 Invoice Number",
        "search_by_product": "📦 Product Name",
        "search_by_date_range": "📅 Date",
        "search_results": "📊 Search Results",
        "no_results": "No results found",
        "search_all": "🔍 Search All",
        "clear_search": "🗑️ Clear Search",
        # ── PDF ──
        "download_pdf": "📄 Download PDF",
        "invoice_notes": "Notes",
        "invoice_notes_placeholder": "Additional notes on the invoice...",
        "company_name_setting": "Company Name",
        "company_address_setting": "Address",
        "company_phone_setting": "Phone",
        "company_email_setting": "Email",
        "signature_label": "Signature & Stamp",
        "pdf_generated": "✅ PDF Created Successfully",
        "pdf_error": "⚠️ PDF Error",
        "pdf_saved_at": "✅ PDF saved at:",
        # ── Invoice Filters ──
        "filter_all": "All",
        "filter_draft": "Draft",
        "filter_final": "Final",
        "filter_paid": "Paid",
        "filter_unpaid": "Unpaid",
        "filter_by_date_btn": "By Date",
        "tax_label": "Tax",
        "tax_percent": "Tax Rate (%)",
        "total_with_tax": "Total with Tax",

    }
}

# Global language manager
class LangManager:
    _lang = "ar"
    _callbacks = []
    _app_ref = None  # set in InventoryApp.__init__
    
    @classmethod
    def get(cls, key):
        return TRANSLATIONS.get(cls._lang, TRANSLATIONS["ar"]).get(key, key)
    
    @classmethod
    def set_lang(cls, lang, page=None):
        cls._lang = lang
        if page:
            page.rtl = (lang == "ar")
            page.title = cls.get("app_title")
            # ── rebuild the shared search_field so hint / label update ──
            if hasattr(cls, "_app_ref") and cls._app_ref is not None:
                sf = cls._app_ref.state.get("search_field")
                if sf is not None:
                    sf.hint_text  = cls.get("search_product")
                    sf.label      = cls.get("search_product_label")
            page.update()
    
    @classmethod
    def current(cls):
        return cls._lang

def T(key):
    """Shortcut to get translation"""
    return LangManager.get(key)

def build_lang_switcher(app):
    """Build language switcher buttons"""
    def switch_lang(lang):
        def handler(e):
            LangManager.set_lang(lang, app.page)
            current_page = app.state.get("current_page", "login")
            if current_page == "login":
                app.auth.show_login_page()
            elif current_page == "main_menu":
                app.main_menu.show()
            elif current_page == "inventory":
                app.inventory.show()
            elif current_page == "add_item":
                app.add_item.show()
            elif current_page == "debts":
                app.debts.show()
            elif current_page == "invoices":
                app.invoices.show_new()
            elif current_page == "reports":
                app.reports.show()
            else:
                app.auth.show_login_page()
        return handler
    
    langs = [("ar", "lang_ar"), ("fr", "lang_fr"), ("en", "lang_en")]
    buttons = []
    for lang_code, key in langs:
        is_active = lang_code == LangManager.current()
        btn = ft.TextButton(
            T(key),
            on_click=switch_lang(lang_code),
            style=ft.ButtonStyle(
                bgcolor="#2196F3" if is_active else "#E0E0E0",
                color="white" if is_active else "#333333",
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding(left=8, top=4, right=8, bottom=4),
            )
        )
        buttons.append(btn)
    
    return ft.Container(
        content=ft.Row(buttons, spacing=5, alignment=ft.MainAxisAlignment.CENTER),
        padding=ft.Padding(left=0, top=8, right=0, bottom=4),
    )

# ==================== Category Name Helper ====================
def get_cat_display_name(name_ar, name_fr, name_en):
    """إرجاع اسم القسم حسب اللغة الحالية"""
    lang = LangManager.current()
    if lang == "fr" and name_fr:
        return name_fr
    if lang == "en" and name_en:
        return name_en
    return name_ar  # الافتراضي: العربية

# ==================== Database Manager ====================
class DatabaseManager:
    """مدير قاعدة البيانات"""
    
    @staticmethod
    def get_db_path():
        """مسار قاعدة البيانات حسب المنصة"""
        try:
            _p = sys.platform
            _is_and = _p == 'android' or 'ANDROID_DATA' in os.environ
            if _is_and:
                _st = os.environ.get('FLET_APP_STORAGE_DATA')
                _base = (Path(_st) if _st else Path.home()) / 'InventoryApp'
            elif _p == 'win32':
                _base = Path(os.environ.get('APPDATA', str(Path.home()))) / 'InventoryApp'
            else:  # Linux / macOS
                _base = Path.home() / '.local' / 'share' / 'InventoryApp'
            _base.mkdir(parents=True, exist_ok=True)
            return str(_base / 'inventory.db')
        except Exception:
            try: return str(Path(__file__).parent / 'inventory.db')
            except Exception: return 'inventory.db'
    
    @staticmethod
    def upgrade_database():
        """ترقية قاعدة البيانات"""
        try:
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            
            # التحقق من وجود أعمدة جديدة
            cursor.execute("PRAGMA table_info(invoices)")
            columns = cursor.fetchall()
            column_names = [col[1] for col in columns]
            
            # إضافة الأعمدة المفقودة للفواتير
            if 'paid_amount' not in column_names:
                cursor.execute("ALTER TABLE invoices ADD COLUMN paid_amount INTEGER DEFAULT 0")
                print("✅ تمت إضافة عمود paid_amount إلى جدول invoices")
            
            if 'remaining_amount' not in column_names:
                cursor.execute("ALTER TABLE invoices ADD COLUMN remaining_amount INTEGER DEFAULT 0")
                print("✅ تمت إضافة عمود remaining_amount إلى جدول invoices")
            
            if 'customer_phone' not in column_names:
                cursor.execute("ALTER TABLE invoices ADD COLUMN customer_phone TEXT")
                print("✅ تمت إضافة عمود customer_phone إلى جدول invoices")
            
            if 'discount_percent' not in column_names:
                cursor.execute("ALTER TABLE invoices ADD COLUMN discount_percent REAL DEFAULT 0")
                print("✅ تمت إضافة عمود discount_percent إلى جدول invoices")
            
            if 'discount_amount' not in column_names:
                cursor.execute("ALTER TABLE invoices ADD COLUMN discount_amount REAL DEFAULT 0")
                print("✅ تمت إضافة عمود discount_amount إلى جدول invoices")
            
            # إنشاء جدول المدفوعات إذا لم يكن موجوداً
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='payments'")
            if not cursor.fetchone():
                cursor.execute('''
                    CREATE TABLE payments (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        invoice_id INTEGER NOT NULL,
                        customer_name TEXT NOT NULL,
                        amount_paid INTEGER NOT NULL,
                        payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        payment_type TEXT DEFAULT 'cash',
                        discount_percent REAL DEFAULT 0,
                        discount_amount REAL DEFAULT 0,
                        payment_note TEXT,
                        notes TEXT,
                        FOREIGN KEY (invoice_id) REFERENCES invoices(id)
                    )
                ''')
                print("✅ تم إنشاء جدول payments")
            else:
                # التحقق من وجود أعمدة التخفيض في جدول المدفوعات
                cursor.execute("PRAGMA table_info(payments)")
                payment_columns = [col[1] for col in cursor.fetchall()]
                
                if 'discount_percent' not in payment_columns:
                    cursor.execute("ALTER TABLE payments ADD COLUMN discount_percent REAL DEFAULT 0")
                    print("✅ تمت إضافة عمود discount_percent إلى جدول payments")
                
                if 'discount_amount' not in payment_columns:
                    cursor.execute("ALTER TABLE payments ADD COLUMN discount_amount REAL DEFAULT 0")
                    print("✅ تمت إضافة عمود discount_amount إلى جدول payments")
                
                if 'payment_note' not in payment_columns:
                    cursor.execute("ALTER TABLE payments ADD COLUMN payment_note TEXT")
                    print("✅ تمت إضافة عمود payment_note إلى جدول payments")
            
            # إضافة أعمدة الدفع الجزئي لجدول الديون
            cursor.execute("PRAGMA table_info(debts)")
            debt_columns = [col[1] for col in cursor.fetchall()]
            if 'paid_amount' not in debt_columns:
                cursor.execute("ALTER TABLE debts ADD COLUMN paid_amount INTEGER DEFAULT 0")
                print("✅ تمت إضافة عمود paid_amount إلى جدول debts")
            if 'remaining_amount' not in debt_columns:
                cursor.execute("ALTER TABLE debts ADD COLUMN remaining_amount INTEGER DEFAULT 0")
                cursor.execute("UPDATE debts SET remaining_amount = amount WHERE paid = 0 AND remaining_amount = 0")
                cursor.execute("UPDATE debts SET paid_amount = amount, remaining_amount = 0 WHERE paid = 1")
                print("✅ تمت إضافة عمود remaining_amount إلى جدول debts")
            if 'customer_phone' not in debt_columns:
                cursor.execute("ALTER TABLE debts ADD COLUMN customer_phone TEXT")
                print("✅ تمت إضافة عمود customer_phone إلى جدول debts")
            if 'customer_image' not in debt_columns:
                cursor.execute("ALTER TABLE debts ADD COLUMN customer_image TEXT")
                print("✅ تمت إضافة عمود customer_image إلى جدول debts")
            if 'next_payment_date' not in debt_columns:
                cursor.execute("ALTER TABLE debts ADD COLUMN next_payment_date TEXT")
                print("✅ تمت إضافة عمود next_payment_date إلى جدول debts")
            if 'debt_status' not in debt_columns:
                cursor.execute("ALTER TABLE debts ADD COLUMN debt_status TEXT DEFAULT 'incomplete'")
                cursor.execute("UPDATE debts SET debt_status = 'paid' WHERE paid = 1")
                print("✅ تمت إضافة عمود debt_status إلى جدول debts")
            if 'national_id' not in debt_columns:
                cursor.execute("ALTER TABLE debts ADD COLUMN national_id TEXT")
                print("✅ تمت إضافة عمود national_id إلى جدول debts")
            if 'city' not in debt_columns:
                cursor.execute("ALTER TABLE debts ADD COLUMN city TEXT")
                print("✅ تمت إضافة عمود city إلى جدول debts")
            if 'country' not in debt_columns:
                cursor.execute("ALTER TABLE debts ADD COLUMN country TEXT")
                print("✅ تمت إضافة عمود country إلى جدول debts")
            if 'address' not in debt_columns:
                cursor.execute("ALTER TABLE debts ADD COLUMN address TEXT")
                print("✅ تمت إضافة عمود address إلى جدول debts")

            # إضافة عمود is_finalized إذا لم يكن موجوداً
            cursor.execute("PRAGMA table_info(invoices)")
            inv_columns = [col[1] for col in cursor.fetchall()]
            if 'is_finalized' not in inv_columns:
                cursor.execute("ALTER TABLE invoices ADD COLUMN is_finalized INTEGER DEFAULT 0")
                # الفواتير المسددة تُعتبر نهائية تلقائياً
                cursor.execute("UPDATE invoices SET is_finalized = 1 WHERE paid = 1")
                print("✅ تمت إضافة عمود is_finalized")
            

            # ترقية جدول المستخدمين
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
            _ue2 = cursor.fetchone()
            if _ue2:
                cursor.execute("PRAGMA table_info(users)")
                if 'password' not in [c[1] for c in cursor.fetchall()]:
                    cursor.execute("DROP TABLE users")
                    _ue2 = None
            if not _ue2:
                cursor.execute('''CREATE TABLE users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL DEFAULT '',
                    full_name TEXT,
                    role TEXT DEFAULT 'customer',
                    is_active INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )''')
            _apw2 = hashlib.sha256('admin'.encode()).hexdigest()
            cursor.execute("INSERT OR IGNORE INTO users (username,password,full_name,role) VALUES(?,?,?,?)",
                ('admin', _apw2, 'المدير', 'admin'))
            cursor.execute("UPDATE users SET password=?,full_name=?,role=? WHERE username='admin' AND (password='' OR password IS NULL)",
                (_apw2, 'المدير', 'admin'))

            conn.commit()
            
            # تصحيح تلقائي: أي فاتورة remaining_amount <= 0 تُعتبر مسددة ونهائية
            cursor.execute("""
                UPDATE invoices SET paid = 1, is_finalized = 1
                WHERE remaining_amount <= 0 AND paid = 0
            """)
            fixed = cursor.rowcount
            if fixed > 0:
                print(f"✅ تم تصحيح {fixed} فاتورة")
            

            # ── phone / email in users ──────────────────────────────────────
            cursor.execute("PRAGMA table_info(users)")
            user_cols = [c[1] for c in cursor.fetchall()]
            for col in [('phone','TEXT'),('email','TEXT')]:
                if col[0] not in user_cols:
                    cursor.execute(f"ALTER TABLE users ADD COLUMN {col[0]} {col[1]}")

            # ── customer_messages table ─────────────────────────────────────────
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='customer_messages'")
            if not cursor.fetchone():
                cursor.execute("""CREATE TABLE customer_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_name TEXT NOT NULL,
                    customer_phone TEXT,
                    user_id INTEGER,
                    message TEXT NOT NULL,
                    is_from_admin INTEGER DEFAULT 0,
                    is_read INTEGER DEFAULT 0,
                    parent_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )""")
                print("✅ تم إنشاء جدول customer_messages")

            # ── created_by in invoices / debts ──────────────────────────────
            cursor.execute("PRAGMA table_info(invoices)")
            if 'created_by' not in [c[1] for c in cursor.fetchall()]:
                cursor.execute("ALTER TABLE invoices ADD COLUMN created_by TEXT")
            cursor.execute("PRAGMA table_info(debts)")
            if 'created_by' not in [c[1] for c in cursor.fetchall()]:
                cursor.execute("ALTER TABLE debts ADD COLUMN created_by TEXT")
            # ── activity_log table ──────────────────────────────────────────
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='activity_log'")
            if not cursor.fetchone():
                cursor.execute("""CREATE TABLE activity_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER, username TEXT NOT NULL, full_name TEXT,
                    action TEXT NOT NULL, entity TEXT, entity_id INTEGER,
                    detail TEXT, ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")

            # ── ترقية الأقسام ──────────────────────────────────────────────
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='categories'")
            if not cursor.fetchone():
                cursor.execute('''CREATE TABLE categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    name_fr TEXT,
                    name_en TEXT,
                    icon TEXT DEFAULT "📦",
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )''')
            else:
                # إضافة أعمدة الترجمة للجدول القديم إن لم تكن موجودة
                cursor.execute("PRAGMA table_info(categories)")
                _cat_cols = [c[1] for c in cursor.fetchall()]
                if "name_fr" not in _cat_cols:
                    cursor.execute("ALTER TABLE categories ADD COLUMN name_fr TEXT")
                    print("✅ تمت إضافة عمود name_fr إلى جدول categories")
                if "name_en" not in _cat_cols:
                    cursor.execute("ALTER TABLE categories ADD COLUMN name_en TEXT")
                    print("✅ تمت إضافة عمود name_en إلى جدول categories")
            _default_cats = [
                ("معدات إلكترونية", "Électronique",   "Electronics",  "📱"),
                ("فواكه",           "Fruits",          "Fruits",        "🍎"),
                ("ملابس",           "Vêtements",       "Clothing",      "👕"),
                ("نعال رجالية",     "Sandales hommes", "Men's Sandals", "👡"),
                ("مواد غذائية",     "Alimentation",    "Food Items",    "🥫"),
            ]
            for _cn, _cfr, _cen, _ci in _default_cats:
                cursor.execute("INSERT OR IGNORE INTO categories (name, name_fr, name_en, icon) VALUES (?, ?, ?, ?)", (_cn, _cfr, _cen, _ci))
                cursor.execute("UPDATE categories SET name_fr=?, name_en=? WHERE name=? AND (name_fr IS NULL OR name_fr='')", (_cfr, _cen, _cn))
            cursor.execute("PRAGMA table_info(items)")
            if "category_id" not in [c[1] for c in cursor.fetchall()]:
                cursor.execute("ALTER TABLE items ADD COLUMN category_id INTEGER REFERENCES categories(id)")
                print("✅ تمت إضافة عمود category_id إلى جدول items")

            conn.commit()
            conn.close()
            print("✅ تمت ترقية قاعدة البيانات بنجاح")
            
        except Exception as e:
            print(f"⚠️ خطأ في ترقية قاعدة البيانات: {e}")
    
    @staticmethod
    def init_database():
        """تهيئة قاعدة البيانات"""
        db_path = DatabaseManager.get_db_path()
        conn = sqlite3.connect(db_path, check_same_thread=False)
        cursor = conn.cursor()
        
        # جدول الأصناف
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                price INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # ── جدول الأقسام ──
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                name_fr TEXT,
                name_en TEXT,
                icon TEXT DEFAULT "📦",
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # إضافة أعمدة الترجمة إن كانت غائبة (للقواعد القديمة)
        cursor.execute("PRAGMA table_info(categories)")
        _existing_cat_cols = [c[1] for c in cursor.fetchall()]
        if "name_fr" not in _existing_cat_cols:
            cursor.execute("ALTER TABLE categories ADD COLUMN name_fr TEXT")
        if "name_en" not in _existing_cat_cols:
            cursor.execute("ALTER TABLE categories ADD COLUMN name_en TEXT")
        # إدراج الأقسام الافتراضية إن لم تكن موجودة
        _default_cats = [
            ("معدات إلكترونية", "Électronique",    "Electronics",  "📱"),
            ("فواكه",           "Fruits",           "Fruits",        "🍎"),
            ("ملابس",           "Vêtements",        "Clothing",      "👕"),
            ("نعال رجالية",     "Sandales hommes",  "Men's Sandals", "👡"),
            ("مواد غذائية",     "Alimentation",     "Food Items",    "🥫"),
        ]
        for _cname, _cfr, _cen, _cicon in _default_cats:
            cursor.execute(
                "INSERT OR IGNORE INTO categories (name, name_fr, name_en, icon) VALUES (?, ?, ?, ?)",
                (_cname, _cfr, _cen, _cicon)
            )
            # تحديث الترجمات للأقسام الموجودة بدون ترجمة
            cursor.execute(
                "UPDATE categories SET name_fr=?, name_en=? WHERE name=? AND (name_fr IS NULL OR name_fr='')",
                (_cfr, _cen, _cname)
            )
        # إضافة عمود category_id لجدول items إن لم يكن موجوداً
        cursor.execute("PRAGMA table_info(items)")
        _item_cols = [c[1] for c in cursor.fetchall()]
        if "category_id" not in _item_cols:
            cursor.execute("ALTER TABLE items ADD COLUMN category_id INTEGER REFERENCES categories(id)")
        
        # جدول الحركات
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (item_id) REFERENCES items(id)
            )
        ''')
        
        # جدول الديون
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS debts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                customer_phone TEXT,
                national_id TEXT,
                customer_image TEXT,
                city TEXT,
                country TEXT,
                address TEXT,
                amount INTEGER NOT NULL,
                paid_amount INTEGER DEFAULT 0,
                remaining_amount INTEGER DEFAULT 0,
                description TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                next_payment_date TEXT,
                debt_status TEXT DEFAULT 'incomplete',
                paid INTEGER DEFAULT 0,
                paid_date TIMESTAMP,
                invoice_id INTEGER,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id)
            )
        ''')
        
        # جدول الفواتير
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                customer_phone TEXT,
                total_amount INTEGER NOT NULL,
                paid_amount INTEGER DEFAULT 0,
                remaining_amount INTEGER DEFAULT 0,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                paid INTEGER DEFAULT 0,
                paid_date TIMESTAMP,
                items_list TEXT,
                discount_percent REAL DEFAULT 0,
                discount_amount REAL DEFAULT 0,
                is_finalized INTEGER DEFAULT 0
            )
        ''')
        
        # جدول عناصر الفاتورة
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS invoice_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                item_id INTEGER NOT NULL,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                price INTEGER NOT NULL,
                subtotal INTEGER NOT NULL,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id),
                FOREIGN KEY (item_id) REFERENCES items(id)
            )
        ''')
        

        # جدول رسائل خدمة العملاء
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customer_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                customer_phone TEXT,
                user_id INTEGER,
                message TEXT NOT NULL,
                is_from_admin INTEGER DEFAULT 0,
                is_read INTEGER DEFAULT 0,
                parent_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # جدول سجل النشاطات
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER, username TEXT NOT NULL, full_name TEXT,
                action TEXT NOT NULL, entity TEXT, entity_id INTEGER,
                detail TEXT, ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
        ''')

        # جدول العملاء
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                phone TEXT,
                address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        

        # جدول المستخدمين (مع إعادة البناء إذا كان الجدول قديماً)
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        _ue = cursor.fetchone()
        if _ue:
            cursor.execute("PRAGMA table_info(users)")
            if 'password' not in [c[1] for c in cursor.fetchall()]:
                cursor.execute("DROP TABLE users")
                _ue = None
        if not _ue:
            cursor.execute('''CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL DEFAULT '',
                full_name TEXT,
                role TEXT DEFAULT 'customer',
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''')
        _apw = hashlib.sha256('admin'.encode()).hexdigest()
        cursor.execute("INSERT OR IGNORE INTO users (username,password,full_name,role) VALUES(?,?,?,?)",
            ('admin', _apw, 'المدير', 'admin'))
        cursor.execute("UPDATE users SET password=?,full_name=?,role=? WHERE username='admin' AND (password='' OR password IS NULL)",
            (_apw, 'المدير', 'admin'))

        conn.commit()
        conn.close()
        print(f"✅ تم تهيئة قاعدة البيانات في: {db_path}")
        
        # ترقية قاعدة البيانات بعد الإنشاء
        DatabaseManager.upgrade_database()
    
    @staticmethod
    def log_activity(username, full_name, action, entity=None, entity_id=None, detail=None, user_id=None):
        try:
            c = DatabaseManager.get_connection(); cur = c.cursor()
            cur.execute(
                "INSERT INTO activity_log (user_id,username,full_name,action,entity,entity_id,detail) VALUES(?,?,?,?,?,?,?)",
                (user_id, str(username), str(full_name or username), str(action),
                 str(entity) if entity else None, entity_id,
                 str(detail) if detail else None))
            c.commit(); c.close()
        except Exception as ex:
            print(f"log_activity error: {ex}")

    @staticmethod
    def get_connection():
        """الحصول على اتصال بقاعدة البيانات"""
        conn = sqlite3.connect(
            DatabaseManager.get_db_path(),
            check_same_thread=False,
            timeout=10  # انتظر 10 ثوانٍ قبل إعطاء خطأ "database is locked"
        )
        conn.execute("PRAGMA journal_mode=WAL")   # يسمح بالقراءة والكتابة بالتوازي
        conn.execute("PRAGMA synchronous=NORMAL")  # أداء أفضل مع أمان كافٍ
        return conn

# ==================== UI Helpers ====================
class UIHelpers:
    """مساعدات واجهة المستخدم"""
    
    @staticmethod
    def show_message(page, message, color="green"):
        """عرض رسالة بسيطة"""
        if page is None:
            print(f"الرسالة (لم تعرض بسبب page=None): {message}")
            return
        
        snackbar = ft.SnackBar(
            content=ft.Text(message, size=14, color="white"),
            bgcolor=color,
            duration=2000
        )
        page.overlay.append(snackbar)
        snackbar.open = True
        page.update()
    
    @staticmethod
    def create_back_button(on_click):
        """إنشاء زر الرجوع إلى القائمة الرئيسية"""
        return ft.FilledButton(
            T("back"),
            on_click=on_click,
            height=45,
            width=150,
            style=ft.ButtonStyle(
                bgcolor="#2196F3",
                color="white",
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding(left=20, top=10, right=20, bottom=10),
            )
        )
    
    @staticmethod
    def create_action_button(icon, color, on_click, tooltip=None):
        """إنشاء زر إجراء موحد باستخدام رمز تعبيري فقط"""
        return ft.FilledButton(
            icon,
            on_click=on_click,
            tooltip=tooltip,
            height=40,
            width=40,
            style=ft.ButtonStyle(
                bgcolor=color,
                color="white",
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding(left=8, top=8, right=8, bottom=8),
            )
        )
    
    @staticmethod
    def create_scrollable_table(content, height=350):
        """إنشاء جدول مع تمرير أفقي وعمودي"""
        return ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [content],
                        scroll=ft.ScrollMode.HIDDEN,
                    )
                ],
                scroll=ft.ScrollMode.ADAPTIVE,
            ),
            height=height,
            border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
            border_radius=10,
            padding=5,
        )
    
    @staticmethod
    def create_amount_text(amount, size=14, weight=None, color=None):
        """إنشاء نص للمبلغ بدون كلمة ريال"""
        if isinstance(weight, str):
            weight = ft.FontWeight.BOLD if weight.lower() == "bold" else ft.FontWeight.NORMAL

        if color:
            return ft.Text(f"{amount:,}", size=size, weight=weight, color=color)
        return ft.Text(f"{amount:,}", size=size, weight=weight)

# ==================== Authentication Manager ====================
class AuthManager:
    """مدير المصادقة"""
    
    def __init__(self, app):
        self.app = app
    
    def show_login_page(self):
        """عرض صفحة تسجيل الدخول"""
        self.app.state["current_page"] = "login"
        
        self.app.state["main_content"].controls.clear()
        
        if self.app.page and hasattr(self.app.page, 'appbar'):
            self.app.page.appbar = None
        
        username_field = ft.TextField(
            label=T("username"),
            width=280,
            text_size=16,
            filled=True,
            border_radius=10,
            bgcolor="#FFFFFF",
            border_color="#2196F3"
        )
        
        password_field = ft.TextField(
            label=T("password"),
            password=True,
            can_reveal_password=True,
            width=280,
            text_size=16,
            filled=True,
            border_radius=10,
            bgcolor="#FFFFFF",
            border_color="#2196F3"
        )
        
        def login_click(e):
            uname = (username_field.value or '').strip()
            pword = password_field.value or ''
            if not uname or not pword:
                UIHelpers.show_message(self.app.page, T("login_error"), "red"); return
            _ph = hashlib.sha256(pword.encode()).hexdigest()
            _c = DatabaseManager.get_connection(); _cur = _c.cursor()
            _cur.execute("SELECT id,username,full_name,role,is_active FROM users WHERE username=? AND password=?", (uname,_ph))
            _u = _cur.fetchone(); _c.close()
            if _u and _u[4] == 1:
                self.app.state["current_user"] = _u[1]
                self.app.state["user_id"]   = _u[0]
                self.app.state["user_role"] = _u[3]
                self.app.state["logged_in"] = True
                DatabaseManager.log_activity(_u[1], _u[2] or _u[1], T("action_login"),
                    "users", _u[0], f"تسجيل دخول")
                UIHelpers.show_message(self.app.page, f"{T('login_success')} {_u[2] or _u[1]}", "green")
                if _u[3] == "admin":   self.app.main_menu.show()
                elif _u[3] == "sales": self.app.sales_menu.show()
                else:                  self.app.customer_dashboard.show()
            else:
                UIHelpers.show_message(self.app.page, T("login_error"), "red")
        
        login_controls: list[ft.Control] = [
            ft.Text(T("login_title") or "", size=28, weight=ft.FontWeight.BOLD, color="#2196F3", text_align=ft.TextAlign.CENTER),
            ft.Container(height=20),
            username_field,
            ft.Container(height=15),
            password_field,
            ft.Container(height=25),
            ft.FilledButton(
                T("login_btn") or "",
                on_click=login_click,
                width=280,
                height=55,
                style=ft.ButtonStyle(
                    bgcolor="#4CAF50",
                    color="white",
                    shape=ft.RoundedRectangleBorder(radius=10),
                    text_style=ft.TextStyle(size=18, weight=ft.FontWeight.BOLD)
                )
            ),
            ft.Container(height=8),
            ft.TextButton(T("register_link") or "",
                on_click=lambda _: self.show_register_page(),
                style=ft.ButtonStyle(color="#2196F3")),
        ]

        login_content = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=30),
                    build_lang_switcher(self.app),
                    ft.Container(height=20),
                    ft.Container(
                        content=ft.Column(login_controls, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                        padding=20,
                        bgcolor="#FFFFFF",
                        border_radius=15,
                        width=340,
                    ),
                    ft.Container(height=30),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
            ),
            expand=True,
            padding=10,
            margin=ft.Margin(left=0, top=0, right=0, bottom=20),
            bgcolor="#E3F2FD",
        )
        
        self.app.state["main_content"].controls = [login_content]
        
        if self.app.page:
            self.app.page.update()


    def show_register_page(self):
        self.app.state["current_page"] = "register"
        self.app.state["main_content"].controls.clear()
        if self.app.page and hasattr(self.app.page,'appbar'): self.app.page.appbar = None
        fn_f  = ft.TextField(label=T("full_name_label"),  width=280, filled=True, border_radius=10, bgcolor="#FFF", border_color="#4CAF50")
        un_f  = ft.TextField(label=T("username_label"),   width=280, filled=True, border_radius=10, bgcolor="#FFF", border_color="#4CAF50")
        ph_f  = ft.TextField(label=T("phone_label"),      width=280, filled=True, border_radius=10, bgcolor="#FFF", border_color="#4CAF50", keyboard_type=ft.KeyboardType.PHONE)
        em_f  = ft.TextField(label=T("email_label"),      width=280, filled=True, border_radius=10, bgcolor="#FFF", border_color="#4CAF50", keyboard_type=ft.KeyboardType.EMAIL)
        pw_f  = ft.TextField(label=T("password_label"),   width=280, filled=True, border_radius=10, bgcolor="#FFF", border_color="#4CAF50", password=True, can_reveal_password=True)
        pw2   = ft.TextField(label=T("confirm_password"), width=280, filled=True, border_radius=10, bgcolor="#FFF", border_color="#4CAF50", password=True, can_reveal_password=True)
        def _reg(e):
            fn=fn_f.value.strip(); un=un_f.value.strip(); pw=pw_f.value
            ph=ph_f.value.strip(); em=em_f.value.strip()
            if not fn or not un or not pw:
                UIHelpers.show_message(self.app.page, T("all_fields_required"), "red"); return
            if pw != pw2.value:
                UIHelpers.show_message(self.app.page, T("passwords_mismatch"), "red"); return
            try:
                _c = DatabaseManager.get_connection(); _cur = _c.cursor()
                _cur.execute(
                    "INSERT INTO users (username,password,full_name,role,phone,email) VALUES(?,?,?,?,?,?)",
                    (un, hashlib.sha256(pw.encode()).hexdigest(), fn, "customer", ph or None, em or None))
                uid = _cur.lastrowid
                _c.commit(); _c.close()
                DatabaseManager.log_activity(un, fn, "register", "users", uid,
                    f"حساب جديد: {fn} (@{un})", uid)
                UIHelpers.show_message(self.app.page, T("account_created"), "green")
                self.show_login_page()
            except:
                UIHelpers.show_message(self.app.page, T("username_exists"), "red")
        register_controls: list[ft.Control] = [
            ft.Text(T("create_account") or "", size=22, weight=ft.FontWeight.BOLD, color="#4CAF50", text_align=ft.TextAlign.CENTER),
            ft.Container(height=10),
            fn_f, ft.Container(height=6),
            un_f, ft.Container(height=6),
            ph_f, ft.Container(height=6),
            em_f, ft.Container(height=6),
            pw_f, ft.Container(height=6),
            pw2, ft.Container(height=16),
            ft.FilledButton(T("create_account") or "", on_click=_reg, width=280, height=50,
                style=ft.ButtonStyle(bgcolor="#4CAF50", color="white",
                shape=ft.RoundedRectangleBorder(radius=10),
                text_style=ft.TextStyle(size=16, weight=ft.FontWeight.BOLD))),
            ft.Container(height=8),
            ft.TextButton(T("back_to_login") or "", on_click=lambda _: self.show_login_page(),
                style=ft.ButtonStyle(color="#2196F3")),
        ]
        self.app.state["main_content"].controls = [ft.Container(
            content=ft.Column([
                ft.Container(height=15),
                ft.Container(
                    content=ft.Column(register_controls, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=20, bgcolor="#FFFFFF", border_radius=15, width=340),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER,
               scroll=ft.ScrollMode.AUTO, expand=True),
            expand=True, padding=10, bgcolor="#E8F5E9")]
        if self.app.page: self.app.page.update()

# ==================== Main Menu ====================
class MainMenu:
    """القائمة الرئيسية"""
    
    def __init__(self, app):
        self.app = app
    
    def show(self):
        """عرض القائمة الرئيسية بعد تسجيل الدخول"""
        self.app.state["current_page"] = "main_menu"
        
        self.app.state["main_content"].controls.clear()
        
        if self.app.page and hasattr(self.app.page, 'appbar'):
            self.app.page.appbar = None
        
        menu_content = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=15),
                    build_lang_switcher(self.app),
                    ft.Container(height=10),
                    ft.Container(
                        content=ft.Column([
                            ft.Text(f"{T('welcome')} {self.app.state['current_user']}", size=26, weight=ft.FontWeight.BOLD, color="#2196F3", text_align=ft.TextAlign.CENTER),
                        ]),
                        padding=ft.Padding(left=0, top=0, right=0, bottom=20)
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.FilledButton(
                                T("inventory_btn"),
                                on_click=lambda e: self.app.inventory.show(),
                                width=300,
                                height=65,
                                style=ft.ButtonStyle(
                                    bgcolor="#21F3E5",
                                    color="white",
                                    shape=ft.RoundedRectangleBorder(radius=10),
                                    text_style=ft.TextStyle(size=18, weight=ft.FontWeight.BOLD)
                                )
                            ),
                            ft.Container(height=15),
                            ft.FilledButton(
                                T("add_item_btn"),
                                on_click=lambda e: self.app.add_item.show(),
                                width=300,
                                height=65,
                                style=ft.ButtonStyle(
                                    bgcolor="#4CAF50",
                                    color="white",
                                    shape=ft.RoundedRectangleBorder(radius=10),
                                    text_style=ft.TextStyle(size=18, weight=ft.FontWeight.BOLD)
                                )
                            ),
                            ft.Container(height=15),
                            ft.FilledButton(
                                T("debts_btn"),
                                on_click=lambda e: self.app.debts.show(),
                                width=300,
                                height=65,
                                style=ft.ButtonStyle(
                                    bgcolor="#FF9800",
                                    color="white",
                                    shape=ft.RoundedRectangleBorder(radius=10),
                                    text_style=ft.TextStyle(size=18, weight=ft.FontWeight.BOLD)
                                )
                            ),
                            ft.Container(height=15),
                            ft.FilledButton(
                                T("invoices_btn"),
                                on_click=lambda e: self.app.invoices.show_new(),
                                width=300,
                                height=65,
                                style=ft.ButtonStyle(
                                    bgcolor="#009688",
                                    color="white",
                                    shape=ft.RoundedRectangleBorder(radius=10),
                                    text_style=ft.TextStyle(size=18, weight=ft.FontWeight.BOLD)
                                )
                            ),
                            ft.Container(height=15),
                            ft.FilledButton(
                                T("reports_btn"),
                                on_click=lambda e: self.app.reports.show(),
                                width=300,
                                height=65,
                                style=ft.ButtonStyle(
                                    bgcolor="#9C27B0",
                                    color="white",
                                    shape=ft.RoundedRectangleBorder(radius=10),
                                    text_style=ft.TextStyle(size=18, weight=ft.FontWeight.BOLD)
                                )
                            ),
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=0),
                    ),
                    ft.Container(height=15),
                    ft.FilledButton(T("user_mgmt_title"),
                        on_click=lambda e: self.app.user_management.show(),
                        width=300,height=65,
                        style=ft.ButtonStyle(bgcolor="#673AB7",color="white",
                        shape=ft.RoundedRectangleBorder(radius=10),text_style=ft.TextStyle(size=18,weight=ft.FontWeight.BOLD))),
                    ft.Container(height=15),
                    ft.FilledButton(T("admin_dashboard_btn"),
                        on_click=lambda e: self.app.admin_dashboard.show(),
                        width=300,height=65,
                        style=ft.ButtonStyle(bgcolor="#E65100",color="white",
                        shape=ft.RoundedRectangleBorder(radius=10),text_style=ft.TextStyle(size=18,weight=ft.FontWeight.BOLD))),
                    ft.Container(height=15),
                    ft.FilledButton(T("backup_btn"),
                        on_click=lambda e: self.app.backup.show(),
                        width=300,height=65,
                        style=ft.ButtonStyle(bgcolor="#1565C0",color="white",
                        shape=ft.RoundedRectangleBorder(radius=10),text_style=ft.TextStyle(size=18,weight=ft.FontWeight.BOLD))),
                    ft.Container(height=15),
                    ft.Stack([
                        ft.FilledButton(T("customer_service_btn"),
                            on_click=lambda e: self.app.customer_service.show(),
                            width=300,height=65,
                            style=ft.ButtonStyle(bgcolor="#E91E63",color="white",
                            shape=ft.RoundedRectangleBorder(radius=10),text_style=ft.TextStyle(size=18,weight=ft.FontWeight.BOLD))),
                        ft.Container(
                            content=ft.Text(str(CustomerServiceManager.unread_count()),size=11,color="white",weight=ft.FontWeight.BOLD),
                            bgcolor="#B71C1C",border_radius=12,
                            padding=ft.Padding(left=6,top=2,right=6,bottom=2),
                            right=8,top=4,
                            visible=CustomerServiceManager.unread_count()>0),
                    ],width=300,height=65),
                    ft.Container(height=15),
                    ft.FilledButton(T("ai_assistant_btn"),
                        on_click=lambda e: self.app.ai_assistant.show(),
                        width=300,height=65,
                        style=ft.ButtonStyle(bgcolor="#673AB7",color="white",
                        shape=ft.RoundedRectangleBorder(radius=10),text_style=ft.TextStyle(size=18,weight=ft.FontWeight.BOLD))),
                    ft.Container(height=15),
                    ft.FilledButton(T("advanced_search_btn"),
                        on_click=lambda e: self.app.advanced_search.show(),
                        width=300,height=65,
                        style=ft.ButtonStyle(bgcolor="#FF5722",color="white",
                        shape=ft.RoundedRectangleBorder(radius=10),text_style=ft.TextStyle(size=18,weight=ft.FontWeight.BOLD))),
                    ft.Container(height=40),
                    ft.Container(
                        content=ft.FilledButton(
                            T("logout"),
                            on_click=lambda e: self.app.auth.show_login_page(),
                            width=200,
                            height=50,
                            style=ft.ButtonStyle(
                                bgcolor="#F44336",
                                color="white",
                                shape=ft.RoundedRectangleBorder(radius=10),
                                text_style=ft.TextStyle(size=16)
                            )
                        ),
                    ),
                    ft.Container(height=30),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
            ),
            expand=True,
            padding=10,
            margin=ft.Margin(left=0, top=0, right=0, bottom=20),
            bgcolor="#E3F2FD",
        )
        
        self.app.state["main_content"].controls = [menu_content]
        
        if self.app.page:
            self.app.page.update()

# ==================== Inventory Manager ====================
class InventoryManager:
    """مدير المخزون"""
    
    def __init__(self, app):
        self.app = app
    
    def search_items(self):
        """بحث الأصناف"""
        self.app.state["current_search_term"] = self.app.state["search_field"].value
        self.show("KEEP")
        if self.app.state["current_search_term"]:
            UIHelpers.show_message(self.app.page, f"{T('searching_for')} {self.app.state['current_search_term']}", "blue")
    
    def clear_search(self):
        """مسح البحث"""
        self.app.state["search_field"].value = ""
        self.app.state["current_search_term"] = ""
        self.show("KEEP")
    
    def show_add_quantity_dialog(self, e, item_id):
        """نافذة إضافة كمية"""
        quantity_field = ft.TextField(
            label=T("col_qty"),
            keyboard_type=ft.KeyboardType.NUMBER,
            width=200,
            text_size=14,
            autofocus=True
        )
        
        def add_quantity(e):
            try:
                quantity = int(quantity_field.value or 0)
                if quantity > 0:
                    conn = DatabaseManager.get_connection()
                    cursor = conn.cursor()
                    cursor.execute(
                        "INSERT INTO transactions (item_id, quantity) VALUES (?, ?)",
                        (item_id, quantity)
                    )
                    conn.commit()
                    conn.close()
                    dialog.open = False
                    self.app.page.update()
                    UIHelpers.show_message(self.app.page, f"✅ {T('qty_added')}", "green")
                    self.show("KEEP")
                else:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_qty')}", "red")
            except ValueError:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_num')}", "red")
        
        dialog = ft.AlertDialog(
            title=ft.Text(T("add_qty_title") or ""),
            content=ft.Column([
                quantity_field,
                ft.Row([
                    ft.FilledButton(T("add"), on_click=add_quantity, expand=True, style=ft.ButtonStyle(bgcolor="#4CAF50")),
                    ft.FilledButton(T("cancel"), on_click=lambda e: [setattr(dialog, 'open', False), self.app.page.update()], expand=True)
                ], spacing=10)
            ], spacing=15)
        )
        
        self.app.page.overlay.append(dialog)
        dialog.open = True
        self.app.page.update()
    
    def show_withdraw_dialog(self, e, item_id):
        """نافذة سحب كمية"""
        quantity_field = ft.TextField(
            label=T("col_qty"),
            keyboard_type=ft.KeyboardType.NUMBER,
            width=200,
            text_size=14,
            autofocus=True
        )
        
        def withdraw_quantity(e):
            try:
                quantity = int(quantity_field.value or 0)
                if quantity > 0:
                    conn = DatabaseManager.get_connection()
                    cursor = conn.cursor()
                    cursor.execute(
                        "SELECT COALESCE(SUM(quantity), 0) FROM transactions WHERE item_id = ?",
                        (item_id,)
                    )
                    available = cursor.fetchone()[0]
                    
                    if available >= quantity:
                        cursor.execute(
                            "INSERT INTO transactions (item_id, quantity) VALUES (?, ?)",
                            (item_id, -quantity)
                        )
                        conn.commit()
                        conn.close()
                        dialog.open = False
                        self.app.page.update()
                        UIHelpers.show_message(self.app.page, f"✅ {T('qty_withdrawn')}", "green")
                        self.show("KEEP")
                    else:
                        UIHelpers.show_message(self.app.page, f"⚠️ {T('available_qty')} {available} {T('only')}", "red")
                else:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_qty')}", "red")
            except ValueError:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_num')}", "red")
        
        dialog = ft.AlertDialog(
            title=ft.Text(T("withdraw_qty_title") or ""),
            content=ft.Column([
                quantity_field,
                ft.Row([
                    ft.FilledButton(T("withdraw"), on_click=withdraw_quantity, expand=True, style=ft.ButtonStyle(bgcolor="#FF9800")),
                    ft.FilledButton(T("cancel"), on_click=lambda e: [setattr(dialog, 'open', False), self.app.page.update()], expand=True)
                ], spacing=10)
            ], spacing=15)
        )
        
        self.app.page.overlay.append(dialog)
        dialog.open = True
        self.app.page.update()
    
    def show_edit_item_dialog(self, e, item_id, current_name, current_price):
        """نافذة تعديل الصنف"""
        name_field = ft.TextField(
            label=T("item_name"),
            value=current_name,
            width=250,
            text_size=14,
            max_length=100
        )
        
        price_field = ft.TextField(
            label=T("price"),
            value=str(current_price),
            width=150,
            keyboard_type=ft.KeyboardType.NUMBER,
            text_size=14
        )

        # القسم الحالي للصنف
        conn_ec = DatabaseManager.get_connection()
        cur_ec = conn_ec.cursor()
        cur_ec.execute("SELECT category_id FROM items WHERE id=?", (item_id,))
        _ec_row = cur_ec.fetchone()
        current_cat_id = _ec_row[0] if _ec_row else None
        cur_ec.execute("SELECT id, name, name_fr, name_en, icon FROM categories ORDER BY id")
        _edit_cats = cur_ec.fetchall()
        conn_ec.close()

        edit_cat_options = [ft.dropdown.Option(key="", text=T("select_category"))]
        for _ecid, _ecname, _ecfr, _ecen, _ecicon in _edit_cats:
            _ec_display = get_cat_display_name(_ecname, _ecfr, _ecen)
            edit_cat_options.append(ft.dropdown.Option(key=str(_ecid), text=f"{_ecicon} {_ec_display}"))
        edit_cat_dropdown = ft.Dropdown(
            label=T("category_label"),
            options=edit_cat_options,
            value=str(current_cat_id) if current_cat_id else "",
            filled=True, border_radius=8, border_color="#7B1FA2",
            text_size=14,
        )
        
        def save_edit(e):
            new_name = name_field.value.strip()
            if not new_name:
                UIHelpers.show_message(self.app.page, T("enter_name"), "red")
                return
            
            try:
                if price_field.value is None or str(price_field.value).strip() == "":
                    UIHelpers.show_message(self.app.page, T("enter_valid_price"), "red")
                    return
                
                new_price = int(str(price_field.value).strip())
                if new_price <= 0:
                    UIHelpers.show_message(self.app.page, T("price_zero"), "red")
                    return

                cat_val = (edit_cat_dropdown.value or "").strip()
                new_cat_id = int(cat_val) if cat_val else None
                
                conn = DatabaseManager.get_connection()
                cursor = conn.cursor()
                
                try:
                    cursor.execute(
                        "UPDATE items SET name = ?, price = ?, category_id = ? WHERE id = ?",
                        (new_name, new_price, new_cat_id, item_id)
                    )
                    conn.commit()
                    conn.close()
                    dialog.open = False
                    self.app.page.update()
                    UIHelpers.show_message(self.app.page, f"✅ {T('item_edited')}", "green")
                    self.show("KEEP")
                except sqlite3.IntegrityError:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('name_exists')}", "red")
                    conn.close()
            except ValueError:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_price')}", "red")
        
        dialog = ft.AlertDialog(
            title=ft.Text(T("edit_item_title") or ""),
            content=ft.Column([
                name_field,
                price_field,
                edit_cat_dropdown,
                ft.Row([
                    ft.FilledButton(T("save"), on_click=save_edit, expand=True, style=ft.ButtonStyle(bgcolor="#2196F3")),
                    ft.FilledButton(T("cancel"), on_click=lambda e: [setattr(dialog, 'open', False), self.app.page.update()], expand=True)
                ], spacing=10)
            ], spacing=15)
        )
        
        self.app.page.overlay.append(dialog)
        dialog.open = True
        self.app.page.update()
    
    def show_delete_dialog(self, e, item_id):
        """نافذة تأكيد الحذف"""
        def confirm_delete(e):
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM items WHERE id = ?", (item_id,))
            item_row = cursor.fetchone()
            item_name = item_row[0] if item_row else str(item_id)
            cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
            cursor.execute("DELETE FROM transactions WHERE item_id = ?", (item_id,))
            conn.commit()
            DatabaseManager.log_activity(
                self.app.state.get("current_user",""),
                self.app.state.get("current_user",""),
                T("action_deleted"), "items", item_id,
                f"حذف صنف: {item_name}")
            conn.close()
            dialog.open = False
            self.app.page.update()
            UIHelpers.show_message(self.app.page, f"✅ {T('item_deleted')}", "green")
            self.show("KEEP")
        
        dialog = ft.AlertDialog(
            title=ft.Text(T("confirm_delete") or ""),
            content=ft.Column(
                controls=[
                    ft.Text(T("delete_confirm_text") or "", size=14),
                    ft.Text(T("delete_warning") or "", size=12, color="red"),
                    ft.Row([
                        ft.FilledButton(T("delete_btn") or "", on_click=confirm_delete, expand=True, style=ft.ButtonStyle(bgcolor="#F44336")),
                        ft.FilledButton(T("cancel") or "", on_click=lambda _: [setattr(dialog, 'open', False), self.app.page.update()], expand=True)
                    ], spacing=10)
                ],
                spacing=15
            )
        )
        
        self.app.page.overlay.append(dialog)
        dialog.open = True
        self.app.page.update()
    
    def build_inventory_stats(self):
        """بناء إحصائيات المخزون"""
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM items')
        total_items = cursor.fetchone()[0]
        
        cursor.execute('''
            SELECT COUNT(*) 
            FROM (
                SELECT i.id, COALESCE(SUM(t.quantity), 0) as total_quantity
                FROM items i
                LEFT JOIN transactions t ON i.id = t.item_id
                GROUP BY i.id
            ) 
            WHERE total_quantity < 10
        ''')
        low_stock = cursor.fetchone()[0]
        
        cursor.execute('''
            SELECT COALESCE(SUM(sub.total_value), 0) as total_value
            FROM (
                SELECT i.price * COALESCE(SUM(t.quantity), 0) as total_value
                FROM items i
                LEFT JOIN transactions t ON i.id = t.item_id
                GROUP BY i.id
            ) sub
        ''')
        
        total_value_result = cursor.fetchone()
        total_value = total_value_result[0] if total_value_result and total_value_result[0] else 0
        
        conn.close()
        
        return ft.ResponsiveRow([
            ft.Container(
                content=ft.Column([
                    ft.Text(T("total_items") or "total_items", size=12, color="#666666", text_align=ft.TextAlign.CENTER),
                    ft.Text(str(total_items), size=20, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER, color="#2196F3")
                ]),
                padding=10,
                bgcolor="#E3F2FD",
                border_radius=10,
                border=ft.Border(top=ft.BorderSide(2,"#2196F3"),right=ft.BorderSide(2,"#2196F3"),bottom=ft.BorderSide(2,"#2196F3"),left=ft.BorderSide(2,"#2196F3")),
                col={"xs": 12, "sm": 6, "md": 4},
            ),
            ft.Container(
                content=ft.Column([
                    ft.Text(T("low_stock") or "low_stock", size=12, color="#666666", text_align=ft.TextAlign.CENTER),
                    ft.Text(str(low_stock), size=20, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER, color="#F44336")
                ]),
                padding=10,
                bgcolor="#FFEBEE",
                border_radius=10,
                border=ft.Border(top=ft.BorderSide(2,"#F44336"),right=ft.BorderSide(2,"#F44336"),bottom=ft.BorderSide(2,"#F44336"),left=ft.BorderSide(2,"#F44336")),
                col={"xs": 12, "sm": 6, "md": 4},
            ),
            ft.Container(
                content=ft.Column([
                    ft.Text(T("total_value") or "total_value", size=12, color="#666666", text_align=ft.TextAlign.CENTER),
                    ft.Text(
                        str(UIHelpers.create_amount_text(total_value, 18, "bold") or ""),
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        text_align=ft.TextAlign.CENTER,
                        color="#4CAF50",
                    )
                ]),
                padding=10,
                bgcolor="#E8F5E8",
                border_radius=10,
                border=ft.Border(top=ft.BorderSide(2,"#4CAF50"),right=ft.BorderSide(2,"#4CAF50"),bottom=ft.BorderSide(2,"#4CAF50"),left=ft.BorderSide(2,"#4CAF50")),
                col={"xs": 12, "sm": 12, "md": 4},
            ),
        ])
    
    def show(self, selected_category_id=None):
        """عرض صفحة المخزون"""
        self.app.state["current_page"] = "inventory"
        self.app.state["main_content"].controls.clear()
        # حفظ القسم المختار في حالة التطبيق
        if not hasattr(self, "_selected_cat_id"):
            self._selected_cat_id = None
        if selected_category_id != "KEEP":
            self._selected_cat_id = selected_category_id

        if self.app.page and hasattr(self.app.page, 'appbar'):
            self.app.page.appbar = ft.AppBar(
                title=ft.Text(T("inventory_title") or "", size=20, weight=ft.FontWeight.BOLD),
                bgcolor="#2196F3",
                color="white",
                center_title=True,
                toolbar_height=60
            )
        
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()

        # ── جلب الأقسام لعرض الشريط العلوي ──
        cursor.execute("SELECT id, name, name_fr, name_en, icon FROM categories ORDER BY id")
        all_cats = cursor.fetchall()

        # ── جلب عدد الأصناف لكل قسم ──
        cursor.execute("""
            SELECT category_id, COUNT(*) 
            FROM items 
            GROUP BY category_id
        """)
        cat_counts = {row[0]: row[1] for row in cursor.fetchall()}

        # ── بناء أزرار الأقسام ──
        def make_cat_btn(cat_id, label, count, is_active):
            btn_color = "#1565C0" if is_active else "#E3F2FD"
            txt_color = "white" if is_active else "#1565C0"
            count_label = f" ({count})" if count else " (0)"
            text_controls: list[ft.Control] = [
                ft.Text(label, size=12, weight=ft.FontWeight.BOLD, color=txt_color,
                        text_align=ft.TextAlign.CENTER),
                ft.Text(count_label, size=10, color=txt_color,
                        text_align=ft.TextAlign.CENTER),
            ]
            return ft.Container(
                content=ft.Column(
                    text_controls,
                    spacing=2,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                bgcolor=btn_color,
                border_radius=10,
                padding=ft.Padding(left=10, top=8, right=10, bottom=8),
                border=ft.Border(
                    top=ft.BorderSide(2, "#1565C0"),
                    right=ft.BorderSide(2, "#1565C0"),
                    bottom=ft.BorderSide(2, "#1565C0"),
                    left=ft.BorderSide(2, "#1565C0"),
                ),
                on_click=lambda e, cid=cat_id: self.show(selected_category_id=cid),
                animate=ft.Animation(200, ft.AnimationCurve.EASE_OUT),
            )

        # زر "الكل"
        all_count = sum(cat_counts.values()) if cat_counts else 0
        cat_buttons: list[ft.Control] = [make_cat_btn(None, T("all_categories"), all_count, self._selected_cat_id is None)]
        for cid, cname, cfr, cen, cicon in all_cats:
            cnt = cat_counts.get(cid, 0)
            display_name = get_cat_display_name(cname, cfr, cen)
            cat_buttons.append(make_cat_btn(cid, f"{cicon} {display_name}", cnt, self._selected_cat_id == cid))

        # زر "إدارة الأقسام" للمدير فقط
        if self.app.state.get("user_role") == "admin":
            cat_buttons.append(
                ft.Container(
                    content=ft.Text(T("manage_categories") or "", size=11, color="#7B1FA2",
                                    text_align=ft.TextAlign.CENTER),
                    bgcolor="#F3E5F5",
                    border_radius=10,
                    padding=ft.Padding(left=8, top=8, right=8, bottom=8),
                    border=ft.Border(
                        top=ft.BorderSide(2, "#7B1FA2"),
                        right=ft.BorderSide(2, "#7B1FA2"),
                        bottom=ft.BorderSide(2, "#7B1FA2"),
                        left=ft.BorderSide(2, "#7B1FA2"),
                    ),
                    on_click=lambda e: self.show_manage_categories_dialog(),
                )
            )

        categories_bar = ft.Container(
            content=ft.Row(
                cat_buttons,
                scroll=ft.ScrollMode.AUTO,
                spacing=8,
            ),
            padding=ft.Padding(left=8, top=8, right=8, bottom=8),
            bgcolor="#EEF2FF",
            border_radius=10,
            margin=ft.Margin(left=0, top=0, right=0, bottom=6),
        )

        # ── جلب الأصناف مع فلتر القسم ──
        search_term = self.app.state["current_search_term"]
        if search_term and self._selected_cat_id is not None:
            cursor.execute('''
                SELECT i.id, i.name, i.price, 
                    COALESCE(SUM(t.quantity), 0) as quantity,
                    COALESCE(c.name, ?) as cat_name
                FROM items i
                LEFT JOIN transactions t ON i.id = t.item_id
                LEFT JOIN categories c ON i.category_id = c.id
                WHERE i.name LIKE ? AND i.category_id = ?
                GROUP BY i.id
                ORDER BY i.name
            ''', (T("no_category"), f"%{search_term}%", self._selected_cat_id))
        elif search_term:
            cursor.execute('''
                SELECT i.id, i.name, i.price, 
                    COALESCE(SUM(t.quantity), 0) as quantity,
                    COALESCE(c.name, ?) as cat_name
                FROM items i
                LEFT JOIN transactions t ON i.id = t.item_id
                LEFT JOIN categories c ON i.category_id = c.id
                WHERE i.name LIKE ?
                GROUP BY i.id
                ORDER BY i.name
            ''', (T("no_category"), f"%{search_term}%"))
        elif self._selected_cat_id is not None:
            cursor.execute('''
                SELECT i.id, i.name, i.price, 
                    COALESCE(SUM(t.quantity), 0) as quantity,
                    COALESCE(c.name, ?) as cat_name
                FROM items i
                LEFT JOIN transactions t ON i.id = t.item_id
                LEFT JOIN categories c ON i.category_id = c.id
                WHERE i.category_id = ?
                GROUP BY i.id
                ORDER BY i.name
            ''', (T("no_category"), self._selected_cat_id))
        else:
            cursor.execute('''
                SELECT i.id, i.name, i.price, 
                    COALESCE(SUM(t.quantity), 0) as quantity,
                    COALESCE(c.name, ?) as cat_name
                FROM items i
                LEFT JOIN transactions t ON i.id = t.item_id
                LEFT JOIN categories c ON i.category_id = c.id
                GROUP BY i.id
                ORDER BY i.name
            ''', (T("no_category"),))

        items = cursor.fetchall()
        cursor.execute('SELECT COUNT(*) FROM items')
        items_count = cursor.fetchone()[0]
        conn.close()
        
        rows = []
        for item in items:
            item_id, name, price, quantity, cat_name = item
            value = price * quantity
            
            if quantity < 5:
                quantity_color = "#F44336"
                quantity_bgcolor = "#FFEBEE"
            elif quantity < 10:
                quantity_color = "#FF9800"
                quantity_bgcolor = "#FFF3E0"
            else:
                quantity_color = "#4CAF50"
                quantity_bgcolor = "#E8F5E8"
            
            add_btn = UIHelpers.create_action_button("➕", "#4CAF50", 
                lambda e, item_id=item_id: self.show_add_quantity_dialog(e, item_id), T("add_qty_tooltip"))
            withdraw_btn = UIHelpers.create_action_button("➖", "#FF9800", 
                lambda e, item_id=item_id: self.show_withdraw_dialog(e, item_id), T("withdraw_qty_tooltip"))
            edit_btn = UIHelpers.create_action_button("✏️", "#2196F3", 
                lambda e, item_id=item_id, name=name, price=price: self.show_edit_item_dialog(e, item_id, name, price), T("edit_item_tooltip"))
            delete_btn = UIHelpers.create_action_button("🗑️", "#F44336", 
                lambda e, item_id=item_id: self.show_delete_dialog(e, item_id), T("delete_item_tooltip"))
            
            row = ft.DataRow(
                cells=[
                    ft.DataCell(ft.Container(ft.Column([
                        ft.Text(name, size=13),
                        ft.Text(f"🗂️ {cat_name}", size=10, color="#7B1FA2"),
                    ], spacing=2), width=150)),
                    ft.DataCell(UIHelpers.create_amount_text(price, 14)),
                    ft.DataCell(
                        ft.Container(
                            ft.Text(str(quantity), size=14, weight=ft.FontWeight.BOLD, color=quantity_color),
                            bgcolor=quantity_bgcolor,
                            padding=5,
                            border_radius=5,
                        )
                    ),
                    ft.DataCell(UIHelpers.create_amount_text(value, 14)),
                    ft.DataCell(
                        ft.Row([add_btn, withdraw_btn, edit_btn, delete_btn], spacing=5, alignment=ft.MainAxisAlignment.CENTER)
                    ),
                ]
            )
            rows.append(row)
        
        if rows:
            data_table = ft.DataTable(
                columns=[
                    ft.DataColumn(label=ft.Text(T("col_name") or "", size=14, weight=ft.FontWeight.BOLD), numeric=False),
                    ft.DataColumn(label=ft.Text(T("col_price") or "", size=14, weight=ft.FontWeight.BOLD), numeric=True),
                    ft.DataColumn(label=ft.Text(T("col_qty") or "", size=14, weight=ft.FontWeight.BOLD), numeric=True),
                    ft.DataColumn(label=ft.Text(T("col_value") or "", size=14, weight=ft.FontWeight.BOLD), numeric=True),
                    ft.DataColumn(label=ft.Text(T("col_actions") or "", size=14, weight=ft.FontWeight.BOLD), numeric=False),
                ],
                rows=rows,
                heading_row_color="#E3F2FD",
                heading_row_height=50,
                data_row_min_height=60,
                column_spacing=10,
                horizontal_margin=10,
                vertical_lines=ft.BorderSide(1, "#E0E0E0"),
                horizontal_lines=ft.BorderSide(1, "#E0E0E0"),
                width=800,
            )
            
            table_container = UIHelpers.create_scrollable_table(data_table, 350)
        else:
            table_container = ft.Container(
                content=ft.Column([
                    ft.Text(T("no_items") or "", size=16, color="grey", text_align=ft.TextAlign.CENTER)
                ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                height=200,
                bgcolor="#F5F5F5",
                border_radius=10,
            )
        
        search_controls: list[ft.Control] = [
                ft.Text(T("quick_search") or "", size=16, weight=ft.FontWeight.BOLD),
                ft.Row([
                    self.app.state["search_field"],
                    ft.FilledButton(
                        "🔍",
                        on_click=lambda _: self.search_items(),
                        height=45,
                        width=60,
                        style=ft.ButtonStyle(bgcolor="#4CAF50", color="white")
                    ),
                    ft.FilledButton(
                        "🗑️",
                        on_click=lambda _: self.clear_search(),
                        height=45,
                        width=60,
                        style=ft.ButtonStyle(bgcolor="#9E9E9E", color="white")
                    ),
                ]),
                ft.Text(
                    f"{T('results_count')} {items_count}" + 
                    (f" - {T('search_label')} '{self.app.state['current_search_term']}'" if self.app.state['current_search_term'] else ""),
                    size=12,
                    color="#666666",
                    text_align=ft.TextAlign.CENTER
                )
            ]
        search_container = ft.Container(
            content=ft.Column(controls=search_controls, spacing=10),
            padding=10,
            bgcolor="#F5F5F5",
            border_radius=10,
            margin=ft.Margin(left=0, top=0, right=0, bottom=10)
        )
        
        content = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(height=10),
                    ft.Container(
                        content=ft.Row(controls=[
                            ft.Text(T("items_list") or "", size=18, weight=ft.FontWeight.BOLD, expand=True),
                            ft.FilledButton(
                                T("refresh") or "",
                                on_click=lambda _: self.show(),
                                height=45,
                                width=110
                            )
                        ]),
                        padding=ft.Padding(left=10, top=5, right=10, bottom=5)
                    ),
                    # ── شريط الأقسام ──
                    ft.Text(T("categories_title") or "", size=14, weight=ft.FontWeight.BOLD, color="#1565C0"),
                    categories_bar,
                    search_container,
                    table_container,
                    self.build_inventory_stats(),
                    ft.Container(
                        content=UIHelpers.create_back_button(lambda _: (self.app.sales_menu.show() if self.app.state.get("user_role")=="sales" else (self.app.customer_dashboard.show() if self.app.state.get("user_role")=="customer" else self.app.main_menu.show()))),
                        padding=10,
                    ),
                    ft.Container(height=10)
                ],  # type: ignore[arg-type]
                scroll=ft.ScrollMode.ADAPTIVE,
                spacing=10
            ),
            margin=ft.Margin(left=0, top=0, right=0, bottom=20),
            padding=10
        )
        
        self.app.state["main_content"].controls = [content]
        if self.app.page:
            self.app.page.update()

    def show_manage_categories_dialog(self):
        """نافذة إدارة الأقسام — إضافة / تعديل / حذف مع دعم متعدد اللغات"""

        # الأقسام الافتراضية (محمية من الحذف)
        DEFAULT_CATS = {"معدات إلكترونية", "فواكه", "ملابس", "نعال رجالية", "مواد غذائية"}

        cats_list_col = ft.Column(spacing=6, scroll=ft.ScrollMode.ADAPTIVE)

        # ── مرجع للـ dialog الرئيسي ──
        dlg_ref: list[ft.AlertDialog | None] = [None]

        def _open_sub(sub_dlg):
            try:
                self.app.page.open(sub_dlg)
            except Exception:
                self.app.page.overlay.append(sub_dlg)
                sub_dlg.open = True
                self.app.page.update()

        def _close_sub(sub_dlg):
            try:
                self.app.page.close(sub_dlg)
            except Exception:
                sub_dlg.open = False
                self.app.page.update()

        # ════════════════════════════════════════════════════
        # دالة تحديث القائمة
        # ════════════════════════════════════════════════════
        def refresh_cats_list():
            c2 = DatabaseManager.get_connection(); cur2 = c2.cursor()
            cur2.execute("SELECT id, name, name_fr, name_en, icon FROM categories ORDER BY id")
            rows2 = cur2.fetchall()
            c2.close()
            cats_list_col.controls.clear()

            for cid2, cname2, cfr2, cen2, cicon2 in rows2:
                cc = DatabaseManager.get_connection(); ccc = cc.cursor()
                ccc.execute("SELECT COUNT(*) FROM items WHERE category_id=?", (cid2,))
                cnt2 = ccc.fetchone()[0]; cc.close()

                langs_parts = []
                if cfr2: langs_parts.append(f"🇫🇷 {cfr2}")
                if cen2: langs_parts.append(f"🇬🇧 {cen2}")
                langs_str = "  |  ".join(langs_parts)

                is_default = cname2 in DEFAULT_CATS

                # ── زر التعديل ──
                def make_edit_btn(cid, cname, cfr, cen, cicon):
                    def on_edit(e):
                        _show_edit_dialog(cid, cname, cfr, cen, cicon)
                    return ft.IconButton(
                        icon=ft.Icons.EDIT, icon_color="#1565C0", icon_size=18,
                        tooltip=T("edit_category"), on_click=on_edit,
                    )

                # ── زر الحذف ──
                def make_del_btn(cid, cname, cnt):
                    def on_delete(e):
                        _show_delete_confirm(cid, cname, cnt)
                    btn = ft.IconButton(
                        icon=ft.Icons.DELETE, icon_color="#F44336", icon_size=18,
                        tooltip=T("delete_category"), on_click=on_delete,
                    )
                    if is_default:
                        btn.disabled = True
                        btn.icon_color = "#BDBDBD"
                        btn.tooltip = T("cannot_delete_default")
                    return btn

                cats_list_col.controls.append(
                    ft.Container(
                        content=ft.Column(controls=[
                            ft.Row(controls=[
                                ft.Text(f"{cicon2} {cname2}", size=13, weight=ft.FontWeight.BOLD, expand=True),
                                ft.Text(f"({cnt2} {T('items_in_category')})", size=11, color="#666"),
                                make_edit_btn(cid2, cname2, cfr2, cen2, cicon2),
                                make_del_btn(cid2, cname2, cnt2),
                            ], spacing=2),
                            ft.Text(langs_str, size=10, color="#7B1FA2") if langs_str else ft.Container(height=0),
                        ], spacing=2),
                        bgcolor="#F3E5F5", border_radius=8,
                        padding=ft.Padding(left=10, top=6, right=10, bottom=6),
                        border=ft.Border(
                            top=ft.BorderSide(1,"#CE93D8"), right=ft.BorderSide(1,"#CE93D8"),
                            bottom=ft.BorderSide(1,"#CE93D8"), left=ft.BorderSide(1,"#CE93D8"),
                        ),
                    )
                )
            if self.app.page:
                self.app.page.update()

        # ════════════════════════════════════════════════════
        # نافذة التعديل
        # ════════════════════════════════════════════════════
        def _show_edit_dialog(cid, cname, cfr, cen, cicon):
            e_icon = ft.TextField(
                label="أيقونة", value=cicon or "📦",
                filled=True, border_radius=8, text_size=14, width=72,
            )
            e_ar = ft.TextField(
                label=T("category_name_ar"), value=cname or "",
                filled=True, border_radius=8, border_color="#7B1FA2",
                text_size=14, autofocus=True, expand=True,
            )
            e_fr = ft.TextField(
                label=T("category_name_fr"), value=cfr or "",
                hint_text=T("enter_category_name_fr"),
                filled=True, border_radius=8, border_color="#1565C0",
                text_size=14, expand=True,
            )
            e_en = ft.TextField(
                label=T("category_name_en"), value=cen or "",
                hint_text=T("enter_category_name_en"),
                filled=True, border_radius=8, border_color="#2E7D32",
                text_size=14, expand=True,
            )

            def do_save(ev):
                nm_ar = (e_ar.value or "").strip()
                nm_fr = (e_fr.value or "").strip() or None
                nm_en = (e_en.value or "").strip() or None
                ic    = (e_icon.value or "📦").strip()
                if not nm_ar:
                    UIHelpers.show_message(self.app.page, T("enter_category_name_ar"), "red")
                    return
                try:
                    c = DatabaseManager.get_connection(); cur = c.cursor()
                    cur.execute(
                        "UPDATE categories SET name=?, name_fr=?, name_en=?, icon=? WHERE id=?",
                        (nm_ar, nm_fr, nm_en, ic, cid)
                    )
                    c.commit(); c.close()
                    UIHelpers.show_message(self.app.page, T("category_updated"), "green")
                    _close_sub(edit_dlg)
                    refresh_cats_list()
                    self.show("KEEP")
                except Exception:
                    UIHelpers.show_message(self.app.page, T("category_exists"), "orange")

            edit_dlg = ft.AlertDialog(
                title=ft.Text(T("edit_category") or "", weight=ft.FontWeight.BOLD, color="#1565C0"),
                content=ft.Container(
                    content=ft.Column([
                        ft.Text(T("multilang_hint") or "", size=11, color="#888"),
                        ft.Row([e_icon, ft.Container(content=e_ar, expand=True)], spacing=8),
                        e_fr,
                        e_en,
                    ], spacing=10),
                    width=340, padding=10,
                ),
                actions=[
                    ft.FilledButton(
                        T("save"), on_click=do_save,
                        style=ft.ButtonStyle(bgcolor="#1565C0", color="white"),
                    ),
                    ft.TextButton(T("cancel"), on_click=lambda ev: _close_sub(edit_dlg)),
                ],
            )
            _open_sub(edit_dlg)

        # ════════════════════════════════════════════════════
        # نافذة تأكيد الحذف
        # ════════════════════════════════════════════════════
        def _show_delete_confirm(cid, cname, cnt):
            if cnt > 0:
                extra = "\n⚠️ {} {} — {}".format(
                    str(cnt),
                    T('items_in_category') or "",
                    T('delete_category_warn') or "",
                )
            else:
                extra = "\n" + (T('delete_category_warn') or "")

            def do_delete(ev):
                try:
                    c = DatabaseManager.get_connection(); cur = c.cursor()
                    # فك ربط الأصناف بهذا القسم
                    cur.execute("UPDATE items SET category_id=NULL WHERE category_id=?", (cid,))
                    cur.execute("DELETE FROM categories WHERE id=?", (cid,))
                    c.commit(); c.close()
                    UIHelpers.show_message(self.app.page, T("category_deleted"), "green")
                    _close_sub(del_dlg)
                    refresh_cats_list()
                    self.show("KEEP")
                except Exception as ex:
                    UIHelpers.show_message(self.app.page, f"⚠️ {ex}", "red")

            del_dlg = ft.AlertDialog(
                title=ft.Text(T("confirm_delete_category") or "", weight=ft.FontWeight.BOLD, color="#F44336"),
                content=ft.Text(
                    (T('delete_confirm_text') or "") + "\n«" + cname + "»" + extra,
                    size=13,
                ),
                actions=[
                    ft.FilledButton(
                        T("delete_btn"), on_click=do_delete,
                        style=ft.ButtonStyle(bgcolor="#F44336", color="white"),
                    ),
                    ft.TextButton(T("cancel"), on_click=lambda ev: _close_sub(del_dlg)),
                ],
            )
            _open_sub(del_dlg)

        # ════════════════════════════════════════════════════
        # حقول إضافة قسم جديد
        # ════════════════════════════════════════════════════
        new_icon_field = ft.TextField(
            label="أيقونة", value="📦",
            filled=True, border_radius=8, text_size=14, width=72,
        )
        new_name_ar_field = ft.TextField(
            label=T("category_name_ar"),
            hint_text=T("enter_category_name_ar"),
            filled=True, border_radius=8, border_color="#7B1FA2",
            text_size=14, autofocus=True, expand=True,
        )
        new_name_fr_field = ft.TextField(
            label=T("category_name_fr"),
            hint_text=T("enter_category_name_fr"),
            filled=True, border_radius=8, border_color="#1565C0",
            text_size=14, expand=True,
        )
        new_name_en_field = ft.TextField(
            label=T("category_name_en"),
            hint_text=T("enter_category_name_en"),
            filled=True, border_radius=8, border_color="#2E7D32",
            text_size=14, expand=True,
        )

        def add_new_category(e):
            nm_ar = (new_name_ar_field.value or "").strip()
            nm_fr = (new_name_fr_field.value or "").strip() or None
            nm_en = (new_name_en_field.value or "").strip() or None
            ic    = (new_icon_field.value or "📦").strip()
            if not nm_ar:
                UIHelpers.show_message(self.app.page, T("enter_category_name_ar"), "red")
                return
            try:
                c3 = DatabaseManager.get_connection(); cur3 = c3.cursor()
                cur3.execute(
                    "INSERT INTO categories (name, name_fr, name_en, icon) VALUES (?, ?, ?, ?)",
                    (nm_ar, nm_fr, nm_en, ic)
                )
                c3.commit(); c3.close()
                new_name_ar_field.value = ""
                new_name_fr_field.value = ""
                new_name_en_field.value = ""
                new_icon_field.value = "📦"
                UIHelpers.show_message(self.app.page, T("category_added"), "green")
                refresh_cats_list()
                self.show("KEEP")
            except Exception:
                UIHelpers.show_message(self.app.page, T("category_exists"), "orange")

        refresh_cats_list()

        add_category_controls: list[ft.Control] = [
            ft.Text(T("add_category") or "", size=13, weight=ft.FontWeight.BOLD, color="#7B1FA2"),
            ft.Text(T("multilang_hint") or "", size=11, color="#888"),
            ft.Row([
                new_icon_field,
                ft.Container(content=new_name_ar_field, expand=True),
            ], spacing=8),
            new_name_fr_field,
            new_name_en_field,
            ft.FilledButton(
                T("add_category") or "", on_click=add_new_category,
                style=ft.ButtonStyle(bgcolor="#7B1FA2", color="white"),
                width=280,
            ),
        ]
        category_header_controls: list[ft.Control] = [
            ft.Text(T("categories_title") or "", size=13, weight=ft.FontWeight.BOLD),
            ft.Text("  ✏️=تعديل  🗑️=حذف", size=10, color="#888"),
        ]
        dialog_content_controls: list[ft.Control] = [
            ft.Container(
                content=ft.Column(add_category_controls, spacing=8),
                bgcolor="#FAF0FF", border_radius=10,
                padding=ft.Padding(left=10, top=10, right=10, bottom=10),
                border=ft.Border(
                    top=ft.BorderSide(1,"#CE93D8"), right=ft.BorderSide(1,"#CE93D8"),
                    bottom=ft.BorderSide(1,"#CE93D8"), left=ft.BorderSide(1,"#CE93D8"),
                ),
            ),
            ft.Divider(height=10),
            ft.Row(category_header_controls),
            ft.Container(content=cats_list_col, height=240),
        ]

        dlg = ft.AlertDialog(
            title=ft.Text(T("manage_categories") or "", weight=ft.FontWeight.BOLD, color="#7B1FA2"),
            content=ft.Container(
                content=ft.Column(dialog_content_controls, spacing=10, scroll=ft.ScrollMode.ADAPTIVE),
                width=380, height=600,
            ),
            actions=[
                ft.TextButton(T("cancel") or "", on_click=lambda e: (
                    setattr(dlg, "open", False),
                    self.app.page.update(),
                    self.show("KEEP"),
                )),
            ],
        )
        dlg_ref[0] = dlg
        try:
            self.app.page.open(dlg)
        except Exception:
            self.app.page.overlay.append(dlg)
            dlg.open = True
            self.app.page.update()


# ==================== Add Item Page ====================
class AddItemPage:
    """صفحة إضافة صنف"""
    
    def __init__(self, app):
        self.app = app
    
    def show(self):
        """عرض صفحة إضافة صنف جديد"""
        self.app.state["current_page"] = "add_item"
        self.app.state["main_content"].controls.clear()
        
        if self.app.page and hasattr(self.app.page, 'appbar'):
            self.app.page.appbar = ft.AppBar(
                title=ft.Text(T("add_item_title"), size=20, weight="bold"),
                bgcolor="#4CAF50",
                color="white",
                center_title=True,
                toolbar_height=60
            )
        
        name_field = ft.TextField(
            label=T("item_name"),
            text_size=16,
            filled=True,
            border_radius=10,
            max_length=100,
            expand=True,
            border_color="#4CAF50"
        )
        
        price_field = ft.TextField(
            label=T("price"),
            keyboard_type=ft.KeyboardType.NUMBER,
            text_size=16,
            filled=True,
            border_radius=10,
            expand=True,
            border_color="#4CAF50"
        )
        
        quantity_field = ft.TextField(
            label=T("initial_qty"),
            keyboard_type=ft.KeyboardType.NUMBER,
            text_size=16,
            filled=True,
            border_radius=10,
            expand=True,
            hint_text=T("qty_hint"),
            border_color="#4CAF50"
        )

        # ── قائمة الأقسام ──
        conn_cat = DatabaseManager.get_connection()
        cursor_cat = conn_cat.cursor()
        cursor_cat.execute("SELECT id, name, name_fr, name_en, icon FROM categories ORDER BY id")
        _cats = cursor_cat.fetchall()
        conn_cat.close()
        category_options = [ft.dropdown.Option(key="", text=T("select_category"))]
        for _cid, _cname, _cfr, _cen, _cicon in _cats:
            _disp = get_cat_display_name(_cname, _cfr, _cen)
            category_options.append(ft.dropdown.Option(key=str(_cid), text=f"{_cicon} {_disp}"))
        category_dropdown = ft.Dropdown(
            label=T("category_label"),
            options=category_options,
            value="",
            filled=True,
            border_radius=10,
            border_color="#7B1FA2",
            expand=True,
            text_size=15,
        )
        
        def save_item(e):
            if not name_field.value.strip():
                UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_name')}", "red")
                return
            
            try:
                price = int(price_field.value or 0)
                quantity = int(quantity_field.value or 0)
                
                if price <= 0:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('price_positive')}", "red")
                    return

                # القسم المختار
                cat_val = (category_dropdown.value or "").strip()
                cat_id = int(cat_val) if cat_val else None
                
                conn = DatabaseManager.get_connection()
                cursor = conn.cursor()
                
                try:
                    cursor.execute(
                        "INSERT INTO items (name, price, category_id) VALUES (?, ?, ?)",
                        (name_field.value.strip(), price, cat_id)
                    )
                    _new_item_id = cursor.lastrowid
                    DatabaseManager.log_activity(
                        self.app.state.get("current_user",""),
                        self.app.state.get("current_user",""),
                        T("action_created"), "items", _new_item_id,
                        f"صنف جديد: {name_field.value.strip()} | السعر: {price:,}")
                    
                    if quantity > 0:
                        item_id = _new_item_id
                        cursor.execute(
                            "INSERT INTO transactions (item_id, quantity) VALUES (?, ?)",
                            (item_id, quantity)
                        )
                    
                    conn.commit()
                    conn.close()
                    name_field.value = ""
                    price_field.value = ""
                    quantity_field.value = ""
                    category_dropdown.value = ""
                    UIHelpers.show_message(self.app.page, f"✅ {T('item_added')}", "green")
                    self.app.inventory.show()
                    
                except sqlite3.IntegrityError:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('item_exists')}", "red")
                    conn.close()
                    
            except ValueError:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_nums')}", "red")
        
        content = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=20),
                    name_field,
                    ft.Container(height=10),
                    category_dropdown,
                    ft.Container(height=5),
                    ft.ResponsiveRow(
                        [
                            ft.Container(content=price_field, padding=5, col={"xs": 12, "sm": 6}),
                            ft.Container(content=quantity_field, padding=5, col={"xs": 12, "sm": 6}),
                        ],
                        spacing=5,
                        run_spacing=5
                    ),
                    ft.Container(height=30),
                    ft.Row([
                        ft.FilledButton(
                            T("add_continue"),
                            on_click=save_item,
                            height=50,
                            expand=True,
                            style=ft.ButtonStyle(bgcolor="#4CAF50", color="white", 
                                shape=ft.RoundedRectangleBorder(radius=10),
                                text_style=ft.TextStyle(size=16, weight="bold")
                            )
                        ),
                    ], spacing=10),
                    ft.Container(height=20),
                    ft.Container(
                        content=UIHelpers.create_back_button(lambda e: (self.app.sales_menu.show() if self.app.state.get("user_role")=="sales" else (self.app.customer_dashboard.show() if self.app.state.get("user_role")=="customer" else self.app.main_menu.show()))),
                    ),
                    ft.Container(height=10)
                ],
                scroll=ft.ScrollMode.ADAPTIVE,
                spacing=10,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER
            ),
            margin=ft.Margin(left=0, top=0, right=0, bottom=20),
            padding=10
        )
        
        self.app.state["main_content"].controls = [content]
        if self.app.page:
            self.app.page.update()

# ==================== Debts Manager ====================
class DebtManager:
    """مدير الديون"""

    def __init__(self, app):
        self.app = app

    def _auto_update_statuses(self):
        try:
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            today = datetime.now().strftime("%Y-%m-%d")
            cursor.execute("""UPDATE debts SET debt_status = 'late'
                WHERE paid = 0 AND next_payment_date IS NOT NULL AND next_payment_date != ''
                AND next_payment_date < ? AND debt_status != 'paid'""", (today,))
            cursor.execute("""UPDATE debts SET debt_status = 'incomplete'
                WHERE paid = 0 AND (next_payment_date IS NULL OR next_payment_date = '' OR next_payment_date >= ?)
                AND debt_status != 'paid'""", (today,))
            cursor.execute("UPDATE debts SET debt_status = 'paid' WHERE paid = 1")
            conn.commit()
            conn.close()
        except Exception as ex:
            print(f"Auto-update error: {ex}")

    def _get_status_info(self, debt_status, paid_status, next_payment_date):
        if paid_status == 1 or debt_status == 'paid':
            return T("status_paid"), "#4CAF50", "#E8F5E8"
        today = datetime.now().strftime("%Y-%m-%d")
        if next_payment_date and next_payment_date < today:
            return T("status_late"), "#F44336", "#FFEBEE"
        return T("status_incomplete"), "#FF9800", "#FFF3E0"

    def show_add_debt_dialog(self, e):
        """نافذة إضافة دين — بدون صور أو FilePicker لضمان التوافق"""
        customer_field = ft.TextField(
            label=T("customer_name"), text_size=14, autofocus=True,
            filled=True, border_radius=8, border_color="#FF9800"
        )
        phone_field = ft.TextField(
            label=T("debt_phone"), keyboard_type=ft.KeyboardType.PHONE,
            text_size=14, filled=True, border_radius=8, border_color="#FF9800"
        )
        amount_field = ft.TextField(
            label=T("total_amount_label"), keyboard_type=ft.KeyboardType.NUMBER,
            text_size=14, filled=True, border_radius=8, border_color="#FF9800"
        )
        paid_field = ft.TextField(
            label=T("paid_amount_label"), keyboard_type=ft.KeyboardType.NUMBER,
            value="0", text_size=14, filled=True, border_radius=8, border_color="#4CAF50"
        )
        remaining_text = ft.Text("", size=13, color="#F44336", weight="bold")
        date_field = ft.TextField(
            label=T("next_payment_date"), hint_text="2025-12-31",
            text_size=14, filled=True, border_radius=8, border_color="#2196F3"
        )
        description_field = ft.TextField(
            label=T("description"), text_size=14,
            multiline=True, min_lines=2, max_lines=3,
            filled=True, border_radius=8
        )
        national_id_field = ft.TextField(
            label=T("national_id_label"),
            text_size=14, filled=True, border_radius=8, border_color="#9C27B0"
        )
        city_field = ft.TextField(
            label=T("city_label"),
            text_size=14, filled=True, border_radius=8, border_color="#2196F3"
        )
        country_field = ft.TextField(
            label=T("country_label"),
            text_size=14, filled=True, border_radius=8, border_color="#2196F3"
        )
        address_field = ft.TextField(
            label=T("address_label"),
            text_size=14, multiline=True, min_lines=2, max_lines=3,
            filled=True, border_radius=8, border_color="#607D8B"
        )
        image_path_ref = [None]
        image_preview = ft.Text("", size=12, color="#9C27B0")

        def pick_image_clicked(e):
            # FilePicker not supported — show path input dialog instead
            path_field = ft.TextField(
                label="📷 " + ("مسار الصورة" if LangManager.current()=="ar" else ("Chemin image" if LangManager.current()=="fr" else "Image path")),
                width=300, filled=True, bgcolor="#FFF",
                hint_text="C:\\path\\to\\image.jpg",
            )
            def confirm_path(e2):
                p = (path_field.value or "").strip()
                if p and os.path.exists(p):
                    image_path_ref[0] = p
                    image_preview.value = f"📷 {os.path.basename(p)}"
                else:
                    image_path_ref[0] = p if p else None
                    image_preview.value = f"📷 {os.path.basename(p)}" if p else ""
                if self.app.page: self.app.page.update()
                dlg_img.open = False
                if dlg_img in self.app.page.overlay:
                    self.app.page.overlay.remove(dlg_img)
                self.app.page.update()
            dlg_img = ft.AlertDialog(
                title=ft.Text("📷 " + ("أدخل مسار الصورة" if LangManager.current()=="ar" else ("Entrez le chemin" if LangManager.current()=="fr" else "Enter image path"))),
                content=path_field,
                actions=[
                    ft.FilledButton(T("save"), on_click=confirm_path,
                        style=ft.ButtonStyle(bgcolor="#9C27B0", color="white")),
                    ft.TextButton(T("cancel"), on_click=lambda e: (
                        setattr(dlg_img, "open", False),
                        self.app.page.overlay.remove(dlg_img) if dlg_img in self.app.page.overlay else None,
                        self.app.page.update()
                    )),
                ]
            )
            self.app.page.overlay.append(dlg_img)
            dlg_img.open = True
            self.app.page.update()

        def calc_remaining(e=None):
            try:
                total = int(amount_field.value or 0)
                paid = int(paid_field.value or 0)
                rem = max(0, total - paid)
                remaining_text.value = f"{T('remaining_amount_label')}: {rem:,}"
                remaining_text.color = "#4CAF50" if rem == 0 else "#F44336"
                if self.app.page:
                    self.app.page.update()
            except:
                pass

        amount_field.on_change = calc_remaining
        paid_field.on_change = calc_remaining

        def save_debt(e):
            customer_name = customer_field.value.strip()
            phone = phone_field.value.strip()
            amount_text = amount_field.value.strip()
            paid_text = paid_field.value.strip()
            next_date = date_field.value.strip()
            description = description_field.value.strip()
            national_id = national_id_field.value.strip()
            city = city_field.value.strip()
            country = country_field.value.strip()
            address = address_field.value.strip()
            customer_image = image_path_ref[0]

            if not customer_name:
                UIHelpers.show_message(self.app.page, T("enter_customer"), "red")
                return
            if not amount_text:
                UIHelpers.show_message(self.app.page, T("enter_amount"), "red")
                return
            try:
                amount = int(amount_text)
                paid_amount = max(0, int(paid_text or 0))
                if amount <= 0:
                    UIHelpers.show_message(self.app.page, T("amount_positive"), "red")
                    return
                remaining = max(0, amount - paid_amount)
                is_paid = 1 if remaining <= 0 else 0
                today = datetime.now().strftime("%Y-%m-%d")
                if is_paid:
                    status = 'paid'
                elif next_date and next_date < today:
                    status = 'late'
                else:
                    status = 'incomplete'

                conn = DatabaseManager.get_connection()
                cursor = conn.cursor()
                debt_creator = self.app.state.get("current_user","")
                cursor.execute(
                    """INSERT INTO debts (customer_name, customer_phone, national_id,
                       customer_image, city, country, address,
                       amount, paid_amount, remaining_amount, description,
                       next_payment_date, debt_status, paid, created_by)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (customer_name, phone or None, national_id or None,
                     customer_image or None, city or None, country or None, address or None,
                     amount, paid_amount, remaining,
                     description or None, next_date or None,
                     status, is_paid, debt_creator)
                )
                did = cursor.lastrowid
                DatabaseManager.log_activity(
                    debt_creator, debt_creator, T('action_created'), 'debts', did,
                    f'دين #{did} | العميل: {customer_name} | المبلغ: {amount:,}')
                conn.commit()
                conn.close()
                try:
                    self.app.page.close(dialog)
                except Exception:
                    dialog.open = False
                    self.app.page.update()
                UIHelpers.show_message(self.app.page, f"✅ {T('debt_added')}", "green")
                self.show()
            except ValueError:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_num')}", "red")
            except Exception as ex:
                UIHelpers.show_message(self.app.page, f"⚠️ {str(ex)}", "red")

        def close_dialog(e):
            try:
                self.app.page.close(dialog)
            except Exception:
                dialog.open = False
                self.app.page.update()

        dialog = ft.AlertDialog(
            title=ft.Text(T("add_debt"), weight="bold"),
            content=ft.Container(
                content=ft.Column([
                    customer_field,
                    phone_field,
                    national_id_field,
                    ft.Row([
                        ft.Container(content=city_field, expand=True),
                        ft.Container(content=country_field, expand=True),
                    ], spacing=8),
                    address_field,
                    ft.Row([
                        ft.Container(content=amount_field, expand=True),
                        ft.Container(content=paid_field, expand=True),
                    ], spacing=8),
                    remaining_text,
                    date_field,
                    description_field,
                    ft.Row([
                        ft.FilledButton(
                            T("upload_image"),
                            on_click=pick_image_clicked,
                            height=40,
                            style=ft.ButtonStyle(bgcolor="#9C27B0", color="white")
                        ),
                        image_preview,
                    ], spacing=8),
                    ft.Row([
                        ft.FilledButton(
                            T("add"), on_click=save_debt,
                            height=45, expand=True,
                            style=ft.ButtonStyle(bgcolor="#4CAF50", color="white")
                        ),
                        ft.FilledButton(
                            T("cancel"),
                            on_click=close_dialog,
                            height=45, expand=True
                        ),
                    ], spacing=10),
                ], spacing=12, scroll=ft.ScrollMode.ADAPTIVE),
                width=340, height=560,
            )
        )
        try:
            self.app.page.open(dialog)
        except Exception:
            self.app.page.overlay.append(dialog)
            dialog.open = True
            self.app.page.update()

    def show_pay_debt_dialog(self, e, debt_id, customer_name, amount):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT remaining_amount, paid_amount FROM debts WHERE id = ?", (debt_id,))
        row = cursor.fetchone()
        conn.close()
        remaining_amount = row[0] if row and row[0] > 0 else amount
        paid_so_far = row[1] if row else 0

        temp_discount_percent = [0.0]
        temp_discount_amount = [0.0]

        pay_field = ft.TextField(
            label=f"{T('amount_field_label')} ({T('remaining_short')}: {remaining_amount:,})",
            value=str(remaining_amount),
            keyboard_type=ft.KeyboardType.NUMBER,
            text_size=14, autofocus=True, border_color="#4CAF50", filled=True, border_radius=8,
        )
        discount_field = ft.TextField(
            label=T("discount_rate_pct"),
            keyboard_type=ft.KeyboardType.NUMBER,
            text_size=13, filled=True, border_radius=8, hint_text="0",
        )
        discount_info = ft.Text("", size=12, color="#FF9800", weight="bold", visible=False)
        remaining_after_text = ft.Text("", size=13, color="#2196F3", weight="bold", visible=False)

        def update_display(e=None):
            try:
                pct = max(0, min(100, float(discount_field.value or 0)))
                disc = (remaining_amount * pct) / 100
                temp_discount_percent[0] = pct
                temp_discount_amount[0] = disc
                if disc > 0:
                    discount_info.value = f"{T('discount_amount_label')} {disc:,.0f}"
                    discount_info.visible = True
                    pay_field.value = str(int(remaining_amount - disc))
                else:
                    discount_info.visible = False
                    pay_field.value = str(remaining_amount)
            except:
                pass
            _preview(None)
            self.app.page.update()

        def _preview(e=None):
            try:
                paid_now = int(pay_field.value or 0)
                after = remaining_amount - paid_now
                if after > 0:
                    remaining_after_text.value = f"{T('remaining_after_pay')} {after:,}"
                    remaining_after_text.color = "#FF9800"
                else:
                    remaining_after_text.value = T("fully_paid_msg")
                    remaining_after_text.color = "#4CAF50"
                remaining_after_text.visible = True
            except:
                remaining_after_text.visible = False
            if self.app.page:
                self.app.page.update()

        discount_field.on_change = update_display
        pay_field.on_change = _preview
        _preview(None)

        def process_payment(e):
            try:
                paid_now = int(pay_field.value or 0)
                if paid_now <= 0:
                    UIHelpers.show_message(self.app.page, T("enter_valid_amount"), "red")
                    return
                disc = temp_discount_amount[0]
                max_payable = remaining_amount - disc
                if paid_now > max_payable + 1:
                    UIHelpers.show_message(self.app.page, f"{T('amount_too_large')} ({int(max_payable):,})", "red")
                    return
                new_remaining = remaining_amount - paid_now - disc
                new_paid = paid_so_far + paid_now
                is_fully_paid = new_remaining <= 0
                conn2 = DatabaseManager.get_connection()
                cur2 = conn2.cursor()
                if is_fully_paid:
                    cur2.execute(
                        "UPDATE debts SET paid_amount=?, remaining_amount=0, paid=1, paid_date=CURRENT_TIMESTAMP, debt_status='paid' WHERE id=?",
                        (amount, debt_id)
                    )
                else:
                    today = datetime.now().strftime("%Y-%m-%d")
                    cur2.execute("SELECT next_payment_date FROM debts WHERE id=?", (debt_id,))
                    r = cur2.fetchone()
                    nd = r[0] if r else None
                    new_status = 'late' if (nd and nd < today) else 'incomplete'
                    cur2.execute(
                        "UPDATE debts SET paid_amount=?, remaining_amount=?, debt_status=? WHERE id=?",
                        (new_paid, int(new_remaining), new_status, debt_id)
                    )
                conn2.commit()
                conn2.close()
                dialog.open = False
                self.app.page.update()
                if is_fully_paid:
                    UIHelpers.show_message(self.app.page, f"{T('debt_paid_full')} {customer_name}", "green")
                else:
                    UIHelpers.show_message(self.app.page, f"{T('payment_registered')} {paid_now:,} {T('remaining_after')} {int(new_remaining):,}", "blue")
                self.show()
            except Exception as ex:
                UIHelpers.show_message(self.app.page, f"{T('error_prefix')} {str(ex)}", "red")

        dialog = ft.AlertDialog(
            title=ft.Text(T("pay_debt_title"), weight="bold"),
            content=ft.Column([
                ft.Text(f"👤 {customer_name}", size=14, weight="bold"),
                ft.Row([
                    ft.Text(f"{T('total_debt_label')} {amount:,}", size=13, color="#666"),
                    ft.Text(f"{T('remaining_short')}: {remaining_amount:,}", size=13, color="#F44336", weight="bold"),
                ], spacing=8),
                ft.Divider(),
                discount_field, discount_info, pay_field, remaining_after_text,
                ft.Divider(),
                ft.Row([
                    ft.FilledButton(T("confirm_payment_btn"), on_click=process_payment,
                        height=45, expand=True, style=ft.ButtonStyle(bgcolor="#4CAF50", color="white")),
                    ft.FilledButton(T("cancel"),
                        on_click=lambda e: [setattr(dialog, 'open', False), self.app.page.update()],
                        height=45, expand=True),
                ], spacing=10),
            ], spacing=10, tight=True),
        )
        self.app.page.overlay.append(dialog)
        dialog.open = True
        self.app.page.update()

    def show_edit_debt_dialog(self, e, debt_id, current_name, current_amount, current_description):
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT customer_phone, next_payment_date, paid_amount FROM debts WHERE id=?", (debt_id,))
        row = cursor.fetchone()
        conn.close()
        current_phone = row[0] if row else ""
        current_next_date = row[1] if row else ""
        current_paid_amount = row[2] if row else 0

        customer_field = ft.TextField(label=T("customer_name"), value=current_name, text_size=14, autofocus=True, filled=True, border_radius=8)
        phone_field = ft.TextField(label=T("debt_phone"), value=current_phone or "", keyboard_type=ft.KeyboardType.PHONE, text_size=14, filled=True, border_radius=8)
        amount_field = ft.TextField(label=T("total_amount_label"), value=str(current_amount), keyboard_type=ft.KeyboardType.NUMBER, text_size=14, filled=True, border_radius=8)
        date_field = ft.TextField(label=T("next_payment_date"), value=current_next_date or "", hint_text="2025-12-31", text_size=14, filled=True, border_radius=8)
        description_field = ft.TextField(label=T("description"), value=current_description or "", text_size=14, multiline=True, min_lines=2, max_lines=3, filled=True, border_radius=8)

        def save_edit(e):
            new_name = customer_field.value.strip()
            phone = phone_field.value.strip()
            amount_text = amount_field.value.strip()
            next_date = date_field.value.strip()
            description = description_field.value.strip()
            if not new_name:
                UIHelpers.show_message(self.app.page, T("enter_customer"), "red")
                return
            if not amount_text:
                UIHelpers.show_message(self.app.page, T("enter_amount"), "red")
                return
            try:
                new_amount = int(amount_text)
                if new_amount <= 0:
                    UIHelpers.show_message(self.app.page, T("amount_positive"), "red")
                    return
                new_remaining = max(0, new_amount - current_paid_amount)
                is_paid = 1 if new_remaining <= 0 else 0
                today = datetime.now().strftime("%Y-%m-%d")
                if is_paid:
                    new_status = 'paid'
                elif next_date and next_date < today:
                    new_status = 'late'
                else:
                    new_status = 'incomplete'
                conn = DatabaseManager.get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    """UPDATE debts SET customer_name=?, customer_phone=?, amount=?,
                       remaining_amount=?, description=?, next_payment_date=?,
                       debt_status=?, paid=? WHERE id=?""",
                    (new_name, phone or None, new_amount, new_remaining,
                     description or None, next_date or None, new_status, is_paid, debt_id)
                )
                conn.commit()
                conn.close()
                dialog.open = False
                self.app.page.update()
                UIHelpers.show_message(self.app.page, f"✅ {T('item_edited')}", "green")
                self.show()
            except ValueError:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_num')}", "red")
            except Exception as ex:
                UIHelpers.show_message(self.app.page, f"⚠️ {str(ex)}", "red")

        dialog = ft.AlertDialog(
            title=ft.Text(T("edit_item_title"), weight="bold"),
            content=ft.Container(
                content=ft.Column([
                    customer_field, phone_field, amount_field, date_field, description_field,
                    ft.Row([
                        ft.FilledButton(T("save"), on_click=save_edit, height=45, expand=True,
                            style=ft.ButtonStyle(bgcolor="#2196F3", color="white")),
                        ft.FilledButton(T("cancel"),
                            on_click=lambda e: [setattr(dialog, 'open', False), self.app.page.update()],
                            height=45, expand=True),
                    ], spacing=10),
                ], spacing=12, scroll=ft.ScrollMode.ADAPTIVE),
                width=340, height=400,
            )
        )
        self.app.page.overlay.append(dialog)
        dialog.open = True
        self.app.page.update()

    def show_delete_debt_dialog(self, e, debt_id, customer_name):
        def confirm_delete(e):
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM debts WHERE id=?", (debt_id,))
            conn.commit()
            conn.close()
            dialog.open = False
            self.app.page.update()
            UIHelpers.show_message(self.app.page, f"✅ {T('item_deleted')} {customer_name}", "green")
            self.show()

        dialog = ft.AlertDialog(
            title=ft.Text(T("confirm_delete")),
            content=ft.Column([
                ft.Text(f"{T('confirm_delete')}: {customer_name}?", size=14),
                ft.Text(T("delete_warning"), size=12, color="red"),
                ft.Row([
                    ft.FilledButton(T("delete_btn"), on_click=confirm_delete,
                        expand=True, style=ft.ButtonStyle(bgcolor="#F44336", color="white")),
                    ft.FilledButton(T("cancel"),
                        on_click=lambda e: [setattr(dialog, 'open', False), self.app.page.update()],
                        expand=True),
                ], spacing=10),
            ], spacing=15)
        )
        self.app.page.overlay.append(dialog)
        dialog.open = True
        self.app.page.update()

    def build_debts_table(self, paid=None):
        """بناء قائمة الديون كبطاقات"""
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        if paid is None:
            cursor.execute("""SELECT id, customer_name, COALESCE(customer_phone,''), amount,
                COALESCE(paid_amount,0), COALESCE(remaining_amount,amount),
                description, date, COALESCE(next_payment_date,''), COALESCE(debt_status,'incomplete'), paid
                FROM debts ORDER BY
                CASE COALESCE(debt_status,'incomplete') WHEN 'late' THEN 0 WHEN 'incomplete' THEN 1 ELSE 2 END, date DESC""")
        elif paid:
            cursor.execute("""SELECT id, customer_name, COALESCE(customer_phone,''), amount,
                COALESCE(paid_amount,0), COALESCE(remaining_amount,0),
                description, date, COALESCE(next_payment_date,''), COALESCE(debt_status,'paid'), paid
                FROM debts WHERE paid=1 ORDER BY date DESC""")
        else:
            cursor.execute("""SELECT id, customer_name, COALESCE(customer_phone,''), amount,
                COALESCE(paid_amount,0), COALESCE(remaining_amount,amount),
                description, date, COALESCE(next_payment_date,''), COALESCE(debt_status,'incomplete'), paid
                FROM debts WHERE paid=0 ORDER BY
                CASE COALESCE(debt_status,'incomplete') WHEN 'late' THEN 0 ELSE 1 END, date DESC""")
        debts = cursor.fetchall()
        conn.close()

        if not debts:
            return ft.Container(
                content=ft.Column([
                    ft.Text("💸", size=48, color="grey", text_align="center"),
                    ft.Text(T("no_debts"), size=16, color="grey", text_align="center"),
                    ft.Container(height=10),
                    ft.FilledButton(T("add_debt"), on_click=lambda e: self.show_add_debt_dialog(e),
                        height=45, style=ft.ButtonStyle(bgcolor="#4CAF50", color="white")),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
                height=250,
            )

        cards = []
        today = datetime.now().strftime("%Y-%m-%d")
        for debt in debts:
            (debt_id, customer_name, phone, amount, paid_amount, remaining,
             description, date, next_date, debt_status, paid_status) = debt

            status_text, status_color, status_bg = self._get_status_info(debt_status, paid_status, next_date)
            try:
                formatted_date = datetime.strptime(date, "%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d")
            except:
                formatted_date = date or "-"

            progress = max(0.0, min(1.0, (paid_amount / amount) if amount > 0 else 0))
            border_color = {"paid": "#4CAF50", "late": "#F44336", "incomplete": "#FF9800"}.get(debt_status, "#FF9800")

            actions = []
            if paid_status == 0:
                actions.append(UIHelpers.create_action_button("💰", "#4CAF50",
                    lambda e, did=debt_id, cn=customer_name, am=amount: self.show_pay_debt_dialog(e, did, cn, am),
                    T("sales_tooltip")))
            actions.extend([
                UIHelpers.create_action_button("✏️", "#2196F3",
                    lambda e, did=debt_id, cn=customer_name, am=amount, desc=description:
                        self.show_edit_debt_dialog(e, did, cn, am, desc),
                    T("edit_debt_tooltip")),
                UIHelpers.create_action_button("🗑️", "#F44336",
                    lambda e, did=debt_id, cn=customer_name:
                        self.show_delete_debt_dialog(e, did, cn),
                    T("delete_debt_tooltip")),
            ])

            next_date_text = ""
            if next_date:
                next_date_text = f"⏰ {next_date}"

            card = ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Container(
                            content=ft.Text("👤", size=22),
                            width=44, height=44,
                            bgcolor=border_color,
                            border_radius=22,
                            padding=ft.Padding(left=8, top=8, right=8, bottom=8),
                        ),
                        ft.Column([
                            ft.Text(customer_name, size=14, weight="bold"),
                            ft.Text(f"📞 {phone}" if phone else "", size=11, color="#666"),
                        ], spacing=2, expand=True),
                        ft.Container(
                            content=ft.Text(status_text, size=11, weight="bold", color=status_color),
                            bgcolor=status_bg,
                            padding=ft.Padding(left=6, top=3, right=6, bottom=3),
                            border_radius=5,
                        ),
                    ], spacing=10),
                    ft.Row([
                        ft.Column([
                            ft.Text(T("total_amount_label"), size=10, color="#888"),
                            ft.Text(f"{amount:,}", size=13, weight="bold"),
                        ], spacing=1, expand=True),
                        ft.Column([
                            ft.Text(T("paid_amount_label"), size=10, color="#888"),
                            ft.Text(f"{paid_amount:,}", size=13, weight="bold", color="#4CAF50"),
                        ], spacing=1, expand=True),
                        ft.Column([
                            ft.Text(T("remaining_amount_label"), size=10, color="#888"),
                            ft.Text(f"{remaining:,}", size=13, weight="bold",
                                color="#F44336" if remaining > 0 else "#4CAF50"),
                        ], spacing=1, expand=True),
                    ], spacing=5),
                    ft.Container(
                        content=ft.Container(
                            width=999,
                            height=6,
                            bgcolor="#E0E0E0",
                            border_radius=3,
                            content=ft.Container(
                                width=999 * progress,
                                height=6,
                                bgcolor=border_color,
                                border_radius=3,
                            )
                        )
                    ),
                    ft.Row([
                        ft.Text(f"📅 {formatted_date}", size=10, color="#888", expand=True),
                        ft.Text(next_date_text, size=10,
                            color="#F44336" if (next_date and next_date < today) else "#2196F3"),
                    ]),
                    ft.Row(actions, spacing=5, alignment=ft.MainAxisAlignment.END),
                ], spacing=8),
                padding=12,
                bgcolor="white",
                border_radius=12,
                border=ft.Border(top=ft.BorderSide(2,border_color),right=ft.BorderSide(2,border_color),bottom=ft.BorderSide(2,border_color),left=ft.BorderSide(2,border_color)),
                margin=ft.Margin(left=0, top=0, right=0, bottom=8),
            )
            cards.append(card)

        return ft.Column(cards, spacing=0)

    def show(self):
        """عرض صفحة الديون"""
        self._auto_update_statuses()
        self.app.state["current_page"] = "debts"
        self.app.state["main_content"].controls.clear()

        if self.app.page and hasattr(self.app.page, 'appbar'):
            self.app.page.appbar = ft.AppBar(
                title=ft.Text(T("debts_title"), size=18, weight="bold"),
                bgcolor="#FF9800", color="white", center_title=True, toolbar_height=60
            )

        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COALESCE(SUM(remaining_amount),0) FROM debts WHERE paid=0")
        total_unpaid = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(DISTINCT customer_name) FROM debts WHERE paid=0")
        debtors_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM debts WHERE debt_status='late'")
        late_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM debts WHERE paid=1")
        paid_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM debts WHERE paid=0 AND COALESCE(debt_status,'incomplete')!='late'")
        unpaid_count = cursor.fetchone()[0]
        conn.close()

        late_banner_controls: list[ft.Control] = [
                ft.Text("⚠️", size=18),
                ft.Text(f"{T('late_alert')} ({late_count})", size=13, color="white", weight=ft.FontWeight.BOLD),
        ]
        late_banner = ft.Container(
            content=ft.Row(late_banner_controls, spacing=8),
            bgcolor="#F44336",
            padding=ft.Padding(left=15, top=10, right=15, bottom=10),
            border_radius=10,
            visible=late_count > 0,
            margin=ft.Margin(left=0, top=0, right=0, bottom=5),
        )

        table_container = ft.Container(content=self.build_debts_table(False))

        def refresh(paid_status=None):
            self._auto_update_statuses()
            table_container.content = self.build_debts_table(paid_status)
            self.app.page.update()

        stats = ft.ResponsiveRow([
            ft.Container(
                content=ft.Column([
                    ft.Text(T("total_debts"), size=11, color="#666", text_align="center"),
                    UIHelpers.create_amount_text(total_unpaid, 16, "bold"),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=10, bgcolor="#FFEBEE", border_radius=10,
                border=ft.Border(top=ft.BorderSide(2,"#F44336"),right=ft.BorderSide(2,"#F44336"),bottom=ft.BorderSide(2,"#F44336"),left=ft.BorderSide(2,"#F44336")), col={"xs": 6, "sm": 3},
            ),
            ft.Container(
                content=ft.Column([
                    ft.Text("👥", size=11, text_align="center"),
                    ft.Text(f"{debtors_count}", size=16, weight="bold", text_align="center", color="#FF9800"),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=10, bgcolor="#FFF3E0", border_radius=10,
                border=ft.Border(top=ft.BorderSide(2,"#FF9800"),right=ft.BorderSide(2,"#FF9800"),bottom=ft.BorderSide(2,"#FF9800"),left=ft.BorderSide(2,"#FF9800")), col={"xs": 6, "sm": 3},
            ),
            ft.Container(
                content=ft.Column([
                    ft.Text(T("late_label"), size=11, color="#666", text_align="center"),
                    ft.Text(f"{late_count}", size=16, weight="bold", text_align="center", color="#F44336"),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=10, bgcolor="#FFEBEE", border_radius=10,
                border=ft.Border(top=ft.BorderSide(2,"#F44336"),right=ft.BorderSide(2,"#F44336"),bottom=ft.BorderSide(2,"#F44336"),left=ft.BorderSide(2,"#F44336")), col={"xs": 6, "sm": 3},
            ),
            ft.Container(
                content=ft.Column([
                    ft.Text(T("paid_label"), size=11, color="#666", text_align="center"),
                    ft.Text(f"{paid_count}", size=16, weight="bold", text_align="center", color="#4CAF50"),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                padding=10, bgcolor="#E8F5E8", border_radius=10,
                border=ft.Border(top=ft.BorderSide(2,"#4CAF50"),right=ft.BorderSide(2,"#4CAF50"),bottom=ft.BorderSide(2,"#4CAF50"),left=ft.BorderSide(2,"#4CAF50")), col={"xs": 6, "sm": 3},
            ),
        ])

        filter_row = ft.Row([
            ft.FilledButton(T("unpaid_label"), on_click=lambda e: refresh(False),
                height=42, expand=True, style=ft.ButtonStyle(bgcolor="#FF9800", color="white")),
            ft.FilledButton(T("late_label"), on_click=lambda e: refresh_late(),
                height=42, expand=True, style=ft.ButtonStyle(bgcolor="#F44336", color="white")),
            ft.FilledButton(T("paid_label"), on_click=lambda e: refresh(True),
                height=42, expand=True, style=ft.ButtonStyle(bgcolor="#4CAF50", color="white")),
            ft.FilledButton("📋", on_click=lambda e: refresh(None),
                height=42, expand=True, style=ft.ButtonStyle(bgcolor="#607D8B", color="white")),
        ], spacing=8)

        def refresh_late():
            self._auto_update_statuses()
            conn2 = DatabaseManager.get_connection()
            cur2 = conn2.cursor()
            cur2.execute("""SELECT id, customer_name, COALESCE(customer_phone,''), amount,
                COALESCE(paid_amount,0), COALESCE(remaining_amount,amount),
                description, date, COALESCE(next_payment_date,''), COALESCE(debt_status,'incomplete'), paid
                FROM debts WHERE debt_status='late' ORDER BY date DESC""")
            debts = cur2.fetchall()
            conn2.close()
            if not debts:
                table_container.content = ft.Container(
                    content=ft.Text(T("no_debts") or "", size=16, color="grey", text_align="center"),
                    height=150,
                )
            else:
                table_container.content = self.build_debts_table(False)
            self.app.page.update()

        debt_header_controls: list[ft.Control] = [
            ft.Text(T("debts_title") or "", size=18, weight=ft.FontWeight.BOLD, expand=True),
            ft.FilledButton(T("add_debt") or "", on_click=lambda e: self.show_add_debt_dialog(e),
                height=42, style=ft.ButtonStyle(bgcolor="#4CAF50", color="white")),
        ]
        debt_page_controls: list[ft.Control] = [
                ft.Container(height=10),
                ft.Row(controls=debt_header_controls, alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                late_banner,
                stats,
                filter_row,
                table_container,
                ft.Container(height=20),
                UIHelpers.create_back_button(lambda _e: (self.app.sales_menu.show() if self.app.state.get("user_role")=="sales" else (self.app.customer_dashboard.show() if self.app.state.get("user_role")=="customer" else self.app.main_menu.show()))),
                ft.Container(height=15),
        ]
        content = ft.Container(
            content=ft.Column(controls=debt_page_controls, scroll=ft.ScrollMode.ADAPTIVE, spacing=10),
            padding=15,
            margin=ft.Margin(left=0, top=0, right=0, bottom=30),
        )

        self.app.state["main_content"].controls = [content]
        if self.app.page:
            self.app.page.update()

# ==================== Invoice Manager ====================
class InvoiceManager:
    """مدير الفواتير مع دعم التخفيضات"""
    
    def __init__(self, app):
        self.app = app
        self.selected_items = {}
        self.editing_invoice_id = None
        self.current_discount_percent = 0
    
    def show_pay_invoice_dialog_new(self, e, invoice_id, customer_name, total_amount, remaining_amount, discount_percent=0):
        """نافذة دفع فاتورة مع إمكانية إضافة تخفيض إضافي عند الدفع"""
        
        # جلب البيانات الحالية من قاعدة البيانات للتأكد من صحة remaining_amount
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT remaining_amount, paid_amount, total_amount, discount_percent, discount_amount FROM invoices WHERE id = ?', (invoice_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            # نستخدم دائماً remaining_amount من قاعدة البيانات لأنه الأدق
            remaining_amount = result[0]
            paid_so_far = result[1]
            original_total = result[2]
            existing_discount_pct = result[3] or 0
            existing_discount_amt = result[4] or 0
        else:
            paid_so_far = 0
            original_total = total_amount
            existing_discount_pct = discount_percent
            existing_discount_amt = 0
        
        # التخفيض الإضافي عند الدفع (يبدأ من صفر دائماً - لا نُعيد تطبيق الخصم القديم)
        temp_discount_percent = 0
        temp_discount_amount = 0
        
        # حقل إدخال المبلغ - يبدأ بـ remaining_amount الحقيقي
        amount_field = ft.TextField(
            label=f"{T('remaining_label2')} {remaining_amount:,}",
            value=str(remaining_amount),
            keyboard_type=ft.KeyboardType.NUMBER,
            width=200,
            text_size=14,
            autofocus=True
        )
        
        # discount field
        discount_field = ft.TextField(
            label=T("discount_rate_pct"),
            value="",
            keyboard_type=ft.KeyboardType.NUMBER,
            width=200,
            text_size=12,
            filled=True,
            border_radius=8,
            hint_text=T("discount")
        )
        
        discount_amount_text = ft.Text(
            value="",
            size=12,
            color="#FF9800",
            weight="bold",
            visible=False
        )
        
        new_total_after_discount = remaining_amount
        new_total_text = ft.Text(
            value="",
            size=13,
            color="#4CAF50",
            weight="bold",
            visible=False
        )
        
        def calculate_discount(e):
            """حساب التخفيض الإضافي عند تغيير النسبة"""
            nonlocal temp_discount_percent, temp_discount_amount, new_total_after_discount
            
            try:
                percent = float(discount_field.value or 0)
                
                if 0 <= percent <= 100:
                    temp_discount_percent = percent
                    temp_discount_amount = round((remaining_amount * percent) / 100)
                    
                    if temp_discount_amount > 0:
                        discount_amount_text.value = f"{T('discount_amount_label')} {temp_discount_amount:,}"
                        discount_amount_text.visible = True
                        
                        new_total_after_discount = remaining_amount - temp_discount_amount
                        new_total_text.value = f"{T('amount_after_discount')} {new_total_after_discount:,}"
                        new_total_text.visible = True
                        
                        # تحديث حقل المبلغ تلقائياً
                        amount_field.value = str(max(0, new_total_after_discount))
                        amount_field.label = f"{T('amount_after_label')} {new_total_after_discount:,}"
                    else:
                        discount_amount_text.visible = False
                        new_total_text.visible = False
                        amount_field.value = str(remaining_amount)
                        amount_field.label = f"{T('remaining_label2')} {remaining_amount:,}"
                        temp_discount_percent = 0
                        temp_discount_amount = 0
                else:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('discount')} 0-100%", "red")
                    discount_field.value = ""
                    temp_discount_percent = 0
                    temp_discount_amount = 0
                
                self.app.page.update()
                
            except ValueError:
                discount_amount_text.visible = False
                new_total_text.visible = False
                amount_field.value = str(remaining_amount)
                amount_field.label = f"💰 {T('remaining')}: {remaining_amount:,}"
                temp_discount_percent = 0
                temp_discount_amount = 0
                self.app.page.update()
        
        discount_field.on_change = calculate_discount
        
        def pay_invoice(e):
            try:
                amount = int(amount_field.value or 0)
                if amount <= 0:
                    UIHelpers.show_message(self.app.page, T("enter_valid_amount"), "red")
                    return
                
                # required amount = المتبقي بعد خصم أي تخفيض جديد يُضاف الآن
                # remaining_amount هو المبلغ الحقيقي المتبقي في قاعدة البيانات
                # temp_discount_amount هو خصم إضافي جديد يطلبه المستخدم عند الدفع
                required_amount = round(remaining_amount - temp_discount_amount)
                if required_amount < 0:
                    required_amount = 0
                if amount > required_amount + 1:  # +1 تسامح للتقريب
                    UIHelpers.show_message(self.app.page, f"{T('amount_too_large')} ({required_amount:,})", "red")
                    return
                
                if temp_discount_percent > 0:
                    def confirm_discount(e):
                        process_payment()
                        confirm_dialog.open = False
                    
                    def cancel_discount(e):
                        confirm_dialog.open = False
                        UIHelpers.show_message(self.app.page, T("discount_confirmation"), "orange")
                    
                    confirm_dialog = ft.AlertDialog(
                        title=ft.Text(T("confirm_discount_title")),
                        content=ft.Column([
                            ft.Text(T("customer_asked_discount"), size=14, weight="bold"),
                            ft.Text(f"{T('discount_rate')}: {temp_discount_percent}%", size=13, color="#FF9800"),
                            ft.Text(f"{T('discount_value')}: {temp_discount_amount:,.0f}", size=13, color="#FF9800"),
                            ft.Text(T("discount_confirmation"), size=12, color="red"),
                        ], spacing=10),
                        actions=[
                            ft.TextButton(T("confirm_yes"), on_click=confirm_discount),
                            ft.TextButton(T("confirm_no"), on_click=cancel_discount),
                        ],
                        actions_alignment=ft.MainAxisAlignment.CENTER,
                    )
                    
                    self.app.page.overlay.append(confirm_dialog)
                    confirm_dialog.open = True
                    self.app.page.update()
                    return
                
                process_payment()
                
            except Exception as ex:
                UIHelpers.show_message(self.app.page, f"{T('error_prefix')} {str(ex)}", "red")
        
        def process_payment():
            try:
                amount = int(amount_field.value or 0)
                
                conn = DatabaseManager.get_connection()
                cursor = conn.cursor()
                
                if temp_discount_percent > 0:
                    cursor.execute('''
                        UPDATE invoices 
                        SET discount_percent = ?, discount_amount = COALESCE(discount_amount,0) + ?
                        WHERE id = ?
                    ''', (temp_discount_percent, temp_discount_amount, invoice_id))
                
                # الخصم الجديد + المبلغ المدفوع = المبلغ المُسقط من remaining
                total_deduction = amount + int(temp_discount_amount)
                cursor.execute('''
                    UPDATE invoices 
                    SET paid_amount = paid_amount + ?, 
                        remaining_amount = MAX(0, remaining_amount - ?)
                    WHERE id = ?
                ''', (amount, total_deduction, invoice_id))
                
                cursor.execute('SELECT remaining_amount FROM invoices WHERE id = ?', (invoice_id,))
                new_remaining = cursor.fetchone()[0]
                
                if new_remaining <= 0:
                    cursor.execute(
                        "UPDATE invoices SET paid = 1, is_finalized = 1, paid_date = CURRENT_TIMESTAMP WHERE id = ?",
                        (invoice_id,)
                    )
                
                payment_note = f"{T('discount_applied')} {temp_discount_percent}% = {temp_discount_amount:,.0f}" if temp_discount_percent > 0 else ""
                cursor.execute('''
                    INSERT INTO payments (invoice_id, customer_name, amount_paid, discount_percent, discount_amount, payment_note)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (invoice_id, customer_name, amount, temp_discount_percent, temp_discount_amount, payment_note))
                
                conn.commit()
                conn.close()
                
                dialog.open = False
                self.app.page.update()
                
                success_msg = f"{T('invoice_paid_msg')} {amount:,} - {T('invoice_id_label')}{invoice_id}"
                if temp_discount_percent > 0:
                    success_msg += f" {T('discount_applied')} {temp_discount_percent}% = {temp_discount_amount:,.0f}"
                UIHelpers.show_message(self.app.page, success_msg, "green")
                self.show_new()
                
            except ValueError:
                UIHelpers.show_message(self.app.page, T("enter_valid_amount"), "red")
            except Exception as ex:
                UIHelpers.show_message(self.app.page, f"{T('error_prefix')} {str(ex)}", "red")
        
        dialog = ft.AlertDialog(
            title=ft.Text(T("pay_invoice_title")),
            content=ft.Column([
                ft.Text(f"👤 {T('customer')}: {customer_name}", size=14, weight="bold"),
                ft.Text(f"{T('invoice_id_label')}{invoice_id}", size=14),
                ft.Text(f"{T('total_label')} {total_amount:,}", size=14),
                ft.Text(f"{T('remaining_label2')} {remaining_amount:,}", size=14, color="#FF9800", weight="bold"),
                ft.Container(height=10),
                ft.Text (T("ReductionOptional"), size=13, weight="bold", color="#FF9800"),
                discount_field,
                discount_amount_text,
                new_total_text,
                ft.Divider(height=1),
                ft.Text(f"💳 {T('paid_amount')}", size=13, weight="bold"),
                amount_field,
                ft.Row([
                    ft.FilledButton(T("confirm_payment_btn"), on_click=pay_invoice, expand=True, style=ft.ButtonStyle(bgcolor="#4CAF50")),
                    ft.FilledButton(T("cancel"), on_click=lambda e: [setattr(dialog, 'open', False), self.app.page.update()], expand=True)
                ], spacing=10)
            ], spacing=10, scroll=ft.ScrollMode.ADAPTIVE, height=480)
        )
        
        self.app.page.overlay.append(dialog)
        dialog.open = True
        self.app.page.update()
    
    def show_invoice_details_new(self, e, invoice_id):
        """عرض تفاصيل الفاتورة مع معلومات التخفيض"""
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT customer_name, total_amount, date, paid, paid_amount, remaining_amount, 
                   customer_phone, discount_percent, discount_amount, is_finalized
            FROM invoices WHERE id = ?
        ''', (invoice_id,))
        
        invoice = cursor.fetchone()
        if not invoice:
            UIHelpers.show_message(self.app.page, f"⚠️ {T('no_invoices')}", "red")
            conn.close()
            return
        
        customer_name, total_amount, date, paid_status, paid_amount, remaining_amount, \
        customer_phone, discount_percent, discount_amount, is_finalized = invoice
        
        # total_amount في DB = الإجمالي بعد الخصم (هكذا يُحفظ عند الإنشاء)
        # الإجمالي الأصلي = total_amount + discount_amount
        discount_amount = discount_amount or 0
        discount_percent = discount_percent or 0
        original_total = total_amount + discount_amount  # الإجمالي قبل الخصم
        total_after_discount = total_amount               # الإجمالي بعد الخصم
        
        cursor.execute('''
            SELECT item_name, quantity, price, subtotal
            FROM invoice_items 
            WHERE invoice_id = ?
            ORDER BY id
        ''', (invoice_id,))
        
        items = cursor.fetchall()
        conn.close()
        
        try:
            invoice_date = datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
            formatted_date = invoice_date.strftime("%Y-%m-%d %H:%M")
        except:
            formatted_date = date
        
        invoice_details_content = ft.Column(
            spacing=10,
            scroll=ft.ScrollMode.ADAPTIVE,
            height=400
        )
        
        invoice_type_label = T("invoice_final") if (is_finalized == 1 or paid_status == 1) else T("invoice_draft")
        invoice_type_color = "#9C27B0" if (is_finalized == 1 or paid_status == 1) else "#FF9800"

        # تحديد حالة الفاتورة
        if paid_status == 1:
            status_label = T("paid_label")
            status_color = "#4CAF50"
            status_bg = "#E8F5E8"
        elif paid_amount > 0:
            status_label = T("paid_partial")
            status_color = "#FF9800"
            status_bg = "#FFF3E0"
        else:
            status_label = T("unpaid_label")
            status_color = "#F44336"
            status_bg = "#FFEBEE"

        def info_row(label, value_widget):
            return ft.Row([
                ft.Text(label, size=13, color="#555555", expand=True),
                value_widget,
            ])

        invoice_rows = [
            # شارة نوع الفاتورة (مبدئية / نهائية)
            ft.Container(
                content=ft.Text(
                    T("invoice_final") if (is_finalized == 1 or paid_status == 1) else T("invoice_draft"),
                    size=14, weight="bold", color=invoice_type_color
                ),
                bgcolor="#F3E5F5" if (is_finalized == 1 or paid_status == 1) else "#FFF3E0",
                padding=ft.Padding(left=12, top=6, right=12, bottom=6),
                border_radius=8,
                border=ft.Border(top=ft.BorderSide(1,invoice_type_color),right=ft.BorderSide(1,invoice_type_color),bottom=ft.BorderSide(1,invoice_type_color),left=ft.BorderSide(1,invoice_type_color)),
            ),
            ft.Divider(height=1, color="#E0E0E0"),
            info_row(f"{T('invoice_id_label')}", ft.Text(f"#{invoice_id}", size=13, weight="bold")),
            info_row(f"👤 {T('customer')}:", ft.Text(customer_name, size=13, weight="bold")),
            info_row(f"📞 {T('phone')}:", ft.Text(customer_phone if customer_phone else "—", size=13)),
            info_row(f"📅 {T('date_from')}:", ft.Text(formatted_date, size=13)),
            ft.Divider(height=1, color="#E0E0E0"),
            # ── 1. الإجمالي الأصلي ──
            info_row(T("original_total_label"), UIHelpers.create_amount_text(original_total, 13, "bold")),
        ]

        if discount_percent > 0 or discount_amount > 0:
            invoice_rows += [
                # ── 2. نسبة التخفيض ──
                info_row(
                    f"🏷️ {T('discount_rate')}:",
                    ft.Text(f"{discount_percent:.1f}%", size=13, weight="bold", color="#FF9800")
                ),
                # ── 3. قيمة التخفيض ──
                info_row(
                    f"💸 {T('discount_value')}:",
                    UIHelpers.create_amount_text(discount_amount, 13, "bold", "#FF9800")
                ),
                # ── 4. الإجمالي بعد التخفيض ──
                info_row(
                    f"✅ {T('total_after_discount_label')}:",
                    UIHelpers.create_amount_text(total_after_discount, 13, "bold", "#4CAF50")
                ),
            ]

        invoice_rows += [
            # ── 5. المبلغ المدفوع ──
            info_row(f"💳 {T('paid_amount')}:", UIHelpers.create_amount_text(paid_amount, 13, "bold", "#4CAF50")),
            # ── 6. المبلغ المتبقي ──
            info_row(f"⏳ {T('remaining')}:", UIHelpers.create_amount_text(remaining_amount, 13, "bold", "#F44336" if remaining_amount > 0 else "#4CAF50")),
            ft.Divider(height=1, color="#E0E0E0"),
            # ── 7. حالة الفاتورة ──
            ft.Row([
                ft.Text(f"{T('invoice_status_label')}:", size=13, color="#555555", expand=True),
                ft.Container(
                    content=ft.Text(status_label, size=12, weight="bold", color=status_color),
                    bgcolor=status_bg,
                    padding=ft.Padding(left=10, top=5, right=10, bottom=5),
                    border_radius=5,
                    border=ft.Border(top=ft.BorderSide(1,status_color),right=ft.BorderSide(1,status_color),bottom=ft.BorderSide(1,status_color),left=ft.BorderSide(1,status_color)),
                ),
            ]),
        ]

        invoice_info = ft.Container(
            content=ft.Column(invoice_rows, spacing=8),
            padding=12,
            bgcolor="#F5F5F5",
            border_radius=10,
            border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
        )
        
        invoice_details_content.controls.append(invoice_info)
        
        if items:
            items_header = ft.Container(
                content=ft.Text(T("items_list"), size=16, weight="bold"),
                padding=ft.Padding(left=0, top=10, right=0, bottom=5)
            )
            invoice_details_content.controls.append(items_header)
            
            items_table = ft.DataTable(
                columns=[
                    ft.DataColumn(ft.Text(T("col_name"), size=12, weight="bold"), numeric=False),
                    ft.DataColumn(ft.Text(T("col_qty"), size=12, weight="bold"), numeric=True),
                    ft.DataColumn(ft.Text(T("col_price"), size=12, weight="bold"), numeric=True),
                    ft.DataColumn(ft.Text(T("col_value"), size=12, weight="bold"), numeric=True),
                ],
                rows=[],
                heading_row_color="#E3F2FD",
                heading_row_height=40,
                data_row_min_height=35,
                column_spacing=5,
                horizontal_margin=5,
                width=350,
            )
            
            for item in items:
                item_name, quantity, price, subtotal = item
                items_table.rows.append(ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(item_name, size=11)),
                        ft.DataCell(ft.Text(str(quantity), size=11)),
                        ft.DataCell(UIHelpers.create_amount_text(price, 11)),
                        ft.DataCell(UIHelpers.create_amount_text(subtotal, 11)),
                    ]
                ))
            
            items_container = ft.Container(
                content=ft.Column([
                    ft.Row([items_table], scroll=ft.ScrollMode.ALWAYS),
                ], scroll=ft.ScrollMode.ADAPTIVE),
                height=min(200, len(items) * 40 + 50),
                border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                border_radius=10,
                padding=5,
            )
            
            invoice_details_content.controls.append(items_container)
        else:
            invoice_details_content.controls.append(
                ft.Container(
                    content=ft.Text(T("no_items"), size=14, color="grey", text_align="center"),
                    padding=10,
                )
            )
        
        buttons_row = ft.Row([
            ft.FilledButton(
                T("download_pdf"),
                on_click=lambda e: InvoicePDFGenerator.generate(invoice_id, self.app.page),
                height=40,
                width=120,
                style=ft.ButtonStyle(bgcolor="#1565C0", color="white",
                    text_style=ft.TextStyle(size=11))
            ),
            ft.FilledButton(
                "📋",
                on_click=lambda e: self.copy_invoice_content({
                    'id': invoice_id,
                    'customer_name': customer_name,
                    'date': formatted_date,
                    'total_amount': total_amount,
                    'discount_percent': discount_percent,
                    'discount_amount': discount_amount,
                    'total_after_discount': total_after_discount,
                    'paid_amount': paid_amount,
                    'remaining_amount': remaining_amount,
                    'paid_status': paid_status,
                    'items': items
                }),
                height=40,
                width=100,
                style=ft.ButtonStyle(bgcolor="#2196F3", color="white", 
                    text_style=ft.TextStyle(size=12)
                )
            ),
            ft.FilledButton(
                T("edit_item"),
                on_click=lambda e: self.show_edit_invoice_page(invoice_id),
                height=40,
                width=100,
                style=ft.ButtonStyle(bgcolor="#FF9800", color="white", 
                    text_style=ft.TextStyle(size=12)
                )
            ),
            ft.FilledButton(
                T("cancel"),
                on_click=lambda e: [setattr(dialog, 'open', False), self.app.page.update()],
                height=40,
                width=100,
                style=ft.ButtonStyle(
                    text_style=ft.TextStyle(size=12)
                )
            )
        ], spacing=10, alignment=ft.MainAxisAlignment.CENTER)
        
        invoice_details_content.controls.append(
            ft.Container(
                content=buttons_row,
                padding=ft.Padding(left=0, top=10, right=0, bottom=0),
            )
        )
        
        dialog = ft.AlertDialog(
            title=ft.Text(
                invoice_type_label,
                size=16,
                weight="bold",
                color=invoice_type_color,
            ),
            content=ft.Container(
                content=invoice_details_content,
                width=350,
                height=min(500, len(items) * 40 + 250),
            ),
            actions_alignment=ft.MainAxisAlignment.END
        )
        
        self.app.page.overlay.append(dialog)
        dialog.open = True
        self.app.page.update()
    
    def copy_invoice_content(self, invoice_data):
        """نسخ محتوى الفاتورة مع معلومات التخفيض"""
        try:
            text_to_copy = f"{T('invoice_id_label')}{invoice_data['id']}\n"
            text_to_copy += f"{T('customer')}: {invoice_data['customer_name']}\n"
            text_to_copy += f"📅 {invoice_data['date']}\n"
            text_to_copy += f"{T('total_label')} {invoice_data['total_amount']:,}\n"
            
            if invoice_data.get('discount_amount', 0) > 0:
                text_to_copy += f"🏷️ {T('discount')} {invoice_data['discount_percent']:.0f}%: -{invoice_data['discount_amount']:,}\n"
                text_to_copy += f"{T('amount_after_discount')} {invoice_data['total_after_discount']:,}\n"
            
            text_to_copy += f"{T('paid_amount')}: {invoice_data['paid_amount']:,}\n"
            text_to_copy += f"{T('remaining')}: {invoice_data['remaining_amount']:,}\n"
            text_to_copy += f"{T('paid_label') if invoice_data['paid_status'] == 1 else T('unpaid_label')}\n\n"
            text_to_copy += f"{T('items_list')}:\n"
            
            for item in invoice_data['items']:
                item_name, quantity, price, subtotal = item
                text_to_copy += f"- {item_name} x{quantity} = {subtotal:,} ({T('col_price')}: {price:,})\n"
            
            if self.app.page and hasattr(self.app.page, 'set_clipboard'):
                self.app.page.set_clipboard(text_to_copy)
                UIHelpers.show_message(self.app.page, f"✅ {T('invoice_saved')}", "green")
        except Exception as e:
            UIHelpers.show_message(self.app.page, f"{T('error_prefix')} {str(e)}", "red")
    
    def show_delete_invoice_dialog_new(self, e, invoice_id, customer_name):
        """نافذة حذف فاتورة"""
        if self.app.state.get("user_role") == "sales":
            _c=DatabaseManager.get_connection();_cur=_c.cursor()
            _cur.execute("SELECT is_finalized,paid FROM invoices WHERE id=?", (invoice_id,))
            _i=_cur.fetchone();_c.close()
            if _i and (_i[0]==1 or _i[1]==1):
                UIHelpers.show_message(self.app.page,T("cannot_delete_invoice"),"red"); return
        def confirm_delete(e):
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT item_id, quantity FROM invoice_items WHERE invoice_id = ?", (invoice_id,))
            invoice_items = cursor.fetchall()
            
            for item_id, quantity in invoice_items:
                cursor.execute(
                    "INSERT INTO transactions (item_id, quantity) VALUES (?, ?)",
                    (item_id, quantity)
                )
            
            cursor.execute("DELETE FROM payments WHERE invoice_id = ?", (invoice_id,))
            cursor.execute("DELETE FROM invoice_items WHERE invoice_id = ?", (invoice_id,))
            cursor.execute("DELETE FROM invoices WHERE id = ?", (invoice_id,))
            
            conn.commit()
            conn.close()
            
            dialog.open = False
            self.app.page.update()
            UIHelpers.show_message(self.app.page, f"✅ {T('item_deleted')} #{invoice_id}", "green")
            self.show_new()
        
        dialog = ft.AlertDialog(
            title=ft.Text(T("delete_invoice_title")),
            content=ft.Column([
                ft.Text(f"{T('delete_invoice_text')} #{invoice_id} {T('for_customer')} {customer_name}?", size=14),
                ft.Text(T("delete_warning"), size=12, color="red"),
                ft.Row([
                    ft.FilledButton(T("delete_btn"), on_click=confirm_delete, expand=True, style=ft.ButtonStyle(bgcolor="#F44336")),
                    ft.FilledButton(T("cancel"), on_click=lambda e: [setattr(dialog, 'open', False), self.app.page.update()], expand=True)
                ], spacing=10)
            ], spacing=15)
        )
        
        self.app.page.overlay.append(dialog)
        dialog.open = True
        self.app.page.update()
    
    def show_delete_customer_dialog(self, e, customer_name):
        """نافذة حذف عميل"""
        def confirm_delete(e):
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT id FROM invoices WHERE customer_name = ?", (customer_name,))
            invoices = cursor.fetchall()
            
            for invoice in invoices:
                invoice_id = invoice[0]
                cursor.execute("SELECT item_id, quantity FROM invoice_items WHERE invoice_id = ?", (invoice_id,))
                invoice_items = cursor.fetchall()
                
                for item_id, quantity in invoice_items:
                    cursor.execute(
                        "INSERT INTO transactions (item_id, quantity) VALUES (?, ?)",
                        (item_id, quantity)
                    )
            
            cursor.execute("DELETE FROM payments WHERE customer_name = ?", (customer_name,))
            cursor.execute("DELETE FROM invoice_items WHERE invoice_id IN (SELECT id FROM invoices WHERE customer_name = ?)", (customer_name,))
            cursor.execute("DELETE FROM invoices WHERE customer_name = ?", (customer_name,))
            
            conn.commit()
            conn.close()
            dialog.open = False
            self.app.page.update()
            UIHelpers.show_message(self.app.page, f"✅ {T('item_deleted')} {customer_name}", "green")
            self.show_new()
        
        dialog = ft.AlertDialog(
            title=ft.Text(T("delete_customer_title")),
            content=ft.Column([
                ft.Text(f"{T('confirm_delete')}: {customer_name}?", size=14),
                ft.Text(T("delete_warning"), size=12, color="red"),
                ft.Row([
                    ft.FilledButton(T("delete_btn"), on_click=confirm_delete, expand=True, style=ft.ButtonStyle(bgcolor="#F44336")),
                    ft.FilledButton(T("cancel"), on_click=lambda e: [setattr(dialog, 'open', False), self.app.page.update()], expand=True)
                ], spacing=10)
            ], spacing=15)
        )
        
        self.app.page.overlay.append(dialog)
        dialog.open = True
        self.app.page.update()
    
    def show_create_invoice_page_new(self):
        """صفحة إنشاء فاتورة جديدة مع إمكانية إضافة تخفيض"""
        self.app.state["current_page"] = "create_invoice"
        self.app.state["main_content"].controls.clear()
        self.editing_invoice_id = None
        self.current_discount_percent = 0
        
        if self.app.page and hasattr(self.app.page, 'appbar'):
            self.app.page.appbar = ft.AppBar(
                title=ft.Text(T("invoice_draft"), size=20, weight="bold"),
                bgcolor="#009688",
                color="white",
                center_title=True,
                toolbar_height=60
            )
        
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT customer_name FROM invoices ORDER BY customer_name")
        existing_customers = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        customer_dropdown = ft.Dropdown(
            label=T("ConfusedCustomer"),
            options=[ft.dropdown.Option(customer) for customer in existing_customers],
            text_size=16,
            filled=True,
            border_radius=10,
            expand=True,
            border_color="#009688"
        )
        
        new_customer_field = ft.TextField(
            label=T("NewCustomer"),
            text_size=16,
            filled=True,
            border_radius=10,
            expand=True,
            border_color="#009688"
        )
        
        customer_phone_field = ft.TextField(
            label=T("PhoneNumber"),
            text_size=16,
            filled=True,
            border_radius=10,
            expand=True,
            border_color="#009688",
            keyboard_type=ft.KeyboardType.PHONE
        )
        
        discount_field = ft.TextField(
            label=T("discount_rate_pct"),
            keyboard_type=ft.KeyboardType.NUMBER,
            width=200,
            text_size=12,
            filled=True,
            border_radius=8,
            hint_text=T("discount")
        )
        
        discount_amount_text = ft.Text(
            value="",
            size=12,
            color="#FF9800",
            weight="bold",
            visible=False
        )
        
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT i.id, i.name, i.price, COALESCE(SUM(t.quantity), 0) as quantity
            FROM items i
            LEFT JOIN transactions t ON i.id = t.item_id
            GROUP BY i.id
            ORDER BY i.name
        ''')
        all_available_items = cursor.fetchall()
        conn.close()
        
        self.selected_items = {}
        selected_items_table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text(T("col_name"), size=12, weight="bold"), numeric=False),
                ft.DataColumn(ft.Text(T("col_qty"), size=12, weight="bold"), numeric=True),
                ft.DataColumn(ft.Text(T("col_price"), size=12, weight="bold"), numeric=True),
                ft.DataColumn(ft.Text(T("col_value"), size=12, weight="bold"), numeric=True),
                ft.DataColumn(ft.Text(T("col_actions"), size=12, weight="bold"), numeric=False),
            ],
            rows=[],
            heading_row_color="#E3F2FD",
            heading_row_height=40,
            data_row_min_height=35,
            column_spacing=5,
            horizontal_margin=5,
            width=350,
        )
        
        total_amount_text = ft.Text(f"{T('total_label')} 0", size=18, weight="bold", color="#009688")
        
        def calculate_total_with_discount():
            subtotal = sum(item['subtotal'] for item in self.selected_items.values())
            
            discount_percent = 0
            try:
                if discount_field.value:
                    discount_percent = float(discount_field.value)
                    if discount_percent < 0:
                        discount_percent = 0
                    if discount_percent > 100:
                        discount_percent = 100
                        discount_field.value = "100"
            except:
                discount_percent = 0
            
            discount_amount = (subtotal * discount_percent) / 100 if discount_percent > 0 else 0
            total = subtotal - discount_amount
            
            if discount_percent > 0:
                discount_amount_text.value = f"{T('discount_value')}: {discount_amount:,.0f}"
                discount_amount_text.visible = True
                total_amount_text.value = f"{T('total_after_discount_label')}: {total:,.0f}"
            else:
                discount_amount_text.visible = False
                total_amount_text.value = f"{T('total_label')} {total:,.0f}"
            
            self.current_discount_percent = discount_percent
            
            if self.app.page:
                self.app.page.update()
            
            return total, discount_percent, discount_amount
        
        def update_total():
            calculate_total_with_discount()
        
        discount_field.on_change = lambda e: update_total()
        
        def on_customer_dropdown_change(e):
            if customer_dropdown.value:
                new_customer_field.value = customer_dropdown.value
                self.app.page.update()
        
        customer_dropdown.on_change = on_customer_dropdown_change
        
        item_quantity_fields = {}
        
        def add_item_to_invoice(item_id, item_name, item_price, max_quantity):
            try:
                quantity_field = item_quantity_fields.get(item_id)
                if not quantity_field:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_qty')}", "red")
                    return
                    
                qty = int(quantity_field.value or 0)
                if qty <= 0:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_qty')}", "red")
                    return
                
                if qty > max_quantity:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('available_qty')} {max_quantity} {T('only')}", "red")
                    return
                
                if item_id in self.selected_items:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('name_exists')}: {item_name}", "orange")
                    return
                
                subtotal = qty * item_price
                self.selected_items[item_id] = {
                    'name': item_name,
                    'price': item_price,
                    'quantity': qty,
                    'subtotal': subtotal
                }
                
                selected_items_table.rows.append(ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(item_name, size=12)),
                        ft.DataCell(ft.Text(str(qty), size=12)),
                        ft.DataCell(UIHelpers.create_amount_text(item_price, 12)),
                        ft.DataCell(UIHelpers.create_amount_text(subtotal, 12)),
                        ft.DataCell(
                            ft.FilledButton(
                                "🗑️",
                                on_click=lambda e, iid=item_id: remove_item(iid),
                                height=30,
                                width=40,
                                style=ft.ButtonStyle(bgcolor="#F44336", color="white", 
                                    shape=ft.RoundedRectangleBorder(radius=5),
                                    padding=ft.Padding(left=0, top=0, right=0, bottom=0)
                                )
                            )
                        ),
                    ]
                ))
                
                quantity_field.value = ""
                
                update_total()
                self.app.page.update()
                UIHelpers.show_message(self.app.page, f"✅ {T('item_added')}: {item_name}", "green")
                
            except ValueError:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_num')}", "red")
        
        def remove_item(item_id_to_remove):
            if item_id_to_remove in self.selected_items:
                item_name = self.selected_items[item_id_to_remove]['name']
                del self.selected_items[item_id_to_remove]
                
                new_rows = []
                for row in selected_items_table.rows:
                    cell_content = row.cells[0].content
                    if isinstance(cell_content, ft.Text) and cell_content.value != item_name:
                        new_rows.append(row)
                
                selected_items_table.rows = new_rows
                
                update_total()
                self.app.page.update()
                UIHelpers.show_message(self.app.page, f"✅ {T('item_deleted')}", "green")
        
        def create_invoice(e):
            customer_name = new_customer_field.value.strip() if new_customer_field.value.strip() else customer_dropdown.value
            if not customer_name:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_customer')}", "red")
                return
            
            if not self.selected_items:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('no_items')}", "red")
                return
            
            subtotal = sum(item['subtotal'] for item in self.selected_items.values())
            total, discount_percent, discount_amount = calculate_total_with_discount()
            
            # إذا الإجمالي بعد الخصم = 0 → فاتورة مدفوعة
            is_paid = 1 if total <= 0 else 0
            paid_amount_init = total if is_paid else 0
            remaining_init = 0 if is_paid else total
            
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            
            try:
                creator = self.app.state.get("current_user","")
                cursor.execute('''
                    INSERT INTO invoices (
                        customer_name, customer_phone, total_amount, paid_amount,
                        remaining_amount, items_list, discount_percent, discount_amount,
                        paid, is_finalized, created_by
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (customer_name, customer_phone_field.value.strip(), total, paid_amount_init,
                      remaining_init, json.dumps(self.selected_items), discount_percent, discount_amount,
                      is_paid, is_paid, creator))
                
                invoice_id = cursor.lastrowid
                DatabaseManager.log_activity(
                    creator, creator, T('action_created'), 'invoices', invoice_id,
                    f'فاتورة #{invoice_id} للعميل: {customer_name} | الإجمالي: {total:,}')
                
                for item_id, item_data in self.selected_items.items():
                    cursor.execute('''
                        INSERT INTO invoice_items (invoice_id, item_id, item_name, quantity, price, subtotal)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (invoice_id, item_id, item_data['name'], item_data['quantity'], 
                        item_data['price'], item_data['subtotal']))
                    
                    cursor.execute(
                        "INSERT INTO transactions (item_id, quantity) VALUES (?, ?)",
                        (item_id, -item_data['quantity'])
                    )
                
                conn.commit()
                conn.close()
                
                self.selected_items = {}
                selected_items_table.rows = []
                discount_field.value = ""
                discount_amount_text.visible = False
                self.current_discount_percent = 0
                
                success_msg = f"✅ {T('invoice_saved')} #{invoice_id}"
                if discount_percent > 0:
                    success_msg += f" {T('discount_applied')} {discount_percent:.0f}% = {discount_amount:,.0f}"
                UIHelpers.show_message(self.app.page, success_msg, "green")
                self.show_new()
                
            except Exception as ex:
                UIHelpers.show_message(self.app.page, f"{T('error_prefix')} {str(ex)}", "red")
                if conn:
                    conn.close()
        
        search_field = ft.TextField(
            hint_text= T("lookingFor"),
            text_size=14,
            filled=True,
            border_radius=10,
            expand=True,
            border_color="#4CAF50",
            content_padding=10,
            on_change=lambda e: filter_items(e)
        )
        
        clear_search_button = ft.Container(
            content=ft.Text("❌", size=20, color="#F44336"),
            on_click=lambda e: clear_search(),
            tooltip=T("delete_btn"),
            visible=False,
            padding=ft.Padding(left=5, top=5, right=5, bottom=5),
            border_radius=5,
            ink=True
        )
        
        filtered_items = all_available_items.copy()
        
        def filter_items(e):
            search_text = search_field.value.lower().strip() if search_field.value else ""
            
            if search_text:
                filtered_items.clear()
                for item in all_available_items:
                    item_id, name, price, quantity = item
                    if search_text in name.lower():
                        filtered_items.append(item)
                
                clear_search_button.visible = True
                items_header_text.value = f"{T('ItemsAvailable')} ({len(filtered_items)})"
            else:
                filtered_items.clear()
                filtered_items.extend(all_available_items)
                clear_search_button.visible = False
                items_header_text.value = T("ItemsAvailable")
            
            rebuild_items_list()
            self.app.page.update()
        
        def clear_search():
            search_field.value = ""
            clear_search_button.visible = False
            
            filtered_items.clear()
            filtered_items.extend(all_available_items)
            
            items_header_text.value = T("ItemsAvailable")
            rebuild_items_list()
            self.app.page.update()
        
        items_list_container = ft.Container()
        items_header_text = ft.Text( T("ItemsAvailable"), size=16, weight="bold")
        
        def rebuild_items_list():
            if filtered_items:
                items_list = ft.Column(
                    spacing=5,
                    scroll=ft.ScrollMode.ADAPTIVE
                )
                
                for item_id, name, price, quantity in filtered_items:
                    quantity_field = ft.TextField(
                        value="",
                        hint_text=T("col_qty"),
                        width=80,
                        height=35,
                        text_size=12,
                        text_align=ft.TextAlign.CENTER,
                        keyboard_type=ft.KeyboardType.NUMBER,
                        border_radius=5,
                        content_padding=5,
                        dense=True
                    )
                    
                    item_quantity_fields[item_id] = quantity_field
                    
                    item_row = ft.Container(
                        content=ft.Row([
                            ft.Container(
                                content=ft.Column([
                                    ft.Text(name, size=12, weight="bold"),
                                    ft.Row([
                                        ft.Text(T("Price"), size=11, color="#666666"),
                                        UIHelpers.create_amount_text(price, 11),
                                        ft.Text(T("Stock1"), size=11, color="#666666"),
                                        ft.Text(str(quantity), size=11, color="#4CAF50" if quantity > 0 else "#F44336"),
                                    ], spacing=5)
                                ], spacing=3),
                                expand=True
                            ),
                            quantity_field,
                            ft.Container(width=5),
                            ft.FilledButton(
                                "➕",
                                on_click=lambda e, iid=item_id, iname=name, iprice=price, iqty=quantity: 
                                    add_item_to_invoice(iid, iname, iprice, iqty),
                                height=35,
                                width=50,
                                style=ft.ButtonStyle(bgcolor="#4CAF50", color="white", 
                                    shape=ft.RoundedRectangleBorder(radius=5),
                                    padding=ft.Padding(left=0, top=0, right=0, bottom=0)
                                )
                            )
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        padding=ft.Padding(left=5, top=8, right=5, bottom=8),
                        border=ft.Border(bottom=ft.BorderSide(1, "#E0E0E0")),
                    )
                    
                    items_list.controls.append(item_row)
                
                items_scroll_container = ft.Container(
                    content=items_list,
                    height=240,
                    border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                    border_radius=10,
                    padding=5,
                )
                
                items_list_container.content = items_scroll_container
            else:
                items_list_container.content = ft.Container(
                    content=ft.Column([
                        ft.Text(T("no_items"), size=12, color="grey", text_align="center"),
                        ft.Text(T("search_hint"), size=10, color="grey", text_align="center"),
                    ], spacing=5, alignment=ft.MainAxisAlignment.CENTER),
                    height=240,
                    border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                    border_radius=10,
                    padding=10,
                )
        
        available_items_container = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Row([
                        search_field,
                        ft.Container(width=5),
                        clear_search_button,
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    padding=ft.Padding(left=0, top=0, right=0, bottom=10)
                ),
                items_header_text,
                ft.Divider(height=1, color="#E0E0E0"),
                items_list_container,
            ], spacing=10),
            height=320,
            border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
            border_radius=10,
            padding=10,
            margin=10,
        )
        
        rebuild_items_list()
        
        content = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=10),
                    customer_dropdown,
                    new_customer_field,
                    customer_phone_field,
                    ft.Text(T("discount_rate"), size=14, weight="bold", color="#FF9800"),
                    ft.Row([discount_field], alignment=ft.MainAxisAlignment.START),
                    discount_amount_text,
                    ft.Container(height=15),
                    available_items_container,
                    ft.Container(height=15),
                    ft.Text(T("items_list"), size=16, weight="bold"),
                    ft.Container(
                        content=ft.Column([
                            ft.Row([selected_items_table], scroll=ft.ScrollMode.ALWAYS),
                        ], scroll=ft.ScrollMode.ADAPTIVE),
                        height=240,
                        border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                        border_radius=10,
                        padding=5,
                    ),
                    ft.Container(height=15),
                    ft.Container(
                        content=total_amount_text,
                    ),
                    ft.Container(height=20),
                    ft.Row([
                        ft.FilledButton(
                            T("CreateAnInvoice"),
                            on_click=create_invoice,
                            height=50,
                            expand=True,
                            style=ft.ButtonStyle(bgcolor="#009688", color="white", 
                                shape=ft.RoundedRectangleBorder(radius=10),
                                text_style=ft.TextStyle(size=16, weight="bold")
                            )
                        ),
                    ], spacing=10),
                    ft.Container(height=15),
                    ft.Container(
                        content=UIHelpers.create_back_button(lambda e: self.show_new()),
                    ),
                    ft.Container(height=10)
                ],
                scroll=ft.ScrollMode.ADAPTIVE,
                spacing=10
            ),
            margin=ft.Margin(left=0, top=0, right=0, bottom=20),
            padding=10
        )
        
        self.app.state["main_content"].controls = [content]
        if self.app.page:
            self.app.page.update()
    
    def show_edit_invoice_page(self, invoice_id):
        """صفحة تعديل فاتورة موجودة"""
        if self.app.state.get("user_role") == "sales":
            _c=DatabaseManager.get_connection();_cur=_c.cursor()
            _cur.execute("SELECT is_finalized,paid FROM invoices WHERE id=?", (invoice_id,))
            _i=_cur.fetchone();_c.close()
            if _i and (_i[0]==1 or _i[1]==1):
                UIHelpers.show_message(self.app.page,T("cannot_edit_invoice"),"red"); return
        self.app.state["current_page"] = "edit_invoice" 
        self.app.state["main_content"].controls.clear()
        self.editing_invoice_id = invoice_id
        
        if self.app.page and hasattr(self.app.page, 'appbar'):
            self.app.page.appbar = ft.AppBar(
                title=ft.Text(T("edit_item_title"), size=20, weight="bold"),
                bgcolor="#FF9800",
                color="white",
                center_title=True,
                toolbar_height=60
            )
        
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT customer_name, customer_phone, total_amount, paid, paid_amount, remaining_amount, discount_percent, discount_amount, is_finalized
            FROM invoices WHERE id = ?
        ''', (invoice_id,))
        
        invoice_data = cursor.fetchone()
        if not invoice_data:
            UIHelpers.show_message(self.app.page, f"⚠️ {T('no_invoices')}", "red")
            conn.close()
            self.show_new()
            return
        
        customer_name, customer_phone, total_amount, paid_status, paid_amount, remaining_amount, discount_percent, discount_amount, is_finalized = invoice_data
        
        cursor.execute('''
            SELECT item_id, item_name, quantity, price, subtotal
            FROM invoice_items WHERE invoice_id = ?
        ''', (invoice_id,))
        
        current_items = cursor.fetchall()
        conn.close()
        
        if is_finalized == 1 or paid_status == 1:
            UIHelpers.show_message(self.app.page, f"🔒 {T('paid_label')} - {T('invoice_saved')}", "red")
            self.show_new()
            return
        
        self.selected_items = {}
        for item in current_items:
            item_id, item_name, quantity, price, subtotal = item
            self.selected_items[item_id] = {
                'name': item_name,
                'price': price,
                'quantity': quantity,
                'subtotal': subtotal
            }
        
        self.current_discount_percent = discount_percent
        
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT customer_name FROM invoices ORDER BY customer_name")
        existing_customers = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        customer_dropdown = ft.Dropdown(
            label=T("ConfusedCustomer"),
            options=[ft.dropdown.Option(customer) for customer in existing_customers],
            value=customer_name,
            text_size=16,
            filled=True,
            border_radius=10,
            expand=True,
            border_color="#FF9800"
        )
        
        new_customer_field = ft.TextField(
            label=T("NewCustomer"),
            value=customer_name,
            text_size=16,
            filled=True,
            border_radius=10,
            expand=True,
            border_color="#FF9800"
        )
        
        customer_phone_field = ft.TextField(
            label=T("PhoneNumber"),
            value=customer_phone if customer_phone else "",
            text_size=16,
            filled=True,
            border_radius=10,
            expand=True,
            border_color="#FF9800",
            keyboard_type=ft.KeyboardType.PHONE
        )
        
        discount_field = ft.TextField(
            label=T("RedutionRate"),
            value=str(int(discount_percent)) if discount_percent > 0 else "",
            keyboard_type=ft.KeyboardType.NUMBER,
            width=200,
            text_size=12,
            filled=True,
            border_radius=8,
            hint_text=T("discount")
        )
        
        discount_amount_text = ft.Text(
            value= f"{T('discount_value')}: {discount_amount:,.0f}" if discount_amount > 0 else "",
            size=12,
            color="#FF9800",
            weight="bold",
            visible=discount_amount > 0
        )
        
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT i.id, i.name, i.price, COALESCE(SUM(t.quantity), 0) as quantity
            FROM items i
            LEFT JOIN transactions t ON i.id = t.item_id
            GROUP BY i.id
            ORDER BY i.name
        ''')
        all_available_items = cursor.fetchall()
        conn.close()
        
        selected_items_table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text(T("col_name"), size=12, weight="bold"), numeric=False),
                ft.DataColumn(ft.Text(T("col_qty"), size=12, weight="bold"), numeric=True),
                ft.DataColumn(ft.Text(T("col_price"), size=12, weight="bold"), numeric=True),
                ft.DataColumn(ft.Text(T("col_value"), size=12, weight="bold"), numeric=True),
                ft.DataColumn(ft.Text(T("col_actions"), size=12, weight="bold"), numeric=False),
            ],
            rows=[],
            heading_row_color="#E3F2FD",
            heading_row_height=40,
            data_row_min_height=35,
            column_spacing=5,
            horizontal_margin=5,
            width=350,
        )
        
        for item_id, item_data in self.selected_items.items():
            selected_items_table.rows.append(ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(item_data['name'], size=12)),
                    ft.DataCell(ft.Text(str(item_data['quantity']), size=12)),
                    ft.DataCell(UIHelpers.create_amount_text(item_data['price'], 12)),
                    ft.DataCell(UIHelpers.create_amount_text(item_data['subtotal'], 12)),
                    ft.DataCell(
                        ft.FilledButton(
                            "🗑️",
                            on_click=lambda e, iid=item_id: remove_item(iid),
                            height=30,
                            width=40,
                            style=ft.ButtonStyle(bgcolor="#F44336", color="white", 
                                shape=ft.RoundedRectangleBorder(radius=5),
                                padding=ft.Padding(left=0, top=0, right=0, bottom=0)
                            )
                        )
                    ),
                ]
            ))
        
        total_amount_text = ft.Text(
            f"{T('total_label')} {total_amount - discount_amount:,.0f}" if discount_amount > 0 else f"{T('total_label')} {total_amount:,}", 
            size=18, 
            weight="bold", 
            color="#FF9800"
        )
        
        def calculate_total_with_discount():
            subtotal = sum(item['subtotal'] for item in self.selected_items.values())
            
            discount_percent = 0
            try:
                if discount_field.value:
                    discount_percent = float(discount_field.value)
                    if discount_percent < 0:
                        discount_percent = 0
                    if discount_percent > 100:
                        discount_percent = 100
                        discount_field.value = "100"
            except:
                discount_percent = 0
            
            discount_amt = (subtotal * discount_percent) / 100 if discount_percent > 0 else 0
            total = subtotal - discount_amt
            
            if discount_percent > 0:
                discount_amount_text.value = f"{T('discount_value')}: {discount_amt:,.0f}"
                discount_amount_text.visible = True
                total_amount_text.value = f"{T('total_after_discount_label')}: {total:,.0f}"
            else:
                discount_amount_text.visible = False
                total_amount_text.value = f"{T('total_label')} {total:,.0f}"
            
            self.current_discount_percent = discount_percent
            
            if self.app.page:
                self.app.page.update()
            
            return total, discount_percent, discount_amt
        
        def update_total():
            calculate_total_with_discount()
        
        discount_field.on_change = lambda e: update_total()
        
        def on_customer_dropdown_change(e):
            if customer_dropdown.value:
                new_customer_field.value = customer_dropdown.value
                self.app.page.update()
        
        customer_dropdown.on_change = on_customer_dropdown_change
        
        item_quantity_fields = {}
        
        def add_item_to_invoice(item_id, item_name, item_price, max_quantity):
            try:
                quantity_field = item_quantity_fields.get(item_id)
                if not quantity_field:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_qty')}", "red")
                    return
                    
                qty = int(quantity_field.value or 0)
                if qty <= 0:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_qty')}", "red")
                    return
                
                current_qty_in_invoice = self.selected_items.get(item_id, {}).get('quantity', 0)
                available_qty = max_quantity + current_qty_in_invoice
                
                if qty > available_qty:
                    UIHelpers.show_message(self.app.page, f"⚠️ {T('available_qty')} {available_qty} {T('only')}", "red")
                    return
                
                subtotal = qty * item_price
                self.selected_items[item_id] = {
                    'name': item_name,
                    'price': item_price,
                    'quantity': qty,
                    'subtotal': subtotal
                }
                
                new_rows = []
                item_found = False
                for row in selected_items_table.rows:
                    cell_content = row.cells[0].content
                    if isinstance(cell_content, ft.Text) and cell_content.value == item_name:
                        new_rows.append(ft.DataRow(
                            cells=[
                                ft.DataCell(ft.Text(item_name, size=12)),
                                ft.DataCell(ft.Text(str(qty), size=12)),
                                ft.DataCell(UIHelpers.create_amount_text(item_price, 12)),
                                ft.DataCell(UIHelpers.create_amount_text(subtotal, 12)),
                                ft.DataCell(
                                    ft.FilledButton(
                                        "🗑️",
                                        on_click=lambda e, iid=item_id: remove_item(iid),
                                        height=30,
                                        width=40,
                                        style=ft.ButtonStyle(bgcolor="#F44336", color="white", 
                                            shape=ft.RoundedRectangleBorder(radius=5),
                                            padding=ft.Padding(left=0, top=0, right=0, bottom=0)
                                        )
                                    )
                                ),
                            ]
                        ))
                        item_found = True
                    else:
                        new_rows.append(row)
                
                if not item_found:
                    new_rows.append(ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(item_name, size=12)),
                            ft.DataCell(ft.Text(str(qty), size=12)),
                            ft.DataCell(UIHelpers.create_amount_text(item_price, 12)),
                            ft.DataCell(UIHelpers.create_amount_text(subtotal, 12)),
                            ft.DataCell(
                                ft.FilledButton(
                                    "🗑️",
                                    on_click=lambda e, iid=item_id: remove_item(iid),
                                    height=30,
                                    width=40,
                                    style=ft.ButtonStyle(bgcolor="#F44336", color="white", 
                                        shape=ft.RoundedRectangleBorder(radius=5),
                                        padding=ft.Padding(left=0, top=0, right=0, bottom=0)
                                    )
                                )
                            ),
                        ]
                    ))
                
                selected_items_table.rows = new_rows
                
                quantity_field.value = ""
                
                update_total()
                self.app.page.update()
                UIHelpers.show_message(self.app.page, f"{T('item_updated')} ({item_name})", "green")
                
            except ValueError:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_valid_num')}", "red")
        
        def remove_item(item_id_to_remove):
            if item_id_to_remove in self.selected_items:
                item_name = self.selected_items[item_id_to_remove]['name']
                del self.selected_items[item_id_to_remove]
                
                new_rows = []
                for row in selected_items_table.rows:
                    cell_content = row.cells[0].content
                    if isinstance(cell_content, ft.Text) and cell_content.value != item_name:
                        new_rows.append(row)
                
                selected_items_table.rows = new_rows
                
                update_total()
                self.app.page.update()
                UIHelpers.show_message(self.app.page, f"✅ {T('item_deleted')}", "green")
        
        def save_invoice_changes(e):
            new_customer_name = new_customer_field.value.strip() if new_customer_field.value.strip() else customer_dropdown.value
            if not new_customer_name:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('enter_customer')}", "red")
                return
            
            if not self.selected_items:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('no_items')}", "red")
                return
            
            new_total, new_discount_percent, new_discount_amount = calculate_total_with_discount()
            
            # إذا الإجمالي بعد الخصم = 0 → فاتورة مدفوعة
            is_paid = 1 if new_total <= 0 else 0
            new_remaining = 0 if is_paid else new_total
            new_paid_amt = new_total if is_paid else 0
            
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            
            try:
                for old_item in current_items:
                    old_item_id, old_item_name, old_quantity, old_price, old_subtotal = old_item
                    cursor.execute(
                        "INSERT INTO transactions (item_id, quantity) VALUES (?, ?)",
                        (old_item_id, old_quantity)
                    )
                
                cursor.execute("DELETE FROM invoice_items WHERE invoice_id = ?", (invoice_id,))
                
                cursor.execute('''
                    UPDATE invoices 
                    SET customer_name = ?, customer_phone = ?, total_amount = ?, 
                        remaining_amount = ?, paid_amount = ?, paid = ?, is_finalized = ?,
                        items_list = ?, discount_percent = ?, discount_amount = ?
                    WHERE id = ?
                ''', (new_customer_name, customer_phone_field.value.strip(), new_total, 
                     new_remaining, new_paid_amt, is_paid, is_paid,
                     json.dumps(self.selected_items), new_discount_percent, new_discount_amount, invoice_id))
                
                for item_id, item_data in self.selected_items.items():
                    cursor.execute('''
                        INSERT INTO invoice_items (invoice_id, item_id, item_name, quantity, price, subtotal)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (invoice_id, item_id, item_data['name'], item_data['quantity'], 
                         item_data['price'], item_data['subtotal']))
                    
                    cursor.execute(
                        "INSERT INTO transactions (item_id, quantity) VALUES (?, ?)",
                        (item_id, -item_data['quantity'])
                    )
                
                conn.commit()
                conn.close()
                
                self.selected_items = {}
                
                success_msg = f"✅ {T('item_edited')} #{invoice_id}"
                if new_discount_percent > 0:
                    success_msg += f" {T('discount_applied')} {new_discount_percent:.0f}% = {new_discount_amount:,.0f}"
                UIHelpers.show_message(self.app.page, success_msg, "green")
                self.show_new()
                
            except Exception as ex:
                UIHelpers.show_message(self.app.page, f"{T('error_prefix')} {str(ex)}", "red")
                if conn:
                    conn.close()
        
        search_field = ft.TextField(
            hint_text=  T("lookingForItem"),
            text_size=14,
            filled=True,
            border_radius=10,
            expand=True,
            border_color="#FF9800",
            content_padding=10,
            on_change=lambda e: filter_items(e)
        )
        
        clear_search_button = ft.Container(
            content=ft.Text("❌", size=20, color="#F44336"),
            on_click=lambda e: clear_search(),
            tooltip=T("delete_btn"),
            visible=False,
            padding=ft.Padding(left=5, top=5, right=5, bottom=5),
            border_radius=5,
            ink=True
        )
        
        filtered_items = all_available_items.copy()
        
        def filter_items(e):
            search_text = search_field.value.lower().strip() if search_field.value else ""
            
            if search_text:
                filtered_items.clear()
                for item in all_available_items:
                    item_id, name, price, quantity = item
                    if search_text in name.lower():
                        filtered_items.append(item)
                
                clear_search_button.visible = True
                items_header_text.value = f"{T('ItemsAvailable')} ({len(filtered_items)})"
            else:
                filtered_items.clear()
                filtered_items.extend(all_available_items)
                clear_search_button.visible = False
                items_header_text.value = T("ItemsAvailable")
            
            rebuild_items_list()
            self.app.page.update()
        
        def clear_search():
            search_field.value = ""
            clear_search_button.visible = False
            
            filtered_items.clear()
            filtered_items.extend(all_available_items)
            
            items_header_text.value = T("ItemsAvailable")
            rebuild_items_list()
            self.app.page.update()
        
        items_list_container = ft.Container()
        items_header_text = ft.Text(T("ItemsAvailable"), size=16, weight="bold")
        
        def rebuild_items_list():
            if filtered_items:
                items_list = ft.Column(
                    spacing=5,
                    scroll=ft.ScrollMode.ADAPTIVE
                )
                
                for item_id, name, price, quantity in filtered_items:
                    quantity_field = ft.TextField(
                        value="",
                        hint_text=T("col_qty"),
                        width=80,
                        height=35,
                        text_size=12,
                        text_align=ft.TextAlign.CENTER,
                        keyboard_type=ft.KeyboardType.NUMBER,
                        border_radius=5,
                        content_padding=5,
                        dense=True
                    )
                    
                    if item_id in self.selected_items:
                        quantity_field.hint_text = f"{T('available_qty')} {self.selected_items[item_id]['quantity']}"
                    
                    item_quantity_fields[item_id] = quantity_field
                    
                    item_row = ft.Container(
                        content=ft.Row([
                            ft.Container(
                                content=ft.Column([
                                    ft.Text(name, size=12, weight="bold"),
                                    ft.Row([
                                        ft.Text(T("Price"), size=11, color="#666666"),
                                        UIHelpers.create_amount_text(price, 11),
                                        ft.Text(T("Stock1"), size=11, color="#666666"),
                                        ft.Text(str(quantity), size=11, color="#4CAF50" if quantity > 0 else "#F44336"),
                                    ], spacing=5)
                                ], spacing=3),
                                expand=True
                            ),
                            quantity_field,
                            ft.Container(width=5),
                            ft.FilledButton(
                                "➕",
                                on_click=lambda e, iid=item_id, iname=name, iprice=price, iqty=quantity: 
                                    add_item_to_invoice(iid, iname, iprice, iqty),
                                height=35,
                                width=50,
                                style=ft.ButtonStyle(bgcolor="#4CAF50", color="white", 
                                    shape=ft.RoundedRectangleBorder(radius=5),
                                    padding=ft.Padding(left=0, top=0, right=0, bottom=0)
                                )
                            )
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        padding=ft.Padding(left=5, top=8, right=5, bottom=8),
                        border=ft.Border(bottom=ft.BorderSide(1, "#E0E0E0")),
                    )
                    
                    items_list.controls.append(item_row)
                
                items_scroll_container = ft.Container(
                    content=items_list,
                    height=240,
                    border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                    border_radius=10,
                    padding=5,
                )
                
                items_list_container.content = items_scroll_container
            else:
                items_list_container.content = ft.Container(
                    content=ft.Column([
                        ft.Text(T("no_items"), size=12, color="grey", text_align="center"),
                        ft.Text(T("search_hint"), size=10, color="grey", text_align="center"),
                    ], spacing=5, alignment=ft.MainAxisAlignment.CENTER),
                    height=240,
                    border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                    border_radius=10,
                    padding=10,
                )
        
        available_items_container = ft.Container(
            content=ft.Column([
                ft.Container(
                    content=ft.Row([
                        search_field,
                        ft.Container(width=5),
                        clear_search_button,
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    padding=ft.Padding(left=0, top=0, right=0, bottom=10)
                ),
                items_header_text,
                ft.Divider(height=1, color="#E0E0E0"),
                items_list_container,
            ], spacing=10),
            height=320,
            border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
            border_radius=10,
            padding=10,
            margin=10,
        )
        
        rebuild_items_list()
        
        content = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=10),
                    ft.Text(f"✏️ {T('edit_item')} #{invoice_id}", size=18, weight="bold", color="#FF9800"),
                    ft.Container(height=10),
                    customer_dropdown,
                    new_customer_field,
                    customer_phone_field,
                    ft.Text(T("discount_rate"), size=14, weight="bold", color="#FF9800"),
                    ft.Row([discount_field], alignment=ft.MainAxisAlignment.START),
                    discount_amount_text,
                    ft.Container(height=15),
                    available_items_container,
                    ft.Container(height=15),
                    ft.Text(T("items_list"), size=16, weight="bold"),
                    ft.Container(
                        content=ft.Column([
                            ft.Row([selected_items_table], scroll=ft.ScrollMode.ALWAYS),
                        ], scroll=ft.ScrollMode.ADAPTIVE),
                        height=240,
                        border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                        border_radius=10,
                        padding=5,
                    ),
                    ft.Container(height=15),
                    ft.Container(
                        content=total_amount_text,
                    ),
                    ft.Container(height=20),
                    ft.Row([
                        ft.FilledButton(
                            T("save"),
                            on_click=save_invoice_changes,
                            height=50,
                            expand=True,
                            style=ft.ButtonStyle(bgcolor="#FF9800", color="white", 
                                shape=ft.RoundedRectangleBorder(radius=10),
                                text_style=ft.TextStyle(size=16, weight="bold")
                            )
                        ),
                    ], spacing=10),
                    ft.Container(height=15),
                    ft.Container(
                        content=UIHelpers.create_back_button(lambda e: self.show_new()),
                    ),
                    ft.Container(height=10)
                ],
                scroll=ft.ScrollMode.ADAPTIVE,
                spacing=10
            ),
            margin=ft.Margin(left=0, top=0, right=0, bottom=20),
            padding=10
        )
        
        self.app.state["main_content"].controls = [content]
        if self.app.page:
            self.app.page.update()
    
    def show_new(self):
        """عرض صفحة الفواتير"""
        self.app.state["current_page"] = "invoices_new"
        self.app.state["main_content"].controls.clear()
        
        if self.app.page and hasattr(self.app.page, 'appbar'):
            self.app.page.appbar = ft.AppBar(
                title=ft.Text(T("invoices_title"), size=20, weight="bold"),
                bgcolor="#009688",
                color="white",
                center_title=True,
                toolbar_height=60
            )
        
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COALESCE(SUM(total_amount), 0) FROM invoices WHERE paid = 0")
        total_unpaid = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COALESCE(SUM(total_amount), 0) FROM invoices WHERE paid = 1")
        total_paid = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COALESCE(SUM(remaining_amount), 0) FROM invoices WHERE paid = 0")
        total_remaining = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COALESCE(SUM(paid_amount), 0) FROM invoices WHERE paid = 1")
        total_paid_amount = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COUNT(*) FROM invoices WHERE paid = 0")
        unpaid_count = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COUNT(*) FROM invoices WHERE paid = 1")
        paid_count = cursor.fetchone()[0] or 0
        
        conn.close()
        
        stats_container = ft.Column(
            spacing=5,
            controls=[
                ft.Container(
                    content=ft.Column([
                        ft.Row([
                            ft.Text(T('notPayed')  , size=12, color="#666666", expand=True),
                            ft.Text(f"{unpaid_count}", size=12, weight="bold")
                        ]),
                        ft.Row([
                            ft.Text(T('totelNotPayed')  , size=12, color="#666666", expand=True),
                            UIHelpers.create_amount_text(total_unpaid, 12, "bold", "#F44336")
                        ]),
                        ft.Row([
                            ft.Text(T("restPayed"), size=12, color="#666666", expand=True),
                            UIHelpers.create_amount_text(total_remaining, 12, "bold", "#FF9800")
                        ]),
                    ], spacing=3),
                    padding=10,
                    bgcolor="#FFEBEE",
                    border_radius=8,
                    border=ft.Border(top=ft.BorderSide(1,"#F44336"),right=ft.BorderSide(1,"#F44336"),bottom=ft.BorderSide(1,"#F44336"),left=ft.BorderSide(1,"#F44336")),
                    margin=ft.Margin(left=0, top=0, right=0, bottom=5)
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Row([
                            ft.Text(T(" paidInvoice"), size=12, color="#666666", expand=True),
                            ft.Text(f"{paid_count}", size=12, weight="bold")
                        ]),
                        ft.Row([
                            ft.Text(T('TotalPaid'), size=12, color="#666666", expand=True),
                            UIHelpers.create_amount_text(total_paid, 12, "bold", "#4CAF50")
                        ]),
                        ft.Row([
                            ft.Text(T('PaidFull'), size=12, color="#666666", expand=True),
                            UIHelpers.create_amount_text(total_paid_amount, 12, "bold", "#009688")
                        ]),
                    ], spacing=3),
                    padding=10,
                    bgcolor="#E8F5E8",
                    border_radius=8,
                    border=ft.Border(top=ft.BorderSide(1,"#4CAF50"),right=ft.BorderSide(1,"#4CAF50"),bottom=ft.BorderSide(1,"#4CAF50"),left=ft.BorderSide(1,"#4CAF50")),
                    margin=ft.Margin(left=0, top=0, right=0, bottom=5)
                )
            ]
        )
        
        # فلاتر الفواتير
        active_filter = {"value": "all"}
        filter_buttons_row_ref = ft.Ref()

        def make_filter_btn(label_key, filter_val):
            is_active = active_filter["value"] == filter_val
            return ft.FilledButton(
                T(label_key), height=34,
                on_click=lambda e, fv=filter_val: apply_filter(fv),
                style=ft.ButtonStyle(
                    bgcolor="#009688" if is_active else "#E0F2F1",
                    color="white" if is_active else "#009688",
                    shape=ft.RoundedRectangleBorder(radius=16),
                    text_style=ft.TextStyle(size=11, weight="bold" if is_active else "normal")
                )
            )

        filter_row = ft.Row(
            [make_filter_btn("filter_all","all"), make_filter_btn("filter_draft","draft"),
             make_filter_btn("filter_final","final"), make_filter_btn("filter_paid","paid"),
             make_filter_btn("filter_unpaid","unpaid")],
            spacing=5, scroll=ft.ScrollMode.HIDDEN, wrap=False
        )

        def apply_filter(fv):
            active_filter["value"] = fv
            # rebuild filter row
            filter_row.controls = [make_filter_btn(k, v) for k, v in
                [("filter_all","all"),("filter_draft","draft"),("filter_final","final"),
                 ("filter_paid","paid"),("filter_unpaid","unpaid")]]
            load_customers_with_invoices(fv)
            if self.app.page: self.app.page.update()

        customers_list_container = ft.Container(
            height=380,
            border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
            border_radius=10,
            padding=5,
            expand=True,
        )
        
        invoice_details_container = ft.Container(
            height=380,
            border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
            border_radius=10,
            padding=5,
            expand=True,
            bgcolor="#FAFAFA"
        )
        
        def load_customers_with_invoices(filter_val="all"):
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            
            if filter_val == "all":
                cursor.execute("SELECT DISTINCT customer_name FROM invoices ORDER BY customer_name")
            elif filter_val == "draft":
                cursor.execute("SELECT DISTINCT customer_name FROM invoices WHERE is_finalized=0 AND paid=0 ORDER BY customer_name")
            elif filter_val == "final":
                cursor.execute("SELECT DISTINCT customer_name FROM invoices WHERE is_finalized=1 ORDER BY customer_name")
            elif filter_val == "paid":
                cursor.execute("SELECT DISTINCT customer_name FROM invoices WHERE paid=1 ORDER BY customer_name")
            elif filter_val == "unpaid":
                cursor.execute("SELECT DISTINCT customer_name FROM invoices WHERE paid=0 ORDER BY customer_name")
            else:
                cursor.execute("SELECT DISTINCT customer_name FROM invoices ORDER BY customer_name")
            customers = cursor.fetchall()
            conn.close()
            
            customers_column = ft.Column(spacing=5, scroll=ft.ScrollMode.ADAPTIVE)
            
            if not customers:
                customers_column.controls.append(
                    ft.Container(
                        content=ft.Column([
                            ft.Text(T("no_invoices"), size=14, color="grey", text_align="center"),
                            ft.Container(height=20),
                            ft.FilledButton(
                                T("create_new_invoice"),
                                on_click=lambda e: self.show_create_invoice_page_new(),
                                height=40,
                                width=200, style=ft.ButtonStyle(bgcolor="#009688", color="white"))
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                        padding=20,
                    )
                )
            else:
                for customer in customers:
                    customer_name = customer[0]
                    
                    conn = DatabaseManager.get_connection()
                    cursor = conn.cursor()
                    cursor.execute('''
                        SELECT COUNT(*), 
                            SUM(CASE WHEN paid = 0 THEN total_amount ELSE 0 END),
                            SUM(CASE WHEN paid = 0 THEN remaining_amount ELSE 0 END)
                        FROM invoices 
                        WHERE customer_name = ?
                    ''', (customer_name,))
                    result = cursor.fetchone()
                    invoice_count = result[0] if result else 0
                    unpaid_total = result[1] if result and result[1] else 0
                    remaining_total = result[2] if result and result[2] else 0
                    conn.close()
                    
                    customer_card = ft.Container(
                        content=ft.Column([
                            ft.Row([
                                ft.Text("👤", size=16),
                                ft.Text(customer_name, size=13, weight="bold", expand=True),
                                ft.TextButton(
                                    content=ft.Text("🗑️", size=14, color="#F44336"),
                                    on_click=lambda e, name=customer_name: self.show_delete_customer_dialog(e, name),
                                    tooltip=T("delete_customer_tooltip"),
                                    style=ft.ButtonStyle(
                                        padding=ft.Padding(left=5, top=0, right=5, bottom=0),
                                    ),
                                    height=30,
                                    width=30,
                                )
                            ]),
                            ft.Row([
                                ft.Text(f"{invoice_count} Invoice", size=11, color="#666666"),
                                ft.Text(f"{unpaid_total:,} Total", size=11, color="#F44336" if unpaid_total > 0 else "#666666"),
                            ]),
                            ft.Row([
                                ft.Text(f"{remaining_total:,} Remaning", size=11, color="#FF9800" if remaining_total > 0 else "#666666"),
                            ])
                        ], spacing=3),
                        padding=8,
                        border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                        border_radius=6,
                        bgcolor="#FFFFFF",
                        on_click=lambda e, name=customer_name: show_customer_invoices(name),
                        data=customer_name
                    )
                    customers_column.controls.append(customer_card)
            
            customers_list_container.content = ft.Column(
                [customers_column],
                scroll=ft.ScrollMode.ADAPTIVE
            )
            if self.app.page:
                self.app.page.update()
        
        def show_customer_invoices(customer_name):
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, total_amount, date, paid, paid_date, paid_amount, remaining_amount, discount_percent, discount_amount
                FROM invoices 
                WHERE customer_name = ?
                ORDER BY date DESC
            ''', (customer_name,))
            
            invoices = cursor.fetchall()
            conn.close()
            
            if not invoices:
                invoice_details_container.content = ft.Column([
                    ft.Text(T("no_invoices"), size=14, color="grey", text_align="center")
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER, spacing=10)
                if self.app.page:
                    self.app.page.update()
                return
            
            # عرض البطاقات: لا يقل عن 440 حتى لا تتشوه الأزرار، وإن ضاقت الشاشة يظهر شريط أفقي
            _pw = (self.app.page.width if self.app.page and self.app.page.width else 0)
            _panel_w = (_pw / 2 - 40) if _pw >= 992 else (_pw - 40)
            invoice_cards_col = ft.Column(
                spacing=8,
                scroll=ft.ScrollMode.ADAPTIVE,
                width=max(440, int(_panel_w)),
            )
            invoice_scroll_container = ft.Container(
                content=ft.Row(
                    [invoice_cards_col],
                    scroll=ft.ScrollMode.ALWAYS,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
                expand=True
            )
            
            for invoice in invoices:
                invoice_id, total_amount, date, paid_status, paid_date, paid_amount, remaining_amount, discount_percent, discount_amount = invoice
                
                # جلب is_finalized لهذه الفاتورة
                conn2 = DatabaseManager.get_connection()
                cur2 = conn2.cursor()
                cur2.execute("SELECT is_finalized FROM invoices WHERE id = ?", (invoice_id,))
                fin_row = cur2.fetchone()
                conn2.close()
                is_finalized = fin_row[0] if fin_row else 0
                
                try:
                    invoice_date = datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
                    formatted_date = invoice_date.strftime("%Y-%m-%d")
                except:
                    formatted_date = date
                
                status_text = T("paid_label") if paid_status == 1 else (
                    T("paid_partial") if paid_amount > 0 else T("unpaid_label")
                )
                status_color = "#4CAF50" if paid_status == 1 else ("#FF9800" if paid_amount > 0 else "#F44336")
                
                # عنوان نوع الفاتورة: مبدئية أو نهائية
                invoice_type_label = T("invoice_final") if (is_finalized == 1 or paid_status == 1) else T("invoice_draft")
                invoice_type_color = "#9C27B0" if (is_finalized == 1 or paid_status == 1) else "#FF9800"
                finalized_badge = ft.Text("")
                
                total_after_discount = total_amount - discount_amount if discount_amount else total_amount
                
                def finalize_invoice(e, inv_id=invoice_id):
                    conn3 = DatabaseManager.get_connection()
                    cur3 = conn3.cursor()
                    cur3.execute("UPDATE invoices SET is_finalized = 1 WHERE id = ?", (inv_id,))
                    conn3.commit()
                    conn3.close()
                    UIHelpers.show_message(self.app.page, f"🔒 {T('invoice_saved')}", "green")
                    show_customer_invoices(customer_name)
                
                invoice_card = ft.Container(
                    content=ft.Column([
                        ft.Container(
                            content=ft.Column([
                                ft.Text(
                                    invoice_type_label,
                                    size=12,
                                    weight="bold",
                                    color=invoice_type_color,
                                ),
                                ft.ResponsiveRow([
                                    ft.Container(
                                        content=ft.Text(f"{T('invoice_id_label')}{invoice_id}", size=13, weight="bold"),
                                        col={"xs": 6}
                                    ),
                                    ft.Container(
                                        content=ft.Text(f"📅 {formatted_date}", size=11, color="#666666"),
                                        col={"xs": 6},
                                    ),
                                ]),
                            ], spacing=2),
                            padding=ft.Padding(left=0, top=0, right=0, bottom=5)
                        ),
                        ft.Container(
                            content=ft.ResponsiveRow([
                                ft.Container(
                                    content=UIHelpers.create_amount_text(total_after_discount, 16, "bold"),
                                    col={"xs": 6},
                                ),
                                ft.Container(
                                    content=ft.Container(
                                        content=ft.Text(status_text, size=11, color=status_color),
                                        bgcolor="#E0F2F1" if paid_status == 1 else "#FFEBEE",
                                        padding=ft.Padding(left=8, top=3, right=8, bottom=3),
                                        border_radius=4,
                                        border=ft.Border(top=ft.BorderSide(1,status_color),right=ft.BorderSide(1,status_color),bottom=ft.BorderSide(1,status_color),left=ft.BorderSide(1,status_color)),
                                    ),
                                    col={"xs": 6},
                                ),
                            ]),
                            padding=ft.Padding(left=0, top=0, right=0, bottom=5)
                        ),
                        ft.Container(
                            content=ft.ResponsiveRow([
                                ft.Container(
                                    content=ft.Text(f"💳 {T('paid_amount')}: {paid_amount:,}", size=11, color="#4CAF50"),
                                    col={"xs": 6},
                                ),
                                ft.Container(
                                    content=ft.Text(f"💰 {T('remaining')}: {remaining_amount:,}", size=11, color="#FF9800"),
                                    col={"xs": 6},
                                ),
                            ]) if paid_status == 0 and paid_amount > 0 else None,
                            padding=ft.Padding(left=0, top=0, right=0, bottom=5)
                        ),
                        ft.Container(
                            content=ft.ResponsiveRow([
                                ft.Container(
                                    content=ft.FilledButton(
                                        T("col_actions"),
                                        on_click=lambda e, inv_id=invoice_id: self.show_invoice_details_new(e, inv_id),
                                        height=30,
                                        style=ft.ButtonStyle(
                                            bgcolor="#2196F3",
                                            color="white",
                                            padding=ft.Padding(left=5, top=0, right=5, bottom=0),
                                            text_style=ft.TextStyle(size=11)
                                        )
                                    ),
                                    col={"xs": 3}
                                ),
                                ft.Container(
                                    content=ft.FilledButton(
                                        T("mark_paid"),
                                        on_click=lambda e, inv_id=invoice_id, name=customer_name, amount=total_after_discount, remaining=remaining_amount, disc=discount_percent: 
                                            self.show_pay_invoice_dialog_new(e, inv_id, name, amount, remaining, disc),
                                        height=30,
                                        style=ft.ButtonStyle(
                                            bgcolor="#4CAF50",
                                            color="white",
                                            padding=ft.Padding(left=5, top=0, right=5, bottom=0),
                                            text_style=ft.TextStyle(size=11)
                                        )
                                    ) if paid_status == 0 else ft.Container(height=30),
                                    col={"xs": 3}
                                ),
                                ft.Container(
                                    content=ft.FilledButton(
                                        T("edit_item") if is_finalized == 0 else "🔒",
                                        on_click=lambda e, inv_id=invoice_id: self.show_edit_invoice_page(inv_id),
                                        height=30,
                                        style=ft.ButtonStyle(
                                            bgcolor="#FF9800" if is_finalized == 0 else "#9E9E9E",
                                            color="white",
                                            padding=ft.Padding(left=5, top=0, right=5, bottom=0),
                                            text_style=ft.TextStyle(size=11)
                                        )
                                    ) if paid_status == 0 else ft.Container(
                                        content=ft.FilledButton(
                                            T("paid_label"),
                                            height=30,
                                            style=ft.ButtonStyle(
                                                bgcolor="#9C27B0",
                                                color="white",
                                                padding=ft.Padding(left=5, top=0, right=5, bottom=0),
                                                text_style=ft.TextStyle(size=11)
                                            )
                                        )
                                    ),
                                    col={"xs": 3}
                                ),
                                ft.Container(
                                    content=ft.FilledButton(
                                        T("finalize") if is_finalized == 0 and paid_status == 0 else T("delete_btn"),
                                        on_click=(lambda e, inv_id=invoice_id: finalize_invoice(e, inv_id))
                                            if is_finalized == 0 and paid_status == 0 
                                            else (lambda e, inv_id=invoice_id, name=customer_name: 
                                                self.show_delete_invoice_dialog_new(e, inv_id, name)),
                                        height=30,
                                        style=ft.ButtonStyle(
                                            bgcolor="#009688" if is_finalized == 0 and paid_status == 0 else "#F44336",
                                            color="white",
                                            padding=ft.Padding(left=5, top=0, right=5, bottom=0),
                                            text_style=ft.TextStyle(size=11)
                                        )
                                    ),
                                    col={"xs": 3}
                                ),
                            ]),
                            padding=ft.Padding(left=0, top=5, right=0, bottom=0)
                        ),
                    ], spacing=0),
                    padding=10,
                    border=ft.Border(top=ft.BorderSide(2,"#9C27B0" if is_finalized == 1 else "#E0E0E0"),right=ft.BorderSide(2,"#9C27B0" if is_finalized == 1 else "#E0E0E0"),bottom=ft.BorderSide(2,"#9C27B0" if is_finalized == 1 else "#E0E0E0"),left=ft.BorderSide(2,"#9C27B0" if is_finalized == 1 else "#E0E0E0")),
                    border_radius=8,
                    bgcolor="#F3E5F5" if is_finalized == 1 else "#FFFFFF",
                    margin=ft.Margin(left=0, top=0, right=0, bottom=8)
                )
                
                if invoice_card.content.controls[2].content is None:
                    invoice_card.content.controls.pop(2)
                
                invoice_cards_col.controls.append(invoice_card)
            
            invoice_details_container.content = ft.Column([
                ft.Container(
                    content=ft.ResponsiveRow([
                        ft.Container(
                            content=ft.Text(f"👤 {customer_name}", size=14, weight="bold"),
                            col={"xs": 8}
                        ),
                        ft.Container(
                            content=ft.Text(f"🧾 {len(invoices)} {T('invoices_title')}", size=11, color="#666666"),
                            col={"xs": 4},
                        ),
                    ]),
                    padding=ft.Padding(left=0, top=0, right=0, bottom=10)
                ),
                invoice_scroll_container
            ], spacing=0)
            
            if self.app.page:
                self.app.page.update()
        
        def refresh_invoices_page(e):
            load_customers_with_invoices()
            invoice_details_container.content = ft.Column([
                ft.Text(T("customer"), size=12, color="grey", text_align="center")
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER, spacing=10)
            if self.app.page:
                self.app.page.update()
        
        load_customers_with_invoices()
        
        invoice_details_container.content = ft.Column([
            ft.Text(T("customer"), size=12, color="grey", text_align="center")
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER, spacing=10)
        
        content = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=5),
                    ft.Container(
                        content=ft.Row([
                            ft.Text(T("invoices_title"), size=18, weight="bold", expand=True),
                            ft.FilledButton(
                               T("new_invoice") ,
                                on_click=lambda e: self.show_create_invoice_page_new(),
                                height=40,
                                width=120,
                                style=ft.ButtonStyle(bgcolor="#009688", color="white", 
                                    text_style=ft.TextStyle(size=12)
                                )
                            )
                        ]),
                        padding=ft.Padding(left=5, top=5, right=5, bottom=5)
                    ),
                    stats_container,
                    ft.Container(height=5),
                    ft.ResponsiveRow([
                        ft.Container(
                            content=ft.Column([
                                ft.Text(f"👥 {T('customer')}", size=14, weight="bold"),
                                customers_list_container
                            ], spacing=5),
                            padding=5,
                            col={"xs": 12, "sm": 12, "md": 6},
                            expand=True,
                        ),
                        ft.Container(
                            content=ft.Column([
                                ft.Text(T("invoices_title"), size=14, weight="bold"),
                                invoice_details_container
                            ], spacing=5),
                            padding=5,
                            col={"xs": 12, "sm": 12, "md": 6},
                            expand=True,
                        ),
                    ]),
                    ft.Container(height=10),
                    ft.Container(
                        content=ft.Row([
                            ft.FilledButton(
                                T("UpDate"),
                                on_click=refresh_invoices_page,
                                height=40,
                                width=100,
                                style=ft.ButtonStyle(bgcolor="#2196F3", color="white", 
                                    text_style=ft.TextStyle(size=12)
                                )
                            ),
                            ft.FilledButton(
                                T("back"),
                                on_click=lambda e: (self.app.sales_menu.show() if self.app.state.get("user_role")=="sales" else (self.app.customer_dashboard.show() if self.app.state.get("user_role")=="customer" else self.app.main_menu.show())),
                                height=40,
                                width=100,
                                style=ft.ButtonStyle(bgcolor="#9E9E9E", color="white", 
                                    text_style=ft.TextStyle(size=12)
                                )
                            ),
                        ], spacing=10, alignment=ft.MainAxisAlignment.CENTER),
                    ),
                    ft.Container(height=5)
                ],
                scroll=ft.ScrollMode.ADAPTIVE,
                spacing=5
            ),
            margin=ft.Margin(left=0, top=0, right=0, bottom=20),
            padding=10
        )
        
        self.app.state["main_content"].controls = [content]
        if self.app.page:
            self.app.page.update()

# ==================== Report Manager ====================
class ReportManager:
    """مدير التقارير"""
    
    def __init__(self, app):
        self.app = app
    
    def create_sales_chart(self, data):
        """إنشاء مخطط أعمدة للمبيعات"""
        try:
            import matplotlib.pyplot as _plt_test
        except ImportError:
            return None  # matplotlib غير متاح على هذه المنصة
        if not data:
            return None
            
        try:
            import matplotlib
            matplotlib.use('Agg')  # non-GUI backend, thread-safe
            import matplotlib.pyplot as plt
            import io
            import base64
            
            def fix_arabic_text(text):
                try:
                    reshaped_text = arabic_reshaper.reshape(text)
                    bidi_text = get_display(reshaped_text)
                    return bidi_text
                except:
                    return text
            
            items = []
            sales_values = []
            
            for row in data[:10]:
                name = row[1]
                fixed_name = fix_arabic_text(name[:15] + "..." if len(name) > 15 else name)
                items.append(fixed_name)
                
                quantity = abs(int(row[2]))
                price = row[3]
                total = quantity * price
                sales_values.append(total)
            
            if not sales_values:
                return None
                
            plt.figure(figsize=(12, 6))
            
            try:
                arabic_fonts = ['Arial', 'DejaVu Sans', 'Tahoma', 'Times New Roman']
                for font in arabic_fonts:
                    try:
                        plt.rcParams['font.family'] = font
                        break
                    except:
                        continue
            except:
                pass
            
            plt.rcParams['font.size'] = 14
            plt.rcParams['axes.unicode_minus'] = False
            
            colors = ['#4CAF50', '#2196F3', '#FF9800', '#F44336', '#9C27B0', 
                    '#FF5722', '#795548', '#607D8B', '#E91E63', '#3F51B5']
            
            bars = plt.bar(range(len(items)), sales_values, color=colors[:len(items)])
            
            title_text = fix_arabic_text(T('chart_title'))
            xlabel_text = fix_arabic_text(T('chart_xlabel'))
            ylabel_text = fix_arabic_text(T('chart_ylabel'))
            
            plt.title(title_text, fontsize=22, pad=25, fontweight='bold')
            plt.xlabel(xlabel_text, fontsize=18, labelpad=15, fontweight='bold')
            plt.ylabel(ylabel_text, fontsize=18, labelpad=15, fontweight='bold')
            
            plt.xticks(range(len(items)), items, rotation=45, ha='right', fontsize=14)
            plt.yticks(fontsize=14)
            
            plt.grid(axis='y', alpha=0.3, linestyle='--', linewidth=1)
            
            for bar, value in zip(bars, sales_values):
                plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(sales_values)*0.02,
                        f'{value:,.0f}', ha='center', va='bottom', fontsize=13, 
                        fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.9, edgecolor='#333333'))
            
            plt.tight_layout()
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
            buf.seek(0)
            
            img_str = base64.b64encode(buf.getvalue()).decode()
            plt.close()
            
            return img_str
            
        except ImportError as e:
            print(f"⚠️ المكتبات المطلوبة غير مثبتة: {str(e)}")
            return None
        except Exception as e:
            print(f"⚠️ خطأ في إنشاء المخطط: {str(e)}")
            return None
    
    def create_sales_chart_native(self, data):
        """بديل بدون matplotlib: أعمدة من عناصر Flet الأصلية (يعمل على أندرويد وكل المنصات)"""
        if not data:
            return None
        try:
            vals = []
            for r in data[:10]:
                nm = str(r[1])
                nm = nm[:14] + ".." if len(nm) > 14 else nm
                vals.append((nm, abs(int(r[2])) * r[3]))
            if not vals:
                return None
            mx = max(v for _, v in vals) or 1
            palette = ["#4CAF50", "#2196F3", "#FF9800", "#F44336", "#9C27B0",
                       "#FF5722", "#795548", "#607D8B", "#E91E63", "#3F51B5"]
            rows = []
            for i, (nm, v) in enumerate(vals):
                rows.append(ft.Row([
                    ft.Text(nm, size=11, width=95),
                    ft.Container(width=max(4, 170 * v / mx), height=18,
                                 bgcolor=palette[i % len(palette)], border_radius=4),
                    ft.Text(f"{v:,.0f}", size=11),
                ], spacing=6))
            b = ft.BorderSide(2, "#9C27B0")
            return ft.Container(
                content=ft.Column(rows, spacing=6),
                padding=15, bgcolor="white", border_radius=15,
                border=ft.Border(top=b, right=b, bottom=b, left=b),
                margin=ft.Margin(left=0, top=0, right=0, bottom=20))
        except Exception as e:
            print(f"⚠️ خطأ في المخطط البديل: {e}")
            return None

    def create_percentage_bar(self, percentage):
        """إنشاء شريط تقدم للنسبة المئوية"""
        if percentage >= 70:
            color = "#4CAF50"
        elif percentage >= 40:
            color = "#FF9800"
        else:
            color = "#F44336"
        
        bar_width = max(percentage * 0.9, 0)
        
        return ft.Container(
            width=90,
            height=25,
            bgcolor="#E0E0E0",
            border_radius=12,
            content=ft.Stack([
                ft.Container(
                    width=bar_width,
                    height=25,
                    bgcolor=color,
                    border_radius=12,
                ),
                ft.Container(
                    content=ft.Text(f"{percentage:.1f}%", size=11, color="white", weight="bold"),
                    width=90,
                    height=25,
                )
            ])
        )
    
    def show_delete_report_item_dialog(self, e, item_id, date_filter, item_name, generate_report_callback, report_type):
        """حذف عنصر من تقرير المبيعات"""
        def confirm_delete(e):
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            
            try:
                if report_type == "monthly":
                    cursor.execute('''
                        DELETE FROM transactions 
                        WHERE item_id = ? 
                        AND strftime('%Y-%m', date) = ?
                        AND quantity < 0
                    ''', (item_id, date_filter))
                elif report_type == "daily":
                    cursor.execute('''
                        DELETE FROM transactions 
                        WHERE item_id = ? 
                        AND date(date) = date(?)
                        AND quantity < 0
                    ''', (item_id, date_filter))
                elif report_type == "date_range":
                    start_date, end_date = date_filter
                    cursor.execute('''
                        DELETE FROM transactions 
                        WHERE item_id = ? 
                        AND date(date) BETWEEN date(?) AND date(?)
                        AND quantity < 0
                    ''', (item_id, start_date, end_date))
                else:
                    cursor.execute('''
                        DELETE FROM transactions 
                        WHERE item_id = ? 
                        AND quantity < 0
                    ''', (item_id,))
                
                conn.commit()
                conn.close()
                dialog.open = False
                if self.app.page:
                    self.app.page.update()
                UIHelpers.show_message(self.app.page, f"✅ {T('item_deleted')} ({item_name})", "green")
                generate_report_callback(None)
            except Exception as ex:
                UIHelpers.show_message(self.app.page, f"{T('error_prefix')} {str(ex)}", "red")
                if conn:
                    conn.close()
        
        dialog = ft.AlertDialog(
            title=ft.Text(T("confirm_report_delete")),
            content=ft.Column([
                ft.Text(f"{T('report_delete_text')} ({item_name})", size=14),
                ft.Text(T("delete_warning"), size=12, color="red"),
                ft.Row([
                    ft.FilledButton(T("delete_btn"), on_click=confirm_delete, expand=True, style=ft.ButtonStyle(bgcolor="#F44336")),
                    ft.FilledButton(T("cancel"), on_click=lambda e: [setattr(dialog, 'open', False), self.app.page.update()], expand=True)
                ], spacing=10)
            ], spacing=15)
        )
        
        if self.app.page:
            self.app.page.overlay.append(dialog)
            dialog.open = True
            self.app.page.update()
    
    def get_current_date(self):
        return time.strftime("%Y-%m-%d")
    
    def get_current_month_name(self):
        months = TRANSLATIONS.get(LangManager.current(), TRANSLATIONS["ar"]).get("months_list", ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"])
        month_num = int(time.strftime("%m")) - 1
        return months[month_num]
    
    def get_current_year(self):
        return time.strftime("%Y")
    
    def generate_report(self, report_type="daily", date_filter=None):
        """توليد التقرير حسب النوع"""
        try:
            conn = DatabaseManager.get_connection()
            cursor = conn.cursor()
            
            if report_type == "daily":
                if not date_filter:
                    date_filter = self.get_current_date()
                
                cursor.execute('''
                    SELECT i.id, i.name, SUM(t.quantity), i.price, MAX(t.date)
                    FROM transactions t
                    JOIN items i ON t.item_id = i.id
                    WHERE date(t.date) = date(?)
                        AND t.quantity < 0
                    GROUP BY i.id
                    ORDER BY i.name
                ''', (date_filter,))
                
            elif report_type == "monthly":
                if not date_filter:
                    current_year = self.get_current_year()
                    current_month = int(time.strftime("%m"))
                    date_filter = f"{current_year}-{current_month:02d}"
                
                cursor.execute('''
                    SELECT i.id, i.name, SUM(t.quantity), i.price, MAX(t.date)
                    FROM transactions t
                    JOIN items i ON t.item_id = i.id
                    WHERE strftime('%Y-%m', t.date) = ?
                        AND t.quantity < 0
                    GROUP BY i.id
                    ORDER BY i.name
                ''', (date_filter,))
                
            elif report_type == "date_range":
                if not date_filter or len(date_filter) != 2:
                    today = self.get_current_date()
                    date_filter = (today, today)
                else:
                    start_date, end_date = date_filter
                
                cursor.execute('''
                    SELECT i.id, i.name, SUM(t.quantity), i.price, MAX(t.date)
                    FROM transactions t
                    JOIN items i ON t.item_id = i.id
                    WHERE date(t.date) BETWEEN date(?) AND date(?)
                        AND t.quantity < 0
                    GROUP BY i.id
                    ORDER BY i.name
                ''', (start_date, end_date))
                
            elif report_type == "weekly":
                if not date_filter:
                    date_filter = self.get_current_date()
                cursor.execute('''
                    SELECT i.id, i.name, SUM(t.quantity), i.price, MAX(t.date)
                    FROM transactions t
                    JOIN items i ON t.item_id = i.id
                    WHERE strftime('%Y-%W', t.date) = strftime('%Y-%W', ?)
                        AND t.quantity < 0
                    GROUP BY i.id ORDER BY i.name
                ''', (date_filter,))

            elif report_type == "quarterly":
                if not date_filter or len(date_filter) != 2:
                    yr = self.get_current_year()
                    date_filter = (f"{yr}-01-01", f"{yr}-03-31")
                cursor.execute('''
                    SELECT i.id, i.name, SUM(t.quantity), i.price, MAX(t.date)
                    FROM transactions t
                    JOIN items i ON t.item_id = i.id
                    WHERE date(t.date) BETWEEN date(?) AND date(?)
                        AND t.quantity < 0
                    GROUP BY i.id ORDER BY i.name
                ''', (date_filter[0], date_filter[1]))

            elif report_type == "semi_annual":
                if not date_filter or len(date_filter) != 2:
                    yr = self.get_current_year()
                    date_filter = (f"{yr}-01-01", f"{yr}-06-30")
                cursor.execute('''
                    SELECT i.id, i.name, SUM(t.quantity), i.price, MAX(t.date)
                    FROM transactions t
                    JOIN items i ON t.item_id = i.id
                    WHERE date(t.date) BETWEEN date(?) AND date(?)
                        AND t.quantity < 0
                    GROUP BY i.id ORDER BY i.name
                ''', (date_filter[0], date_filter[1]))

            elif report_type == "annual":
                if not date_filter:
                    date_filter = self.get_current_year()
                cursor.execute('''
                    SELECT i.id, i.name, SUM(t.quantity), i.price, MAX(t.date)
                    FROM transactions t
                    JOIN items i ON t.item_id = i.id
                    WHERE strftime('%Y', t.date) = ?
                        AND t.quantity < 0
                    GROUP BY i.id ORDER BY i.name
                ''', (str(date_filter),))

            else:
                cursor.execute('''
                    SELECT i.id, i.name, SUM(t.quantity), i.price, MAX(t.date)
                    FROM transactions t
                    JOIN items i ON t.item_id = i.id
                    WHERE t.quantity < 0
                    GROUP BY i.id
                    ORDER BY i.name
                ''')

            sales = cursor.fetchall()
            conn.close()
            
            rows = []
            total_sales = 0
            items_count = len(sales)
            
            for item_id, name, quantity, price, last_sale_date in sales:
                quantity = abs(int(quantity))
                total = quantity * price
                total_sales += total
                
                display_date = "---"
                if last_sale_date:
                    date_obj = last_sale_date.split()[0]
                    display_date = date_obj
                
                rows.append(ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Container(ft.Text(name, size=14), width=150)),
                        ft.DataCell(ft.Text(str(quantity), size=14)),
                        ft.DataCell(UIHelpers.create_amount_text(price, 14)),
                        ft.DataCell(UIHelpers.create_amount_text(total, 14)),
                        ft.DataCell(ft.Text(display_date, size=14)),
                        ft.DataCell(
                            ft.FilledButton(
                                "🗑️",
                                on_click=lambda e, item_id=item_id, date_filter=date_filter, name=name: 
                                    self.show_delete_report_item_dialog(e, item_id, date_filter, name, 
                                                                       lambda e: self.generate_report(report_type, date_filter), report_type),
                                tooltip=T("delete_report_tooltip")
                            , style=ft.ButtonStyle(bgcolor="#F44336", color="white"))
                        ),
                    ]
                ))
            
            return rows, total_sales, items_count, sales
            
        except Exception as e:
            print(f"⚠️ خطأ في توليد التقرير: {str(e)}")
            return [], 0, 0, []
    
    def update_report_display(self, rows, total_sales, items_count, raw_data, report_type, date_filter, 
                            table_container, chart_container, sales_text, items_count_text, 
                            report_type_text, date_range_text, today_date, current_month, 
                            current_year, months_list):
        """تحديث عرض التقرير"""
        
        chart_img = self.create_sales_chart(raw_data) if raw_data else None
        
        if chart_img:
            chart_container.content = ft.Container(
                content=ft.Image(
                    src=f"data:image/png;base64,{chart_img}",
                    width=900,
                    height=420,
                ),
                border=ft.Border(top=ft.BorderSide(2,"#9C27B0"),right=ft.BorderSide(2,"#9C27B0"),bottom=ft.BorderSide(2,"#9C27B0"),left=ft.BorderSide(2,"#9C27B0")),
                border_radius=15,
                padding=15,
                bgcolor="white",
                margin=ft.Margin(left=0, top=0, right=0, bottom=20)
            )
            chart_container.visible = True
        else:
            # matplotlib غير متاح (مثل أندرويد) → مخطط Flet الأصلي
            _native = self.create_sales_chart_native(raw_data) if raw_data else None
            if _native:
                chart_container.content = _native
                chart_container.height = None
                chart_container.visible = True
            else:
                chart_container.visible = False
        
        if rows:
            enhanced_rows = []
            for row in rows:
                cells = row.cells
                name_cell = cells[0]
                quantity_cell = cells[1]
                price_cell = cells[2]
                total_cell = cells[3]
                date_cell = cells[4]
                delete_cell = cells[5]
                
                total_text = total_cell.content.value
                total_value = float(total_text.replace(',', '').strip())
                percentage = (total_value / total_sales * 100) if total_sales > 0 else 0
                
                percentage_cell = ft.DataCell(self.create_percentage_bar(percentage))
                
                enhanced_rows.append(ft.DataRow(
                    cells=[
                        name_cell,
                        quantity_cell,
                        price_cell,
                        total_cell,
                        percentage_cell,
                        date_cell,
                        delete_cell,
                    ]
                ))
            
            data_table = ft.DataTable(
                columns=[
                    ft.DataColumn(ft.Text(T("col_name"), size=14, weight="bold"), numeric=False),
                    ft.DataColumn(ft.Text(T("col_qty"), size=14, weight="bold"), numeric=True),
                    ft.DataColumn(ft.Text(T("col_price"), size=14, weight="bold"), numeric=True),
                    ft.DataColumn(ft.Text(T("col_value"), size=14, weight="bold"), numeric=True),
                    ft.DataColumn(ft.Text("📊 %", size=14, weight="bold"), numeric=False),
                    ft.DataColumn(ft.Text("📅", size=14, weight="bold"), numeric=False),
                    ft.DataColumn(ft.Text("🗑️", size=14, weight="bold"), numeric=False),
                ],
                rows=enhanced_rows,
                heading_row_color="#F3E5F5",
                heading_row_height=50,
                data_row_min_height=60,
                column_spacing=10,
                horizontal_margin=10,
                vertical_lines=ft.BorderSide(1, "#E0E0E0"),
                horizontal_lines=ft.BorderSide(1, "#E0E0E0"),
                width=1050,
            )
            
            table_container.content = ft.Container(
                content=ft.Column([
                    ft.Container(
                        content=ft.Row(
                            [data_table],
                            scroll=ft.ScrollMode.ALWAYS,
                        ),
                        height=350,
                    )
                ], scroll=ft.ScrollMode.ADAPTIVE),
                border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                border_radius=10,
                padding=5,
            )
        else:
            table_container.content = ft.Container(
                content=ft.Column([
                    ft.Text(T("no_items"), size=16, color="grey", text_align="center")
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER),
                height=200,
                bgcolor="#F5F5F5",
                border_radius=10,
            )
        
        sales_text.value = f"💰 {T('total_sales')}: {total_sales:,.0f}"
        items_count_text.value = f"📊 {T('total_items')}: {items_count}"
        
        if report_type == "daily":
            report_type_text.value = f"📋 {T('daily_report')}"
            date_range_text.value = f"📅 {date_filter if date_filter else today_date}"
        elif report_type == "weekly":
            report_type_text.value = f"📋 {T('weekly_report')}"
            date_range_text.value = f"📅 {date_filter if date_filter else today_date}"
        elif report_type == "monthly":
            report_type_text.value = f"📋 {T('monthly_report')}"
            date_range_text.value = f"📅 {date_filter if date_filter else f'{current_year}-{months_list.index(current_month)+1:02d}'}"
        elif report_type in ("quarterly","semi_annual"):
            lbl = T("quarterly_report") if report_type=="quarterly" else T("semi_annual_report")
            report_type_text.value = f"📋 {lbl}"
            date_range_text.value = f"📅 {date_filter[0]} → {date_filter[1]}" if date_filter and len(date_filter)==2 else ""
        elif report_type == "annual":
            report_type_text.value = f"📋 {T('annual_report')}"
            date_range_text.value = f"📅 {date_filter}"
        elif report_type == "date_range":
            report_type_text.value = f"📋 {T('date_range')}"
            if date_filter and len(date_filter) == 2:
                start_date, end_date = date_filter
                date_range_text.value = f"📅 {start_date} → {end_date}"
            else:
                date_range_text.value = T("date_range")
        else:
            report_type_text.value = f"📋 {T('generate_report')}"
            date_range_text.value = T("generate_report")
        
        if self.app.page:
            self.app.page.update()
    
    def show(self):
        """عرض صفحة التقارير"""
        self.app.state["current_page"] = "reports"
        self.app.state["main_content"].controls.clear()
        
        if self.app.page and hasattr(self.app.page, 'appbar'):
            self.app.page.appbar = ft.AppBar(
                title=ft.Text(T("reports_title"), size=20, weight="bold"),
                bgcolor="#9C27B0",
                color="white",
                center_title=True,
                toolbar_height=60
            )
        
        today_date = self.get_current_date()
        current_month = self.get_current_month_name()
        current_year = self.get_current_year()
        
        months_list = TRANSLATIONS.get(LangManager.current(), TRANSLATIONS["ar"]).get("months_list", ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"])
        
        years_list = [str(int(current_year) - 2), str(int(current_year) - 1), current_year]
        
        date_field = ft.TextField(
            label=T("daily_report"),
            value=today_date,
            text_size=14,
            filled=True,
            border_radius=8,
            expand=True,
            border_color="#4CAF50"
        )
        
        start_date_field = ft.TextField(
            label=T("date_from"),
            value=today_date,
            text_size=14,
            filled=True,
            border_radius=8,
            expand=True,
            border_color="#FF9800"
        )
        
        end_date_field = ft.TextField(
            label=T("date_to"),
            value=today_date,
            text_size=14,
            filled=True,
            border_radius=8,
            expand=True,
            border_color="#FF9800"
        )
        
        month_dropdown = ft.Dropdown(
            label=T("month_label"),
            value=current_month,
            text_size=14,
            filled=True,
            border_radius=8,
            expand=True,
            border_color="#2196F3"
        )
        
        for month in months_list:
            month_dropdown.options.append(ft.dropdown.Option(month))
        
        year_dropdown = ft.Dropdown(
            label=T("year_label"),
            value=current_year,
            text_size=14,
            filled=True,
            border_radius=8,
            expand=True,
            border_color="#2196F3"
        )
        
        for year in years_list:
            year_dropdown.options.append(ft.dropdown.Option(year))
        
        table_container = ft.Container(
            height=350,
            border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
            border_radius=10,
            padding=5,
        )
        
        chart_container = ft.Container(
            height=450,
            visible=False,
        )
        
        sales_text = ft.Text(f"💰 {T('total_sales')}: 0", size=18, weight="bold", color="#4CAF50")
        items_count_text = ft.Text(f"📊 {T('total_items')}: 0", size=18, weight="bold", color="#2196F3")
        report_type_text = ft.Text(f"📋 {T('daily_report')}", size=16, weight="bold", color="#9C27B0")
        date_range_text = ft.Text(f"📅 {today_date}", size=14, color="#666666", text_align="center")
        
        def generate_daily_report(e):
            selected_date = date_field.value if date_field.value else today_date
            rows, total_sales, items_count, raw_data = self.generate_report("daily", selected_date)
            self.update_report_display(rows, total_sales, items_count, raw_data, "daily", selected_date,
                                     table_container, chart_container, sales_text, items_count_text, 
                                     report_type_text, date_range_text, today_date, 
                                     current_month, current_year, months_list)
        
        def generate_monthly_report(e):
            month_num = months_list.index(month_dropdown.value) + 1
            year_num = int(year_dropdown.value)
            date_filter = f"{year_num:04d}-{month_num:02d}"
            rows, total_sales, items_count, raw_data = self.generate_report("monthly", date_filter)
            self.update_report_display(rows, total_sales, items_count, raw_data, "monthly", date_filter,
                                     table_container, chart_container, sales_text, items_count_text, 
                                     report_type_text, date_range_text, today_date, 
                                     current_month, current_year, months_list)
        
        def generate_date_range_report(e):
            start_date = start_date_field.value if start_date_field.value else today_date
            end_date = end_date_field.value if end_date_field.value else today_date
            
            import re
            date_pattern = r'^\d{4}-\d{2}-\d{2}$'
            
            if not re.match(date_pattern, start_date) or not re.match(date_pattern, end_date):
                UIHelpers.show_message(self.app.page, f"⚠️ {T('date_from')} YYYY-MM-DD", "red")
                return
            
            if start_date > end_date:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('date_from')} < {T('date_to')}", "red")
                return
            
            date_filter = (start_date, end_date)
            rows, total_sales, items_count, raw_data = self.generate_report("date_range", date_filter)
            self.update_report_display(rows, total_sales, items_count, raw_data, "date_range", date_filter,
                                     table_container, chart_container, sales_text, items_count_text, 
                                     report_type_text, date_range_text, today_date, 
                                     current_month, current_year, months_list)
        
        def generate_all_report(e):
            rows, total_sales, items_count, raw_data = self.generate_report("all")
            self.update_report_display(rows, total_sales, items_count, raw_data, "all", None,
                                     table_container, chart_container, sales_text, items_count_text,
                                     report_type_text, date_range_text, today_date,
                                     current_month, current_year, months_list)

        # ── التقارير الإضافية ──
        def generate_weekly_report(e):
            rows, total_sales, items_count, raw_data = self.generate_report("weekly", today_date)
            self.update_report_display(rows, total_sales, items_count, raw_data, "weekly", today_date,
                table_container, chart_container, sales_text, items_count_text,
                report_type_text, date_range_text, today_date, current_month, current_year, months_list)

        def generate_quarterly_report(q_start, q_end):
            df = (q_start, q_end)
            rows, total_sales, items_count, raw_data = self.generate_report("quarterly", df)
            self.update_report_display(rows, total_sales, items_count, raw_data, "quarterly", df,
                table_container, chart_container, sales_text, items_count_text,
                report_type_text, date_range_text, today_date, current_month, current_year, months_list)

        def generate_semi_annual_report(h_start, h_end):
            df = (h_start, h_end)
            rows, total_sales, items_count, raw_data = self.generate_report("semi_annual", df)
            self.update_report_display(rows, total_sales, items_count, raw_data, "semi_annual", df,
                table_container, chart_container, sales_text, items_count_text,
                report_type_text, date_range_text, today_date, current_month, current_year, months_list)

        def generate_annual_report(yr):
            rows, total_sales, items_count, raw_data = self.generate_report("annual", yr)
            self.update_report_display(rows, total_sales, items_count, raw_data, "annual", yr,
                table_container, chart_container, sales_text, items_count_text,
                report_type_text, date_range_text, today_date, current_month, current_year, months_list)

        def export_report_pdf(e):
            ReportPDFExporter.export(self.app.page, report_type_text.value, date_range_text.value,
                                     sales_text.value, items_count_text.value, table_container)

        def export_report_excel(e):
            ReportExcelExporter.export(self.app.page, report_type_text.value, date_range_text.value,
                                       sales_text.value, items_count_text.value, table_container)
        
        def load_initial_report():
            rows, total_sales, items_count, raw_data = self.generate_report("daily", today_date)
            self.update_report_display(rows, total_sales, items_count, raw_data, "daily", today_date,
                                     table_container, chart_container, sales_text, items_count_text, 
                                     report_type_text, date_range_text, today_date, 
                                     current_month, current_year, months_list)
        
        daily_report_section = ft.Container(
            content=ft.Column([
                ft.Text(T("daily_report"), size=16, weight="bold", color="#4CAF50"),
                ft.Row([
                    date_field,
                    ft.FilledButton(
                        T("search_btn"),
                        on_click=generate_daily_report,
                        height=45,
                        width=100, style=ft.ButtonStyle(bgcolor="#4CAF50", color="white"))
                ]),
            ], spacing=10),
            padding=15,
            bgcolor="#F5F5F5",
            border_radius=10,
            border=ft.Border(top=ft.BorderSide(2,"#4CAF50"),right=ft.BorderSide(2,"#4CAF50"),bottom=ft.BorderSide(2,"#4CAF50"),left=ft.BorderSide(2,"#4CAF50")),
            margin=ft.Margin(left=0, top=0, right=0, bottom=10)
        )
        
        monthly_report_section = ft.Container(
            content=ft.Column([
                ft.Text(T("monthly_report"), size=16, weight="bold", color="#2196F3"),
                ft.Row([
                    ft.Container(content=month_dropdown, expand=True),
                    ft.Container(content=year_dropdown, expand=True),
                ]),
                ft.Row([
                    ft.FilledButton(
                        T("search_btn"),
                        on_click=generate_monthly_report,
                        height=45,
                        expand=True, style=ft.ButtonStyle(bgcolor="#2196F3", color="white"))
                ]),
            ], spacing=10),
            padding=15,
            bgcolor="#F5F5F5",
            border_radius=10,
            border=ft.Border(top=ft.BorderSide(2,"#2196F3"),right=ft.BorderSide(2,"#2196F3"),bottom=ft.BorderSide(2,"#2196F3"),left=ft.BorderSide(2,"#2196F3")),
            margin=ft.Margin(left=0, top=0, right=0, bottom=10)
        )
        
        date_range_report_section = ft.Container(
            content=ft.Column([
                ft.Text(T("date_range"), size=16, weight="bold", color="#FF9800"),
                ft.Row([
                    ft.Column([
                        ft.Text(T("date_from"), size=12, color="#666666"),
                        start_date_field
                    ], expand=True),
                    ft.Column([
                        ft.Text(T("date_to"), size=12, color="#666666"),
                        end_date_field
                    ], expand=True),
                ]),
                ft.Row([
                    ft.FilledButton(
                        T("search_btn"),
                        on_click=generate_date_range_report,
                        height=45,
                        expand=True, style=ft.ButtonStyle(bgcolor="#FF9800", color="white"))
                ]),
            ], spacing=10),
            padding=15,
            bgcolor="#F5F5F5",
            border_radius=10,
            border=ft.Border(top=ft.BorderSide(2,"#FF9800"),right=ft.BorderSide(2,"#FF9800"),bottom=ft.BorderSide(2,"#FF9800"),left=ft.BorderSide(2,"#FF9800")),
            margin=ft.Margin(left=0, top=0, right=0, bottom=10)
        )
        
        all_report_section = ft.Container(
            content=ft.Column([
                ft.Text(T("generate_report"), size=16, weight="bold", color="#9C27B0"),
                ft.Row([
                    ft.FilledButton(
                        T("total_sales"),
                        on_click=generate_all_report,
                        height=45,
                        expand=True, style=ft.ButtonStyle(bgcolor="#9C27B0", color="white"))
                ]),
            ], spacing=10),
            padding=15,
            bgcolor="#F5F5F5",
            border_radius=10,
            border=ft.Border(top=ft.BorderSide(2,"#9C27B0"),right=ft.BorderSide(2,"#9C27B0"),bottom=ft.BorderSide(2,"#9C27B0"),left=ft.BorderSide(2,"#9C27B0")),
            margin=ft.Margin(left=0, top=0, right=0, bottom=10)
        )
        
        # ── قسم التقرير الأسبوعي ──
        weekly_report_section = ft.Container(
            content=ft.Column([
                ft.Text(T("weekly_report"), size=16, weight="bold", color="#00897B"),
                ft.FilledButton(T("search_btn"), on_click=generate_weekly_report, height=40, expand=True,
                    style=ft.ButtonStyle(bgcolor="#00897B", color="white")),
            ], spacing=8), padding=12, bgcolor="#F5F5F5", border_radius=10,
            border=ft.Border(top=ft.BorderSide(2,"#00897B"),right=ft.BorderSide(2,"#00897B"),
                             bottom=ft.BorderSide(2,"#00897B"),left=ft.BorderSide(2,"#00897B")),
            margin=ft.Margin(left=0, top=0, right=0, bottom=10))

        # ── قسم التقارير الربعية ──
        yr = current_year
        quarterly_section = ft.Container(
            content=ft.Column([
                ft.Text(T("quarterly_report"), size=16, weight="bold", color="#F57F17"),
                ft.Row([
                    ft.FilledButton("Q1", height=38, expand=True,
                        on_click=lambda e,y=yr: generate_quarterly_report(f"{y}-01-01",f"{y}-03-31"),
                        style=ft.ButtonStyle(bgcolor="#F57F17",color="white")),
                    ft.FilledButton("Q2", height=38, expand=True,
                        on_click=lambda e,y=yr: generate_quarterly_report(f"{y}-04-01",f"{y}-06-30"),
                        style=ft.ButtonStyle(bgcolor="#F57F17",color="white")),
                    ft.FilledButton("Q3", height=38, expand=True,
                        on_click=lambda e,y=yr: generate_quarterly_report(f"{y}-07-01",f"{y}-09-30"),
                        style=ft.ButtonStyle(bgcolor="#F57F17",color="white")),
                    ft.FilledButton("Q4", height=38, expand=True,
                        on_click=lambda e,y=yr: generate_quarterly_report(f"{y}-10-01",f"{y}-12-31"),
                        style=ft.ButtonStyle(bgcolor="#F57F17",color="white")),
                ], spacing=5),
            ], spacing=8), padding=12, bgcolor="#F5F5F5", border_radius=10,
            border=ft.Border(top=ft.BorderSide(2,"#F57F17"),right=ft.BorderSide(2,"#F57F17"),
                             bottom=ft.BorderSide(2,"#F57F17"),left=ft.BorderSide(2,"#F57F17")),
            margin=ft.Margin(left=0, top=0, right=0, bottom=10))

        # ── قسم نصف السنوي ──
        semi_annual_section = ft.Container(
            content=ft.Column([
                ft.Text(T("semi_annual_report"), size=16, weight="bold", color="#6A1B9A"),
                ft.Row([
                    ft.FilledButton("H1", height=38, expand=True,
                        on_click=lambda e,y=yr: generate_semi_annual_report(f"{y}-01-01",f"{y}-06-30"),
                        style=ft.ButtonStyle(bgcolor="#6A1B9A",color="white")),
                    ft.FilledButton("H2", height=38, expand=True,
                        on_click=lambda e,y=yr: generate_semi_annual_report(f"{y}-07-01",f"{y}-12-31"),
                        style=ft.ButtonStyle(bgcolor="#6A1B9A",color="white")),
                ], spacing=5),
            ], spacing=8), padding=12, bgcolor="#F5F5F5", border_radius=10,
            border=ft.Border(top=ft.BorderSide(2,"#6A1B9A"),right=ft.BorderSide(2,"#6A1B9A"),
                             bottom=ft.BorderSide(2,"#6A1B9A"),left=ft.BorderSide(2,"#6A1B9A")),
            margin=ft.Margin(left=0, top=0, right=0, bottom=10))

        # ── قسم السنوي ──
        annual_section = ft.Container(
            content=ft.Column([
                ft.Text(T("annual_report"), size=16, weight="bold", color="#1565C0"),
                ft.Row([
                    ft.FilledButton(str(int(yr)-1), height=38, expand=True,
                        on_click=lambda e,y=str(int(yr)-1): generate_annual_report(y),
                        style=ft.ButtonStyle(bgcolor="#1565C0",color="white")),
                    ft.FilledButton(yr, height=38, expand=True,
                        on_click=lambda e,y=yr: generate_annual_report(y),
                        style=ft.ButtonStyle(bgcolor="#1565C0",color="white")),
                ], spacing=5),
            ], spacing=8), padding=12, bgcolor="#F5F5F5", border_radius=10,
            border=ft.Border(top=ft.BorderSide(2,"#1565C0"),right=ft.BorderSide(2,"#1565C0"),
                             bottom=ft.BorderSide(2,"#1565C0"),left=ft.BorderSide(2,"#1565C0")),
            margin=ft.Margin(left=0, top=0, right=0, bottom=10))

        # ── أزرار التصدير ──
        export_row = ft.Row([
            ft.FilledButton(T("export_pdf"), height=40, expand=True, on_click=export_report_pdf,
                style=ft.ButtonStyle(bgcolor="#C62828",color="white",shape=ft.RoundedRectangleBorder(radius=8))),
            ft.FilledButton(T("export_excel"), height=40, expand=True, on_click=export_report_excel,
                style=ft.ButtonStyle(bgcolor="#1B5E20",color="white",shape=ft.RoundedRectangleBorder(radius=8))),
        ], spacing=8)

        quick_options = ft.Container(
            content=ft.Column([
                daily_report_section,
                weekly_report_section,
                monthly_report_section,
                quarterly_section,
                semi_annual_section,
                annual_section,
                date_range_report_section,
                all_report_section,
                export_row,
            ], spacing=10),
            margin=ft.Margin(left=0, top=0, right=0, bottom=15)
        )
        
        content = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=10),
                    ft.Container(
                        content=ft.Row([
                            ft.Text(T("reports_title"), size=20, weight="bold", expand=True),
                            ft.FilledButton(
                                T("refresh"),
                                on_click=lambda e: load_initial_report(),
                                height=45,
                                width=100, style=ft.ButtonStyle(bgcolor="#607D8B", color="white"))
                        ]),
                        padding=ft.Padding(left=10, top=5, right=10, bottom=5)
                    ),
                    ft.Container(
                        content=report_type_text,
                        padding=ft.Padding(left=0, top=0, right=0, bottom=5),
                    ),
                    ft.Container(
                        content=date_range_text,
                        padding=ft.Padding(left=0, top=0, right=0, bottom=15),
                    ),
                    quick_options,
                    ft.Container(
                        content=ft.Column([
                            ft.Text(T("SalesChart"), size=22, weight="bold", color="#9C27B0"),
                            ft.Text(T("top10"), size=16, color="#663444"),
                        ]),
                        padding=ft.Padding(left=0, top=5, right=0, bottom=5),
                    ),
                    chart_container,
                    ft.Container(height=15),
                    ft.ResponsiveRow([
                        ft.Container(
                            content=ft.Column([
                                ft.Text(T("TotalSales"), size=14, color="#666666", text_align="center", weight="bold"),
                                sales_text
                            ], spacing=5),
                            padding=15,
                            bgcolor="#E8F5E8",
                            border_radius=10,
                            border=ft.Border(top=ft.BorderSide(2,"#4CAF50"),right=ft.BorderSide(2,"#4CAF50"),bottom=ft.BorderSide(2,"#4CAF50"),left=ft.BorderSide(2,"#4CAF50")),
                            col={"xs": 12, "sm": 6},
                        ),
                        ft.Container(
                            content=ft.Column([
                                ft.Text(T("NumberOfItemsSold"), size=14, color="#666666", text_align="center", weight="bold"),
                                items_count_text
                            ], spacing=5),
                            padding=15,
                            bgcolor="#E3F2FD",
                            border_radius=10,
                            border=ft.Border(top=ft.BorderSide(2,"#2196F3"),right=ft.BorderSide(2,"#2196F3"),bottom=ft.BorderSide(2,"#2196F3"),left=ft.BorderSide(2,"#2196F3")),
                            col={"xs": 12, "sm": 6},
                        ),
                    ]),
                    ft.Container(height=10),
                    ft.Text(T("SalesDetails"), size=18, weight="bold"),
                    table_container,
                    ft.Container(height=20),
                    ft.Container(
                        content=UIHelpers.create_back_button(lambda e: (self.app.sales_menu.show() if self.app.state.get("user_role")=="sales" else (self.app.customer_dashboard.show() if self.app.state.get("user_role")=="customer" else self.app.main_menu.show()))),
                    ),
                    ft.Container(height=10)
                ],
                scroll=ft.ScrollMode.ADAPTIVE,
                spacing=10
            ),
            margin=ft.Margin(left=0, top=0, right=0, bottom=20),
            padding=10
        )
        
        self.app.state["main_content"].controls = [content]
        if self.app.page:
            self.app.page.update()
            load_initial_report()


# ==================== Sales Menu ====================
class SalesMenu:
    def __init__(self, app): self.app = app
    def show(self):
        self.app.state["current_page"] = "sales_menu"
        self.app.state["main_content"].controls.clear()
        if self.app.page and hasattr(self.app.page,'appbar'): self.app.page.appbar = None
        def _btn(label,color,action):
            return ft.FilledButton(label,on_click=action,width=300,height=65,
                style=ft.ButtonStyle(bgcolor=color,color="white",
                shape=ft.RoundedRectangleBorder(radius=10),text_style=ft.TextStyle(size=18,weight="bold")))
        self.app.state["main_content"].controls=[ft.Container(
            content=ft.Column([
                ft.Container(height=15),build_lang_switcher(self.app),ft.Container(height=10),
                ft.Text(f"👔 {T('welcome')} {self.app.state['current_user']}",size=24,weight="bold",color="#009688",text_align="center"),
                ft.Text(T("sales_manager_label"),size=13,color="#757575",text_align="center"),ft.Container(height=15),
                _btn(T("inventory_btn"),"#21F3E5",lambda e:self.app.inventory.show()),ft.Container(height=12),
                _btn(T("add_item_btn"),"#4CAF50",lambda e:self.app.add_item.show()),ft.Container(height=12),
                _btn(T("debts_btn"),"#FF9800",lambda e:self.app.debts.show()),ft.Container(height=12),
                _btn(T("invoices_btn"),"#009688",lambda e:self.app.invoices.show_new()),ft.Container(height=12),
                _btn(T("reports_btn"),"#9C27B0",lambda e:self.app.reports.show()),ft.Container(height=12),
                _btn(T("backup_btn"),"#1565C0",lambda e:self.app.backup.show()),ft.Container(height=12),
                ft.Stack([
                    ft.FilledButton(T("customer_service_btn"),
                        on_click=lambda e:self.app.customer_service.show(),
                        width=300,height=65,
                        style=ft.ButtonStyle(bgcolor="#E91E63",color="white",
                        shape=ft.RoundedRectangleBorder(radius=10),text_style=ft.TextStyle(size=18,weight="bold"))),
                    ft.Container(
                        content=ft.Text(str(CustomerServiceManager.unread_count()),size=11,color="white",weight="bold"),
                        bgcolor="#B71C1C",border_radius=12,
                        padding=ft.Padding(left=6,top=2,right=6,bottom=2),
                        right=8,top=4,
                        visible=CustomerServiceManager.unread_count()>0),
                ],width=300,height=65),ft.Container(height=12),
                _btn(T("ai_assistant_btn"),"#673AB7",lambda e:self.app.ai_assistant.show()),ft.Container(height=12),
                _btn(T("advanced_search_btn"),"#FF5722",lambda e:self.app.advanced_search.show()),ft.Container(height=35),
                ft.FilledButton(T("logout"),on_click=lambda e:self.app.auth.show_login_page(),width=200,height=50,
                    style=ft.ButtonStyle(bgcolor="#F44336",color="white",shape=ft.RoundedRectangleBorder(radius=10),text_style=ft.TextStyle(size=16))),
                ft.Container(height=20),
            ],horizontal_alignment=ft.CrossAxisAlignment.CENTER,scroll=ft.ScrollMode.AUTO,expand=True),
            expand=True,padding=10,bgcolor="#E0F2F1")]
        if self.app.page: self.app.page.update()


# ==================== Customer Dashboard ====================
class CustomerDashboard:
    def __init__(self, app):
        self.app = app
        self.cart = {}  # {item_id: {'name':..,'price':..,'qty_field':..,'stock':..}}

    def _back(self): return UIHelpers.create_back_button(lambda e: self.show())

    def show(self):
        self.cart = {}
        self.app.state["current_page"] = "customer_home"
        self.app.state["main_content"].controls.clear()
        if self.app.page and hasattr(self.app.page, 'appbar'):
            self.app.page.appbar = None
        def _btn(label, color, action):
            return ft.FilledButton(label, on_click=action, width=280, height=60,
                style=ft.ButtonStyle(bgcolor=color, color="white",
                shape=ft.RoundedRectangleBorder(radius=10),
                text_style=ft.TextStyle(size=17, weight="bold")))
        self.app.state["main_content"].controls = [ft.Container(
            content=ft.Column([
                ft.Container(height=15), build_lang_switcher(self.app), ft.Container(height=10),
                ft.Text(f"👋 {T('welcome')} {self.app.state['current_user']}",
                        size=22, weight="bold", color="#1976D2", text_align="center"),
                ft.Text(T("customer_account"), size=13, color="#757575", text_align="center"),
                ft.Container(height=20),
                _btn(T("order_products"), "#1976D2", lambda e: self.show_order_page()),
                ft.Container(height=12),
                _btn(T("request_debt"), "#E65100", lambda e: self.show_request_debt()),
                ft.Container(height=12),
                _btn(T("my_invoices_btn"), "#009688", lambda e: self.show_my_invoices()),
                ft.Container(height=12),
                _btn(T("my_debts_btn"), "#FF9800", lambda e: self.show_my_debts()),
                ft.Container(height=12),
                _btn(T("my_messages_btn"), "#E91E63", lambda e: self.show_my_messages()),
                ft.Container(height=35),
                ft.FilledButton(T("logout"), on_click=lambda e: self.app.auth.show_login_page(),
                    width=200, height=50,
                    style=ft.ButtonStyle(bgcolor="#F44336", color="white",
                    shape=ft.RoundedRectangleBorder(radius=10),
                    text_style=ft.TextStyle(size=16))),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER,
               scroll=ft.ScrollMode.AUTO, expand=True),
            expand=True, padding=15, bgcolor="#E3F2FD")]
        if self.app.page: self.app.page.update()

    # ── طلب منتجات (سلة تسوق) ────────────────────────────────────────────────
    def show_order_page(self):
        self.cart = {}
        self.app.state["current_page"] = "customer_order"
        self.app.state["main_content"].controls.clear()

        _c = DatabaseManager.get_connection(); _cur = _c.cursor()
        _cur.execute("""
            SELECT i.id, i.name, i.price,
                   COALESCE((SELECT SUM(t.quantity) FROM transactions t WHERE t.item_id=i.id),0) as stock
            FROM items i ORDER BY i.name
        """)
        items = _cur.fetchall(); _c.close()

        cart_total_text = ft.Text(f"{T('cart_total')} 0", size=16, weight="bold", color="#1976D2")
        cart_items_text = ft.Text(T("cart_empty"), size=13, color="#757575")

        def update_cart_display():
            total = sum(v['price'] * v['qty'] for v in self.cart.values())
            if self.cart:
                lines = [f"• {v['name']} × {v['qty']} = {v['price']*v['qty']:,}" for v in self.cart.values()]
                cart_items_text.value = chr(10).join(lines)
            else:
                cart_items_text.value = T("cart_empty")
            cart_total_text.value = f"{T('cart_total')} {total:,}"
            if self.app.page: self.app.page.update()

        product_rows = []
        for item_id, name, price, stock in items:
            if stock <= 0:
                product_rows.append(ft.Container(
                    content=ft.Row([
                        ft.Text(name, size=13, expand=True),
                        ft.Text(f"{price:,}", size=13, color="#9E9E9E", width=70, text_align="right"),
                        ft.Text(T("out_of_stock"), size=12, color="#F44336", width=70),
                    ], spacing=8),
                    padding=ft.Padding(left=10, top=8, right=10, bottom=8),
                    border=ft.Border(bottom=ft.BorderSide(1, "#EEEEEE")),
                    bgcolor="#FAFAFA",
                ))
                continue

            qty_field = ft.TextField(value="0", width=55, text_align="center",
                                     keyboard_type=ft.KeyboardType.NUMBER,
                                     text_size=14, border_radius=8,
                                     bgcolor="#FFFFFF", border_color="#1976D2")

            def make_add(iid, iname, iprice, istock, qf):
                def add_click(e):
                    try:
                        q = int(qf.value or 0)
                    except ValueError:
                        q = 0
                    if q <= 0:
                        UIHelpers.show_message(self.app.page, T("zero_qty_warn"), "red"); return
                    if q > istock:
                        UIHelpers.show_message(self.app.page, f"{T('stock_warn')} {istock}", "red"); return
                    self.cart[iid] = {'name': iname, 'price': iprice, 'qty': q}
                    UIHelpers.show_message(self.app.page, f"{T('item_added_to_cart')} {iname}", "green")
                    update_cart_display()
                return add_click

            product_rows.append(ft.Container(
                content=ft.Row([
                    ft.Column([
                        ft.Text(name, size=13, weight="bold"),
                        ft.Text(f"{price:,} | {T('available_label')} {stock}", size=11, color="#757575"),
                    ], expand=True),
                    qty_field,
                    ft.FilledButton("➕", on_click=make_add(item_id, name, price, stock, qty_field),
                        height=40, width=45,
                        style=ft.ButtonStyle(bgcolor="#1976D2", color="white",
                        shape=ft.RoundedRectangleBorder(radius=8),
                        padding=ft.Padding(left=4, top=4, right=4, bottom=4))),
                ], spacing=8, alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                padding=ft.Padding(left=10, top=8, right=10, bottom=8),
                border=ft.Border(bottom=ft.BorderSide(1, "#E3F2FD")),
            ))

        def submit_order(e):
            if not self.cart:
                UIHelpers.show_message(self.app.page, T("cart_empty"), "red"); return
            uname = self.app.state["current_user"]
            total = sum(v['price'] * v['qty'] for v in self.cart.values())
            items_json = str({iid: {'name': v['name'], 'price': v['price'], 'qty': v['qty']}
                              for iid, v in self.cart.items()})
            from datetime import datetime
            _c = DatabaseManager.get_connection(); _cur = _c.cursor()
            _cur.execute("""
                INSERT INTO invoices
                (customer_name, total_amount, paid_amount, remaining_amount,
                 items_list, is_finalized, paid, discount_percent, discount_amount, created_by)
                VALUES (?,?,0,?,?,0,0,0,0,?)
            """, (uname, total, total, items_json, uname))
            inv_id = _cur.lastrowid
            DatabaseManager.log_activity(uname, uname, T("action_created"), "invoices", inv_id,
                f"طلب عميل #{inv_id} | الإجمالي: {total:,}")
            # حفظ عناصر الفاتورة
            for iid, v in self.cart.items():
                _cur.execute("""
                    INSERT INTO invoice_items (invoice_id, item_id, item_name, quantity, price, subtotal)
                    VALUES (?,?,?,?,?,?)
                """, (inv_id, iid, v['name'], v['qty'], v['price'], v['price']*v['qty']))
                # خصم من المخزون
                _cur.execute("INSERT INTO transactions (item_id, quantity) VALUES (?,?)",
                             (iid, -v['qty']))
            _c.commit(); _c.close()
            self.cart = {}
            UIHelpers.show_message(self.app.page,
                f"{T('order_sent')} (#{inv_id})", "green")
            self.show()

        cart_box = ft.Container(
            content=ft.Column([
                ft.Text(T("cart_title"), size=14, weight="bold", color="#1976D2"),
                cart_items_text,
                cart_total_text,
                ft.Container(height=8),
                ft.FilledButton(T("submit_order"), on_click=submit_order,
                    width=240, height=48,
                    style=ft.ButtonStyle(bgcolor="#4CAF50", color="white",
                    shape=ft.RoundedRectangleBorder(radius=10),
                    text_style=ft.TextStyle(size=15, weight="bold"))),
            ], spacing=6),
            padding=12, bgcolor="#E8F5E9", border_radius=10,
            border=ft.Border(top=ft.BorderSide(1,"#A5D6A7"),right=ft.BorderSide(1,"#A5D6A7"),
                             bottom=ft.BorderSide(1,"#A5D6A7"),left=ft.BorderSide(1,"#A5D6A7")),
        )

        self.app.state["main_content"].controls = [ft.Container(
            content=ft.Column([
                ft.Text(T("order_products"), size=20, weight="bold", color="#1976D2", text_align="center"),
                ft.Container(height=8),
                ft.Container(
                    content=ft.Column(product_rows, spacing=0, scroll=ft.ScrollMode.AUTO),
                    height=340, border_radius=10,
                    border=ft.Border(top=ft.BorderSide(1,"#BBDEFB"),right=ft.BorderSide(1,"#BBDEFB"),
                                     bottom=ft.BorderSide(1,"#BBDEFB"),left=ft.BorderSide(1,"#BBDEFB")),
                ),
                ft.Container(height=10),
                cart_box,
                ft.Container(height=12),
                self._back(),
            ], expand=True, scroll=ft.ScrollMode.AUTO),
            expand=True, padding=10, bgcolor="#E3F2FD",
        )]
        if self.app.page: self.app.page.update()

    # ── طلب دين / ائتمان ────────────────────────────────────────────────────
    def show_request_debt(self):
        self.app.state["current_page"] = "customer_request_debt"
        self.app.state["main_content"].controls.clear()
        uname = self.app.state["current_user"]

        amount_f = ft.TextField(label=T("debt_amount_label"), width=280, filled=True,
                                bgcolor="#FFFFFF", border_color="#E65100",
                                keyboard_type=ft.KeyboardType.NUMBER)
        desc_f = ft.TextField(label=T("debt_reason_label"), width=280, filled=True,
                              bgcolor="#FFFFFF", border_color="#E65100",
                              multiline=True, max_lines=3)

        def submit_debt(e):
            try:
                amount = int(float(amount_f.value or 0))
            except ValueError:
                UIHelpers.show_message(self.app.page, T("enter_valid_amount"), "red"); return
            if amount <= 0:
                UIHelpers.show_message(self.app.page, f"⚠️ {T('amount_positive')}", "red"); return
            desc = (desc_f.value or "").strip() or T("default_debt_desc")
            _c = DatabaseManager.get_connection(); _cur = _c.cursor()
            _cur.execute("""
                INSERT INTO debts
                (customer_name, amount, paid_amount, remaining_amount,
                 description, debt_status, paid)
                VALUES (?,?,0,?,'🔔 ' || ?,'incomplete',0)
            """, (uname, amount, amount, desc))
            _c.commit(); _c.close()
            UIHelpers.show_message(self.app.page,
                T("debt_sent"), "green")
            amount_f.value = ""; desc_f.value = ""
            if self.app.page: self.app.page.update()

        self.app.state["main_content"].controls = [ft.Container(
            content=ft.Column([
                ft.Text(T("request_debt_title"), size=20, weight="bold",
                        color="#E65100", text_align="center"),
                ft.Container(height=10),
                ft.Container(
                    content=ft.Column([
                        ft.Text(T("enter_debt_details_hint"), size=14, color="#757575"),
                        ft.Container(height=10),
                        amount_f, ft.Container(height=8), desc_f,
                        ft.Container(height=18),
                        ft.FilledButton(T("submit_order"), on_click=submit_debt,
                            width=260, height=50,
                            style=ft.ButtonStyle(bgcolor="#E65100", color="white",
                            shape=ft.RoundedRectangleBorder(radius=10),
                            text_style=ft.TextStyle(size=15, weight="bold"))),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4),
                    padding=20, bgcolor="#FFFFFF", border_radius=12,
                    border=ft.Border(top=ft.BorderSide(1,"#FFCCBC"),right=ft.BorderSide(1,"#FFCCBC"),
                                     bottom=ft.BorderSide(1,"#FFCCBC"),left=ft.BorderSide(1,"#FFCCBC")),
                ),
                ft.Container(height=15),
                self._back(),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER,
               scroll=ft.ScrollMode.AUTO, expand=True),
            expand=True, padding=15, bgcolor="#FFF3E0",
        )]
        if self.app.page: self.app.page.update()
    def show_products(self):
        self.app.state["current_page"]="customer_products"
        self.app.state["main_content"].controls.clear()
        _c=DatabaseManager.get_connection();_cur=_c.cursor()
        _cur.execute("SELECT i.name,i.price,COALESCE((SELECT SUM(t.quantity) FROM transactions t WHERE t.item_id=i.id),0) FROM items i ORDER BY i.name")
        items=_cur.fetchall();_c.close()
        rows=[]
        for name,price,qty in items:
            rows.append(ft.Container(
                content=ft.Row([ft.Text(name,size=14,expand=True),
                    ft.Text(f"{price:,}",size=14,color="#1976D2",width=80,text_align="right"),
                    ft.Text(T("in_stock") if qty>0 else T("out_of_stock"),size=12,color="#4CAF50" if qty>0 else "#F44336",width=80)],spacing=8),
                padding=ft.Padding(left=12, top=10, right=12, bottom=10),
                border=ft.Border(bottom=ft.BorderSide(1,"#E0E0E0"))))
        hdr=ft.Container(content=ft.Row([ft.Text(T("col_product"),size=13,weight="bold",expand=True),
            ft.Text(T("col_price"),size=13,weight="bold",width=80,text_align="right"),
            ft.Text(T("col_status_header"),size=13,weight="bold",width=80)],spacing=8),
            padding=ft.Padding(left=12, top=8, right=12, bottom=8),bgcolor="#BBDEFB",border_radius=ft.BorderRadius(8,8,0,0))
        self.app.state["main_content"].controls=[ft.Container(
            content=ft.Column([ft.Text(T("products_available_title"),size=20,weight="bold",color="#1976D2",text_align="center"),
                ft.Container(height=8),hdr,ft.Column(rows,spacing=0,scroll=ft.ScrollMode.AUTO,expand=True),
                ft.Container(height=15),self._back()],expand=True),
            expand=True,padding=10,bgcolor="#E3F2FD")]
        if self.app.page: self.app.page.update()
    def show_my_invoices(self):
        self.app.state["current_page"]="customer_invoices"
        self.app.state["main_content"].controls.clear()
        uname=self.app.state["current_user"]
        _c=DatabaseManager.get_connection();_cur=_c.cursor()
        _cur.execute("SELECT id,customer_name,total_amount,paid_amount,remaining_amount,date,is_finalized,paid FROM invoices WHERE customer_name=? ORDER BY date DESC",(uname,))
        invs=_cur.fetchall();_c.close()
        rows=[]
        for inv_id,cn,total,pa,rem,ds,isfin,paid in invs:
            d=ds[:10] if ds else ""
            st=T("paid_label") if paid else(T("invoice_finalized_label") if isfin else T("invoice_draft_label"))
            sc="#4CAF50" if paid else("#9C27B0" if isfin else "#FF9800")
            rows.append(ft.Container(content=ft.Column([
                ft.Row([ft.Text(f"🧾 #{inv_id}",size=13,weight="bold",color="#1976D2"),ft.Text(d,size=12,color="#757575"),
                    ft.Container(content=ft.Text(st,size=11,color=sc),bgcolor=sc+"22",border_radius=5,padding=ft.Padding(left=8, top=3, right=8, bottom=3))],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Row([ft.Text(f"💰 {total:,}",size=13),ft.Text(f"✅ {pa:,}",size=13,color="#4CAF50"),
                    ft.Text(f"⏳ {rem:,}",size=13,color="#F44336" if rem>0 else "#4CAF50")],spacing=12)],spacing=5),
                padding=12,margin=ft.Margin(left=0, top=0, right=0, bottom=8),bgcolor="#FFFFFF",border_radius=10,
                border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),
                    bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0"))))
        self.app.state["main_content"].controls=[ft.Container(
            content=ft.Column([ft.Text(T("my_invoices_btn"),size=20,weight="bold",color="#009688",text_align="center"),ft.Container(height=8),
                ft.Column(rows,spacing=0,scroll=ft.ScrollMode.AUTO,expand=True) if rows else ft.Text(T("no_invoices"),size=16,color="grey",text_align="center"),
                ft.Container(height=15),self._back()],expand=True),
            expand=True,padding=10,bgcolor="#E0F2F1")]
        if self.app.page: self.app.page.update()
    def show_my_debts(self):
        self.app.state["current_page"]="customer_debts"
        self.app.state["main_content"].controls.clear()
        uname=self.app.state["current_user"]
        _c=DatabaseManager.get_connection();_cur=_c.cursor()
        _cur.execute("SELECT id,customer_name,amount,paid_amount,remaining_amount,date,debt_status FROM debts WHERE customer_name=? ORDER BY date DESC",(uname,))
        debts=_cur.fetchall();_c.close()
        rows=[]
        sl_map={"paid":T("status_paid"),"incomplete":T("status_incomplete"),"late":T("status_late")}
        sc_map={"paid":"#4CAF50","incomplete":"#FF9800","late":"#F44336"}
        for did,cn,amount,pa,rem,ds,status in debts:
            d=ds[:10] if ds else "";sl=sl_map.get(status,status);sc=sc_map.get(status,"#757575")
            rows.append(ft.Container(content=ft.Column([
                ft.Row([ft.Text(f"💳 #{did}",size=13,weight="bold",color="#E65100"),ft.Text(d,size=12,color="#757575"),
                    ft.Container(content=ft.Text(sl,size=11,color=sc),bgcolor=sc+"22",border_radius=5,padding=ft.Padding(left=8, top=3, right=8, bottom=3))],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Row([ft.Text(f"💰 {amount:,}",size=13),ft.Text(f"✅ {pa:,}",size=13,color="#4CAF50"),
                    ft.Text(f"⏳ {rem:,}",size=13,color="#F44336" if rem>0 else "#4CAF50")],spacing=12)],spacing=5),
                padding=12,margin=ft.Margin(left=0, top=0, right=0, bottom=8),bgcolor="#FFFFFF",border_radius=10,
                border=ft.Border(top=ft.BorderSide(1,"#FFE0B2"),right=ft.BorderSide(1,"#FFE0B2"),
                    bottom=ft.BorderSide(1,"#FFE0B2"),left=ft.BorderSide(1,"#FFE0B2"))))
        self.app.state["main_content"].controls=[ft.Container(
            content=ft.Column([ft.Text(T("my_debts_btn"),size=20,weight="bold",color="#E65100",text_align="center"),ft.Container(height=8),
                ft.Column(rows,spacing=0,scroll=ft.ScrollMode.AUTO,expand=True) if rows else ft.Text(T("no_debts"),size=16,color="grey",text_align="center"),
                ft.Container(height=15),self._back()],expand=True),
            expand=True,padding=10,bgcolor="#FFF3E0")]
        if self.app.page: self.app.page.update()

    def show_my_messages(self):
        """عرض رسائل العميل مع الإدارة"""
        self.app.state["current_page"] = "customer_messages"
        self.app.state["main_content"].controls.clear()
        uname = self.app.state["current_user"]
        uid = self.app.state.get("user_id")

        msg_col = ft.Column(spacing=8, scroll=ft.ScrollMode.ADAPTIVE, expand=True)

        def load_msgs():
            try:
                c = DatabaseManager.get_connection(); cur = c.cursor()
                # تحديد الرسائل كمقروءة
                cur.execute("UPDATE customer_messages SET is_read=1 WHERE customer_name=? AND is_from_admin=1", (uname,))
                c.commit()
                cur.execute("SELECT id,message,is_from_admin,created_at FROM customer_messages WHERE customer_name=? ORDER BY created_at ASC", (uname,))
                msgs = cur.fetchall(); c.close()
            except: msgs = []
            msg_col.controls.clear()
            if not msgs:
                msg_col.controls.append(ft.Container(
                    content=ft.Text(T("no_messages"), size=14, color="grey", text_align="center"), padding=20))
            else:
                for _,mtxt,fadmin,mdt in msgs:
                    try: fmt = datetime.strptime(mdt,"%Y-%m-%d %H:%M:%S").strftime("%H:%M %Y-%m-%d")
                    except: fmt = str(mdt)
                    is_admin = bool(fadmin)
                    align = ft.CrossAxisAlignment.END if is_admin else ft.CrossAxisAlignment.START
                    bg = "#DCF8C6" if is_admin else "#FFFFFF"
                    sender = T("msg_from_admin") if is_admin else f"👤 {uname}"
                    msg_col.controls.append(ft.Column([ft.Container(
                        content=ft.Column([
                            ft.Text(sender, size=9, color="#888"),
                            ft.Text(mtxt, size=12),
                            ft.Text(fmt, size=8, color="#AAA")
                        ], spacing=2),
                        padding=10, bgcolor=bg, border_radius=10,
                        border=ft.Border(top=ft.BorderSide(0.5,"#DDD"),right=ft.BorderSide(0.5,"#DDD"),
                                         bottom=ft.BorderSide(0.5,"#DDD"),left=ft.BorderSide(0.5,"#DDD")),
                        margin=ft.Margin(left=30 if is_admin else 0,top=0,right=0 if is_admin else 30,bottom=0)
                    )], horizontal_alignment=align))
            if self.app.page: self.app.page.update()

        msg_field = ft.TextField(hint_text=T("message_placeholder"), expand=True,
            border_color="#E91E63", filled=True, text_size=13,
            multiline=True, min_lines=2, max_lines=4, border_radius=8)

        def send_msg(e):
            txt = (msg_field.value or "").strip()
            if not txt: return
            try:
                c = DatabaseManager.get_connection(); cur = c.cursor()
                cur.execute("INSERT INTO customer_messages(customer_name,user_id,message,is_from_admin,is_read) VALUES(?,?,?,0,0)",
                    (uname, uid, txt))
                c.commit(); c.close()
                msg_field.value = ""
                UIHelpers.show_message(self.app.page, T("msg_sent"), "green")
                load_msgs()
            except Exception as ex: UIHelpers.show_message(self.app.page, f"⚠️ {ex}", "red")

        self.app.state["main_content"].controls = [ft.Container(
            content=ft.Column([
                ft.Text(T("my_messages_btn"), size=20, weight="bold", color="#E91E63", text_align="center"),
                ft.Container(height=8),
                ft.Container(content=msg_col, expand=True,
                    border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),
                                     bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                    border_radius=10, padding=8, height=400),
                ft.Container(height=8),
                ft.Row([msg_field,
                    ft.FilledButton("📤", height=50, width=55, on_click=send_msg,
                        style=ft.ButtonStyle(bgcolor="#E91E63",color="white",shape=ft.RoundedRectangleBorder(radius=8)))
                ], spacing=5),
                ft.Container(height=10),
                self._back(),
            ], expand=True, spacing=5),
            expand=True, padding=12, bgcolor="#FCE4EC")]
        load_msgs()
        if self.app.page: self.app.page.update()


# ==================== User Management ====================
class UserManagement:
    def __init__(self, app): self.app = app
    def _open(self,dlg): self.app.page.overlay.append(dlg);dlg.open=True;self.app.page.update()
    def _close(self,dlg):
        dlg.open=False
        if dlg in self.app.page.overlay: self.app.page.overlay.remove(dlg)
        self.app.page.update()
    def show(self):
        self.app.state["current_page"]="user_management"
        self.app.state["main_content"].controls.clear()
        if self.app.page and hasattr(self.app.page,'appbar'):
            self.app.page.appbar=ft.AppBar(title=ft.Text(T("user_mgmt_title"),size=20,weight="bold"),bgcolor="#673AB7",color="white",center_title=True)
        _c=DatabaseManager.get_connection();_cur=_c.cursor()
        _cur.execute("SELECT id,username,full_name,role,is_active FROM users ORDER BY role,username")
        users=_cur.fetchall();_c.close()
        rl={"admin":T("role_admin"),"sales":T("role_sales"),"customer":T("role_customer")}
        rc={"admin":"#673AB7","sales":"#009688","customer":"#1976D2"}
        rows=[]
        for uid,uname,fname,role,active in users:
            rows.append(ft.Container(
                content=ft.Row([
                    ft.Column([ft.Text(fname or uname,size=14,weight="bold"),ft.Text(f"@{uname}",size=12,color="#757575")],expand=True),
                    ft.Container(content=ft.Text(rl.get(role,role),size=11,color=rc.get(role,"#757575")),
                        bgcolor=rc.get(role,"#757575")+"22",border_radius=5,padding=ft.Padding(left=8, top=3, right=8, bottom=3)),
                    ft.Text("✅" if active else "❌",size=16),
                    ft.Row([
                        UIHelpers.create_action_button("✏️","#FF9800",
                            on_click=lambda e,u=uid,un=uname,fn=fname,r=role,ac=active:self.show_edit(u,un,fn,r,ac),tooltip=T("edit_tooltip")),
                        UIHelpers.create_action_button("🗑️","#F44336",
                            on_click=lambda e,u=uid,un=uname:self.show_delete(u,un),tooltip=T("delete_tooltip")),
                    ],spacing=5)
                ],spacing=10,alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                padding=12,margin=ft.Margin(left=0, top=0, right=0, bottom=8),bgcolor="#FFFFFF",border_radius=10,
                border=ft.Border(top=ft.BorderSide(1,"#E1BEE7"),right=ft.BorderSide(1,"#E1BEE7"),
                    bottom=ft.BorderSide(1,"#E1BEE7"),left=ft.BorderSide(1,"#E1BEE7"))))
        self.app.state["main_content"].controls=[ft.Container(
            content=ft.Column([ft.Container(height=8),
                ft.FilledButton(T("add_user"),on_click=lambda e:self.show_add(),width=240,height=50,
                    style=ft.ButtonStyle(bgcolor="#4CAF50",color="white",shape=ft.RoundedRectangleBorder(radius=10),text_style=ft.TextStyle(size=15,weight="bold"))),
                ft.Container(height=8),
                ft.Column(rows,spacing=0,scroll=ft.ScrollMode.AUTO,expand=True) if rows else ft.Text(T("no_users"),size=16,color="grey"),
                ft.Container(height=15),UIHelpers.create_back_button(lambda e:self.app.main_menu.show())],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,expand=True),
            expand=True,padding=10,bgcolor="#EDE7F6")]
        if self.app.page: self.app.page.update()
    def _role_dd(self,val="customer"):
        return ft.Dropdown(label=T("role_dropdown_label"),width=260,value=val,options=[
            ft.dropdown.Option("admin",T("role_admin")),ft.dropdown.Option("sales",T("role_sales")),
            ft.dropdown.Option("customer",T("role_customer"))])
    def show_add(self):
        fn=ft.TextField(label=T("full_name_label"),width=260,filled=True,bgcolor="#FFF")
        un=ft.TextField(label=T("username_label"),width=260,filled=True,bgcolor="#FFF")
        ph=ft.TextField(label=T("phone_label"),width=260,filled=True,bgcolor="#FFF",keyboard_type=ft.KeyboardType.PHONE)
        em=ft.TextField(label=T("email_label"),width=260,filled=True,bgcolor="#FFF",keyboard_type=ft.KeyboardType.EMAIL)
        pw=ft.TextField(label=T("password_label"),password=True,can_reveal_password=True,width=260,filled=True,bgcolor="#FFF")
        rd=self._role_dd()
        def do(e):
            if not un.value.strip() or not pw.value:
                UIHelpers.show_message(self.app.page,T("fields_required"),"red"); return
            try:
                _c=DatabaseManager.get_connection();_cur=_c.cursor()
                _cur.execute("INSERT INTO users (username,password,full_name,role,phone,email) VALUES(?,?,?,?,?,?)",
                    (un.value.strip(),hashlib.sha256(pw.value.encode()).hexdigest(),
                     fn.value.strip(),rd.value,ph.value.strip() or None,em.value.strip() or None))
                uid=_cur.lastrowid; _c.commit();_c.close()
                DatabaseManager.log_activity(
                    self.app.state["current_user"],
                    self.app.state["current_user"],
                    T("action_created"), "users", uid,
                    f"أضاف مستخدم: {fn.value.strip()} (@{un.value.strip()})")
                UIHelpers.show_message(self.app.page,T("user_added"),"green")
                self._close(dlg);self.show()
            except: UIHelpers.show_message(self.app.page,T("username_exists"),"red")
        dlg=ft.AlertDialog(title=ft.Text(T("add_user"),weight="bold"),
            content=ft.Column([fn,un,ph,em,pw,rd],spacing=8,tight=True,
                scroll=ft.ScrollMode.AUTO),
            actions=[ft.FilledButton(T("save"),on_click=do,style=ft.ButtonStyle(bgcolor="#4CAF50",color="white")),
                ft.TextButton(T("cancel"),on_click=lambda e:self._close(dlg))])
        self._open(dlg)
    def show_edit(self,uid,uname,fname,role,active):
        fn=ft.TextField(label=T("full_name_label"),value=fname or "",width=260,filled=True,bgcolor="#FFF")
        pw=ft.TextField(label=T("new_password_label"),password=True,can_reveal_password=True,width=260,filled=True,bgcolor="#FFF")
        rd=self._role_dd(role)
        sw=ft.Switch(label=T("account_active"),value=bool(active))
        def do(e):
            _c=DatabaseManager.get_connection();_cur=_c.cursor()
            na=1 if sw.value else 0
            if pw.value:
                _cur.execute("UPDATE users SET full_name=?,role=?,is_active=?,password=? WHERE id=?",
                    (fn.value.strip(),rd.value,na,hashlib.sha256(pw.value.encode()).hexdigest(),uid))
            else:
                _cur.execute("UPDATE users SET full_name=?,role=?,is_active=? WHERE id=?",
                    (fn.value.strip(),rd.value,na,uid))
            _c.commit();_c.close()
            UIHelpers.show_message(self.app.page,T("user_updated"),"green")
            self._close(dlg);self.show()
        dlg=ft.AlertDialog(title=ft.Text(f"{T('edit_user')}: {uname}",weight="bold"),
            content=ft.Column([fn,pw,rd,sw],spacing=10,tight=True),
            actions=[ft.FilledButton(T("save"),on_click=do,style=ft.ButtonStyle(bgcolor="#FF9800",color="white")),
                ft.TextButton(T("cancel"),on_click=lambda e:self._close(dlg))])
        self._open(dlg)
    def show_delete(self,uid,uname):
        def do(e):
            _c=DatabaseManager.get_connection();_cur=_c.cursor()
            _cur.execute("DELETE FROM users WHERE id=?",(uid,))
            _c.commit();_c.close()
            UIHelpers.show_message(self.app.page,f"{T('user_deleted')} {uname}","green")
            self._close(dlg);self.show()
        dlg=ft.AlertDialog(title=ft.Text(T("confirm_delete"),weight="bold"),
            content=ft.Text(f"{T('confirm_delete_user')} @{uname}?",size=14),
            actions=[ft.FilledButton(T("delete_btn"),on_click=do,style=ft.ButtonStyle(bgcolor="#F44336",color="white")),
                ft.TextButton(T("cancel"),on_click=lambda e:self._close(dlg))])
        self._open(dlg)



# ==================== Admin Dashboard ====================
class AdminDashboard:
    """لوحة تحكم المدير — عرض النشاطات، المستخدمين الجدد، آخر العمليات"""

    def __init__(self, app):
        self.app = app

    def _card(self, icon, title, value, color):
        return ft.Container(
            content=ft.Column([
                ft.Text(icon, size=26, text_align="center"),
                ft.Text(str(value), size=28, weight="bold", color=color, text_align="center"),
                ft.Text(title, size=11, color="#757575", text_align="center"),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=3),
            width=110, height=100, bgcolor="#FFFFFF", border_radius=14,
            border=ft.Border(
                top=ft.BorderSide(2,color), right=ft.BorderSide(2,color),
                bottom=ft.BorderSide(2,color), left=ft.BorderSide(2,color)),
            padding=10,
        )

    def show(self):
        self.app.state["current_page"] = "admin_dashboard"
        self.app.state["main_content"].controls.clear()
        if self.app.page and hasattr(self.app.page,"appbar"):
            self.app.page.appbar = None

        c = DatabaseManager.get_connection(); cur = c.cursor()

        # ── إحصائيات عامة ─────────────────────────────────────────────────
        today = datetime.now().strftime("%Y-%m-%d")
        cur.execute("SELECT COUNT(*) FROM users")
        total_users = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM invoices WHERE date(date)=?", (today,))
        today_inv = cur.fetchone()[0]
        cur.execute("SELECT COALESCE(SUM(total_amount),0) FROM invoices WHERE date(date)=?", (today,))
        today_sales = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM invoices WHERE paid=0")
        unpaid_inv = cur.fetchone()[0]

        # ── المستخدمون الجدد (آخر 5) ──────────────────────────────────────
        cur.execute("""SELECT username,full_name,role,phone,email,created_at
                       FROM users ORDER BY id DESC LIMIT 5""")
        new_users = cur.fetchall()

        # ── آخر الفواتير مع صاحبها (آخر 8) ──────────────────────────────
        cur.execute("""SELECT id,customer_name,total_amount,remaining_amount,
                              paid,date,created_by,is_finalized
                       FROM invoices ORDER BY id DESC LIMIT 8""")
        recent_invoices = cur.fetchall()

        # ── آخر 15 نشاط ──────────────────────────────────────────────────
        cur.execute("""SELECT username,full_name,action,entity,detail,ts
                       FROM activity_log ORDER BY id DESC LIMIT 15""")
        activities = cur.fetchall()

        c.close()

        # ── Summary cards ──────────────────────────────────────────────────
        summary_row = ft.Row([
            self._card("👥", T("total_users"),    total_users,  "#673AB7"),
            self._card("🧾", T("today_invoices"), today_inv,    "#009688"),
            self._card("💰", T("today_sales"),    f"{today_sales:,}", "#4CAF50"),
            self._card("⏳", T("unpaid_label"),   unpaid_inv,   "#F44336"),
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=8, wrap=True)

        # ── New users table ────────────────────────────────────────────────
        role_colors = {"admin":"#673AB7","sales":"#009688","customer":"#1976D2"}
        role_labels = {"admin":T("role_admin"),"sales":T("role_sales"),"customer":T("role_customer")}
        user_rows = []
        for uname,fname,role,phone,email,cat in new_users:
            rc = role_colors.get(role,"#757575")
            user_rows.append(ft.Container(
                content=ft.Row([
                    ft.Column([
                        ft.Text(fname or uname, size=13, weight="bold"),
                        ft.Row([
                            ft.Text(f"@{uname}", size=11, color="#757575"),
                            ft.Text(f" | {phone}" if phone else "", size=11, color="#555"),
                        ], spacing=2),
                        ft.Text(email or "", size=10, color="#888"),
                    ], expand=True, spacing=1),
                    ft.Container(
                        content=ft.Text(role_labels.get(role,role), size=10, color=rc),
                        bgcolor=rc+"22", border_radius=5,
                        padding=ft.Padding(left=6, top=3, right=6, bottom=3)),
                ], spacing=8),
                padding=ft.Padding(left=10, top=8, right=10, bottom=8),
                bgcolor="#FFFFFF", border_radius=8, margin=ft.Margin(left=0, top=0, right=0, bottom=4),
                border=ft.Border(
                    top=ft.BorderSide(1,"#E1BEE7"), right=ft.BorderSide(1,"#E1BEE7"),
                    bottom=ft.BorderSide(1,"#E1BEE7"), left=ft.BorderSide(1,"#E1BEE7"))))

        # ── Recent invoices ────────────────────────────────────────────────
        inv_rows = []
        for iid,cname,total,rem,paid,dt,created_by,isfin in recent_invoices:
            d = (dt or "")[:10]
            st = T("paid_label") if paid else (T("invoice_finalized_label") if isfin else T("invoice_draft_label"))
            sc = "#4CAF50" if paid else ("#9C27B0" if isfin else "#FF9800")
            inv_rows.append(ft.Container(
                content=ft.Column([
                    ft.Row([
                        ft.Text(f"🧾 #{iid}", size=13, weight="bold", color="#009688"),
                        ft.Container(
                            content=ft.Text(st, size=10, color=sc),
                            bgcolor=sc+"22", border_radius=5,
                            padding=ft.Padding(left=6, top=2, right=6, bottom=2)),
                        ft.Text(d, size=11, color="#9E9E9E"),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Row([
                        ft.Text(f"👤 {cname}", size=12),
                        ft.Text(f"💰 {total:,}", size=12, color="#1976D2"),
                    ], spacing=12),
                    ft.Text(f"{T('created_by_label')} {created_by or '—'}", size=10, color="#757575"),
                ], spacing=3),
                padding=ft.Padding(left=10, top=8, right=10, bottom=8),
                bgcolor="#FFFFFF", border_radius=8, margin=ft.Margin(left=0, top=0, right=0, bottom=4),
                border=ft.Border(
                    top=ft.BorderSide(1,"#B2DFDB"), right=ft.BorderSide(1,"#B2DFDB"),
                    bottom=ft.BorderSide(1,"#B2DFDB"), left=ft.BorderSide(1,"#B2DFDB"))))

        # ── Activity log ──────────────────────────────────────────────────
        act_rows = []
        act_colors = {"create":"#4CAF50","edit":"#FF9800","delete":"#F44336",
                      "pay":"#9C27B0","login":"#1976D2","register":"#009688"}
        for uname,fname,action,entity,detail,ts in activities:
            ts_short = (ts or "")[:16].replace("T"," ")
            act_rows.append(ft.Container(
                content=ft.Row([
                    ft.Column([
                        ft.Row([
                            ft.Text(fname or uname, size=12, weight="bold", color="#333"),
                            ft.Text(f"(@{uname})", size=10, color="#9E9E9E"),
                        ], spacing=4),
                        ft.Text(f"⚡ {action}" + (f" — {detail[:60]}" if detail else ""),
                                size=11, color="#555"),
                    ], expand=True, spacing=2),
                    ft.Text(ts_short, size=10, color="#BDBDBD"),
                ], spacing=8, alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                padding=ft.Padding(left=10, top=7, right=10, bottom=7),
                bgcolor="#FAFAFA", border_radius=8, margin=ft.Margin(left=0, top=0, right=0, bottom=3),
                border=ft.Border(
                    top=ft.BorderSide(1,"#E0E0E0"), right=ft.BorderSide(1,"#E0E0E0"),
                    bottom=ft.BorderSide(1,"#E0E0E0"), left=ft.BorderSide(1,"#E0E0E0"))))

        def _section(title, color, rows, empty_msg):
            return ft.Container(
                content=ft.Column([
                    ft.Text(title, size=15, weight="bold", color=color),
                    ft.Container(height=6),
                    ft.Column(rows, spacing=0) if rows else
                        ft.Text(empty_msg, size=13, color="#BDBDBD", text_align="center"),
                ], spacing=0),
                bgcolor="#F5F5F5", border_radius=12, padding=12,
                border=ft.Border(
                    top=ft.BorderSide(1,color+"44"), right=ft.BorderSide(1,color+"44"),
                    bottom=ft.BorderSide(1,color+"44"), left=ft.BorderSide(1,color+"44")))

        self.app.state["main_content"].controls = [ft.Container(
            content=ft.Column([
                ft.Container(height=8),
                ft.Text(T("admin_dashboard_title"), size=22, weight="bold",
                        color="#1565C0", text_align="center"),
                ft.Container(height=10),
                summary_row,
                ft.Container(height=10),
                _section(T("new_users_title"), "#673AB7", user_rows, T("no_activity")),
                ft.Container(height=8),
                _section(T("recent_orders_title"), "#009688", inv_rows, T("no_invoices")),
                ft.Container(height=8),
                _section(T("recent_activities_title"), "#1565C0", act_rows, T("no_activity")),
                ft.Container(height=12),
                UIHelpers.create_back_button(lambda e: self.app.main_menu.show()),
                ft.Container(height=20),
            ], expand=True, scroll=ft.ScrollMode.AUTO),
            expand=True, padding=12, bgcolor="#E8EAF6",
        )]
        if self.app.page:
            self.app.page.update()


# ==================== Backup & Restore Manager ====================
class BackupManager:
    """نظام النسخ الاحتياطي والاستعادة وعرض معلومات قاعدة البيانات"""

    def __init__(self, app):
        self.app = app
        self._pick_result = None

    def _open(self, dlg):
        self.app.page.overlay.append(dlg)
        dlg.open = True
        self.app.page.update()

    def _close(self, dlg):
        dlg.open = False
        if dlg in self.app.page.overlay:
            self.app.page.overlay.remove(dlg)
        self.app.page.update()

    # ── إحصائيات قاعدة البيانات ──────────────────────────────────────────
    def _get_stats(self):
        try:
            c = DatabaseManager.get_connection()
            cur = c.cursor()
            stats = {}
            for tbl in ['items', 'invoices', 'debts', 'users', 'customers', 'transactions']:
                try:
                    cur.execute(f"SELECT COUNT(*) FROM {tbl}")
                    stats[tbl] = cur.fetchone()[0]
                except Exception:
                    stats[tbl] = 0
            c.close()
            return stats
        except Exception:
            return {}

    # ── صفحة النسخ الاحتياطي الرئيسية ───────────────────────────────────
    def show(self):
        self.app.state["current_page"] = "backup"
        self.app.state["main_content"].controls.clear()
        if self.app.page and hasattr(self.app.page, 'appbar'):
            self.app.page.appbar = None

        db_path = DatabaseManager.get_db_path()
        try:
            db_size = os.path.getsize(db_path)
            size_str = f"{db_size / 1024:.1f} KB" if db_size < 1024*1024 else f"{db_size / (1024*1024):.2f} MB"
        except Exception:
            size_str = "—"

        stats = self._get_stats()

        def _stat_card(icon, label, value, color):
            return ft.Container(
                content=ft.Column([
                    ft.Text(icon, size=22, text_align="center"),
                    ft.Text(str(value), size=24, weight="bold", color=color, text_align="center"),
                    ft.Text(label, size=11, color="#757575", text_align="center"),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
                width=100, height=90, bgcolor="#FFFFFF", border_radius=12,
                border=ft.Border(
                    top=ft.BorderSide(1, color + "55"), right=ft.BorderSide(1, color + "55"),
                    bottom=ft.BorderSide(1, color + "55"), left=ft.BorderSide(1, color + "55")
                ),
                padding=8,
            )

        stat_row1 = ft.Row([
            _stat_card("📦", T("stat_items"),        stats.get('items', 0),        "#4CAF50"),
            _stat_card("🧾", T("stat_invoices"),     stats.get('invoices', 0),     "#009688"),
            _stat_card("💰", T("stat_debts"),        stats.get('debts', 0),        "#FF9800"),
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=10)

        stat_row2 = ft.Row([
            _stat_card("👥", T("stat_users"),        stats.get('users', 0),        "#673AB7"),
            _stat_card("👤", T("stat_customers"),    stats.get('customers', 0),    "#1976D2"),
            _stat_card("🔄", T("stat_transactions"), stats.get('transactions', 0), "#F44336"),
        ], alignment=ft.MainAxisAlignment.CENTER, spacing=10)

        path_card = ft.Container(
            content=ft.Column([
                ft.Text(T("db_path_label"), size=12, color="#757575", weight="bold"),
                ft.Text(db_path, size=11, color="#333", selectable=True),
                ft.Container(height=6),
                ft.Text(T("db_size_label"), size=12, color="#757575", weight="bold"),
                ft.Text(size_str, size=13, color="#1976D2", weight="bold"),
            ], spacing=3),
            bgcolor="#F5F5F5", border_radius=10, padding=14,
            border=ft.Border(
                top=ft.BorderSide(1, "#E0E0E0"), right=ft.BorderSide(1, "#E0E0E0"),
                bottom=ft.BorderSide(1, "#E0E0E0"), left=ft.BorderSide(1, "#E0E0E0")
            ),
        )

        db_dir = os.path.dirname(db_path)

        def do_backup(e):
            try:
                import shutil
                from datetime import datetime
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_path = os.path.join(db_dir, f"inventory_backup_{ts}.db")
                shutil.copy2(db_path, backup_path)
                UIHelpers.show_message(self.app.page, f"{T('backup_saved_at')} {backup_path}", "green")
                self.show()   # refresh to show new backup in list
            except Exception as ex:
                UIHelpers.show_message(self.app.page, f"{T('backup_error')}: {ex}", "red")

        # ── Scan for existing backup files ───────────────────────────────────
        import glob
        backup_files = sorted(
            glob.glob(os.path.join(db_dir, "inventory_backup_*.db")),
            reverse=True   # newest first
        )

        selected_backup = [None]   # mutable container

        def make_select(path):
            def _on_click(e):
                selected_backup[0] = path
                for c in backup_list.controls:
                    c.bgcolor = "#E3F2FD" if c.data == path else "#FFFFFF"
                if self.app.page: self.app.page.update()
            return _on_click

        backup_rows = []
        for bp in backup_files[:10]:   # show max 10
            fname = os.path.basename(bp)
            try:
                fsize = f"{os.path.getsize(bp)/1024:.1f} KB"
            except Exception:
                fsize = ""
            row = ft.Container(
                data=bp,
                content=ft.Row([
                    ft.Text("💾", size=16),
                    ft.Column([
                        ft.Text(fname, size=11, weight="bold"),
                        ft.Text(fsize, size=10, color="#757575"),
                    ], expand=True, spacing=1),
                ], spacing=8),
                padding=ft.Padding(left=10, top=8, right=10, bottom=8),
                bgcolor="#FFFFFF", border_radius=8,
                border=ft.Border(
                    top=ft.BorderSide(1,"#BBDEFB"), right=ft.BorderSide(1,"#BBDEFB"),
                    bottom=ft.BorderSide(1,"#BBDEFB"), left=ft.BorderSide(1,"#BBDEFB")
                ),
                on_click=make_select(bp),
            )
            backup_rows.append(row)

        backup_list = ft.Column(
            backup_rows if backup_rows else [
                ft.Text(T("no_backup_file"), size=13, color="#9E9E9E",
                        text_align="center")
            ],
            spacing=6,
        )

        def do_restore(e):
            src = selected_backup[0]
            if not src:
                UIHelpers.show_message(self.app.page, T("no_backup_file"), "orange")
                return

            def confirm_restore(e2):
                self._close(confirm_dlg)
                try:
                    import shutil
                    shutil.copy2(src, db_path)
                    UIHelpers.show_message(self.app.page, T("restore_success"), "green")
                    self.show()
                except Exception as ex:
                    UIHelpers.show_message(self.app.page, f"{T('restore_error')}: {ex}", "red")

            confirm_dlg = ft.AlertDialog(
                title=ft.Text(T("restore_confirm"), weight="bold", color="#F44336"),
                content=ft.Text(T("restore_warning"), size=13),
                actions=[
                    ft.FilledButton(T("yes"), on_click=confirm_restore,
                        style=ft.ButtonStyle(bgcolor="#F44336", color="white")),
                    ft.TextButton(T("cancel"), on_click=lambda e: self._close(confirm_dlg)),
                ]
            )
            self._open(confirm_dlg)

        self.app.state["main_content"].controls = [ft.Container(
            content=ft.Column([
                ft.Container(height=8),
                ft.Text(T("backup_title"), size=22, weight="bold",
                        color="#1565C0", text_align="center"),
                ft.Container(height=10),

                # ── إحصائيات ──
                ft.Text(T("db_stats_title"), size=14, weight="bold",
                        color="#424242", text_align="center"),
                ft.Container(height=6),
                stat_row1, ft.Container(height=6), stat_row2,
                ft.Container(height=12),

                # ── مسار قاعدة البيانات ──
                path_card,
                ft.Container(height=14),

                # ── نسخ احتياطي ──
                ft.FilledButton(T("backup_btn"), on_click=do_backup,
                    width=280, height=52,
                    style=ft.ButtonStyle(bgcolor="#1976D2", color="white",
                    shape=ft.RoundedRectangleBorder(radius=10),
                    text_style=ft.TextStyle(size=15, weight="bold"))),
                ft.Container(height=10),

                # ── استعادة ──
                ft.Container(
                    content=ft.Column([
                        ft.Text(T("select_backup_file"), size=12, color="#555",
                                weight="bold"),
                        ft.Container(
                            content=backup_list,
                            height=min(len(backup_rows)*60+20, 200) if backup_rows else 50,
                            border_radius=8,
                        ),
                        ft.FilledButton(T("restore_btn"), on_click=do_restore,
                            width=280, height=52,
                            style=ft.ButtonStyle(bgcolor="#F44336", color="white",
                            shape=ft.RoundedRectangleBorder(radius=10),
                            text_style=ft.TextStyle(size=15, weight="bold"))),
                    ], spacing=8, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    bgcolor="#FFF3F3", border_radius=10, padding=14,
                    border=ft.Border(
                        top=ft.BorderSide(1, "#FFCDD2"), right=ft.BorderSide(1, "#FFCDD2"),
                        bottom=ft.BorderSide(1, "#FFCDD2"), left=ft.BorderSide(1, "#FFCDD2")
                    ),
                ),
                ft.Container(height=14),
                UIHelpers.create_back_button(lambda e: self.app.main_menu.show()),
                ft.Container(height=20),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER,
               scroll=ft.ScrollMode.AUTO, expand=True),
            expand=True, padding=14, bgcolor="#E8EAF6",
        )]
        if self.app.page:
            self.app.page.update()



# ==================== File Exporter (حفظ وفتح الملفات المصدّرة) ====================
class FileExporter:
    """يحدد مجلد حفظ صالح، ثم يفتح الملف تلقائياً ويعرض مساره في نافذة واضحة."""

    @staticmethod
    def is_android():
        return sys.platform == "android" or "ANDROID_DATA" in os.environ

    @staticmethod
    def get_save_dir(sub):
        candidates = []
        if FileExporter.is_android():
            for k in ("FLET_APP_STORAGE_DATA", "FLET_APP_STORAGE_TEMP"):
                if os.environ.get(k):
                    candidates.append(Path(os.environ[k]))
        if sys.platform == "win32":
            # المسار الحقيقي لمجلد المستندات (يعمل حتى لو كان منقولاً إلى OneDrive)
            try:
                import ctypes
                from ctypes import wintypes
                buf = ctypes.create_unicode_buffer(wintypes.MAX_PATH)
                for csidl in (5, 0):            # 5 = Documents ، 0 = Desktop
                    if ctypes.windll.shell32.SHGetFolderPathW(None, csidl, None, 0, buf) == 0:
                        candidates.append(Path(buf.value))
            except Exception:
                pass
        home = Path.home()
        candidates += [home / "Documents", home / "Desktop", home]
        try:
            candidates.append(Path(DatabaseManager.get_db_path()).parent)
        except Exception:
            pass
        import tempfile
        candidates.append(Path(tempfile.gettempdir()))

        for base in candidates:
            try:
                d = base / sub
                d.mkdir(parents=True, exist_ok=True)
                probe = d / ".write_test"
                probe.write_text("ok")
                probe.unlink()
                return d
            except Exception:
                continue
        raise PermissionError("لا يوجد مجلد صالح للحفظ")

    @staticmethod
    def open_path(path):
        if FileExporter.is_android():
            return False
        try:
            if sys.platform == "win32":
                os.startfile(str(path))
            elif sys.platform == "darwin":
                import subprocess; subprocess.Popen(["open", str(path)])
            else:
                import subprocess; subprocess.Popen(["xdg-open", str(path)])
            return True
        except Exception:
            return False

    @staticmethod
    def android_save(page, path):
        """على أندرويد: يفتح نافذة النظام لاختيار مكان حفظ الملف (Downloads مثلاً)."""
        try:
            data = Path(path).read_bytes()
            name = Path(path).name

            async def _do():
                fp = ft.FilePicker()
                try:
                    page.services.append(fp)
                except Exception:
                    page.overlay.append(fp)
                page.update()
                await fp.save_file(file_name=name, src_bytes=data)

            page.run_task(_do)
        except Exception as ex:
            UIHelpers.show_message(page, f"⚠️ {ex}", "red")

    @staticmethod
    def notify_saved(page, path, auto_open=True):
        """يفتح الملف تلقائياً ويعرض نافذة فيها المسار + زر فتح الملف + زر فتح المجلد."""
        path = str(path)
        opened = FileExporter.open_path(path) if auto_open else False
        if page is None:
            print("تم الحفظ:", path)
            return
        try:
            dlg = ft.AlertDialog(modal=True)

            def _close(e=None):
                dlg.open = False
                page.update()

            def _open_file(e):
                FileExporter.open_path(path)

            def _open_folder(e):
                FileExporter.open_path(Path(path).parent)

            dlg.title = ft.Text("✅ تم حفظ الملف")
            dlg.content = ft.Column([
                ft.Text("الملف محفوظ في:", size=13),
                ft.Text(path, size=12, selectable=True, color="#1565C0"),
            ], tight=True, width=420)
            def _save_as(e):
                FileExporter.android_save(page, path)

            if FileExporter.is_android():
                dlg.actions = [
                    ft.TextButton("💾 حفظ / مشاركة", on_click=_save_as),
                    ft.TextButton("إغلاق", on_click=_close),
                ]
            else:
                dlg.actions = [
                    ft.TextButton("📄 فتح الملف", on_click=_open_file),
                    ft.TextButton("📁 فتح المجلد", on_click=_open_folder),
                    ft.TextButton("إغلاق", on_click=_close),
                ]
            page.overlay.append(dlg)
            dlg.open = True
            page.update()
        except Exception:
            UIHelpers.show_message(page, f"✅ {path}", "green")

    @staticmethod
    def strip_emoji(text):
        return re.sub(r"[\U00010000-\U0010FFFF\u2600-\u27BF\uFE0F]", "", str(text or "")).strip()


# ==================== PDF Builder (fpdf2 — بديل يعمل على أندرويد/ويندوز/لينكس/ماك) ====================
def _find_pdf_font():
    """يبحث عن خط يدعم العربية: داخل التطبيق أولاً ثم خطوط النظام"""
    here = Path(__file__).parent
    cands = []
    for d in (here / "assets" / "fonts", here / "fonts", here / "assets"):
        for n in ("Amiri-Regular.ttf", "NotoNaskhArabic-Regular.ttf", "NotoSansArabic-Regular.ttf"):
            cands.append(d / n)
    if sys.platform == "win32":
        wd = Path(os.environ.get("WINDIR", "C:\\Windows")) / "Fonts"
        cands += [wd / "arial.ttf", wd / "tahoma.ttf", wd / "segoeui.ttf"]
    elif sys.platform == "darwin":
        cands += [Path("/Library/Fonts/Arial Unicode.ttf"),
                  Path("/System/Library/Fonts/Supplemental/Arial.ttf")]
    else:
        for d in ("/system/fonts", "/usr/share/fonts/truetype/dejavu",
                  "/usr/share/fonts/truetype/noto", "/usr/share/fonts/TTF"):
            for n in ("NotoNaskhArabic-Regular.ttf", "NotoSansArabic-Regular.ttf",
                      "DroidSansArabic.ttf", "DejaVuSans.ttf", "Roboto-Regular.ttf"):
                cands.append(Path(d) / n)
    for p in cands:
        try:
            if p.exists():
                return str(p)
        except Exception:
            pass
    return None


def build_pdf(path, title, info_lines, headers, rows, totals=()):
    """يبني PDF بجدول عبر fpdf2 — يدعم العربية (RTL) عبر arabic_reshaper + bidi"""
    from fpdf import FPDF
    rtl = LangManager.current() == "ar"

    def R(t):
        t = FileExporter.strip_emoji(str(t if t is not None else ""))
        if rtl:
            try:
                return get_display(arabic_reshaper.reshape(t))
            except Exception:
                return t
        return t

    font_path = _find_pdf_font()
    if not font_path:
        _R = R
        R = lambda t: _R(t).encode("latin-1", "replace").decode("latin-1")
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    if font_path:
        pdf.add_font("AppFont", "", font_path)
        fam = "AppFont"
    else:
        fam = "Helvetica"
    pdf.set_font(fam, size=18)
    pdf.cell(0, 12, R(title), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(fam, size=11)
    for ln in info_lines:
        pdf.cell(0, 7, R(ln), align="R" if rtl else "L", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    w = (pdf.w - pdf.l_margin - pdf.r_margin) / max(1, len(headers))
    pdf.set_fill_color(156, 39, 176)
    pdf.set_text_color(255, 255, 255)
    for h in (list(headers)[::-1] if rtl else headers):
        pdf.cell(w, 9, R(h), border=1, align="C", fill=True)
    pdf.ln()
    pdf.set_text_color(0, 0, 0)
    for i, r in enumerate(rows):
        if i % 2:
            pdf.set_fill_color(245, 245, 245)
        else:
            pdf.set_fill_color(255, 255, 255)
        for c in (list(r)[::-1] if rtl else r):
            pdf.cell(w, 8, R(c), border=1, align="C", fill=True)
        pdf.ln()
    pdf.ln(4)
    for t in totals:
        pdf.cell(0, 8, R(t), align="R" if rtl else "L", new_x="LMARGIN", new_y="NEXT")
    pdf.output(path)


def _table_rows_from_container(table_container):
    """يستخرج نصوص أول 5 أعمدة من DataTable (نفس منطق التصدير الأصلي)"""
    def find_dt(ctrl):
        if isinstance(ctrl, ft.DataTable):
            return ctrl
        if getattr(ctrl, "content", None):
            r = find_dt(ctrl.content)
            if r:
                return r
        for c in (getattr(ctrl, "controls", None) or []):
            r = find_dt(c)
            if r:
                return r
        return None

    def get_text(ctrl):
        if isinstance(ctrl, ft.Text):
            return ctrl.value or ""
        if getattr(ctrl, "content", None):
            return get_text(ctrl.content)
        cs = getattr(ctrl, "controls", None)
        if cs:
            return get_text(cs[0])
        return ""

    dt = find_dt(table_container)
    out = []
    if dt and dt.rows:
        for row in dt.rows:
            vals = []
            for cell in row.cells[:5]:
                try:
                    vals.append(get_text(cell.content))
                except Exception:
                    vals.append("")
            if len(vals) == 5:
                out.append(vals)
    return out


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


class _PdfKit:
    """أدوات رسم فوق fpdf2 لإعادة تصميم reportlab الأصلي (بما فيه QR) على أندرويد وكل المنصات"""

    def __init__(self):
        from fpdf import FPDF
        self.lang = LangManager.current()
        self.rtl = self.lang == "ar"
        fp = _find_pdf_font()
        self.pdf = FPDF(format="A4", unit="mm")
        self.pdf.set_auto_page_break(False)
        self.pdf.add_page()
        if fp:
            bold = fp.replace("Regular", "Bold") if "Regular" in fp else fp
            if not os.path.exists(bold):
                bold = fp
            self.pdf.add_font("AppFont", "", fp)
            self.pdf.add_font("AppFont", "B", bold)
            self.fam, self.uni = "AppFont", True
        else:
            self.fam, self.uni = "Helvetica", False

    def S(self, t):
        t = FileExporter.strip_emoji(str(t if t is not None else ""))
        if not self.uni:
            return t.encode("latin-1", "replace").decode("latin-1")
        if any("\u0600" <= c <= "\u06ff" for c in t):
            try:
                return get_display(arabic_reshaper.reshape(t))
            except Exception:
                return t
        return t

    def box(self, x, y, w, h, fill=None, border=None, lw=0.3):
        p = self.pdf
        if fill:
            p.set_fill_color(*_hex(fill))
        if border:
            p.set_draw_color(*_hex(border))
            p.set_line_width(lw)
        style = "DF" if (fill and border) else "F" if fill else "D" if border else None
        if style:
            p.rect(x, y, w, h, style=style)

    def line(self, x1, y1, x2, y2, color="#B0BEC5", lw=0.3):
        self.pdf.set_draw_color(*_hex(color))
        self.pdf.set_line_width(lw)
        self.pdf.line(x1, y1, x2, y2)

    def text(self, x, y, w, h, t, size=10, bold=False, color="#000000", align="L"):
        p = self.pdf
        t = self.S(t)
        st = "B" if bold else ""
        p.set_font(self.fam, st, size)
        while size > 6 and p.get_string_width(t) > w - 1:
            size -= 0.5
            p.set_font(self.fam, st, size)
        p.set_text_color(*_hex(color))
        p.set_xy(x, y)
        p.cell(w, h, t, align=align)

    def qr(self, data, x, y, size=25):
        """يرسم QR كمربعات (بدون Pillow). يحتاج segno أو qrcode"""
        try:
            try:
                import segno
                m = [[bool(c) for c in row] for row in segno.make_qr(data, error="m").matrix]
            except ImportError:
                import qrcode
                q = qrcode.QRCode(version=1, border=0,
                                  error_correction=qrcode.constants.ERROR_CORRECT_M)
                q.add_data(data)
                q.make(fit=True)
                m = [[bool(c) for c in r] for r in q.get_matrix()]
            quiet = 2
            ms = size / (len(m) + 2 * quiet)
            self.box(x, y, size, size, fill="#FFFFFF")
            self.pdf.set_fill_color(0, 0, 0)
            for r, row in enumerate(m):
                for c, v in enumerate(row):
                    if v:
                        self.pdf.rect(x + (c + quiet) * ms, y + (r + quiet) * ms,
                                      ms + 0.02, ms + 0.02, style="F")
            return True
        except Exception as e:
            print(f"⚠️ QR غير متاح (ثبّت segno): {e}")
            return False


# ==================== Report PDF Exporter ====================
class ReportPDFExporter:
    @staticmethod
    def export(page, report_type_label, date_label, sales_label, count_label, table_container):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.units import mm
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import ParagraphStyle
            from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
            from datetime import datetime as dt2
            import os

            pdf_path = str(FileExporter.get_save_dir('Reports') / f"Report_{dt2.now().strftime('%Y%m%d_%H%M%S')}.pdf")

            doc = SimpleDocTemplate(pdf_path, pagesize=A4,
                rightMargin=15*mm, leftMargin=15*mm, topMargin=12*mm, bottomMargin=12*mm)
            lang = LangManager.current()

            _fonts = InvoicePDFGenerator._register_font()
            def ps(name, size, bold=False, color=colors.black, align=TA_RIGHT if lang=="ar" else TA_LEFT):
                return ParagraphStyle(name, fontSize=size,
                    fontName=_fonts['b'] if bold else _fonts['r'],
                    textColor=color, alignment=align, leading=size*1.4)

            R = InvoicePDFGenerator._reshape if lang == "ar" else (lambda t: str(t))

            story = []
            story.append(Paragraph(R(FileExporter.strip_emoji(report_type_label)), ps("t",18,True,colors.HexColor("#9C27B0"),TA_CENTER)))
            story.append(Paragraph(R(FileExporter.strip_emoji(date_label)), ps("d",11,color=colors.grey,align=TA_CENTER)))
            story.append(Spacer(1,5*mm))

            summary_data = [
                [Paragraph(R(FileExporter.strip_emoji(sales_label)), ps("s",12,True,colors.HexColor("#4CAF50"))),
                 Paragraph(R(FileExporter.strip_emoji(count_label)), ps("c",12,True,colors.HexColor("#2196F3")))],
            ]
            st = Table(summary_data, colWidths=[90*mm, 85*mm])
            st.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,-1),colors.HexColor("#F3E5F5")),
                ('GRID',(0,0),(-1,-1),0.5,colors.lightgrey),
                ('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),
                ('ALIGN',(0,0),(-1,-1),'CENTER'),
            ]))
            story.append(st); story.append(Spacer(1,5*mm))

            # محاولة استخراج بيانات الجدول
            try:
                dt_widget = None
                if hasattr(table_container, 'content') and table_container.content:
                    def find_datatable(ctrl):
                        if isinstance(ctrl, ft.DataTable): return ctrl
                        if hasattr(ctrl, 'content') and ctrl.content:
                            r = find_datatable(ctrl.content)
                            if r: return r
                        if hasattr(ctrl, 'controls'):
                            for c in ctrl.controls:
                                r = find_datatable(c)
                                if r: return r
                        return None
                    dt_widget = find_datatable(table_container)

                if dt_widget and dt_widget.rows:
                    if lang=="ar": hdr=["الصنف","الكمية","السعر","الإجمالي","التاريخ"]
                    elif lang=="fr": hdr=["Article","Qté","Prix","Total","Date"]
                    else: hdr=["Item","Qty","Price","Total","Date"]
                    tdata = [[Paragraph(R(h),ps("th",10,True,colors.white,TA_CENTER)) for h in hdr]]
                    for row in dt_widget.rows:
                        cells = row.cells
                        row_data = []
                        for i, cell in enumerate(cells[:5]):
                            try:
                                def get_text(ctrl):
                                    if isinstance(ctrl, ft.Text): return ctrl.value or ""
                                    if hasattr(ctrl, 'content'): return get_text(ctrl.content)
                                    if hasattr(ctrl, 'controls') and ctrl.controls: return get_text(ctrl.controls[0])
                                    return ""
                                row_data.append(Paragraph(R(FileExporter.strip_emoji(get_text(cell.content))).replace("&","&amp;").replace("<","&lt;"),ps(f"c{i}",9,align=TA_CENTER)))
                            except: row_data.append(Paragraph("",ps("ce",9)))
                        if len(row_data)==5:
                            tdata.append(row_data)

                    if len(tdata) > 1:
                        items_tbl = Table(tdata, colWidths=[60*mm,25*mm,35*mm,35*mm,25*mm])
                        items_tbl.setStyle(TableStyle([
                            ('BACKGROUND',(0,0),(-1,0),colors.HexColor("#9C27B0")),
                            ('TEXTCOLOR',(0,0),(-1,0),colors.white),
                            ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor("#F5F5F5")]),
                            ('GRID',(0,0),(-1,-1),0.5,colors.HexColor("#E0E0E0")),
                            ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
                            ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
                        ]))
                        story.append(items_tbl)
            except Exception: pass

            story.append(Spacer(1,5*mm))
            story.append(Paragraph(
                f"Generated: {dt2.now().strftime('%Y-%m-%d %H:%M')}",
                ps("footer",8,color=colors.grey,align=TA_CENTER)))
            doc.build(story)
            FileExporter.notify_saved(page, pdf_path)
        except ImportError:
            if not ReportPDFExporter._export_fpdf(page, report_type_label, date_label, sales_label, count_label, table_container):
                UIHelpers.show_message(page, "⚠️ المكتبة ناقصة: pip install reportlab أو fpdf2", "red")
        except Exception as ex:
            import traceback; traceback.print_exc()
            if not ReportPDFExporter._export_fpdf(page, report_type_label, date_label, sales_label, count_label, table_container):
                UIHelpers.show_message(page, f"⚠️ فشل إنشاء PDF: {ex}", "red")

    @staticmethod
    def _export_fpdf(page, report_type_label, date_label, sales_label, count_label, table_container):
        """بديل عبر fpdf2 بنفس تصميم التقرير الأصلي — يرجع True عند النجاح"""
        try:
            from datetime import datetime as dt2
            k = _PdfKit(); p = k.pdf
            pdf_path = str(FileExporter.get_save_dir('Reports') / f"Report_{dt2.now().strftime('%Y%m%d_%H%M%S')}.pdf")
            lang = k.lang
            if lang == "ar": hdr = ["الصنف", "الكمية", "السعر", "الإجمالي", "التاريخ"]
            elif lang == "fr": hdr = ["Article", "Qté", "Prix", "Total", "Date"]
            else: hdr = ["Item", "Qty", "Price", "Total", "Date"]
            X, W = 15, 180
            k.text(X, 12, W, 10, report_type_label, 18, True, "#9C27B0", "C")
            k.text(X, 23, W, 7, date_label, 11, False, "#757575", "C")
            k.box(X, 33, 92, 14, "#F3E5F5", "#D3D3D3"); k.box(X + 92, 33, 88, 14, "#F3E5F5", "#D3D3D3")
            k.text(X, 33, 92, 14, sales_label, 12, True, "#4CAF50", "C")
            k.text(X + 92, 33, 88, 14, count_label, 12, True, "#2196F3", "C")
            cw = [62, 26, 36, 36, 20]
            y = 53

            def head(y):
                x = X
                for h, w in zip(hdr, cw):
                    k.box(x, y, w, 9, "#9C27B0", "#E0E0E0")
                    k.text(x, y, w, 9, h, 10, True, "#FFFFFF", "C")
                    x += w
                return y + 9
            y = head(y)
            for i, row in enumerate(_table_rows_from_container(table_container)):
                if y + 8 > 280:
                    p.add_page(); y = head(15)
                x = X
                for v, w in zip(row, cw):
                    k.box(x, y, w, 8, "#FFFFFF" if i % 2 == 0 else "#F5F5F5", "#E0E0E0")
                    k.text(x, y, w, 8, v, 9, False, "#000000", "C")
                    x += w
                y += 8
            k.text(X, min(y + 6, 285), W, 6, f"Generated: {dt2.now().strftime('%Y-%m-%d %H:%M')}", 8, False, "#808080", "C")
            p.output(pdf_path)
            FileExporter.notify_saved(page, pdf_path)
            return True
        except Exception:
            import traceback; traceback.print_exc()
            return False

# ==================== Report Excel Exporter ====================
class ReportExcelExporter:
    @staticmethod
    def export(page, report_type_label, date_label, sales_label, count_label, table_container):
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            from openpyxl.utils import get_column_letter
            from datetime import datetime as dt2
            import os

            path = str(FileExporter.get_save_dir('Reports') / f"Report_{dt2.now().strftime('%Y%m%d_%H%M%S')}.xlsx")

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Report"
            ws.sheet_view.rightToLeft = (LangManager.current() == "ar")

            # ترويسة
            ws.merge_cells("A1:E1")
            ws["A1"] = FileExporter.strip_emoji(report_type_label)
            ws["A1"].font = Font(bold=True, size=14, color="FFFFFF")
            ws["A1"].fill = PatternFill("solid", fgColor="9C27B0")
            ws["A1"].alignment = Alignment(horizontal="center")

            ws.merge_cells("A2:E2")
            ws["A2"] = FileExporter.strip_emoji(date_label)
            ws["A2"].alignment = Alignment(horizontal="center")

            ws["A3"] = FileExporter.strip_emoji(sales_label)
            ws["A3"].font = Font(bold=True, color="4CAF50")
            ws["C3"] = FileExporter.strip_emoji(count_label)
            ws["C3"].font = Font(bold=True, color="2196F3")

            lang = LangManager.current()
            if lang=="ar": hdr=["الصنف","الكمية","السعر","الإجمالي","التاريخ"]
            elif lang=="fr": hdr=["Article","Qté","Prix","Total","Date"]
            else: hdr=["Item","Qty","Price","Total","Date"]

            hdr_row = 5
            for ci, h in enumerate(hdr, 1):
                cell = ws.cell(row=hdr_row, column=ci, value=h)
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="9C27B0")
                cell.alignment = Alignment(horizontal="center")

            # بيانات الجدول
            try:
                def find_datatable(ctrl):
                    if isinstance(ctrl, ft.DataTable): return ctrl
                    if hasattr(ctrl,'content') and ctrl.content:
                        r=find_datatable(ctrl.content)
                        if r: return r
                    if hasattr(ctrl,'controls'):
                        for c in ctrl.controls:
                            r=find_datatable(c)
                            if r: return r
                    return None
                def get_text(ctrl):
                    if isinstance(ctrl, ft.Text): return ctrl.value or ""
                    if hasattr(ctrl,'content'): return get_text(ctrl.content)
                    if hasattr(ctrl,'controls') and ctrl.controls: return get_text(ctrl.controls[0])
                    return ""
                dt_widget = find_datatable(table_container)
                if dt_widget and dt_widget.rows:
                    fills = [PatternFill("solid",fgColor="FFFFFF"), PatternFill("solid",fgColor="F5F5F5")]
                    for ri, row in enumerate(dt_widget.rows, hdr_row+1):
                        for ci, cell in enumerate(row.cells[:5], 1):
                            val = get_text(cell.content)
                            try: val = float(val.replace(',',''))
                            except: pass
                            c = ws.cell(row=ri, column=ci, value=val)
                            c.fill = fills[ri % 2]
                            c.alignment = Alignment(horizontal="center")
            except Exception: pass

            # تعديل عرض الأعمدة
            for col in ws.columns:
                max_len = max((len(str(cell.value or "")) for cell in col), default=10)
                ws.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 4, 30)

            wb.save(path)
            FileExporter.notify_saved(page, path)
        except ImportError:
            UIHelpers.show_message(page, "⚠️ المكتبة ناقصة: pip install openpyxl", "red")
        except PermissionError:
            UIHelpers.show_message(page, "⚠️ أغلق ملف Excel المفتوح ثم أعد المحاولة", "red")
        except Exception as ex:
            import traceback; traceback.print_exc()
            UIHelpers.show_message(page, f"⚠️ فشل إنشاء Excel: {ex}", "red")


# ==================== PDF Invoice Generator ====================
class InvoicePDFGenerator:
    # ── بيانات الشركة الثابتة ──────────────────────────────────────────────
    COMPANY_INFO = {
        "name":    "ZFAD",
        "phone":   "66182955",
        "email":   "info@zfad.com",
        "address": "",
    }

    @staticmethod
    def _find_arabic_font():
        candidates = []
        if sys.platform == "win32":
            fonts_dir = Path(os.environ.get("WINDIR", "C:\\Windows")) / "Fonts"
            for name in ["arial.ttf","arialbd.ttf","calibri.ttf","calibrib.ttf",
                         "tahoma.ttf","tahomabd.ttf","segoeui.ttf","segoeuib.ttf"]:
                p = fonts_dir / name
                if p.exists():
                    candidates.append(str(p))
        else:
            for root in ["/usr/share/fonts","/usr/local/share/fonts",
                         str(Path.home()/".fonts")]:
                if Path(root).exists():
                    for f in Path(root).rglob("*.ttf"):
                        n = f.name.lower()
                        if any(x in n for x in ["arial","noto","freesans","dejavu","liberation"]):
                            candidates.append(str(f))
        return candidates[0] if candidates else None

    _font_reg = {}

    @staticmethod
    def _register_font():
        if InvoicePDFGenerator._font_reg:
            return InvoicePDFGenerator._font_reg
        try:
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            path = InvoicePDFGenerator._find_arabic_font()
            if path:
                pdfmetrics.registerFont(TTFont("AppFont",     path))
                pdfmetrics.registerFont(TTFont("AppFontBold", path))
                InvoicePDFGenerator._font_reg = {"r": "AppFont", "b": "AppFontBold"}
            else:
                InvoicePDFGenerator._font_reg = {"r": "Helvetica", "b": "Helvetica-Bold"}
        except Exception:
            InvoicePDFGenerator._font_reg = {"r": "Helvetica", "b": "Helvetica-Bold"}
        return InvoicePDFGenerator._font_reg

    @staticmethod
    def _reshape(text):
        try:
            import arabic_reshaper
            from bidi.algorithm import get_display
            return get_display(arabic_reshaper.reshape(str(text)))
        except Exception:
            return str(text)

    @staticmethod
    def _safe(text):
        t = str(text or "")
        if any("؀" <= c <= "ۿ" for c in t):
            return InvoicePDFGenerator._reshape(t)
        return t

    @staticmethod
    def generate(invoice_id, page=None):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.units import mm
            from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                             Paragraph, Spacer, HRFlowable)
            from reportlab.lib.styles import ParagraphStyle
            from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
            import os
            from datetime import datetime as dt2

            # ── الخطوط ───────────────────────────────────────────────────
            fonts = InvoicePDFGenerator._register_font()
            FONT  = fonts["r"]
            FONTB = fonts["b"]
            S     = InvoicePDFGenerator._safe

            # ── ألوان التصميم الاحترافي ───────────────────────────────────
            C_DARK   = colors.HexColor("#1A237E")   # أزرق داكن للعنوان
            C_ACCENT = colors.HexColor("#0288D1")   # أزرق فاتح للتمييز
            C_GREEN  = colors.HexColor("#2E7D32")
            C_RED    = colors.HexColor("#C62828")
            C_ORANGE = colors.HexColor("#E65100")
            C_GREY   = colors.HexColor("#546E7A")
            C_LGREY  = colors.HexColor("#ECEFF1")
            C_THEAD  = colors.HexColor("#0D47A1")
            C_ROW1   = colors.white
            C_ROW2   = colors.HexColor("#F0F4F8")
            C_TOTAL  = colors.HexColor("#E3F2FD")
            C_BORDER = colors.HexColor("#B0BEC5")

            # ── قراءة بيانات الفاتورة ─────────────────────────────────────
            conn = DatabaseManager.get_connection(); cur = conn.cursor()
            cur.execute("""SELECT customer_name, customer_phone, total_amount, paid_amount,
                       remaining_amount, date, paid, discount_percent, discount_amount, is_finalized
                       FROM invoices WHERE id=?""", (invoice_id,))
            inv = cur.fetchone()
            if not inv:
                conn.close()
                if page: UIHelpers.show_message(page, T("pdf_error"), "red")
                return None
            cname, cphone, total, paid_amt, remaining, idate, paid_status, disc_pct, disc_amt, is_final = inv
            disc_amt = disc_amt or 0; disc_pct = disc_pct or 0
            original_total = total + disc_amt
            cname_s  = str(cname  or "")
            cphone_s = str(cphone or "—")

            cur.execute("SELECT item_name,quantity,price,subtotal FROM invoice_items WHERE invoice_id=? ORDER BY id",
                        (invoice_id,))
            items = cur.fetchall(); conn.close()

            # ── مسار الحفظ ────────────────────────────────────────────────
            pdf_path = str(FileExporter.get_save_dir('Invoices') / f"Invoice_{invoice_id}_{dt2.now().strftime('%Y%m%d_%H%M%S')}.pdf")

            doc = SimpleDocTemplate(pdf_path, pagesize=A4,
                rightMargin=15*mm, leftMargin=15*mm,
                topMargin=10*mm, bottomMargin=10*mm)

            lang = LangManager.current()

            def ps(nm, sz, bold=False, color=colors.black,
                   align=TA_RIGHT if lang=="ar" else TA_LEFT, leading=None):
                return ParagraphStyle(nm, fontSize=sz,
                    fontName=FONTB if bold else FONT,
                    textColor=color, alignment=align,
                    leading=leading or sz*1.55, spaceAfter=0, spaceBefore=0)

            story = []
            ci    = InvoicePDFGenerator.COMPANY_INFO

            # ══════════════════════════════════════════════════════════════
            # 1. ترويسة ZFAD — بارزة لوحدها في الأعلى
            # ══════════════════════════════════════════════════════════════
            try: fmt_date = dt2.strptime(idate,"%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d")
            except: fmt_date = str(idate)[:10]

            lang_lbl = (S("فاتورة") if lang=="ar" else ("Facture" if lang=="fr" else "INVOICE"))

            header_tbl = Table([
                # الصف الأول: اسم الشركة الكبير + رقم الفاتورة
                [
                    Paragraph(f"<b>{ci['name']}</b>",
                              ps("hname", 32, True, C_DARK, TA_LEFT)),
                    Paragraph(
                        f"<b>{lang_lbl}</b><br/>"
                        f"<font size='11' color='#546E7A'>#{invoice_id}</font>",
                        ps("hinv", 22, True, C_ACCENT, TA_RIGHT)),
                ],
                # الصف الثاني: بريد + تاريخ
                [
                    Paragraph(f"<font color='#546E7A'>{ci['email']}</font>",
                              ps("hemail",9,color=C_GREY,align=TA_LEFT)),
                    Paragraph(
                        f"<font color='#546E7A'>{fmt_date}</font>",
                        ps("hdate",9,color=C_GREY,align=TA_RIGHT)),
                ],
            ], colWidths=[95*mm, 77*mm])
            header_tbl.setStyle(TableStyle([
                ("BACKGROUND",(0,0),(-1,0), C_LGREY),
                ("LINEBELOW", (0,0),(-1,0), 2.5, C_DARK),
                ("TOPPADDING",(0,0),(-1,-1), 6),
                ("BOTTOMPADDING",(0,0),(-1,-1), 6),
                ("LEFTPADDING",(0,0),(-1,-1), 6),
                ("RIGHTPADDING",(0,0),(-1,-1), 6),
                ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
            ]))
            story.append(header_tbl)
            story.append(Spacer(1, 4*mm))

            # ══════════════════════════════════════════════════════════════
            # 2. معلومات العميل + حالة الفاتورة
            # ══════════════════════════════════════════════════════════════
            if paid_status:
                stxt = S(T("paid_label"));   sclr = C_GREEN
            elif paid_amt > 0:
                stxt = S(T("paid_partial")); sclr = C_ORANGE
            else:
                stxt = S(T("unpaid_label")); sclr = C_RED
            ityp = S(T("invoice_final")) if (is_final or paid_status) else S(T("invoice_draft"))
            tclr = colors.HexColor("#6A1B9A") if (is_final or paid_status) else C_ORANGE

            client_lbl = (S(T("customer")) if lang=="ar" else
                          ("Client" if lang=="fr" else "Client"))
            phone_lbl  = (S(T("phone")) if lang=="ar" else
                          ("Tél" if lang=="fr" else "Phone"))

            info_tbl = Table([
                [
                    Paragraph(f"<b>{client_lbl}:</b>  {S(cname_s)}",
                              ps("cname",11,align=TA_LEFT)),
                    Paragraph(f"<b>{phone_lbl}:</b>  {cphone_s}",
                              ps("cphone",10,color=C_GREY,align=TA_LEFT)),
                    Paragraph(f"<b>{ityp}</b>",  ps("ityp",10,True,tclr,TA_CENTER)),
                    Paragraph(f"<b>{stxt}</b>",  ps("stxt",10,True,sclr,TA_CENTER)),
                ],
            ], colWidths=[55*mm, 45*mm, 40*mm, 32*mm])
            info_tbl.setStyle(TableStyle([
                ("BACKGROUND",(0,0),(-1,-1), colors.HexColor("#F8F9FA")),
                ("BOX",(0,0),(-1,-1), 0.8, C_BORDER),
                ("INNERGRID",(0,0),(-1,-1), 0.4, C_BORDER),
                ("TOPPADDING",(0,0),(-1,-1), 7),
                ("BOTTOMPADDING",(0,0),(-1,-1), 7),
                ("LEFTPADDING",(0,0),(-1,-1), 6),
                ("RIGHTPADDING",(0,0),(-1,-1), 6),
                ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                ("ROUNDEDCORNERS",[2]),
            ]))
            story.append(info_tbl)
            story.append(Spacer(1, 4*mm))

            # ══════════════════════════════════════════════════════════════
            # 3. جدول المنتجات الاحترافي
            # ══════════════════════════════════════════════════════════════
            if lang=="ar":
                th = [S(T("col_name")), S(T("col_qty")), S(T("col_price")), S(T("col_value"))]
            elif lang=="fr":
                th = ["Désignation", "Qté", "Prix Unit.", "Montant"]
            else:
                th = ["Designation", "Qty", "Unit Price", "Amount"]

            idata = [[
                Paragraph(f"<b>{h}</b>", ps(f"th{i}",10,True,colors.white,TA_CENTER))
                for i,h in enumerate(th)
            ]]
            for row_i, (iname, qty, price, sub) in enumerate(items):
                bg = C_ROW1 if row_i % 2 == 0 else C_ROW2
                idata.append([
                    Paragraph(S(iname),        ps(f"n{row_i}",10)),
                    Paragraph(str(qty),        ps(f"q{row_i}",10,align=TA_CENTER)),
                    Paragraph(f"{price:,.0f}", ps(f"p{row_i}",10,align=TA_CENTER)),
                    Paragraph(f"<b>{sub:,.0f}</b>",
                                               ps(f"s{row_i}",10,True,C_DARK,TA_CENTER)),
                ])

            items_tbl = Table(idata, colWidths=[78*mm, 18*mm, 38*mm, 38*mm])
            # بناء ألوان الصفوف المتبادلة
            row_styles = [("ROWBACKGROUNDS",(0,1),(-1,-1),[C_ROW1, C_ROW2])]
            items_tbl.setStyle(TableStyle([
                ("BACKGROUND",(0,0),(-1,0), C_THEAD),
                ("TEXTCOLOR",(0,0),(-1,0), colors.white),
                *row_styles,
                ("BOX",(0,0),(-1,-1), 1, C_BORDER),
                ("LINEBELOW",(0,0),(-1,0), 1.5, C_DARK),
                ("INNERGRID",(0,1),(-1,-1), 0.4, C_BORDER),
                ("TOPPADDING",(0,0),(-1,-1), 6),
                ("BOTTOMPADDING",(0,0),(-1,-1), 6),
                ("LEFTPADDING",(0,0),(-1,-1), 5),
                ("RIGHTPADDING",(0,0),(-1,-1), 5),
                ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
            ]))
            story.append(items_tbl)
            story.append(Spacer(1, 4*mm))

            # ══════════════════════════════════════════════════════════════
            # 4. ملخص المبالغ — يمين الصفحة
            # ══════════════════════════════════════════════════════════════
            def amt_row(lbl, val, bold=False, bg=None, txt_clr=colors.black, sep=False):
                r = [
                    Paragraph(S(lbl), ps(f"al{lbl[:4]}",10,bold,txt_clr,TA_LEFT)),
                    Paragraph(f"{'<b>' if bold else ''}{val:,.0f}{'</b>' if bold else ''}",
                               ps(f"av{lbl[:4]}",10,bold,txt_clr,TA_RIGHT)),
                ]
                return r

            sum_data = [amt_row(T("original_total_label"), original_total, True)]
            if disc_pct > 0:
                sum_data.append(amt_row(
                    f"{T('discount')} ({disc_pct:.1f}%)", -int(disc_amt),
                    txt_clr=C_ORANGE))
            sum_data.append(amt_row(T("total"), total, True,
                                    txt_clr=C_DARK))
            sum_data.append(amt_row(T("paid_amount"), paid_amt,
                                    txt_clr=C_GREEN))
            if remaining > 0:
                sum_data.append(amt_row(T("remaining"), remaining, True,
                                        txt_clr=C_RED))

            # الصف الأخير يحمل الخلفية الملونة
            last_bg = colors.HexColor("#E8F5E9") if remaining == 0 else colors.HexColor("#FFEBEE")
            sum_tbl = Table(sum_data, colWidths=[100*mm, 72*mm])
            sum_style = [
                ("BOX",(0,0),(-1,-1), 0.8, C_BORDER),
                ("INNERGRID",(0,0),(-1,-1), 0.3, C_BORDER),
                ("BACKGROUND",(0,-1),(-1,-1), last_bg),
                ("LINEABOVE",(0,-1),(-1,-1), 1.5, C_DARK),
                ("TOPPADDING",(0,0),(-1,-1), 5),
                ("BOTTOMPADDING",(0,0),(-1,-1), 5),
                ("LEFTPADDING",(0,0),(-1,-1), 8),
                ("RIGHTPADDING",(0,0),(-1,-1), 8),
            ]
            sum_tbl.setStyle(TableStyle(sum_style))
            story.append(sum_tbl)
            story.append(Spacer(1, 7*mm))

            # ══════════════════════════════════════════════════════════════
            # 5. قسم التوقيعات الثلاثية + ختم الشركة
            # ══════════════════════════════════════════════════════════════
            story.append(HRFlowable(width="100%", thickness=1, color=C_BORDER))
            story.append(Spacer(1, 3*mm))

            sig_header = (S("التوقيعات والمصادقة") if lang=="ar" else
                          ("Signatures et approbation" if lang=="fr" else "Signatures & Approval"))
            story.append(Paragraph(f"<b>{sig_header}</b>",
                                    ps("sigh",11,True,C_DARK,TA_CENTER)))
            story.append(Spacer(1, 3*mm))

            # عناوين الأعمدة
            d_sig  = (S("توقيع المدير") if lang=="ar" else
                      ("Signature Direction" if lang=="fr" else "Manager Signature"))
            dt_sig = (S("التاريخ") if lang=="ar" else
                      ("Date" if lang=="fr" else "Date"))
            cl_sig = (S("توقيع العميل") if lang=="ar" else
                      ("Signature Client" if lang=="fr" else "Client Signature"))
            st_sig = (S("ختم الشركة") if lang=="ar" else
                      ("Cachet de la société" if lang=="fr" else "Company Stamp"))

            sig_tbl = Table([
                # رؤوس الأعمدة
                [
                    Paragraph(f"<b>{d_sig}</b>",  ps("s1h",9,True,C_GREY,TA_CENTER)),
                    Paragraph(f"<b>{dt_sig}</b>",  ps("s2h",9,True,C_GREY,TA_CENTER)),
                    Paragraph(f"<b>{cl_sig}</b>",  ps("s3h",9,True,C_GREY,TA_CENTER)),
                    Paragraph(f"<b>{st_sig}</b>",  ps("s4h",9,True,C_GREY,TA_CENTER)),
                ],
                # مساحات فارغة للتوقيع والختم
                ["", "", "", ""],
                ["", "", "", ""],
                ["", "", "", ""],
            ], colWidths=[44*mm, 28*mm, 44*mm, 56*mm])

            sig_tbl.setStyle(TableStyle([
                ("BACKGROUND",(0,0),(-1,0), colors.HexColor("#EDE7F6")),
                ("BOX",(0,0),(0,-1), 0.8, C_BORDER),
                ("BOX",(1,0),(1,-1), 0.8, C_BORDER),
                ("BOX",(2,0),(2,-1), 0.8, C_BORDER),
                ("BOX",(3,0),(3,-1), 1.2, C_DARK),   # إطار أسمك للختم
                ("INNERGRID",(0,0),(-1,0), 0.4, C_BORDER),
                ("TOPPADDING",(0,0),(-1,-1), 4),
                ("BOTTOMPADDING",(0,0),(-1,-1), 4),
                ("LEFTPADDING",(0,0),(-1,-1), 4),
                ("RIGHTPADDING",(0,0),(-1,-1), 4),
                ("MINROWHEIGHT",(0,1),(-1,-1), 10*mm),
                ("VALIGN",(0,0),(-1,-1),"TOP"),
                # خط منقط أفقي للتوقيع في منتصف المساحة
                ("LINEABOVE",(0,2),(2,2), 0.5, C_BORDER),
            ]))
            story.append(sig_tbl)
            story.append(Spacer(1, 5*mm))

            # ══════════════════════════════════════════════════════════════
            # 6. ملاحظة الفاتورة المبدئية/النهائية
            # ══════════════════════════════════════════════════════════════
            if not (is_final or paid_status):
                draft_note = (
                    S("فاتورة مبدئية — تحتاج تأكيد لتصبح نهائية") if lang=="ar" else
                    ("Facture provisoire — nécessite confirmation pour devenir définitive"
                     if lang=="fr" else
                     "Proforma invoice — requires confirmation to become final"))
                story.append(Paragraph(
                    f"<i>{draft_note}</i>",
                    ps("drnote",8,color=C_ORANGE,align=TA_CENTER)))
                story.append(Spacer(1, 3*mm))

            # ══════════════════════════════════════════════════════════════
            # 7. رقم هاتف الشركة + QR Code في الأسفل
            # ══════════════════════════════════════════════════════════════
            story.append(HRFlowable(width="100%", thickness=0.5, color=C_BORDER))
            story.append(Spacer(1, 2*mm))

            # بناء QR أولاً (اختياري)
            qr_cell = ""
            try:
                import qrcode, io as _io
                qr = qrcode.QRCode(version=1, box_size=4, border=2,
                    error_correction=qrcode.constants.ERROR_CORRECT_M)
                qr.add_data(
                    f"Invoice#{invoice_id}|{cname_s}|{cphone_s}"
                    f"|Total:{total}|Paid:{paid_amt}|Date:{fmt_date}")
                qr.make(fit=True)
                qr_img = qr.make_image(fill_color="black", back_color="white")
                buf = _io.BytesIO()
                qr_img.save(buf, format="PNG"); buf.seek(0)
                from reportlab.platypus import Image as RLImage
                qr_cell = RLImage(buf, width=25*mm, height=25*mm)
            except Exception:
                qr_cell = Paragraph("", ps("qe",8))

            # شكر + هاتف في اليسار — QR في اليمين
            thanks = (S("شكراً لثقتكم بنا") if lang=="ar" else
                      ("Merci pour votre confiance" if lang=="fr" else
                       "Thank you for your business"))
            footer_tbl = Table([
                [
                    Paragraph(
                        f"<b>{ci['name']}</b><br/>"
                        f"<font size='9' color='#546E7A'>Tel: {ci['phone']}</font><br/>"
                        f"<font size='8' color='#546E7A'>{ci['email']}</font>",
                        ps("ftxt",11,True,C_DARK,TA_LEFT)),
                    Paragraph(f"<i>{thanks}</i>",
                              ps("fthanks",9,color=C_GREY,align=TA_CENTER)),
                    qr_cell,
                ],
            ], colWidths=[60*mm, 72*mm, 40*mm])
            footer_tbl.setStyle(TableStyle([
                ("BACKGROUND",(0,0),(-1,-1), C_LGREY),
                ("BOX",(0,0),(-1,-1), 0.5, C_BORDER),
                ("TOPPADDING",(0,0),(-1,-1), 6),
                ("BOTTOMPADDING",(0,0),(-1,-1), 6),
                ("LEFTPADDING",(0,0),(-1,-1), 8),
                ("RIGHTPADDING",(0,0),(-1,-1), 6),
                ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                ("ALIGN",(2,0),(2,0),"CENTER"),
            ]))
            story.append(footer_tbl)

            # ── بناء PDF ──────────────────────────────────────────────────
            doc.build(story)
            FileExporter.notify_saved(page, pdf_path)
            return pdf_path

        except ImportError as ie:
            _fb = InvoicePDFGenerator._generate_fpdf(invoice_id, page)
            if _fb: return _fb
            if page: UIHelpers.show_message(page, f"⚠️ {ie}. pip install reportlab أو fpdf2", "red")
            return None
        except Exception as ex:
            import traceback; traceback.print_exc()
            _fb = InvoicePDFGenerator._generate_fpdf(invoice_id, page)
            if _fb: return _fb
            if page: UIHelpers.show_message(page, f"{T('pdf_error')}: {ex}", "red")
            return None

    @staticmethod
    def _generate_fpdf(invoice_id, page=None):
        """بديل عبر fpdf2 بنفس تصميم الفاتورة الأصلي (ترويسة، جدول، مبالغ، توقيعات، QR)"""
        try:
            from datetime import datetime as dt2
            conn = DatabaseManager.get_connection(); cur = conn.cursor()
            cur.execute("""SELECT customer_name, customer_phone, total_amount, paid_amount,
                       remaining_amount, date, paid, discount_percent, discount_amount, is_finalized
                       FROM invoices WHERE id=?""", (invoice_id,))
            inv = cur.fetchone()
            if not inv:
                conn.close()
                if page: UIHelpers.show_message(page, T("pdf_error"), "red")
                return None
            cname, cphone, total, paid_amt, remaining, idate, paid_status, disc_pct, disc_amt, is_final = inv
            disc_amt = disc_amt or 0; disc_pct = disc_pct or 0
            paid_amt = paid_amt or 0; remaining = remaining or 0
            original_total = total + disc_amt
            cname_s = str(cname or ""); cphone_s = str(cphone or "—")
            cur.execute("SELECT item_name,quantity,price,subtotal FROM invoice_items WHERE invoice_id=? ORDER BY id",
                        (invoice_id,))
            items = cur.fetchall(); conn.close()
            try: fmt_date = dt2.strptime(idate, "%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d")
            except Exception: fmt_date = str(idate)[:10]

            k = _PdfKit(); p = k.pdf; lang = k.lang; rtl = k.rtl
            ci = InvoicePDFGenerator.COMPANY_INFO
            pdf_path = str(FileExporter.get_save_dir('Invoices') /
                           f"Invoice_{invoice_id}_{dt2.now().strftime('%Y%m%d_%H%M%S')}.pdf")
            C_DARK, C_ACC, C_GREEN, C_RED, C_ORANGE = "#1A237E", "#0288D1", "#2E7D32", "#C62828", "#E65100"
            C_GREY, C_LGREY, C_THEAD, C_ROW2, C_BORDER = "#546E7A", "#ECEFF1", "#0D47A1", "#F0F4F8", "#B0BEC5"
            X, W = 15, 180
            AL = "R" if rtl else "L"

            def tr(ar, fr, en):
                return ar if lang == "ar" else (fr if lang == "fr" else en)

            # 1) الترويسة
            k.box(X, 10, W, 24, C_LGREY)
            k.line(X, 34, X + W, 34, C_DARK, 0.9)
            k.text(X + 4, 11, 100, 14, ci["name"], 28, True, C_DARK, "L")
            k.text(X + W - 64, 11, 60, 10, tr("فاتورة", "Facture", "INVOICE"), 20, True, C_ACC, "R")
            k.text(X + W - 64, 21, 60, 6, f"#{invoice_id}", 11, False, C_GREY, "R")
            k.text(X + 4, 27, 100, 6, ci["email"], 9, False, C_GREY, "L")
            k.text(X + W - 64, 27, 60, 6, fmt_date, 9, False, C_GREY, "R")

            # 2) العميل والحالة
            if paid_status: stxt, sclr = T("paid_label"), C_GREEN
            elif paid_amt > 0: stxt, sclr = T("paid_partial"), C_ORANGE
            else: stxt, sclr = T("unpaid_label"), C_RED
            fin = bool(is_final or paid_status)
            ityp = T("invoice_final") if fin else T("invoice_draft")
            tclr = "#6A1B9A" if fin else C_ORANGE
            client_lbl = T("customer") if lang == "ar" else "Client"
            phone_lbl = T("phone") if lang == "ar" else ("Tél" if lang == "fr" else "Phone")
            iw = [58, 47, 42, 33]; y = 39; x = X
            cells = [(f"{client_lbl}:  {cname_s}", 11, False, "#000000", AL),
                     (f"{phone_lbl}:  {cphone_s}", 10, False, C_GREY, AL),
                     (ityp, 10, True, tclr, "C"), (stxt, 10, True, sclr, "C")]
            for (t, sz, bd, cl, al), w in zip(cells, iw):
                k.box(x, y, w, 12, "#F8F9FA", C_BORDER, 0.3)
                k.text(x + 2, y, w - 4, 12, t, sz, bd, cl, al)
                x += w
            y += 17

            # 3) جدول المنتجات
            if lang == "ar": th = [T("col_name"), T("col_qty"), T("col_price"), T("col_value")]
            elif lang == "fr": th = ["Désignation", "Qté", "Prix Unit.", "Montant"]
            else: th = ["Designation", "Qty", "Unit Price", "Amount"]
            cw = [82, 19, 39.5, 39.5]

            def head(y):
                x = X
                for h, w in zip(th, cw):
                    k.box(x, y, w, 9, C_THEAD, C_BORDER)
                    k.text(x, y, w, 9, h, 10, True, "#FFFFFF", "C")
                    x += w
                return y + 9
            y = head(y)
            for i, (iname, qty, price, sub) in enumerate(items):
                if y + 8 > 275:
                    p.add_page(); y = head(15)
                bg = "#FFFFFF" if i % 2 == 0 else C_ROW2
                vals = [(str(iname), False, "#000000", AL), (str(qty), False, "#000000", "C"),
                        (f"{price:,.0f}", False, "#000000", "C"), (f"{sub:,.0f}", True, C_DARK, "C")]
                x = X
                for (v, bd, cl, al), w in zip(vals, cw):
                    k.box(x, y, w, 8, bg, C_BORDER)
                    k.text(x + 1.5, y, w - 3, 8, v, 10, bd, cl, al)
                    x += w
                y += 8
            y += 5

            # 4) ملخص المبالغ
            rows = [(T("original_total_label"), f"{original_total:,.0f}", True, "#000000")]
            if disc_pct > 0:
                rows.append((f"{T('discount')} ({disc_pct:.1f}%)", f"{-int(disc_amt):,}", False, C_ORANGE))
            rows.append((T("total"), f"{total:,.0f}", True, C_DARK))
            rows.append((T("paid_amount"), f"{paid_amt:,.0f}", False, C_GREEN))
            if remaining > 0:
                rows.append((T("remaining"), f"{remaining:,.0f}", True, C_RED))
            if y + 8 * len(rows) + 75 > 285:
                p.add_page(); y = 15
            for i, (lbl, val, bd, cl) in enumerate(rows):
                last = i == len(rows) - 1
                bg = ("#E8F5E9" if remaining == 0 else "#FFEBEE") if last else "#FFFFFF"
                k.box(X, y, 110, 8, bg, C_BORDER); k.box(X + 110, y, 70, 8, bg, C_BORDER)
                k.text(X + 3, y, 104, 8, lbl, 10, bd, cl, "L")
                k.text(X + 112, y, 65, 8, val, 10, bd, cl, "R")
                if last: k.line(X, y, X + W, y, C_DARK, 0.5)
                y += 8
            y += 7

            # 5) التوقيعات والختم
            k.line(X, y, X + W, y, C_BORDER, 0.3); y += 3
            k.text(X, y, W, 7, tr("التوقيعات والمصادقة", "Signatures et approbation", "Signatures & Approval"), 11, True, C_DARK, "C")
            y += 9
            sig = [(tr("توقيع المدير", "Signature Direction", "Manager Signature"), 46),
                   (tr("التاريخ", "Date", "Date"), 30),
                   (tr("توقيع العميل", "Signature Client", "Client Signature"), 46),
                   (tr("ختم الشركة", "Cachet de la société", "Company Stamp"), 58)]
            x = X
            for i, (lbl, w) in enumerate(sig):
                k.box(x, y, w, 8, "#EDE7F6", C_BORDER)
                k.box(x, y, w, 30, None, C_DARK if i == 3 else C_BORDER, 0.5 if i == 3 else 0.3)
                k.text(x, y, w, 8, lbl, 9, True, C_GREY, "C")
                if i < 3:
                    k.line(x + 2, y + 24, x + w - 2, y + 24, C_BORDER, 0.3)
                x += w
            y += 34

            # 6) ملاحظة الفاتورة المبدئية
            if not fin:
                k.text(X, y, W, 6, tr("فاتورة مبدئية — تحتاج تأكيد لتصبح نهائية",
                                      "Facture provisoire — nécessite confirmation pour devenir définitive",
                                      "Proforma invoice — requires confirmation to become final"), 8, False, C_ORANGE, "C")
                y += 8

            # 7) الذيل: بيانات الشركة + شكر + QR
            if y + 34 > 290:
                p.add_page(); y = 15
            k.line(X, y, X + W, y, C_BORDER, 0.2); y += 2
            k.box(X, y, W, 32, C_LGREY, C_BORDER, 0.2)
            k.text(X + 4, y + 4, 60, 7, ci["name"], 11, True, C_DARK, "L")
            k.text(X + 4, y + 12, 60, 6, f"Tel: {ci['phone']}", 9, False, C_GREY, "L")
            k.text(X + 4, y + 18, 60, 6, ci["email"], 8, False, C_GREY, "L")
            k.text(X + 62, y, 76, 32, tr("شكراً لثقتكم بنا", "Merci pour votre confiance", "Thank you for your business"), 9, False, C_GREY, "C")
            k.qr(f"Invoice#{invoice_id}|{cname_s}|{cphone_s}|Total:{total}|Paid:{paid_amt}|Date:{fmt_date}",
                 X + W - 30, y + 3.5, 25)

            p.output(pdf_path)
            FileExporter.notify_saved(page, pdf_path)
            return pdf_path
        except Exception as ex:
            import traceback; traceback.print_exc()
            if page: UIHelpers.show_message(page, f"{T('pdf_error')}: {ex}", "red")
            return None

class CustomerServiceManager:
    def __init__(self, app):
        self.app = app

    @staticmethod
    def unread_count():
        try:
            c = DatabaseManager.get_connection(); cur = c.cursor()
            cur.execute("SELECT COUNT(*) FROM customer_messages WHERE is_read=0 AND is_from_admin=0")
            n = cur.fetchone()[0]; c.close(); return n
        except: return 0

    def show(self):
        self.app.state["current_page"] = "customer_service"
        self.app.state["main_content"].controls.clear()
        if self.app.page and hasattr(self.app.page,'appbar'):
            self.app.page.appbar = ft.AppBar(
                title=ft.Text(T("customer_service_title"),size=20,weight="bold"),
                bgcolor="#E91E63", color="white", center_title=True, toolbar_height=60
            )

        search_field = ft.TextField(hint_text=T("search_conversations"), expand=True,
            border_color="#E91E63", filled=True, text_size=13, height=45, border_radius=8,
            prefix_icon="search")

        conv_col = ft.Column(spacing=5, scroll=ft.ScrollMode.ADAPTIVE, expand=True)
        detail_col = ft.Column(spacing=5, scroll=ft.ScrollMode.ADAPTIVE, expand=True)

        conv_ctr = ft.Container(content=conv_col, expand=True,
            border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),
                             bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
            border_radius=10, padding=5)
        detail_ctr = ft.Container(content=detail_col, expand=True, bgcolor="#FAFAFA",
            border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),
                             bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
            border_radius=10, padding=5)

        def load_convs(srch=""):
            try:
                c = DatabaseManager.get_connection(); cur = c.cursor()
                if srch:
                    cur.execute("""SELECT DISTINCT customer_name, MAX(created_at),
                        SUM(CASE WHEN is_read=0 AND is_from_admin=0 THEN 1 ELSE 0 END)
                        FROM customer_messages WHERE customer_name LIKE ? OR message LIKE ?
                        GROUP BY customer_name ORDER BY MAX(created_at) DESC""",
                        (f"%{srch}%",f"%{srch}%"))
                else:
                    cur.execute("""SELECT DISTINCT customer_name, MAX(created_at),
                        SUM(CASE WHEN is_read=0 AND is_from_admin=0 THEN 1 ELSE 0 END)
                        FROM customer_messages GROUP BY customer_name ORDER BY MAX(created_at) DESC""")
                rows = cur.fetchall(); c.close()
            except: rows = []
            conv_col.controls.clear()
            conv_col.controls.append(ft.FilledButton(T("new_message"),height=38,width=180,
                on_click=lambda e: show_new_msg_dlg(),
                style=ft.ButtonStyle(bgcolor="#E91E63",color="white",
                    shape=ft.RoundedRectangleBorder(radius=8),text_style=ft.TextStyle(size=12))))
            if not rows:
                conv_col.controls.append(ft.Container(
                    content=ft.Text(T("no_messages"),size=13,color="grey",text_align="center"),padding=15))
            else:
                for cname,ldt,unread in rows:
                    try: fdt=datetime.strptime(ldt,"%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d")
                    except: fdt=str(ldt) if ldt else ""
                    conv_col.controls.append(ft.Container(
                        content=ft.Column([
                            ft.Row([ft.Text("👤",size=14),ft.Text(cname,size=12,weight="bold",expand=True),
                                ft.Container(content=ft.Text(str(int(unread)),size=10,color="white"),
                                    bgcolor="#F44336",border_radius=10,
                                    padding=ft.Padding(left=5,top=1,right=5,bottom=1),visible=unread>0)]),
                            ft.Text(fdt,size=9,color="#888888"),
                        ],spacing=2), padding=8,
                        border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),
                                         bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                        border_radius=6,bgcolor="#FFFFFF",
                        on_click=lambda e,n=cname: show_conv(n)))
            if self.app.page: self.app.page.update()

        def show_conv(customer_name):
            try:
                c=DatabaseManager.get_connection();cur=c.cursor()
                cur.execute("UPDATE customer_messages SET is_read=1 WHERE customer_name=? AND is_from_admin=0",(customer_name,))
                c.commit();c.close()
            except: pass
            try:
                c=DatabaseManager.get_connection();cur=c.cursor()
                cur.execute("SELECT id,message,is_from_admin,created_at FROM customer_messages WHERE customer_name=? ORDER BY created_at ASC",(customer_name,))
                msgs=cur.fetchall();c.close()
            except: msgs=[]
            try:
                c=DatabaseManager.get_connection();cur=c.cursor()
                cur.execute("SELECT COUNT(*),SUM(CASE WHEN paid=1 THEN 1 ELSE 0 END) FROM invoices WHERE customer_name=?",(customer_name,))
                ir=cur.fetchone();c.close()
                inv_t=ir[0] if ir else 0; inv_p=ir[1] if ir and ir[1] else 0
            except: inv_t=inv_p=0
            detail_col.controls.clear()
            detail_col.controls.append(ft.Container(
                content=ft.Column([
                    ft.Text(f"👤 {customer_name}",size=13,weight="bold"),
                    ft.Text(f"🧾 {T('total_invoices')}: {inv_t}  ✅ {T('paid_label')}: {inv_p}",size=10,color="#666"),
                ],spacing=2),padding=8,bgcolor="#E3F2FD",border_radius=8))
            for _,mtxt,fadmin,mdt in msgs:
                try: fmt=datetime.strptime(mdt,"%Y-%m-%d %H:%M:%S").strftime("%H:%M %Y-%m-%d")
                except: fmt=str(mdt)
                align=ft.CrossAxisAlignment.END if fadmin else ft.CrossAxisAlignment.START
                bg="#DCF8C6" if fadmin else "#FFFFFF"
                sender=T("from_admin") if fadmin else f"👤 {customer_name}"
                detail_col.controls.append(ft.Column([ft.Container(
                    content=ft.Column([ft.Text(sender,size=9,color="#888"),ft.Text(mtxt,size=12),ft.Text(fmt,size=8,color="#AAA")],spacing=2),
                    padding=8,bgcolor=bg,border_radius=10,
                    border=ft.Border(top=ft.BorderSide(0.5,"#DDD"),right=ft.BorderSide(0.5,"#DDD"),
                                     bottom=ft.BorderSide(0.5,"#DDD"),left=ft.BorderSide(0.5,"#DDD")))
                ],horizontal_alignment=align))
            rep_f=ft.TextField(hint_text=T("message_placeholder"),expand=True,border_color="#E91E63",
                filled=True,text_size=12,multiline=True,min_lines=2,max_lines=3,border_radius=8)
            def send_rep(e):
                if not rep_f.value or not rep_f.value.strip(): return
                try:
                    c=DatabaseManager.get_connection();cur=c.cursor()
                    cur.execute("INSERT INTO customer_messages(customer_name,message,is_from_admin,is_read) VALUES(?,?,1,1)",(customer_name,rep_f.value.strip()))
                    c.commit();c.close()
                    UIHelpers.show_message(self.app.page,T("msg_sent"),"green")
                    rep_f.value=""
                    show_conv(customer_name); load_convs()
                except Exception as ex: UIHelpers.show_message(self.app.page,f"⚠️ {ex}","red")
            detail_col.controls.append(ft.Divider())
            detail_col.controls.append(ft.Row([rep_f,ft.FilledButton(T("send_message"),height=45,on_click=send_rep,
                style=ft.ButtonStyle(bgcolor="#E91E63",color="white",shape=ft.RoundedRectangleBorder(radius=8)))],spacing=5))
            if self.app.page: self.app.page.update()

        def show_new_msg_dlg():
            nf=ft.TextField(label=T("customer_name"),border_color="#E91E63",filled=True,width=270)
            pf=ft.TextField(label=T("phone"),border_color="#E91E63",filled=True,width=270)
            mf=ft.TextField(label=T("message_placeholder"),border_color="#E91E63",filled=True,multiline=True,min_lines=3,width=270)
            def do_send(e):
                if not nf.value or not mf.value: return
                try:
                    c=DatabaseManager.get_connection();cur=c.cursor()
                    cur.execute("INSERT INTO customer_messages(customer_name,customer_phone,message,is_from_admin) VALUES(?,?,?,0)",
                        (nf.value.strip(),pf.value.strip(),mf.value.strip()))
                    c.commit();c.close()
                    dlg.open=False;self.app.page.update()
                    UIHelpers.show_message(self.app.page,T("msg_sent"),"green"); load_convs()
                except Exception as ex: UIHelpers.show_message(self.app.page,f"⚠️ {ex}","red")
            dlg=ft.AlertDialog(title=ft.Text(T("new_message"),size=15,weight="bold"),
                content=ft.Column([nf,pf,mf],spacing=10,tight=True),
                actions=[ft.FilledButton(T("send_message"),on_click=do_send,
                    style=ft.ButtonStyle(bgcolor="#E91E63",color="white")),
                    ft.FilledButton(T("cancel"),on_click=lambda e:[setattr(dlg,"open",False),self.app.page.update()])])
            self.app.page.overlay.append(dlg); dlg.open=True; self.app.page.update()

        search_field.on_change = lambda e: load_convs(search_field.value or "")

        layout = ft.Container(content=ft.Column([
            ft.Row([search_field],spacing=5),ft.Container(height=5),
            ft.ResponsiveRow([
                ft.Container(content=conv_ctr,col={"xs":12,"sm":4}),
                ft.Container(content=detail_ctr,col={"xs":12,"sm":8}),
            ],spacing=10,expand=True)
        ],spacing=8,expand=True),expand=True,padding=10,margin=ft.Margin(left=0,top=0,right=0,bottom=20))

        self.app.state["main_content"].controls=[layout,UIHelpers.create_back_button(lambda e:self.app.main_menu.show())]
        load_convs()
        if self.app.page: self.app.page.update()


# ==================== AI Inventory Assistant ====================
class InventoryAssistant:
    def __init__(self, app):
        self.app = app

    def _query(self, q_text):
        q = q_text.lower().strip()
        words = [w for w in q.split() if len(w) > 2]
        conn = DatabaseManager.get_connection(); cur = conn.cursor()
        found = None
        if words:
            ph = " OR ".join(["LOWER(name) LIKE ?" for _ in words])
            params = [f"%{w}%" for w in words]
            cur.execute(f"""
                SELECT i.name,
                  COALESCE(SUM(CASE WHEN t.quantity>0 THEN t.quantity ELSE 0 END),0) -
                  COALESCE(SUM(CASE WHEN t.quantity<0 THEN -t.quantity ELSE 0 END),0) as stock,
                  i.price
                FROM items i LEFT JOIN transactions t ON t.item_id=i.id
                WHERE {ph} GROUP BY i.id LIMIT 1""", params)
            found = cur.fetchone()
        alts = []
        if not found:
            cur.execute("""
                SELECT i.name,
                  COALESCE(SUM(CASE WHEN t.quantity>0 THEN t.quantity ELSE 0 END),0)-
                  COALESCE(SUM(CASE WHEN t.quantity<0 THEN -t.quantity ELSE 0 END),0) as stock,
                  i.price
                FROM items i LEFT JOIN transactions t ON t.item_id=i.id
                GROUP BY i.id HAVING stock>0 ORDER BY RANDOM() LIMIT 3""")
            alts = cur.fetchall()
        conn.close()
        lang = LangManager.current()
        if found:
            name, stock, price = found; stock = stock or 0
            if stock > 0:
                if lang=="ar":
                    return f"✅ {T('product_available')} ({name})!\n📦 {T('product_qty')} {int(stock)}\n💰 {T('product_price')} {int(price):,}"
                elif lang=="fr":
                    return f"✅ '{name}' est disponible!\n📦 Quantite: {int(stock)}\n💰 Prix: {int(price):,}"
                else:
                    return f"✅ '{name}' is available!\n📦 Qty: {int(stock)}\n💰 Price: {int(price):,}"
            else:
                msg = f"❌ {T('product_unavailable')} ({name})"
                if alts: msg += f"\n💡 {T('suggest_alternative')}: {', '.join(a[0] for a in alts)}"
                return msg
        else:
            msg = f"🔍 {T('no_results')}"
            if alts: msg += f"\n💡 {T('suggest_alternative')}: {', '.join(a[0] for a in alts)}"
            return msg

    def show(self):
        self.app.state["current_page"] = "ai_assistant"
        self.app.state["main_content"].controls.clear()
        if self.app.page and hasattr(self.app.page,'appbar'):
            self.app.page.appbar = ft.AppBar(title=ft.Text(T("ai_assistant_title"),size=18,weight="bold"),
                bgcolor="#673AB7",color="white",center_title=True,toolbar_height=60)

        chat_col = ft.Column(spacing=8,scroll=ft.ScrollMode.ADAPTIVE,expand=True,controls=[
            ft.Container(content=ft.Text(T("assistant_greeting"),size=13),
                padding=10,bgcolor="#EDE7F6",border_radius=10)])

        q_field = ft.TextField(hint_text=T("ask_assistant"),expand=True,border_color="#673AB7",
            filled=True,text_size=13,border_radius=8,height=48,on_submit=lambda e:ask(e))

        def ask(e):
            q = q_field.value
            if not q or not q.strip(): return
            q_field.value = ""
            chat_col.controls.append(ft.Column([ft.Container(
                content=ft.Text(q,size=12),padding=8,bgcolor="#BBDEFB",border_radius=10,
                margin=ft.Margin(left=40,top=0,right=0,bottom=0))],horizontal_alignment=ft.CrossAxisAlignment.START))
            ans = self._query(q)
            chat_col.controls.append(ft.Column([ft.Container(
                content=ft.Text(ans,size=12),padding=8,bgcolor="#E8F5E9",border_radius=10,
                margin=ft.Margin(left=0,top=0,right=40,bottom=0))],horizontal_alignment=ft.CrossAxisAlignment.END))
            if self.app.page: self.app.page.update()

        def show_all(e):
            conn=DatabaseManager.get_connection();cur=conn.cursor()
            cur.execute("""SELECT i.name,
                COALESCE(SUM(CASE WHEN t.quantity>0 THEN t.quantity ELSE 0 END),0)-
                COALESCE(SUM(CASE WHEN t.quantity<0 THEN -t.quantity ELSE 0 END),0) as stock,
                i.price FROM items i LEFT JOIN transactions t ON t.item_id=i.id
                GROUP BY i.id HAVING stock>0 ORDER BY i.name""")
            its=cur.fetchall();conn.close()
            if its:
                lines="\n".join([f"• {n} — {int(s)} — {int(p):,}" for n,s,p in its])
                chat_col.controls.append(ft.Container(
                    content=ft.Text(f"📦 {T('products_available_title')}:\n{lines}",size=11),
                    padding=8,bgcolor="#E8F5E9",border_radius=10))
            if self.app.page: self.app.page.update()

        lang=LangManager.current()
        qqar=["كم الكمية؟","كم السعر؟","هل يوجد بديل؟"]
        qqfr=["Quelle quantite?","Quel prix?","Y a-t-il alternative?"]
        qqen=["What is the quantity?","What is the price?","Any alternative?"]
        qq=qqar if lang=="ar" else (qqfr if lang=="fr" else qqen)
        quick=ft.Row([ft.FilledButton(q,height=32,on_click=lambda e,qv=q:[setattr(q_field,"value",qv) or ask(None)],
            style=ft.ButtonStyle(bgcolor="#EDE7F6",color="#673AB7",shape=ft.RoundedRectangleBorder(radius=14),
            text_style=ft.TextStyle(size=11))) for q in qq],spacing=5,wrap=True)

        content=ft.Container(content=ft.Column([
            ft.Container(content=chat_col,expand=True,
                border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),
                                 bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                border_radius=10,padding=8,height=400),
            ft.Container(height=4),quick,
            ft.FilledButton("📦 "+T("products_available_title"),height=34,on_click=show_all,
                style=ft.ButtonStyle(bgcolor="#E8F5E9",color="#388E3C",shape=ft.RoundedRectangleBorder(radius=8),
                text_style=ft.TextStyle(size=12))),
            ft.Container(height=4),
            ft.Row([q_field,ft.FilledButton("📤",height=48,width=50,on_click=ask,
                style=ft.ButtonStyle(bgcolor="#673AB7",color="white",shape=ft.RoundedRectangleBorder(radius=8)))],spacing=5),
            ft.Container(height=5),UIHelpers.create_back_button(lambda e:self.app.main_menu.show()),
        ],spacing=8,scroll=ft.ScrollMode.ADAPTIVE,expand=True),expand=True,padding=10,
        margin=ft.Margin(left=0,top=0,right=0,bottom=20))

        self.app.state["main_content"].controls=[content]
        if self.app.page: self.app.page.update()


# ==================== Advanced Search ====================
class AdvancedSearch:
    def __init__(self, app):
        self.app = app

    def show(self):
        self.app.state["current_page"] = "advanced_search"
        self.app.state["main_content"].controls.clear()
        if self.app.page and hasattr(self.app.page,'appbar'):
            self.app.page.appbar = ft.AppBar(title=ft.Text(T("advanced_search_title"),size=18,weight="bold"),
                bgcolor="#FF5722",color="white",center_title=True,toolbar_height=60)

        cust_f=ft.TextField(label=T("search_by_customer"),border_color="#FF5722",filled=True,text_size=13,height=48,border_radius=8)
        phon_f=ft.TextField(label=T("search_by_phone"),border_color="#FF5722",filled=True,text_size=13,height=48,border_radius=8)
        inv_f=ft.TextField(label=T("search_by_invoice"),border_color="#FF5722",filled=True,text_size=13,height=48,border_radius=8,keyboard_type=ft.KeyboardType.NUMBER)
        prod_f=ft.TextField(label=T("search_by_product"),border_color="#FF5722",filled=True,text_size=13,height=48,border_radius=8)
        df_f=ft.TextField(label=T("date_from")+" (YYYY-MM-DD)",border_color="#FF5722",filled=True,text_size=13,height=48,border_radius=8)
        dt_f=ft.TextField(label=T("date_to")+" (YYYY-MM-DD)",border_color="#FF5722",filled=True,text_size=13,height=48,border_radius=8)
        res_col=ft.Column(spacing=5,scroll=ft.ScrollMode.ADAPTIVE)

        def do_search(e):
            res_col.controls.clear()
            conn=DatabaseManager.get_connection();cur=conn.cursor()
            sql="SELECT inv.id,inv.customer_name,inv.customer_phone,inv.total_amount,inv.date,inv.paid,inv.is_finalized,'' FROM invoices inv WHERE 1=1"
            params=[]
            if cust_f.value: sql+=" AND LOWER(inv.customer_name) LIKE ?"; params.append(f"%{cust_f.value.lower()}%")
            if phon_f.value: sql+=" AND inv.customer_phone LIKE ?"; params.append(f"%{phon_f.value}%")
            if inv_f.value:
                try: sql+=" AND inv.id=?"; params.append(int(inv_f.value))
                except: pass
            if df_f.value: sql+=" AND DATE(inv.date)>=?"; params.append(df_f.value)
            if dt_f.value: sql+=" AND DATE(inv.date)<=?"; params.append(dt_f.value)
            cur.execute(sql+" ORDER BY inv.date DESC LIMIT 50",params)
            rows=list(cur.fetchall())
            if prod_f.value:
                cur.execute("""SELECT inv.id,inv.customer_name,inv.customer_phone,inv.total_amount,inv.date,inv.paid,inv.is_finalized,ii.item_name
                    FROM invoice_items ii JOIN invoices inv ON inv.id=ii.invoice_id
                    WHERE LOWER(ii.item_name) LIKE ? ORDER BY inv.date DESC LIMIT 30""",
                    (f"%{prod_f.value.lower()}%",))
                rows+=list(cur.fetchall())
            conn.close()
            if not rows:
                res_col.controls.append(ft.Container(
                    content=ft.Text(T("no_results"),size=14,color="grey",text_align="center"),padding=20))
            else:
                res_col.controls.append(ft.Text(f"{T('search_results')}: {len(rows)}",size=13,weight="bold",color="#FF5722"))
                seen=set()
                for rid,rcname,rphone,rtotal,rdate,rpaid,rfinal,ritem in rows:
                    key=f"{rid}-{ritem}"
                    if key in seen: continue
                    seen.add(key)
                    try: fdate=datetime.strptime(rdate,"%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d")
                    except: fdate=str(rdate)
                    stat=T("paid_label") if rpaid else T("unpaid_label")
                    sc="#4CAF50" if rpaid else "#F44336"
                    itl=T("invoice_final") if (rfinal or rpaid) else T("invoice_draft")
                    res_col.controls.append(ft.Container(
                        content=ft.Column([
                            ft.Row([ft.Text(f"🧾 #{rid}",size=12,weight="bold"),
                                    ft.Text(itl,size=10,color="#9C27B0" if (rfinal or rpaid) else "#FF9800"),
                                    ft.Container(content=ft.Text(stat,size=10,color=sc),
                                        bgcolor="#E8F5E9" if rpaid else "#FFEBEE",
                                        padding=ft.Padding(left=6,top=2,right=6,bottom=2),border_radius=4)],spacing=5),
                            ft.Row([ft.Text(f"👤 {rcname}",size=11),ft.Text(f"📞 {rphone or '—'}",size=10,color="#666")],spacing=10),
                            ft.Row([ft.Text(f"💰 {rtotal:,}",size=11,weight="bold"),ft.Text(f"📅 {fdate}",size=10,color="#666")],spacing=10),
                            ft.Text(f"📦 {ritem}",size=10,color="#666") if ritem else ft.Text("",size=0),
                            ft.Row([
                                ft.FilledButton(T("col_actions"),height=28,
                                    on_click=lambda e,iid=rid:self.app.invoices.show_invoice_details_new(e,iid),
                                    style=ft.ButtonStyle(bgcolor="#FF5722",color="white",
                                        shape=ft.RoundedRectangleBorder(radius=6),text_style=ft.TextStyle(size=10))),
                                ft.FilledButton("📄 PDF",height=28,
                                    on_click=lambda e,iid=rid:InvoicePDFGenerator.generate(iid,self.app.page),
                                    style=ft.ButtonStyle(bgcolor="#1565C0",color="white",
                                        shape=ft.RoundedRectangleBorder(radius=6),text_style=ft.TextStyle(size=10))),
                            ],spacing=5),
                        ],spacing=3),
                        padding=10,bgcolor="#FFFFFF",
                        border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),
                                         bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                        border_radius=8))
            if self.app.page: self.app.page.update()

        def clear_all(e):
            for f in [cust_f,phon_f,inv_f,prod_f,df_f,dt_f]: f.value=""
            res_col.controls.clear()
            if self.app.page: self.app.page.update()

        content=ft.Container(content=ft.Column([
            ft.ResponsiveRow([
                ft.Container(content=cust_f,col={"xs":12,"sm":6}),
                ft.Container(content=phon_f,col={"xs":12,"sm":6}),
                ft.Container(content=inv_f,col={"xs":12,"sm":6}),
                ft.Container(content=prod_f,col={"xs":12,"sm":6}),
                ft.Container(content=df_f,col={"xs":12,"sm":6}),
                ft.Container(content=dt_f,col={"xs":12,"sm":6}),
            ],spacing=8),
            ft.Row([
                ft.FilledButton(T("search_all"),height=45,expand=True,on_click=do_search,
                    style=ft.ButtonStyle(bgcolor="#FF5722",color="white",shape=ft.RoundedRectangleBorder(radius=8),
                    text_style=ft.TextStyle(size=14,weight="bold"))),
                ft.FilledButton(T("clear_search"),height=45,on_click=clear_all,
                    style=ft.ButtonStyle(bgcolor="#9E9E9E",color="white",shape=ft.RoundedRectangleBorder(radius=8))),
            ],spacing=8),
            ft.Container(height=5),
            ft.Container(content=res_col,expand=True,
                border=ft.Border(top=ft.BorderSide(1,"#E0E0E0"),right=ft.BorderSide(1,"#E0E0E0"),
                                 bottom=ft.BorderSide(1,"#E0E0E0"),left=ft.BorderSide(1,"#E0E0E0")),
                border_radius=10,padding=5,height=380),
            ft.Container(height=10),
            UIHelpers.create_back_button(lambda e:self.app.main_menu.show()),
            ft.Container(height=20),
        ],spacing=8,scroll=ft.ScrollMode.ADAPTIVE),expand=True,padding=10,
        margin=ft.Margin(left=0,top=0,right=0,bottom=20))

        self.app.state["main_content"].controls=[content]
        if self.app.page: self.app.page.update()


# ==================== Main Application ====================
class InventoryApp:
    """التطبيق الرئيسي"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.state = self.create_app_state()
        self.page = None
        LangManager._app_ref = self   # lets set_lang rebuild search_field
        
        self.ui_helpers = UIHelpers()
        self.auth = AuthManager(self)
        self.main_menu = MainMenu(self)
        self.inventory = InventoryManager(self)
        self.add_item = AddItemPage(self)
        self.debts = DebtManager(self)
        self.invoices = InvoiceManager(self)
        self.reports = ReportManager(self)
        self.sales_menu = SalesMenu(self)
        self.customer_dashboard = CustomerDashboard(self)
        self.user_management = UserManagement(self)
        self.admin_dashboard = AdminDashboard(self)
        self.backup = BackupManager(self)
        self.customer_service = CustomerServiceManager(self)
        self.ai_assistant = InventoryAssistant(self)
        self.advanced_search = AdvancedSearch(self)
    
    def create_app_state(self):
        """إنشاء حالة التطبيق"""
        return {
            "current_user": None,
            "user_id": None,
            "user_role": None,
            "logged_in": False,
            "current_page": "login",
            "current_search_term": "",
            "page": None,
            "main_content": ft.Column(scroll=ft.ScrollMode.AUTO, expand=True),
            "search_field": ft.TextField(
                hint_text=T("search_product"),
                label=T("search_product_label"),
                expand=True,
                border_color="#4CAF50",
                filled=True,
                text_size=14,
                max_length=100
            )
        }
    
    def main(self, page: ft.Page):
        """الدالة الرئيسية — متعدد المنصات"""
        self.db_manager.init_database()
        self.state["page"] = page
        self.page = page

        page.title = T("app_title")
        page.theme_mode = ft.ThemeMode.LIGHT
        page.rtl = (LangManager.current() == "ar")
        page.padding = 0
        page.scroll = ft.ScrollMode.ADAPTIVE

        # خط المنصة
        _fn = _get_font(page)
        page.fonts = {"AppFont": _fn}
        page.theme = ft.Theme(font_family="AppFont")

        # حجم النافذة حسب المنصة
        try:
            if _is_mobile(page):
                page.window.width      = 400
                page.window.height     = 720
                page.window.min_width  = 320
                page.window.min_height = 568
            else:
                page.window.width      = 500
                page.window.height     = 820
                page.window.min_width  = 400
                page.window.min_height = 600
                page.window.maximizable = True
            page.window.resizable = True
        except Exception:
            pass

        # إعادة رسم عند تغيير الحجم
        def _on_resize(e):
            page.rtl = (LangManager.current() == "ar")
            page.update()
        page.on_resized = _on_resize

        page.add(self.state["main_content"])
        self.auth.show_login_page()

# تشغيل التطبيق
if __name__ == "__main__":
    app = InventoryApp()
    # view=None: نافذة على الكمبيوتر، WebView على أندرويد
    ft.run(
        app.main,
        assets_dir="assets",
    )