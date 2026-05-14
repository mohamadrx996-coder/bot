"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                         NexSecurity Bot                                     ║
║              Advanced Protection & Auto-Restore System                     ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import re
import json
import asyncio
import datetime
import time
import urllib.parse
from typing import Optional, Dict, List, Set, Any
from collections import defaultdict

import discord
from discord.ext import commands
from discord import app_commands
from discord.ui import Button, View, Modal, TextInput, Select

# تحميل متغيرات البيئة من ملف .env
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("[OK] Loaded .env file")
except ImportError:
    print("[WARN] python-dotenv not installed, using system env vars only")

# ═══════════════════════════════════════════════════════════════════════════════
#                         إعدادات البوت - Bot Configuration
# ═══════════════════════════════════════════════════════════════════════════════

# <<< ضع توكن البوت هنا >>> أو أضفه في ملف .env كـ TOKEN=توكن_البوت
BOT_TOKEN = ""

# تحميل التوكن: أولوية من متغير البيئة TOKEN، ثم من القيمة أعلاه
TOKEN = os.getenv("TOKEN") or BOT_TOKEN
if not TOKEN:
    print("=" * 60)
    print("  [ERROR] لم يتم تقديم توكن البوت!")
    print("  ")
    print("  لحل المشكلة، اختر أحد الطرق التالية:")
    print("  1. أضف TOKEN=توكن_البوت في ملف .env")
    print("  2. أو ضع التوكن مباشرة في السطر 30 من هذا الملف")
    print("  3. أو عيّن متغير البيئة TOKEN قبل تشغيل البوت")
    print("  ")
    print("  مثال في .env:")
    print("  TOKEN=MTIzNDU2Nzg5MDEyMzQ1Njc4")
    print("=" * 60)
    raise SystemExit(1)
else:
    print(f"[OK] Token loaded (length: {len(TOKEN)})")
BOT_NAME = "NexSecurity"
SUPPORT_SERVER = "https://discord.gg/K6WDWAssYh"

# روابط ضارة شائعة للفلترة
MALICIOUS_LINK_PATTERNS = [
    r"discord\.gg/[a-zA-Z0-9]+",
    r"discord\.com/invite/[a-zA-Z0-9]+",
    r"dsc\.gg/[a-zA-Z0-9]+",
    r"invite\.gg/[a-zA-Z0-9]+",
    r"discord\.me/[a-zA-Z0-9]+",
    r"discord\.io/[a-zA-Z0-9]+",
    r"discord\.li/[a-zA-Z0-9]+",
    # FIX: Additional common malicious link patterns
    r"discord\.gg/[^\s]+",
    r"discord\.com/invite/[^\s]+",
    r"dsc\.gg/[^\s]+",
    r"discord\.gift/[^\s]+",
    r"discord\.app/[^\s]+",
    r"disboard\.org/[^\s]+",
]

# أنماط أسماء القنوات الممنوعة (نكز/تخريب)
BANNED_NAME_PATTERNS = [
    r"nuked",
    r"pwned",
    r"hacked\s*by",
    r"owned\s*by",
    r"get\s*rekt",
    r"server\s*destroyed",
    r"raided",
    r"crashed",
    r"gg\s*ez",
    r"lenny\s*face",
    # FIX: Additional nuke patterns commonly used
    r"owned",
    r"you\s*got\s*hacked",
    r"you\s*got\s*pwned",
    r"noob",
    r"rekt",
    r"lol\s*get\s*rekt",
    r"server\s*is\s*gone",
    r"bye\s*bye",
    r"f\s*you",
    r"screw\s*you",
]

# الألوان
RED = 0xFF0000
GREEN = 0x00FF00
BLUE = 0x5865F2
YELLOW = 0xFEE75C
ORANGE = 0xFF6600
PURPLE = 0x9b59b6
GOLD = 0xFFD700
CYAN = 0x00FFFF
DARK_RED = 0xCC0000

# ═══════════════════════════════════════════════════════════════════════════════
#                         نظام اللغة - Language System
# ═══════════════════════════════════════════════════════════════════════════════

LANGUAGES = {
    "ar": {
        "bot_name": "NexSecurity",
        "stats_title": "الإحصائيات",
        "attacks_blocked": "هجمات محجوبة",
        "logs_sent": "لوقات مرسلة",
        "names_restored": "أسماء مسترجعة",
        "bots_kicked": "بوتات مطرودة",
        "alts_blocked": "حسابات وهمية محجوبة",
        "spam_blocked": "سبام محجوب",
        "perms_removed": "صلاحيات مسحوبة",
        "roles_blocked": "إعطاء رتب محجوب",
        "raids_blocked": "غارات محجوبة",
        "links_blocked": "روابط محجوبة",
        "webhooks_blocked": "ويب هوك محجوب",
        "protection_title": "نظام الحماية المتقدم",
        "protection_desc": "إدارة جميع إعدادات الحماية والاستعادة التلقائية",
        "anti_nuke": "الحماية من التخريب",
        "name_guard": "حماية الأسماء",
        "admin_guard": "حماية الأدمن",
        "role_guard": "حماية إعطاء الرتب",
        "bot_guard": "حماية من البوتات",
        "anti_alt": "حماية الحسابات الوهمية",
        "anti_mention_spam": "حماية سبام المنشن",
        "anti_message_spam": "حماية سبام الرسائل",
        "anti_raid": "حماية الغارات",
        "anti_link": "حماية الروابط",
        "anti_webhook": "حماية الويب هوك",
        "emoji_filter": "فلتر الرموز التعبيرية",
        "enabled": "مفعّل",
        "disabled": "معطّل",
        "status": "الحالة",
        "owner_only": "هذا الأمر لصاحب السيرفر فقط!",
        "admin_only": "هذا الأمر للأدمن فقط!",
        "no_permission": "لا تملك صلاحية",
        "saved": "تم الحفظ بنجاح",
        "done": "تم بنجاح",
        "error": "حدث خطأ",
        "whitelist_title": "القائمة البيضاء",
        "whitelist_members": "الأعضاء المسموح لهم",
        "whitelist_bots": "البوتات المسموحة",
        "whitelist_roles": "الرتب المسموحة",
        "backup_title": "النسخ الاحتياطي",
        "backup_created": "تم إنشاء النسخة الاحتياطية بنجاح!",
        "backup_restored": "تمت استعادة النسخة الاحتياطية بنجاح!",
        "backup_deleted": "تم حذف النسخة الاحتياطية",
        "no_backups": "لا توجد نسخ احتياطية",
        "backup_list_title": "قائمة النسخ الاحتياطية",
        "logging_title": "نظام اللوق",
        "logging_set": "تم تعيين قناة اللوق",
        "logging_disabled": "تم إطفاء نظام اللوق",
        "spam_detected": "تم اكتشاف سبام!",
        "timeout_applied": "تم تطبيق الحظر المؤقت",
        "limit_settings": "إعدادات الحدود",
        "punishment_settings": "إعدادات العقاب",
        "ban": "حظر",
        "kick": "طرد",
        "channel_create_limit": "حد إنشاء القنوات",
        "channel_delete_limit": "حد حذف القنوات",
        "role_create_limit": "حد إنشاء الرتب",
        "role_delete_limit": "حد حذف الرتب",
        "mention_limit": "حد المنشن",
        "message_limit": "حد الرسائل",
        "raid_protection": "حماية الغارات - الانضمام المتعدد",
        "link_protection": "حماية الروابط الضارة",
        "webhook_protection": "حماية الويب هوك",
        "help_title": "NexSecurity - الحماية والاستعادة",
        "help_desc": "بوت متخصص في حماية السيرفرات والاستعادة التلقائية",
        "help_protection": "أنظمة الحماية",
        "help_backup": "أوامر النسخ الاحتياطي",
        "help_whitelist": "أوامر القائمة البيضاء",
        "help_logging": "أوامر اللوق",
        "already_enabled": "هذه الحماية مفعّلة بالفعل",
        "already_disabled": "هذه الحماية معطّلة بالفعل",
        "protection_enabled": "تم تفعيل الحماية",
        "protection_disabled": "تم إطفاء الحماية",
        "all_enabled": "تم تفعيل جميع أنظمة الحماية",
        "all_disabled": "تم إطفاء جميع أنظمة الحماية",
        "value_set": "تم تعيين القيمة",
        "member_added": "تمت إضافة العضو للقائمة البيضاء",
        "member_removed": "تمت إزالة العضو من القائمة البيضاء",
        "bot_added": "تمت إضافة البوت للقائمة البيضاء",
        "bot_removed": "تمت إزالة البوت من القائمة البيضاء",
        "role_added": "تمت إضافة الرتبة للقائمة البيضاء",
        "role_removed": "تمت إزالة الرتبة من القائمة البيضاء",
        "confirm_restore": "هل أنت متأكد؟ سيتم استعادة بنية السيرفر بالكامل من النسخة الاحتياطية",
        "restoring": "جاري استعادة النسخة الاحتياطية...",
        "not_in_list": "غير موجود في القائمة",
        "confirm_delete": "هل أنت متأكد من حذف هذه النسخة الاحتياطية؟",
        "raid_detected": "تم اكتشاف غارة! تم قفل السيرفر مؤقتاً",
        "link_blocked_msg": "تم حجب رسالة تحتوي على رابط ضار",
        "webhook_deleted": "تم حذف ويب هوك غير مصرح به",
        "mute": "كتم",
        "unmute": "إلغاء الكتم",
        "timeout": "حظر مؤقت",
        "untimeout": "إلغاء الحظر المؤقت",
        "warn": "تحذير",
        "warnings": "التحذيرات",
        "clear": "مسح",
        "slowmode": "وضع بطيء",
        "setlang": "تغيير اللغة",
        "no_reason": "بدون سبب",
        "banned": "تم حظر",
        "unbanned": "تم إلغاء الحظر",
        "kicked": "تم الطرد",
        "muted": "تم الكتم",
        "unmuted": "تم إلغاء الكتم",
        "timed_out": "تم الحظر المؤقت",
        "untimed_out": "تم إلغاء الحظر المؤقت",
        "warned": "تم التحذير",
        "messages_cleared": "تم مسح الرسائل",
        "slowmode_set": "تم تعيين الوضع البطيء",
        "warn_count": "عدد التحذيرات",
        "no_warnings": "لا توجد تحذيرات",
        "invalid_duration": "مدة غير صالحة",
        "cannot_moderate": "لا يمكنك الإشراف على هذا العضو",
        "anti_caps": "حماية الأحرف الكبيرة",
        "anti_zalgo": "حماية النص المشوه",
        "anti_emoji_spam": "حماية سبام الإيموجي",
        "anti_file_spam": "حماية سبام الملفات",
        "anti_mass_mention": "حماية المنشن الجماعي",
        "caps_detected": "تم اكتشاف أحرف كبيرة مفرطة",
        "zalgo_detected": "تم اكتشاف نص مشوه",
        "emoji_spam_detected": "تم اكتشاف سبام إيموجي",
        "file_spam_detected": "تم اكتشاف سبام ملفات",
        "mass_mention_detected": "تم اكتشاف منشن جماعي",
        "reason": "السبب",
        "duration": "المدة",
        "minutes": "دقيقة",
        "days": "أيام",
        "member": "العضو",
        "moderator": "المشرف",
        "help_moderation": "أوامر الإشراف",
        "help_rooms": "أوامر الرومات",
        "auto_backup": "النسخ الاحتياطي التلقائي",
        "smart_restore": "الاستعادة الذكية",
        "smart_restore_desc": "إعدادات الاستعادة التلقائية الذكية",
        "restore_channels": "استرجاع الرومات المحذوفة",
        "restore_categories": "استرجاع الكيجتوري المحذوفة",
        "restore_roles": "استرجاع الرتب المحذوفة",
        "delete_created": "حذف الرومات/الرتب المنشأة",
        "name_change_action": "إجراء تغيير الاسم",
        "auto_restore": "استرجاع تلقائي",
        "backup_detail": "تفاصيل النسخة",
        "stage_channels": "رومات ستايج",
        "amount": "الكمية",
        "anti_perm_guard": "حماية الصلاحيات",
        "anti_perm_guard_desc": "منع منح صلاحيات خطيرة للرتب خاصة @everyone",
        "perm_guard_blocked": "صلاحيات محجوبة",
        "bot_add_blacklist": "قائمة منع إضافة البوتات",
        "bot_add_blacklist_desc": "أشخاص محظورين نهائياً من إضافة أي بوت",
        "bot_add_blocked": "إضافة بوت محجوبة",
        "added_to_blacklist": "تمت إضافة الشخص للقائمة السوداء - لن يستطيع إضافة أي بوت",
        "removed_from_blacklist": "تمت إزالة الشخص من القائمة السوداء",
        "already_in_blacklist": "هذا الشخص موجود بالفعل في القائمة السوداء",
        "not_in_blacklist": "هذا الشخص غير موجود في القائمة السوداء",
        "blacklist_title": "القائمة السوداء - منع إضافة البوتات",
        "blacklist_empty": "القائمة السوداء فارغة",
        "blacklist_info": "الأشخاص في هذه القائمة لا يستطيعون إضافة أي بوت نهائياً",
        "blacklist_cleared": "تم مسح القائمة السوداء بالكامل",
        "blacklist_cannot_add_owner": "لا يمكنك إضافة صاحب السيرفر للقائمة السوداء!",
        "blacklist_cannot_add_bot": "لا يمكنك إضافة البوت للقائمة السوداء!",
        "blacklist_specify_user": "يرجى تحديد الشخص!",
        "blacklist_add_desc": "هذا الشخص لن يستطيع إضافة أي بوت نهائياً! إذا حاول سيتم حظر البوت وبانده.",
        "blacklist_remove_desc": "يمكنه الآن إضافة بوتات.",
        "blacklist_add_title": "تمت الإضافة للقائمة السوداء",
        "blacklist_remove_title": "تمت الإزالة من القائمة السوداء",
        "blacklist_use_cmd": "استخدم `/antibotadd` لإضافة أو إزالة أشخاص.",
        "blacklist_empty_cmd": "استخدم `/antibotadd` لإضافة أشخاص محظورين من إضافة البوتات.",
        "dangerous_perm_granted": "تم اكتشاف منح صلاحيات خطيرة!",
        "dangerous_perm_everyone": "تم اكتشاف منح صلاحيات خطيرة لـ @everyone!",
        "perm_reverted": "تم التراجع عن الصلاحيات",
        "protect_everyone": "حماية @everyone",
        "everyone_perm_blocked": "صلاحيات @everyone تم حجبها وتراجعها",
        "perm_guard_settings": "إعدادات حماية الصلاحيات",
        "perm_guard_status": "حماية الصلاحيات",
        "perm_guard_everyone_status": "حماية @everyone",
        "perm_guard_punishment_ban": "العقاب: BAN - سيتم باند من يمنح صلاحيات خطيرة",
        "perm_guard_punishment_kick": "العقاب: KICK - سيتم طرد من يمنح صلاحيات خطيرة",
        "perm_guard_everyone_ban": "مفعّل - باند مباشر لمن يمنح صلاحيات لـ @everyone",
        "perm_guard_explanation": "عند تفعيل هذه الحماية:\n• إذا أعطى شخص صلاحية خطيرة لأي رتبة → يتم التراجع + عقاب\n• إذا أعطى شخص صلاحية خطيرة لـ @everyone → يتم التراجع + باند مباشر\n• صاحب السيرفر والقائمة البيضاء مستثنيين",
        "perm_guard_protected_perms": "الصلاحيات الخطيرة المحمية",
        "perm_guard_banned_for_everyone": "تم اكتشاف منح صلاحيات خطيرة لـ @everyone!",
        "perm_guard_banned_for_perms": "تم اكتشاف منح صلاحيات خطيرة!",
        "server_name_guard": "حماية اسم السيرفر",
        "server_name_guard_desc": "حماية من تغيير اسم السيرفر - باند فوري للمخالف",
        "server_name_changed": "تم اكتشاف تغيير اسم السيرفر!",
        "server_name_banned": "تم باند الشخص الذي غير اسم السيرفر",
        "server_name_reverted": "تم استرجاع اسم السيرفر",
        "anti_webhook_panel": "حماية الويب هوك",
        "anti_webhook_panel_desc": "حماية من إنشاء ويب هوك - حذف فوري + باند",
        "webhook_punishment": "عقاب الويب هوك",
        "webhook_settings": "إعدادات حماية الويب هوك",
        "anti_server_name_settings": "إعدادات حماية اسم السيرفر",
        "mention_spam_settings": "إعدادات سبام المنشن",
        "message_spam_settings": "إعدادات سبام الرسائل",
    },
    "en": {
        "bot_name": "NexSecurity",
        "stats_title": "Statistics",
        "attacks_blocked": "Attacks Blocked",
        "logs_sent": "Logs Sent",
        "names_restored": "Names Restored",
        "bots_kicked": "Bots Kicked",
        "alts_blocked": "Alts Blocked",
        "spam_blocked": "Spam Blocked",
        "perms_removed": "Permissions Removed",
        "roles_blocked": "Roles Given Blocked",
        "raids_blocked": "Raids Blocked",
        "links_blocked": "Links Blocked",
        "webhooks_blocked": "Webhooks Blocked",
        "protection_title": "Advanced Protection System",
        "protection_desc": "Manage all protection and auto-restore settings",
        "anti_nuke": "Anti-Nuke",
        "name_guard": "Name Guard",
        "admin_guard": "Admin Guard",
        "role_guard": "Role Guard",
        "bot_guard": "Bot Guard",
        "anti_alt": "Anti-Alt",
        "anti_mention_spam": "Anti-Mention Spam",
        "anti_message_spam": "Anti-Message Spam",
        "anti_raid": "Anti-Raid",
        "anti_link": "Anti-Link",
        "anti_webhook": "Anti-Webhook",
        "emoji_filter": "Emoji Filter",
        "enabled": "Enabled",
        "disabled": "Disabled",
        "status": "Status",
        "owner_only": "Server owner only!",
        "admin_only": "Admin only!",
        "no_permission": "No permission",
        "saved": "Saved successfully",
        "done": "Done",
        "error": "Error occurred",
        "whitelist_title": "Whitelist System",
        "whitelist_members": "Whitelisted Members",
        "whitelist_bots": "Whitelisted Bots",
        "whitelist_roles": "Whitelisted Roles",
        "backup_title": "Backup System",
        "backup_created": "Backup created successfully!",
        "backup_restored": "Backup restored successfully!",
        "backup_deleted": "Backup deleted",
        "no_backups": "No backups available",
        "backup_list_title": "Backup List",
        "logging_title": "Logging System",
        "logging_set": "Log channel set",
        "logging_disabled": "Logging disabled",
        "spam_detected": "Spam detected!",
        "timeout_applied": "Timeout applied",
        "limit_settings": "Limit Settings",
        "punishment_settings": "Punishment Settings",
        "ban": "Ban",
        "kick": "Kick",
        "channel_create_limit": "Channel Create Limit",
        "channel_delete_limit": "Channel Delete Limit",
        "role_create_limit": "Role Create Limit",
        "role_delete_limit": "Role Delete Limit",
        "mention_limit": "Mention Limit",
        "message_limit": "Message Limit",
        "raid_protection": "Anti-Raid - Mass Join Protection",
        "link_protection": "Malicious Link Protection",
        "webhook_protection": "Webhook Protection",
        "help_title": "NexSecurity - Security & Auto-Restore",
        "help_desc": "Bot specialized in server protection and auto-restore",
        "help_protection": "Protection Systems",
        "help_backup": "Backup Commands",
        "help_whitelist": "Whitelist Commands",
        "help_logging": "Logging Commands",
        "already_enabled": "This protection is already enabled",
        "already_disabled": "This protection is already disabled",
        "protection_enabled": "Protection enabled",
        "protection_disabled": "Protection disabled",
        "all_enabled": "All protection systems enabled",
        "all_disabled": "All protection systems disabled",
        "value_set": "Value set",
        "member_added": "Member added to whitelist",
        "member_removed": "Member removed from whitelist",
        "bot_added": "Bot added to whitelist",
        "bot_removed": "Bot removed from whitelist",
        "role_added": "Role added to whitelist",
        "role_removed": "Role removed from whitelist",
        "confirm_restore": "Are you sure? The server structure will be fully restored from backup",
        "restoring": "Restoring backup...",
        "not_in_list": "Not found in the list",
        "confirm_delete": "Are you sure you want to delete this backup?",
        "raid_detected": "Raid detected! Server temporarily locked down",
        "link_blocked_msg": "Message containing malicious link was blocked",
        "webhook_deleted": "Unauthorized webhook was deleted",
        "mute": "Mute",
        "unmute": "Unmute",
        "timeout": "Timeout",
        "untimeout": "Untimeout",
        "warn": "Warn",
        "warnings": "Warnings",
        "clear": "Clear",
        "slowmode": "Slowmode",
        "setlang": "Set Language",
        "no_reason": "No reason",
        "banned": "Banned",
        "unbanned": "Unbanned",
        "kicked": "Kicked",
        "muted": "Muted",
        "unmuted": "Unmuted",
        "timed_out": "Timed out",
        "untimed_out": "Untimed out",
        "warned": "Warned",
        "messages_cleared": "Messages cleared",
        "slowmode_set": "Slowmode set",
        "warn_count": "Warning count",
        "no_warnings": "No warnings",
        "invalid_duration": "Invalid duration",
        "cannot_moderate": "Cannot moderate this member",
        "anti_caps": "Anti-Caps",
        "anti_zalgo": "Anti-Zalgo",
        "anti_emoji_spam": "Anti-Emoji Spam",
        "anti_file_spam": "Anti-File Spam",
        "anti_mass_mention": "Anti-Mass Mention",
        "caps_detected": "Excessive caps detected",
        "zalgo_detected": "Zalgo text detected",
        "emoji_spam_detected": "Emoji spam detected",
        "file_spam_detected": "File spam detected",
        "mass_mention_detected": "Mass mention detected",
        "reason": "Reason",
        "duration": "Duration",
        "minutes": "minutes",
        "days": "days",
        "member": "Member",
        "moderator": "Moderator",
        "help_moderation": "Moderation Commands",
        "help_rooms": "Room Commands",
        "auto_backup": "Auto Backup",
        "smart_restore": "Smart Restore",
        "smart_restore_desc": "Smart Auto-Restore Settings",
        "restore_channels": "Restore Deleted Channels",
        "restore_categories": "Restore Deleted Categories",
        "restore_roles": "Restore Deleted Roles",
        "delete_created": "Delete Created Channels/Roles",
        "name_change_action": "Name Change Action",
        "auto_restore": "Auto Restore",
        "backup_detail": "Backup Details",
        "stage_channels": "Stage Channels",
        "amount": "Amount",
        "anti_perm_guard": "Permission Guard",
        "anti_perm_guard_desc": "Block granting dangerous permissions to roles, especially @everyone",
        "perm_guard_blocked": "Permissions Blocked",
        "bot_add_blacklist": "Bot Add Blacklist",
        "bot_add_blacklist_desc": "Users permanently banned from adding any bot",
        "bot_add_blocked": "Bot Adds Blocked",
        "added_to_blacklist": "User added to blacklist - cannot add any bot",
        "removed_from_blacklist": "User removed from blacklist",
        "already_in_blacklist": "User is already in the blacklist",
        "not_in_blacklist": "User is not in the blacklist",
        "blacklist_title": "Blacklist - Bot Add Prevention",
        "blacklist_empty": "Blacklist is empty",
        "blacklist_info": "Users in this list are permanently banned from adding any bot",
        "blacklist_cleared": "Blacklist has been cleared",
        "blacklist_cannot_add_owner": "You cannot add the server owner to the blacklist!",
        "blacklist_cannot_add_bot": "You cannot add the bot to the blacklist!",
        "blacklist_specify_user": "Please specify a user!",
        "blacklist_add_desc": "This user will not be able to add any bot permanently! If they try, the bot will be banned and they will be banned too.",
        "blacklist_remove_desc": "Can now add bots.",
        "blacklist_add_title": "Added to Blacklist",
        "blacklist_remove_title": "Removed from Blacklist",
        "blacklist_use_cmd": "Use `/antibotadd` to add or remove users.",
        "blacklist_empty_cmd": "Use `/antibotadd` to add users banned from adding bots.",
        "dangerous_perm_granted": "Dangerous permission grant detected!",
        "dangerous_perm_everyone": "Dangerous permission grant to @everyone detected!",
        "perm_reverted": "Permissions reverted",
        "protect_everyone": "Protect @everyone",
        "everyone_perm_blocked": "@everyone permissions blocked and reverted",
        "perm_guard_settings": "Permission Guard Settings",
        "perm_guard_status": "Permission Guard",
        "perm_guard_everyone_status": "Protect @everyone",
        "perm_guard_punishment_ban": "Punishment: BAN - Will ban anyone granting dangerous permissions",
        "perm_guard_punishment_kick": "Punishment: KICK - Will kick anyone granting dangerous permissions",
        "perm_guard_everyone_ban": "Enabled - Instant ban for granting perms to @everyone",
        "perm_guard_explanation": "When this protection is enabled:\n• If someone grants a dangerous permission to any role → Revert + Punish\n• If someone grants a dangerous permission to @everyone → Revert + Instant BAN\n• Server owner and whitelisted members are exempt",
        "perm_guard_protected_perms": "Protected Dangerous Permissions",
        "perm_guard_banned_for_everyone": "Dangerous permission grant to @everyone detected!",
        "perm_guard_banned_for_perms": "Dangerous permission grant detected!",
        "server_name_guard": "Server Name Guard",
        "server_name_guard_desc": "Protect server name from changes - instant ban",
        "server_name_changed": "Server name change detected!",
        "server_name_banned": "Person who changed server name has been banned",
        "server_name_reverted": "Server name has been reverted",
        "anti_webhook_panel": "Anti-Webhook",
        "anti_webhook_panel_desc": "Block webhook creation - instant delete + ban",
        "webhook_punishment": "Webhook Punishment",
        "webhook_settings": "Webhook Protection Settings",
        "anti_server_name_settings": "Server Name Guard Settings",
        "mention_spam_settings": "Mention Spam Settings",
        "message_spam_settings": "Message Spam Settings",
    }
}

def get_text(lang: str, key: str) -> str:
    lang_dict = LANGUAGES.get(lang, LANGUAGES["en"])
    return lang_dict.get(key, LANGUAGES["en"].get(key, key))

# ═══════════════════════════════════════════════════════════════════════════════
#                         قاعدة البيانات - Database
# ═══════════════════════════════════════════════════════════════════════════════

class Database:
    def __init__(self):
        self.data = {"guilds": {}}
        self._lock = None
        self.dirty = False
        self.filename = "nexsecurity_data.json"
        self._load()

    @property
    def lock(self) -> asyncio.Lock:
        if self._lock is None:
            self._lock = asyncio.Lock()
        return self._lock

    def _load(self):
        # دعم ملف البيانات القديم أيضاً
        old_file = "bot_data.json"
        if os.path.exists(self.filename):
            target = self.filename
        elif os.path.exists(old_file):
            target = old_file
        else:
            return

        try:
            with open(target, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
            if target == old_file:
                # ترحيل البيانات من الملف القديم
                self._migrate()
            print("[OK] Database loaded")
        except json.JSONDecodeError:
            print("[WARN] Database corrupted, starting fresh")
            self.data = {"guilds": {}}
        except Exception as e:
            print(f"[ERROR] Database load error: {e}")
            self.data = {"guilds": {}}

    def _migrate(self):
        """ترحيل البيانات من الإصدارات القديمة"""
        for gid, gd in self.data.get("guilds", {}).items():
            # إضافة إعدادات الحماية الجديدة إذا لم تكن موجودة
            if "anti_raid" not in gd:
                gd["anti_raid"] = {
                    "enabled": True,
                    "join_limit": 5,
                    "time_window": 10,
                    "action": "lockdown",
                    "lockdown_duration": 60,
                }
            if "anti_link" not in gd:
                gd["anti_link"] = {
                    "enabled": False,
                    "block_discord_invites": True,
                    "action": "delete",
                    "allowed_domains": [],
                }
            if "anti_webhook" not in gd:
                gd["anti_webhook"] = {
                    "enabled": True,
                    "delete_unauthorized": True,
                }
            if "auto_backup" not in gd:
                gd["auto_backup"] = {
                    "enabled": False,
                    "interval_hours": 24,
                    "max_backups": 10,
                    "last_backup": None,
                }
            # تحديث الإحصائيات
            stats = gd.setdefault("stats", {})
            stats.setdefault("raids_blocked", 0)
            stats.setdefault("links_blocked", 0)
            stats.setdefault("webhooks_blocked", 0)
            if "anti_caps" not in gd:
                gd["anti_caps"] = {
                    "enabled": False,
                    "min_caps_percent": 70,
                    "min_length": 10,
                    "action": "delete",
                    "timeout_duration": 5,
                }
            if "anti_zalgo" not in gd:
                gd["anti_zalgo"] = {
                    "enabled": True,
                    "max_combining_chars": 15,
                }
            if "anti_emoji_spam" not in gd:
                gd["anti_emoji_spam"] = {
                    "enabled": False,
                    "max_emojis": 15,
                    "action": "delete",
                }
            if "anti_file_spam" not in gd:
                gd["anti_file_spam"] = {
                    "enabled": False,
                    "max_files": 5,
                    "action": "delete",
                }
            if "anti_mass_mention" not in gd:
                gd["anti_mass_mention"] = {
                    "enabled": True,
                    "block_everyone": True,
                    "block_here": True,
                }
            if "warnings" not in gd:
                gd["warnings"] = {}
            stats.setdefault("bans_manual", 0)
            stats.setdefault("kicks_manual", 0)
            stats.setdefault("mutes_manual", 0)
            stats.setdefault("warnings_given", 0)
            # تحديث الاسم
            gd["language"] = gd.get("language", "en")
            gd["raid_tracking"] = gd.get("raid_tracking", {})
            # Migration for new anti-nuke action fields
            an_mig = gd.setdefault("anti_nuke", {})
            an_mig.setdefault("name_change_action", "revert")
            an_mig.setdefault("channel_delete_action", "punish_restore")
            an_mig.setdefault("channel_create_action", "punish_delete")
            an_mig.setdefault("role_delete_action", "punish_restore")
            an_mig.setdefault("role_create_action", "punish_delete")
            an_mig.setdefault("restore_deleted_channels", True)
            an_mig.setdefault("restore_deleted_roles", True)
            an_mig.setdefault("restore_deleted_categories", True)
            an_mig.setdefault("delete_created_channels", True)
            an_mig.setdefault("delete_created_roles", True)
            an_mig.setdefault("delete_created_categories", True)
            gd.setdefault("deleted_channel_cache", {})
            gd.setdefault("deleted_role_cache", {})
            gd.setdefault("deleted_category_cache", {})
            gd.setdefault("channel_restore_queue", [])
            # Migration for anti-perm-guard and bot-add-blacklist
            if "anti_perm_guard" not in gd:
                gd["anti_perm_guard"] = {
                    "enabled": True,
                    "dangerous_perms": [
                        "administrator", "manage_guild", "manage_channels",
                        "manage_roles", "ban_members", "kick_members",
                        "manage_messages", "mention_everyone",
                        "manage_nicknames", "manage_webhooks",
                        "manage_emojis_and_stickers",
                    ],
                    "punishment": "ban",
                    "protect_everyone": True,
                    "everyone_max_perms": 0,
                }
            if "bot_add_blacklist" not in gd:
                gd["bot_add_blacklist"] = []
            stats_mig2 = gd.setdefault("stats", {})
            stats_mig2.setdefault("perm_guard_blocked", 0)
            stats_mig2.setdefault("bot_add_blocked", 0)
            if "anti_server_name_guard" not in gd:
                gd["anti_server_name_guard"] = {
                    "enabled": True,
                    "punishment": "ban",
                }
            stats_mig2.setdefault("server_names_protected", 0)
            gd.setdefault("channels_restored", 0)
            gd.setdefault("roles_restored", 0)
            gd.setdefault("categories_restored", 0)
            stats_mig = gd.setdefault("stats", {})
            stats_mig.setdefault("channels_restored", 0)
            stats_mig.setdefault("roles_restored", 0)
            stats_mig.setdefault("categories_restored", 0)
            # تحديث إعدادات سبام المنشن (حد 2 + تايم اوت 60)
            ams_mig = gd.setdefault("anti_mention_spam", {})
            if "limit" not in ams_mig or ams_mig["limit"] > 2:
                ams_mig["limit"] = 2
            if "timeout_duration" not in ams_mig or ams_mig["timeout_duration"] < 60:
                ams_mig["timeout_duration"] = 60
            ams_mig.setdefault("remove_roles", True)
        self.dirty = True

    def get(self, guild_id: int) -> dict:
        gid = str(guild_id)
        if gid not in self.data["guilds"]:
            self.data["guilds"][gid] = self._default_guild_data()
            self.dirty = True
        return self.data["guilds"][gid]

    def _default_guild_data(self) -> dict:
        return {
            "language": "en",
            "protection": True,
            "disabled_protections": [],
            "whitelist": [],
            "bot_whitelist": [],
            "role_whitelist": [],
            "permissions": {},
            "logging": {
                "enabled": True, "channel_id": None,
                "events": {
                    "channel_create": True, "channel_delete": True, "channel_update": True,
                    "role_create": True, "role_delete": True, "role_update": True,
                    "member_ban": True, "member_join": True, "member_leave": True,
                    "message_delete": True, "admin_given": True, "role_given": True,
                    "webhook_create": True, "webhook_delete": True,
                    "raid_detected": True, "link_blocked": True,
                    "caps_detected": True, "zalgo_detected": True,
                    "emoji_spam_detected": True, "file_spam_detected": True,
                    "mass_mention_detected": True,
                }
            },
            "channel_names": {},
            "anti_nuke": {
                "enabled": True, "channel_delete_limit": 2, "channel_create_limit": 3,
                "role_delete_limit": 2, "role_create_limit": 3, "ban_limit": 2,
                "kick_limit": 2, "role_give_limit": 3, "time_window": 600, "punishment": "ban",
                "name_change_action": "revert",
                "channel_delete_action": "punish_restore",
                "channel_create_action": "punish_delete",
                "role_delete_action": "punish_restore",
                "role_create_action": "punish_delete",
                "restore_deleted_channels": True,
                "restore_deleted_roles": True,
                "restore_deleted_categories": True,
                "delete_created_channels": True,
                "delete_created_roles": True,
                "delete_created_categories": True,
            },
            "anti_alt": {"enabled": True, "min_account_age": 3, "action": "kick"},
            "anti_mention_spam": {
                "enabled": True, "limit": 2, "time_window": 10,
                "punishment": "timeout", "timeout_duration": 60, "remove_roles": True,
            },
            "anti_message_spam": {
                "enabled": True, "limit": 5, "time_window": 5,
                "punishment": "timeout", "timeout_duration": 10,
            },
            "anti_raid": {
                "enabled": True,
                "join_limit": 5,
                "time_window": 10,
                "action": "lockdown",
                "lockdown_duration": 60,
            },
            "anti_link": {
                "enabled": True,
                "block_discord_invites": True,
                "action": "delete",
                "allowed_domains": [],
            },
            "anti_webhook": {
                "enabled": True,
                "delete_unauthorized": True,
                "punishment": "ban",  # ban or kick
            },
            "anti_caps": {
                "enabled": True,
                "min_caps_percent": 70,
                "min_length": 10,
                "action": "delete",
                "timeout_duration": 5,
            },
            "anti_zalgo": {
                "enabled": True,
                "max_combining_chars": 15,
            },
            "anti_emoji_spam": {
                "enabled": True,
                "max_emojis": 15,
                "action": "delete",
            },
            "anti_file_spam": {
                "enabled": True,
                "max_files": 5,
                "action": "delete",
            },
            "anti_mass_mention": {
                "enabled": True,
                "block_everyone": True,
                "block_here": True,
            },
            "deleted_channel_cache": {},
            "deleted_role_cache": {},
            "deleted_category_cache": {},
            "channel_restore_queue": [],
            "channels_restored": 0,
            "roles_restored": 0,
            "categories_restored": 0,
            "auto_backup": {
                "enabled": False,
                "interval_hours": 24,
                "max_backups": 10,
                "last_backup": None,
            },
            "spam_tracking": {},
            "mention_tracking": {},
            "raid_tracking": {},
            "snapshots": [],
            "warnings": {},
            "stats": {
                "attacks_blocked": 0, "bots_banned": 0, "users_banned": 0,
                "perms_removed": 0, "alts_blocked": 0, "channel_names_restored": 0,
                "logs_sent": 0, "roles_given_blocked": 0, "malicious_bots_kicked": 0,
                "spam_blocked": 0, "mention_spam_blocked": 0,
                "raids_blocked": 0, "links_blocked": 0, "webhooks_blocked": 0,
                "bans_manual": 0, "kicks_manual": 0, "mutes_manual": 0, "warnings_given": 0,
                "channels_restored": 0, "roles_restored": 0, "categories_restored": 0,
                "perm_guard_blocked": 0, "bot_add_blocked": 0,
            },
            "action_tracking": {},
            "role_give_tracking": {},
            "restoring": False,
            "lockdown_active": False,
            "lockdown_until": None,
            # حماية من إضافة بوتات - قائمة سوداء دائمة
            "bot_add_blacklist": [],
            # حماية من منح صلاحيات خطيرة
            "anti_perm_guard": {
                "enabled": True,
                "dangerous_perms": [
                    "administrator",
                    "manage_guild",
                    "manage_channels",
                    "manage_roles",
                    "ban_members",
                    "kick_members",
                    "manage_messages",
                    "mention_everyone",
                    "manage_nicknames",
                    "manage_webhooks",
                    "manage_emojis_and_stickers",
                ],
                "punishment": "ban",
                "protect_everyone": True,
                "everyone_max_perms": 0,  # الحد الأقصى للصلاحيات على @everyone (0 = لا شيء خطر)
            },
            # حماية اسم السيرفر
            "anti_server_name_guard": {
                "enabled": True,
                "punishment": "ban",  # ban or kick
            },
        }

    async def save(self):
        if not self.dirty:
            return
        async with self.lock:
            try:
                # FIX: Save to temp file first, then rename for atomic write
                # This prevents data corruption if the bot crashes mid-write
                temp_filename = self.filename + ".tmp"
                # FIX: Handle large data - use separators to reduce file size
                json_str = json.dumps(self.data, indent=2, ensure_ascii=False, separators=None)
                data_size_mb = len(json_str.encode('utf-8')) / (1024 * 1024)
                if data_size_mb > 5:
                    # Large data: use minimal formatting to reduce size and write time
                    print(f"[WARN] Database size is {data_size_mb:.1f}MB, using compact format")
                    json_str = json.dumps(self.data, ensure_ascii=False, separators=(',', ':'))
                with open(temp_filename, 'w', encoding='utf-8') as f:
                    f.write(json_str)
                # Atomic rename
                os.replace(temp_filename, self.filename)
                self.dirty = False
                print(f"[OK] Database saved ({data_size_mb:.2f}MB)")
            except Exception as e:
                print(f"[ERROR] Database save error: {e}")
                # Clean up temp file if it exists
                try:
                    if os.path.exists(self.filename + ".tmp"):
                        os.remove(self.filename + ".tmp")
                except Exception:
                    pass

    def mark_dirty(self):
        self.dirty = True

db = Database()

# ═══════════════════════════════════════════════════════════════════════════════
#              SafeView - منع خطأ Unknown interaction
# ═══════════════════════════════════════════════════════════════════════════════

class SafeView(View):
    """View يلتقط خطأ Unknown interaction تلقائياً"""
    async def on_error(self, interaction: discord.Interaction, error: Exception, item) -> None:
        if isinstance(error, discord.NotFound):
            return  # التفاعل منتهي الصلاحية - تجاهل
        if isinstance(error, discord.HTTPException):
            return  # خطأ شبكة - تجاهل
        try:
            print(f"[ERROR] View error in {item}: {error}")
        except Exception:
            pass

# ═══════════════════════════════════════════════════════════════════════════════
#                     دوال الصلاحيات - Permission Functions
# ═══════════════════════════════════════════════════════════════════════════════

def is_guild_owner(member) -> bool:
    if not member:
        return False
    if isinstance(member, discord.User) and not isinstance(member, discord.Member):
        return False
    if not getattr(member, 'guild', None):
        return False
    if not member.guild.owner_id:
        return False
    return member.id == member.guild.owner_id

def is_admin(member) -> bool:
    if not member:
        return False
    if isinstance(member, discord.User) and not isinstance(member, discord.Member):
        return False
    if not getattr(member, 'guild', None):
        return False
    if member.guild.owner_id and member.id == member.guild.owner_id:
        return True
    return member.guild_permissions.administrator

def is_whitelisted(member: discord.Member, gd: dict) -> bool:
    if not member:
        return False
    if member.id in gd.get("whitelist", []):
        return True
    for role in member.roles:
        if role.id in gd.get("role_whitelist", []):
            return True
    return False

def is_bot_whitelisted(bot_id: int, gd: dict) -> bool:
    return bot_id in gd.get("bot_whitelist", [])

def is_protection_enabled(gd: dict, protection_type: str = None) -> bool:
    disabled = gd.get("disabled_protections", [])
    if "all" in disabled:
        return False
    if protection_type and protection_type in disabled:
        return False
    # Also check individual enabled field for protections that have it
    if protection_type and protection_type in gd:
        config = gd[protection_type]
        if isinstance(config, dict) and "enabled" in config:
            return config["enabled"]
    return True

def is_channel_nuke_name(name: str) -> bool:
    """التحقق مما إذا كان اسم القناة يحتوي على كلمات تخريب"""
    name_lower = name.lower()
    for pattern in BANNED_NAME_PATTERNS:
        if re.search(pattern, name_lower):
            return True
    return False

def contains_malicious_links(content: str) -> bool:
    """التحقق مما إذا كان المحتوى يحتوي على روابط ضارة"""
    if not content:
        return False
    # FIX: Also decode common URL encodings before checking
    try:
        decoded = urllib.parse.unquote(content)
    except Exception:
        decoded = content
    # Check both original and decoded content
    for text in (content, decoded):
        for pattern in MALICIOUS_LINK_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return True
    return False

# ═══════════════════════════════════════════════════════════════════════════════
#                         نظام اللوق - Logging System
# ═══════════════════════════════════════════════════════════════════════════════

class LogSystem:
    def __init__(self):
        self.message_cache: Dict[int, dict] = {}
        self.max_cache = 5000

    def cache_message(self, message: discord.Message):
        if not message or not message.guild or message.author.bot:
            return
        if len(self.message_cache) > self.max_cache:
            keys = list(self.message_cache.keys())[:500]
            for k in keys:
                del self.message_cache[k]
        self.message_cache[message.id] = {
            "content": message.content or "",
            "author_id": message.author.id,
            "author_name": str(message.author),
            "channel_id": message.channel.id,
            "channel_name": getattr(message.channel, 'name', 'Unknown'),
            "attachments": [a.url for a in message.attachments] if message.attachments else [],
        }

    async def send_log(self, guild: discord.Guild, gd: dict, event_type: str,
                       title: str, description: str, color: int,
                       user: discord.abc.User = None, fields: List[Dict] = None,
                       thumbnail: str = None):
        if not guild or not gd:
            return
        logging_config = gd.get("logging", {})
        if not logging_config.get("enabled", True):
            return
        if not logging_config.get("events", {}).get(event_type, True):
            return
        channel_id = logging_config.get("channel_id")
        if not channel_id:
            return
        try:
            log_channel = guild.get_channel(int(channel_id))
        except (ValueError, TypeError):
            return
        if not log_channel:
            return

        embed = discord.Embed(title=title, description=description[:4096], color=color,
                            timestamp=datetime.datetime.now(datetime.timezone.utc))
        if user:
            try:
                embed.set_author(name=str(user), icon_url=user.display_avatar.url if user.display_avatar else None)
            except Exception:
                embed.set_author(name=str(user))
        if fields:
            for field in fields[:25]:
                field_name = field.get("name", "N/A")
                field_value = field.get("value", "N/A")
                if field_name and field_value:
                    embed.add_field(name=field_name[:256],
                                  value=field_value[:1024],
                                  inline=field.get("inline", False))
        if thumbnail:
            embed.set_thumbnail(url=thumbnail)
        embed.set_footer(text=BOT_NAME)

        try:
            await log_channel.send(embed=embed)
            gd["stats"]["logs_sent"] = gd["stats"].get("logs_sent", 0) + 1
            db.mark_dirty()
        except (discord.Forbidden, discord.HTTPException, Exception):
            pass

log_system = LogSystem()

# ═══════════════════════════════════════════════════════════════════════════════
#                 حماية أسماء القنوات - Channel Name Protection
# ═══════════════════════════════════════════════════════════════════════════════

class ChannelNameProtection:
    def __init__(self):
        self.tracked_channels: Dict[int, Dict[int, str]] = {}

    def track_channel(self, guild_id: int, channel_id: int, name: str):
        if guild_id not in self.tracked_channels:
            self.tracked_channels[guild_id] = {}
        self.tracked_channels[guild_id][channel_id] = name

    def get_old_name(self, guild_id: int, channel_id: int) -> Optional[str]:
        return self.tracked_channels.get(guild_id, {}).get(channel_id)

    async def restore_name(self, channel, old_name: str, gd: dict) -> bool:
        try:
            bot_tracker.mark_renaming(channel.id)
            await channel.edit(name=old_name, reason=f"{BOT_NAME} Name Guard")
            bot_tracker.clear_renaming(channel.id)
            gd["stats"]["channel_names_restored"] = gd["stats"].get("channel_names_restored", 0) + 1
            db.mark_dirty()
            return True
        except Exception:
            bot_tracker.clear_renaming(channel.id)
            return False

channel_protection = ChannelNameProtection()

# ═══════════════════════════════════════════════════════════════════════════════
#              دوال مساعدة للاستعادة - Restore Helper Functions
# ═══════════════════════════════════════════════════════════════════════════════

def cache_channel_for_restore(channel, gd):
    """Save full channel data for restore after deletion"""
    overwrites_data = {}
    if hasattr(channel, 'overwrites') and channel.overwrites:
        for target, perm in channel.overwrites.items():
            allow_val = getattr(getattr(perm, 'allow', None), 'value', 0) or 0
            deny_val = getattr(getattr(perm, 'deny', None), 'value', 0) or 0
            overwrites_data[str(target.id)] = {
                "type": "member" if isinstance(target, discord.Member) else "role",
                "allow": int(allow_val),
                "deny": int(deny_val),
            }
    ch_data = {
        "id": channel.id,
        "name": channel.name,
        "position": channel.position,
        "category_id": channel.category_id,
        "type": str(channel.type),
        "overwrites": overwrites_data,
    }
    # BUG FIX #11: Save ForumChannel data too (was missing!)
    if isinstance(channel, discord.TextChannel) and str(channel.type) != "news":
        ch_data["topic"] = channel.topic
        ch_data["slowmode"] = channel.slowmode_delay
        ch_data["nsfw"] = channel.is_nsfw()
    elif str(channel.type) == "news":
        ch_data["topic"] = channel.topic
        ch_data["slowmode"] = channel.slowmode_delay
        ch_data["nsfw"] = channel.is_nsfw()
    elif isinstance(channel, discord.VoiceChannel) and not isinstance(channel, discord.StageChannel):
        ch_data["bitrate"] = channel.bitrate
        ch_data["user_limit"] = channel.user_limit
    elif isinstance(channel, discord.StageChannel):
        ch_data["bitrate"] = channel.bitrate
        ch_data["user_limit"] = channel.user_limit
    elif isinstance(channel, discord.ForumChannel):
        ch_data["topic"] = channel.topic
        ch_data["slowmode"] = channel.slowmode_delay
        ch_data["nsfw"] = channel.is_nsfw()
        # FIX: Save ForumChannel default_thread_slowmode_delay
        if hasattr(channel, 'default_thread_slowmode_delay'):
            ch_data["default_thread_slowmode"] = channel.default_thread_slowmode_delay
    gd.setdefault("deleted_channel_cache", {})[str(channel.id)] = ch_data
    db.mark_dirty()


def cache_category_for_restore(category, gd):
    """Save full category data for restore after deletion"""
    overwrites_data = {}
    if hasattr(category, 'overwrites') and category.overwrites:
        for target, perm in category.overwrites.items():
            allow_val = getattr(getattr(perm, 'allow', None), 'value', 0) or 0
            deny_val = getattr(getattr(perm, 'deny', None), 'value', 0) or 0
            overwrites_data[str(target.id)] = {
                "type": "member" if isinstance(target, discord.Member) else "role",
                "allow": int(allow_val),
                "deny": int(deny_val),
            }
    cat_data = {
        "id": category.id,
        "name": category.name,
        "position": category.position,
        "overwrites": overwrites_data,
        "nsfw": category.is_nsfw() if hasattr(category, 'is_nsfw') else False,
    }
    gd.setdefault("deleted_category_cache", {})[str(category.id)] = cat_data
    db.mark_dirty()


def cache_role_for_restore(role, gd):
    """Save full role data for restore after deletion"""
    role_data = {
        "id": role.id,
        "name": role.name,
        "permissions": role.permissions.value,
        "color": role.color.value,
        "hoist": role.hoist,
        "mentionable": role.mentionable,
        "position": role.position,
    }
    gd.setdefault("deleted_role_cache", {})[str(role.id)] = role_data
    db.mark_dirty()


async def restore_deleted_channel(guild, channel_data, gd):
    """Recreate a deleted channel with exact same settings"""
    an = gd.get("anti_nuke", {})
    if not an.get("restore_deleted_channels", True):
        print(f"[INFO] restore_deleted_channel: Skipped (restore_deleted_channels=disabled)")
        return None
    try:
        category = None
        if channel_data.get("category_id"):
            category = guild.get_channel(channel_data["category_id"])
            if category and not isinstance(category, discord.CategoryChannel):
                category = None

        kwargs = {"name": channel_data["name"], "category": category, "reason": f"{BOT_NAME} Auto-Restore"}

        ch_type = channel_data.get("type", "text")
        # FIX: Create NewsChannel with correct method (not as TextChannel)
        if ch_type in ("news", "NewsChannel"):
            kwargs["topic"] = channel_data.get("topic")
            kwargs["slowmode_delay"] = channel_data.get("slowmode", 0)
            kwargs["nsfw"] = channel_data.get("nsfw", False)
            new_ch = await guild.create_news_channel(**kwargs)
        elif ch_type in ("text", "TextChannel"):
            kwargs["topic"] = channel_data.get("topic")
            kwargs["slowmode_delay"] = channel_data.get("slowmode", 0)
            kwargs["nsfw"] = channel_data.get("nsfw", False)
            new_ch = await guild.create_text_channel(**kwargs)
        elif ch_type in ("voice", "VoiceChannel"):
            kwargs["bitrate"] = channel_data.get("bitrate", 64000)
            kwargs["user_limit"] = channel_data.get("user_limit", 0)
            new_ch = await guild.create_voice_channel(**kwargs)
        elif ch_type in ("stage_voice", "StageChannel"):
            kwargs["bitrate"] = channel_data.get("bitrate", 64000)
            kwargs["user_limit"] = channel_data.get("user_limit", 0)
            new_ch = await guild.create_stage_channel(**kwargs)
        elif ch_type in ("forum", "ForumChannel"):
            kwargs["topic"] = channel_data.get("topic")
            kwargs["slowmode_delay"] = channel_data.get("slowmode", 0)
            kwargs["nsfw"] = channel_data.get("nsfw", False)
            # FIX: Restore ForumChannel default_thread_slowmode_delay
            if channel_data.get("default_thread_slowmode"):
                kwargs["default_thread_slowmode_delay"] = channel_data["default_thread_slowmode"]
            new_ch = await guild.create_forum(**kwargs)
        else:
            new_ch = await guild.create_text_channel(**kwargs)

        bot_tracker.mark_channel_created(guild.id, new_ch.id)
        channel_protection.track_channel(guild.id, new_ch.id, new_ch.name)
        gd.setdefault("channel_names", {})[str(new_ch.id)] = new_ch.name

        # Apply overwrites
        overwrites = channel_data.get("overwrites", {})
        ow_count = len(overwrites)
        if overwrites:
            await snapshot_system._apply_overwrites(new_ch, overwrites, guild)

        # Fix position
        try:
            await new_ch.edit(position=channel_data.get("position", 0))
        except Exception:
            pass

        gd["channels_restored"] = gd.get("channels_restored", 0) + 1
        gd["stats"]["channels_restored"] = gd["stats"].get("channels_restored", 0) + 1
        db.mark_dirty()
        print(f"[OK] Restored channel: {new_ch.name} (type={ch_type}, pos={channel_data.get('position', 0)}, overwrites={ow_count})")
        return new_ch
    except Exception as e:
        print(f"[ERROR] restore_deleted_channel: {e}")
        return None


async def restore_deleted_category(guild, cat_data, gd):
    """Recreate a deleted category with exact same settings"""
    an = gd.get("anti_nuke", {})
    if not an.get("restore_deleted_categories", True):
        print(f"[INFO] restore_deleted_category: Skipped (restore_deleted_categories=disabled)")
        return None
    try:
        new_cat = await guild.create_category(
            name=cat_data["name"],
            reason=f"{BOT_NAME} Auto-Restore"
        )
        bot_tracker.mark_channel_created(guild.id, new_cat.id)

        # Apply overwrites
        overwrites = cat_data.get("overwrites", {})
        ow_count = len(overwrites)
        if overwrites:
            await snapshot_system._apply_overwrites(new_cat, overwrites, guild)

        # Fix position
        try:
            await new_cat.edit(position=cat_data.get("position", 0))
        except Exception:
            pass

        gd["categories_restored"] = gd.get("categories_restored", 0) + 1
        gd["stats"]["categories_restored"] = gd["stats"].get("categories_restored", 0) + 1
        db.mark_dirty()
        print(f"[OK] Restored category: {new_cat.name} (pos={cat_data.get('position', 0)}, overwrites={ow_count})")
        return new_cat
    except Exception as e:
        print(f"[ERROR] restore_deleted_category: {e}")
        return None


async def restore_deleted_role(guild, role_data, gd):
    """Recreate a deleted role with exact same settings"""
    an = gd.get("anti_nuke", {})
    if not an.get("restore_deleted_roles", True):
        print(f"[INFO] restore_deleted_role: Skipped (restore_deleted_roles=disabled)")
        return None
    try:
        perms = discord.Permissions(role_data.get("permissions", 0))
        new_role = await guild.create_role(
            name=role_data["name"],
            permissions=perms,
            color=discord.Color(role_data.get("color", 0)),
            hoist=role_data.get("hoist", False),
            mentionable=role_data.get("mentionable", False),
            reason=f"{BOT_NAME} Auto-Restore"
        )
        bot_tracker.mark_role_created(guild.id, new_role.id)

        # Fix position
        try:
            await new_role.edit(position=role_data.get("position", 0))
        except Exception:
            pass

        gd["roles_restored"] = gd.get("roles_restored", 0) + 1
        gd["stats"]["roles_restored"] = gd["stats"].get("roles_restored", 0) + 1
        db.mark_dirty()
        print(f"[OK] Restored role: {new_role.name} (pos={role_data.get('position', 0)}, perms={perms.value})")
        return new_role
    except Exception as e:
        print(f"[ERROR] restore_deleted_role: {e}")
        return None

# ═══════════════════════════════════════════════════════════════════════════════
#            نظام تتبع إجراءات البوت - Bot Action Tracking System
# ═══════════════════════════════════════════════════════════════════════════════

class BotActionTracker:
    """يتتبع القنوات والرتب التي ينشئها أو يحذفها البوت نفسه لمنع الإيجابيات الكاذبة"""

    def __init__(self):
        self.bot_created_channels: Dict[int, Set[int]] = defaultdict(set)
        self.bot_created_roles: Dict[int, Set[int]] = defaultdict(set)
        self.bot_deleted_channels: Dict[int, Set[int]] = defaultdict(set)
        self.bot_deleted_roles: Dict[int, Set[int]] = defaultdict(set)
        self.bot_renaming: Set[int] = set()

    def mark_channel_created(self, guild_id: int, channel_id: int):
        self.bot_created_channels[guild_id].add(channel_id)

    def mark_role_created(self, guild_id: int, role_id: int):
        self.bot_created_roles[guild_id].add(role_id)

    def mark_channel_deleted(self, guild_id: int, channel_id: int):
        self.bot_deleted_channels[guild_id].add(channel_id)

    def mark_role_deleted(self, guild_id: int, role_id: int):
        self.bot_deleted_roles[guild_id].add(role_id)

    def mark_renaming(self, channel_id: int):
        self.bot_renaming.add(channel_id)

    def clear_renaming(self, channel_id: int):
        self.bot_renaming.discard(channel_id)

    def is_bot_created_channel(self, guild_id: int, channel_id: int) -> bool:
        return channel_id in self.bot_created_channels.get(guild_id, set())

    def is_bot_created_role(self, guild_id: int, role_id: int) -> bool:
        return role_id in self.bot_created_roles.get(guild_id, set())

    def is_bot_deleted_channel(self, guild_id: int, channel_id: int) -> bool:
        return channel_id in self.bot_deleted_channels.get(guild_id, set())

    def is_bot_deleted_role(self, guild_id: int, role_id: int) -> bool:
        return role_id in self.bot_deleted_roles.get(guild_id, set())

    def is_bot_renaming(self, channel_id: int) -> bool:
        return channel_id in self.bot_renaming

    def cleanup_channel(self, guild_id: int, channel_id: int):
        self.bot_created_channels[guild_id].discard(channel_id)
        self.bot_deleted_channels[guild_id].discard(channel_id)

    def cleanup_role(self, guild_id: int, role_id: int):
        self.bot_created_roles[guild_id].discard(role_id)
        self.bot_deleted_roles[guild_id].discard(role_id)

bot_tracker = BotActionTracker()


class UserCreatedTracker:
    """تتبع الرتب والقنوات التي أنشأها كل مستخدم لتنظيف دقيق عند العقاب"""

    def __init__(self):
        self.user_roles: Dict[int, Dict[int, Set[int]]] = {}       # guild_id -> user_id -> {role_ids}
        self.user_channels: Dict[int, Dict[int, Set[int]]] = {}    # guild_id -> user_id -> {channel_ids}
        self.punished_users: Dict[int, Dict[int, float]] = {}      # guild_id -> user_id -> timestamp
        self.PUNISH_COOLDOWN = 120  # ثوانٍ - تجاهل أحداث المستخدم المُعاقَب

    def track_role(self, guild_id: int, user_id: int, role_id: int):
        self.user_roles.setdefault(guild_id, {}).setdefault(user_id, set()).add(role_id)

    def track_channel(self, guild_id: int, user_id: int, channel_id: int):
        self.user_channels.setdefault(guild_id, {}).setdefault(user_id, set()).add(channel_id)

    def get_user_roles(self, guild_id: int, user_id: int) -> Set[int]:
        return set(self.user_roles.get(guild_id, {}).get(user_id, set()))

    def get_user_channels(self, guild_id: int, user_id: int) -> Set[int]:
        return set(self.user_channels.get(guild_id, {}).get(user_id, set()))

    def mark_punished(self, guild_id: int, user_id: int):
        self.punished_users.setdefault(guild_id, {})[user_id] = time.time()

    def was_punished(self, guild_id: int, user_id: int) -> bool:
        ts = self.punished_users.get(guild_id, {}).get(user_id)
        if ts and time.time() - ts < self.PUNISH_COOLDOWN:
            return True
        return False

    def clear_user(self, guild_id: int, user_id: int):
        self.user_roles.get(guild_id, {}).pop(user_id, None)
        self.user_channels.get(guild_id, {}).pop(user_id, None)

    def cleanup_role(self, guild_id: int, role_id: int):
        for uid_data in self.user_roles.get(guild_id, {}).values():
            uid_data.discard(role_id)

    def cleanup_channel(self, guild_id: int, channel_id: int):
        for uid_data in self.user_channels.get(guild_id, {}).values():
            uid_data.discard(channel_id)


user_created_tracker = UserCreatedTracker()

# ═══════════════════════════════════════════════════════════════════════════════
#              نظام حماية الغارات - Anti-Raid System
# ═══════════════════════════════════════════════════════════════════════════════

class AntiRaidSystem:
    """نظام حماية متقدم ضد الغارات (الانضمام الجماعي)"""

    def __init__(self):
        self.join_cache: Dict[int, List[float]] = defaultdict(list)
        self.lockdown_active: Dict[int, float] = {}
        # تتبع حالة القنوات قبل القفل لاستعادتها بدقة
        self.locked_text_channels: Dict[int, Set[int]] = defaultdict(set)
        self.locked_voice_channels: Dict[int, Set[int]] = defaultdict(set)

    def check_raid(self, guild_id: int, gd: dict) -> bool:
        """التحقق مما إذا كان هناك غارة جارية - ترجع True إذا تم اكتشاف غارة"""
        ar = gd.get("anti_raid", {})
        if not ar.get("enabled", True):
            return False
        if not is_protection_enabled(gd, "anti_raid"):
            return False

        now = time.time()
        time_window = ar.get("time_window", 10)
        join_limit = ar.get("join_limit", 5)

        cache = self.join_cache[guild_id]
        cache[:] = [t for t in cache if now - t < time_window]
        cache.append(now)

        return len(cache) >= join_limit

    def is_lockdown_active(self, guild_id: int) -> bool:
        """التحقق مما إذا كان الإغلاق المؤقت لا يزال فعالاً"""
        if guild_id not in self.lockdown_active:
            return False
        if time.time() > self.lockdown_active[guild_id]:
            del self.lockdown_active[guild_id]
            self.locked_text_channels.pop(guild_id, None)
            self.locked_voice_channels.pop(guild_id, None)
            return False
        return True

    async def activate_lockdown(self, guild: discord.Guild, gd: dict):
        """تفعيل الإغلاق المؤقت للسيرفر - يقفل القنوات النصية والصوتية"""
        ar = gd.get("anti_raid", {})
        duration = ar.get("lockdown_duration", 60)

        self.lockdown_active[guild.id] = time.time() + duration
        self.locked_text_channels[guild.id] = set()
        self.locked_voice_channels[guild.id] = set()
        gd["lockdown_active"] = True
        gd["lockdown_until"] = time.time() + duration
        gd["stats"]["raids_blocked"] = gd["stats"].get("raids_blocked", 0) + 1
        db.mark_dirty()
        await db.save()  # Save immediately to persist lockdown state

        lang = gd.get("language", "en")

        # قفل جميع القنوات النصية (إلا إذا كانت مقفلة أصلاً)
        try:
            for channel in guild.text_channels:
                try:
                    overwrites = channel.overwrites_for(guild.default_role)
                    # نحتاج قفل القناة فقط إذا لم تكن مقفولة مسبقاً
                    if overwrites.send_messages is False:
                        continue
                    # إذا كان هناك override نصي (True أو None) نقوم بالقفل
                    await channel.set_permissions(
                        guild.default_role,
                        send_messages=False,
                        reason=f"{BOT_NAME} Raid Lockdown"
                    )
                    self.locked_text_channels[guild.id].add(channel.id)
                except (discord.Forbidden, discord.HTTPException):
                    continue
        except Exception:
            pass

        # قفل جميع قنوات الصوت (منع الاتصال والتحدث)
        try:
            for channel in guild.voice_channels:
                try:
                    overwrites = channel.overwrites_for(guild.default_role)
                    # إذا كانت القناة مقفولة مسبقاً نتجاوزها
                    if overwrites.connect is False:
                        continue
                    await channel.set_permissions(
                        guild.default_role,
                        connect=False,
                        reason=f"{BOT_NAME} Raid Lockdown"
                    )
                    self.locked_voice_channels[guild.id].add(channel.id)
                except (discord.Forbidden, discord.HTTPException):
                    continue
        except Exception:
            pass

        # حظر/طرد الأعضاء الذين انضموا مؤخراً خلال نافذة الغارة
        try:
            ar_config = gd.get("anti_raid", {})
            time_window = ar_config.get("time_window", 10)
            now = time.time()
            recent_joins = self.join_cache.get(guild.id, [])
            cutoff = now - time_window

            for member in list(guild.members):
                if member.bot or member.id == guild.owner_id:
                    continue
                member_obj = guild.get_member(member.id)
                if not member_obj:
                    continue
                if is_whitelisted(member_obj, gd):
                    continue
                # التحقق من وقت الانضمام (الأعضاء الذين انضموا خلال النافذة)
                try:
                    join_time = member.joined_at
                    if join_time and join_time.timestamp() >= cutoff:
                        try:
                            await guild.ban(
                                discord.Object(id=member.id),
                                reason=f"{BOT_NAME}: Raid participant",
                                delete_message_seconds=0
                            )
                        except (discord.Forbidden, discord.HTTPException):
                            try:
                                await member.kick(reason=f"{BOT_NAME}: Raid participant")
                            except (discord.Forbidden, discord.HTTPException):
                                pass
                except Exception:
                    pass
        except Exception:
            pass

        # إرسال تنبيه
        await log_system.send_log(
            guild, gd, "raid_detected",
            f"RAID DETECTED - {get_text(lang, 'raid_detected')}",
            f"Server locked down for {duration} seconds.\n"
            f"Join rate exceeded the limit.\n"
            f"Text & voice channels have been secured.\n"
            f"Recent raid participants have been removed.\n"
            f"Admins can use `/panel` -> Anti-Raid -> End Lockdown.",
            RED
        )

    async def deactivate_lockdown(self, guild: discord.Guild, gd: dict):
        """إلغاء الإغلاق المؤقت - فك القفل عن القنوات النصية والصوتية فقط التي قفلناها"""
        self.lockdown_active.pop(guild.id, None)
        # FIX: Clear the raid join cache to prevent false positive raid detections after lockdown
        self.join_cache.pop(guild.id, None)
        gd["lockdown_active"] = False
        gd["lockdown_until"] = None
        db.mark_dirty()
        await db.save()

        # فك القفل عن القنوات النصية التي قفلناها فقط
        locked_text = self.locked_text_channels.pop(guild.id, set())
        for ch_id in locked_text:
            try:
                channel = guild.get_channel(ch_id)
                if channel:
                    await channel.set_permissions(
                        guild.default_role,
                        send_messages=None,
                        reason=f"{BOT_NAME} Lockdown Ended"
                    )
            except (discord.Forbidden, discord.HTTPException):
                continue
            except Exception:
                continue

        # فك القفل عن قنوات الصوت التي قفلناها فقط
        locked_voice = self.locked_voice_channels.pop(guild.id, set())
        for ch_id in locked_voice:
            try:
                channel = guild.get_channel(ch_id)
                if channel:
                    await channel.set_permissions(
                        guild.default_role,
                        connect=None,
                        reason=f"{BOT_NAME} Lockdown Ended"
                    )
            except (discord.Forbidden, discord.HTTPException):
                continue
            except Exception:
                continue

        await log_system.send_log(
            guild, gd, "raid_detected",
            "Lockdown Ended",
            "Server lockdown has been lifted. Normal operations resumed.",
            GREEN
        )

    def sync_from_db(self, guild_id: int, gd: dict):
        """مزامنة حالة القفل من قاعدة البيانات عند بدء التشغيل (لمعالجة القفل العالق)"""
        if gd.get("lockdown_active"):
            until = gd.get("lockdown_until")
            if until and time.time() < until:
                # القفل لا يزال صالحاً - تفعيله في الذاكرة
                duration = until - time.time()
                self.lockdown_active[guild_id] = until
            else:
                # القفل انتهى لكن البيانات لم تُحدث - تنظيف
                gd["lockdown_active"] = False
                gd["lockdown_until"] = None
                db.mark_dirty()

    def get_recent_join_times(self, guild_id: int) -> List[float]:
        """إرجاع أوقات الانضمام الأخيرة لسيرفر معين"""
        return list(self.join_cache.get(guild_id, []))

anti_raid = AntiRaidSystem()

# ═══════════════════════════════════════════════════════════════════════════════
#                     نظام النسخ الذكي - Smart Snapshot System
# ═══════════════════════════════════════════════════════════════════════════════

class SnapshotSystem:
    def __init__(self):
        self.restoring: Set[int] = set()
        # تتبع عمليات الحذف الجماعي لتفعيل الاستعادة الكاملة
        self.delete_tracker: Dict[int, Dict[int, list]] = {}  # guild_id -> {user_id -> [timestamps]}
        self.MASS_DELETE_THRESHOLD = 3  # عدد الحذوفات لتشغيل الاستعادة الكاملة
        self.MASS_DELETE_WINDOW = 5     # ثواني

    def track_delete(self, guild_id: int, user_id: int) -> bool:
        """تتبع حذف قناة/رتبة - يرجع True إذا كان حذف جماعي (نيوك)"""
        now = time.time()
        if guild_id not in self.delete_tracker:
            self.delete_tracker[guild_id] = {}
        if user_id not in self.delete_tracker[guild_id]:
            self.delete_tracker[guild_id][user_id] = []
        tracker = self.delete_tracker[guild_id][user_id]
        # تنظيف القديم
        tracker[:] = [t for t in tracker if now - t < self.MASS_DELETE_WINDOW]
        tracker.append(now)
        return len(tracker) >= self.MASS_DELETE_THRESHOLD

    def clear_delete_tracker(self, guild_id: int, user_id: int = None):
        if guild_id in self.delete_tracker:
            if user_id:
                self.delete_tracker[guild_id].pop(user_id, None)
            else:
                del self.delete_tracker[guild_id]

    async def _rate_limit_safe(self):
        """Smart rate limit handler with exponential backoff for large operations"""
        await asyncio.sleep(0.15)

    async def _api_call_with_retry(self, coro, operation_name="API"):
        """Execute an API call with automatic retry on rate limit (429)"""
        max_retries = 5
        for attempt in range(max_retries):
            try:
                return await coro
            except discord.HTTPException as e:
                if e.status == 429:
                    retry_after = float(e.response.headers.get('Retry-After', 1))
                    # Exponential backoff: increase wait time on repeated rate limits
                    wait_time = retry_after * (1.5 ** attempt)
                    print(f"[WARN] Rate limited on {operation_name}, waiting {wait_time:.1f}s (attempt {attempt+1}/{max_retries})")
                    await asyncio.sleep(wait_time)
                else:
                    raise
        print(f"[ERROR] {operation_name} failed after {max_retries} retries")
        return None

    async def create_snapshot(self, guild: discord.Guild) -> dict:
        snapshot = {
            "id": f"{guild.id}_{int(time.time())}",
            "created_at": datetime.datetime.now().isoformat(),
            "guild_name": guild.name,
            "icon_url": str(guild.icon.url) if guild.icon else None,
            "channels": [],
            "roles": [],
            "categories": [],
            # FIX: Save server settings too
            "server_settings": {
                "name": guild.name,
                "icon": str(guild.icon.url) if guild.icon else None,
                "banner": str(guild.banner.url) if guild.banner else None,
                "splash": str(guild.splash.url) if guild.splash else None,
                "description": guild.description,
                "system_channel_id": guild.system_channel.id if guild.system_channel else None,
                "rules_channel_id": guild.rules_channel.id if guild.rules_channel else None,
                "public_updates_channel_id": guild.public_updates_channel.id if guild.public_updates_channel else None,
                "afk_channel_id": guild.afk_channel.id if guild.afk_channel else None,
                "afk_timeout": guild.afk_timeout,
                "verification_level": str(guild.verification_level),
                "default_notifications": str(guild.default_notifications),
                "explicit_content_filter": str(guild.explicit_content_filter),
                "system_channel_flags": guild.system_channel_flags.value if hasattr(guild, 'system_channel_flags') else 0,
                "preferred_locale": str(guild.preferred_locale) if guild.preferred_locale else None,
                "nsfw_level": str(guild.nsfw_level) if hasattr(guild, 'nsfw_level') else None,
            },
            "stats": {"text_channels": 0, "voice_channels": 0, "stage_channels": 0, "news_channels": 0, "forum_channels": 0, "roles": 0, "categories": 0}
        }
        # FIX: Fetch from Discord API instead of using cached guild.channels/guild.roles
        # The cache is often incomplete, especially for large servers or right after startup
        try:
            all_fetched_channels = await guild.fetch_channels()
        except Exception as e:
            print(f"[WARN] fetch_channels failed for {guild.name}, falling back to cache: {e}")
            all_fetched_channels = guild.channels
        try:
            all_fetched_roles = await guild.fetch_roles()
        except Exception as e:
            print(f"[WARN] fetch_roles failed for {guild.name}, falling back to cache: {e}")
            all_fetched_roles = guild.roles

        # Save categories with structured overwrites - per item error handling
        all_categories = [ch for ch in all_fetched_channels if isinstance(ch, discord.CategoryChannel)]
        for cat in sorted(all_categories, key=lambda c: c.position):
            try:
                overwrites_data = {}
                if cat.overwrites:
                    for target, perm in cat.overwrites.items():
                        allow_val = getattr(getattr(perm, 'allow', None), 'value', 0) or 0
                        deny_val = getattr(getattr(perm, 'deny', None), 'value', 0) or 0
                        overwrites_data[str(target.id)] = {
                            "type": "member" if isinstance(target, discord.Member) else "role",
                            "allow": int(allow_val),
                            "deny": int(deny_val),
                        }
                snapshot["categories"].append({
                    "id": cat.id, "name": cat.name, "position": cat.position,
                    "permissions": overwrites_data,
                    "nsfw": cat.is_nsfw() if hasattr(cat, 'is_nsfw') else False,
                })
            except Exception as e:
                print(f"[WARN] Snapshot category {getattr(cat, 'name', '?')} error: {e}")
        snapshot["stats"]["categories"] = len(snapshot["categories"])

        # Save channels sorted by (category_id, position) to preserve exact order
        # Channels MUST be sorted this way so restore recreates them in correct order
        all_channels = [ch for ch in all_fetched_channels if not isinstance(ch, discord.CategoryChannel)]
        all_channels.sort(key=lambda c: (c.category_id or 0, c.position))

        for ch in all_channels:
            try:
                overwrites_data = {}
                if ch.overwrites:
                    for target, perm in ch.overwrites.items():
                        allow_val = getattr(getattr(perm, 'allow', None), 'value', 0) or 0
                        deny_val = getattr(getattr(perm, 'deny', None), 'value', 0) or 0
                        overwrites_data[str(target.id)] = {
                            "type": "member" if isinstance(target, discord.Member) else "role",
                            "allow": int(allow_val),
                            "deny": int(deny_val),
                        }
                cat_pos = ch.category.position if ch.category else -1
                ch_data = {
                    "id": ch.id, "name": ch.name, "position": ch.position,
                    "category_id": ch.category_id,
                    "category_position": cat_pos,
                    "type": str(ch.type),
                    "permissions": overwrites_data,
                }
                if isinstance(ch, discord.VoiceChannel) and not isinstance(ch, discord.StageChannel):
                    snapshot["stats"]["voice_channels"] += 1
                    ch_data["bitrate"] = ch.bitrate
                    ch_data["user_limit"] = ch.user_limit
                    ch_data["rtc_region"] = str(ch.rtc_region) if ch.rtc_region else None
                elif isinstance(ch, discord.StageChannel):
                    snapshot["stats"]["stage_channels"] += 1
                    ch_data["bitrate"] = ch.bitrate
                    ch_data["user_limit"] = ch.user_limit
                elif isinstance(ch, discord.ForumChannel):
                    snapshot["stats"]["forum_channels"] += 1
                    ch_data["topic"] = ch.topic
                    ch_data["slowmode"] = ch.slowmode_delay
                    ch_data["nsfw"] = ch.is_nsfw()
                    # FIX: Save ForumChannel default_thread_slowmode_delay
                    if hasattr(ch, 'default_thread_slowmode_delay'):
                        ch_data["default_thread_slowmode"] = ch.default_thread_slowmode_delay
                elif isinstance(ch, discord.TextChannel):
                    # FIX: TextChannel check AFTER VoiceChannel/StageChannel/ForumChannel
                    # NewsChannel is a subclass of TextChannel, so check it first
                    if str(ch.type) == "news":
                        snapshot["stats"]["news_channels"] += 1
                    else:
                        snapshot["stats"]["text_channels"] += 1
                    ch_data["topic"] = ch.topic
                    ch_data["slowmode"] = ch.slowmode_delay
                    ch_data["nsfw"] = ch.is_nsfw()
                    ch_data["default_thread_slowmode"] = ch.default_thread_slowmode_delay
                snapshot["channels"].append(ch_data)
            except Exception as e:
                print(f"[WARN] Snapshot channel {getattr(ch, 'name', '?')} error: {e}")

        # Save roles - per item error handling (using fetched roles for complete data)
        for role in all_fetched_roles:
            try:
                if role.managed or role.is_default():
                    continue
                snapshot["roles"].append({
                    "id": role.id, "name": role.name, "color": role.color.value,
                    "position": role.position, "permissions": role.permissions.value,
                    "hoist": role.hoist, "mentionable": role.mentionable,
                    "icon": str(role.icon.url) if role.icon else None,
                    "unicode_emoji": role.unicode_emoji,
                })
            except Exception as e:
                print(f"[WARN] Snapshot role {getattr(role, 'name', '?')} error: {e}")
        snapshot["stats"]["roles"] = len(snapshot["roles"])

        print(f"[OK] Snapshot created for {guild.name}: {snapshot['stats']}")
        print(f"[OK]   Categories: {len(snapshot['categories'])}, Channels: {len(snapshot['channels'])}, Roles: {len(snapshot['roles'])}")
        return snapshot

    async def _apply_overwrites(self, channel, overwrites_data, guild):
        """Apply permission overwrites to a channel from snapshot data with smart rate limit handling"""
        for i, (target_id_str, ow_data) in enumerate(overwrites_data.items()):
            try:
                target_id = int(target_id_str)
                target_type = ow_data.get("type", "role")
                allow = discord.Permissions(ow_data.get("allow", 0))
                deny = discord.Permissions(ow_data.get("deny", 0))

                if target_type == "member":
                    target = guild.get_member(target_id)
                else:
                    target = guild.get_role(target_id)

                if target:
                    result = await self._api_call_with_retry(
                        channel.set_permissions(
                            target,
                            overwrite=discord.PermissionOverwrite(allow=allow, deny=deny),
                            reason=f"{BOT_NAME} Restore"
                        ),
                        operation_name=f"set_permissions ch={getattr(channel, 'name', '?')} target={target_id}"
                    )
                    # Adaptive sleep: slower for channels with many overwrites
                    if len(overwrites_data) > 10:
                        await asyncio.sleep(0.25)
                    else:
                        await asyncio.sleep(0.1)
            except Exception as e:
                print(f"[WARN] Overwrite failed for {target_id_str} on {getattr(channel, 'name', '?')}: {e}")
                continue

    async def smart_restore(self, guild: discord.Guild, snapshot: dict, gd: dict) -> dict:
        if guild.id in self.restoring:
            return {"error": "Already restoring"}

        self.restoring.add(guild.id)
        results = {
            "roles_created": 0, "roles_updated": 0,
            "categories_created": 0, "categories_updated": 0,
            "channels_created": 0, "channels_updated": 0,
            "errors": []
        }

        try:
            # FIX: Fetch from API for complete data (cache may be incomplete)
            try:
                fetched_channels = await guild.fetch_channels()
            except Exception:
                fetched_channels = guild.channels
            try:
                fetched_roles = await guild.fetch_roles()
            except Exception:
                fetched_roles = guild.roles

            # ═══════════════════════════════════════════════
            # Phase 1: Restore roles (channels need them)
            # ═══════════════════════════════════════════════
            existing_roles = {r.id: r for r in fetched_roles if not r.managed and not r.is_default()}
            created_roles: Dict[int, Any] = {}  # FIX: Track original_id → new_role for position fixing

            for role_data in sorted(snapshot.get("roles", []), key=lambda r: r["position"]):
                try:
                    if role_data["id"] in existing_roles:
                        existing_role = existing_roles[role_data["id"]]
                        perms = discord.Permissions(role_data["permissions"])
                        await self._api_call_with_retry(
                            existing_role.edit(
                                permissions=perms,
                                color=discord.Color(role_data["color"]),
                                hoist=role_data.get("hoist", False),
                                mentionable=role_data.get("mentionable", False),
                                reason=f"{BOT_NAME} Restore"
                            ),
                            operation_name=f"edit_role {role_data.get('name', '?')}"
                        )
                        results["roles_updated"] += 1
                    else:
                        perms = discord.Permissions(role_data["permissions"])
                        new_role = await self._api_call_with_retry(
                            guild.create_role(
                                name=role_data["name"],
                                color=discord.Color(role_data["color"]),
                                permissions=perms,
                                hoist=role_data.get("hoist", False),
                                mentionable=role_data.get("mentionable", False),
                                reason=f"{BOT_NAME} Restore"
                            ),
                            operation_name=f"create_role {role_data.get('name', '?')}"
                        )
                        if new_role:
                            bot_tracker.mark_role_created(guild.id, new_role.id)
                            created_roles[role_data["id"]] = new_role  # FIX: Track mapping
                            results["roles_created"] += 1
                    # Adaptive sleep: slower when there are many roles
                    total_roles = len(snapshot.get("roles", []))
                    await asyncio.sleep(0.2 if total_roles > 50 else 0.1)
                except Exception as e:
                    results["errors"].append(f"Role {role_data.get('name', '?')}: {e}")

            # ═══════════════════════════════════════════════
            # Phase 2: Restore categories with exact permissions
            # ═══════════════════════════════════════════════
            existing_cats = {c.id: c for c in fetched_channels if isinstance(c, discord.CategoryChannel)}
            created_categories: Dict[int, Any] = {}

            for cat_data in sorted(snapshot.get("categories", []), key=lambda c: c["position"]):
                try:
                    if cat_data["id"] in existing_cats:
                        existing_cat = existing_cats[cat_data["id"]]
                        try:
                            await self._api_call_with_retry(
                                existing_cat.edit(
                                    name=cat_data["name"],
                                    nsfw=cat_data.get("nsfw", False),
                                    reason=f"{BOT_NAME} Restore"
                                ),
                                operation_name=f"edit_cat {cat_data.get('name', '?')}"
                            )
                        except Exception:
                            pass
                        overwrites = cat_data.get("permissions", {})
                        if overwrites:
                            await self._apply_overwrites(existing_cat, overwrites, guild)
                        results["categories_updated"] += 1
                    else:
                        new_cat = await self._api_call_with_retry(
                            guild.create_category(
                                name=cat_data["name"],
                                overwrites={},
                                reason=f"{BOT_NAME} Restore"
                            ),
                            operation_name=f"create_cat {cat_data.get('name', '?')}"
                        )
                        if new_cat:
                            bot_tracker.mark_channel_created(guild.id, new_cat.id)
                            overwrites = cat_data.get("permissions", {})
                            if overwrites:
                                await self._apply_overwrites(new_cat, overwrites, guild)
                            created_categories[cat_data["id"]] = new_cat
                            results["categories_created"] += 1
                    # Adaptive sleep for categories
                    total_cats = len(snapshot.get("categories", []))
                    await asyncio.sleep(0.25 if total_cats > 20 else 0.15)
                except Exception as e:
                    results["errors"].append(f"Category {cat_data.get('name', '?')}: {e}")

            # ═══════════════════════════════════════════════
            # Phase 3: Restore channels with exact type, permissions, settings
            # ═══════════════════════════════════════════════
            existing_channels = {ch.id: ch for ch in fetched_channels if not isinstance(ch, discord.CategoryChannel)}
            created_channels: Dict[int, Any] = {}  # FIX: Track original_id → new_ch
            channels_data = sorted(snapshot.get("channels", []), key=lambda c: (c.get("category_id") or 0, c["position"]))

            for ch_data in channels_data:
                try:
                    ch_type = ch_data.get("type", "text")
                    # FIX: Look up category from both existing and created
                    cat_id = ch_data.get("category_id")
                    category = None
                    if cat_id:
                        category = existing_cats.get(cat_id) or created_categories.get(cat_id)

                    if ch_data["id"] in existing_channels:
                        existing_ch = existing_channels[ch_data["id"]]
                        edit_kwargs = {"reason": f"{BOT_NAME} Restore"}

                        if ch_type in ("text", "TextChannel", "news", "NewsChannel", "forum", "ForumChannel"):
                            edit_kwargs["topic"] = ch_data.get("topic")
                            edit_kwargs["slowmode_delay"] = ch_data.get("slowmode", 0)
                            edit_kwargs["nsfw"] = ch_data.get("nsfw", False)
                            # FIX: Restore ForumChannel default_thread_slowmode_delay
                            if ch_type in ("forum", "ForumChannel") and ch_data.get("default_thread_slowmode"):
                                edit_kwargs["default_thread_slowmode_delay"] = ch_data["default_thread_slowmode"]
                        elif ch_type in ("voice", "VoiceChannel", "stage_voice", "StageChannel"):
                            edit_kwargs["bitrate"] = ch_data.get("bitrate", 64000)
                            edit_kwargs["user_limit"] = ch_data.get("user_limit", 0)

                        if category and existing_ch.category_id != (cat_id or 0):
                            edit_kwargs["category"] = category

                        try:
                            await self._api_call_with_retry(
                                existing_ch.edit(**edit_kwargs),
                                operation_name=f"edit_ch {ch_data.get('name', '?')}"
                            )
                        except Exception:
                            pass

                        overwrites = ch_data.get("permissions", {})
                        if overwrites:
                            await self._apply_overwrites(existing_ch, overwrites, guild)
                        results["channels_updated"] += 1
                        # Adaptive sleep for channels
                        total_channels = len(channels_data)
                        await asyncio.sleep(0.2 if total_channels > 50 else 0.1)
                        continue

                    # FIX: Create channel with CORRECT type (NewsChannel vs TextChannel)
                    new_ch = None
                    if ch_type in ("news", "NewsChannel"):
                        new_ch = await self._api_call_with_retry(
                            guild.create_news_channel(
                                name=ch_data["name"], category=category,
                                topic=ch_data.get("topic"),
                                slowmode_delay=ch_data.get("slowmode", 0),
                                nsfw=ch_data.get("nsfw", False)
                            ),
                            operation_name=f"create_news_ch {ch_data.get('name', '?')}"
                        )
                    elif ch_type in ("text", "TextChannel"):
                        new_ch = await self._api_call_with_retry(
                            guild.create_text_channel(
                                name=ch_data["name"], category=category,
                                topic=ch_data.get("topic"),
                                slowmode_delay=ch_data.get("slowmode", 0),
                                nsfw=ch_data.get("nsfw", False)
                            ),
                            operation_name=f"create_text_ch {ch_data.get('name', '?')}"
                        )
                    elif ch_type in ("voice", "VoiceChannel"):
                        new_ch = await self._api_call_with_retry(
                            guild.create_voice_channel(
                                name=ch_data["name"], category=category,
                                bitrate=ch_data.get("bitrate", 64000),
                                user_limit=ch_data.get("user_limit", 0),
                                rtc_region=ch_data.get("rtc_region"),
                            ),
                            operation_name=f"create_voice_ch {ch_data.get('name', '?')}"
                        )
                    elif ch_type in ("stage_voice", "StageChannel"):
                        new_ch = await self._api_call_with_retry(
                            guild.create_stage_channel(
                                name=ch_data["name"], category=category,
                                bitrate=ch_data.get("bitrate", 64000),
                                user_limit=ch_data.get("user_limit", 0)
                            ),
                            operation_name=f"create_stage_ch {ch_data.get('name', '?')}"
                        )
                    elif ch_type in ("forum", "ForumChannel"):
                        new_ch = await self._api_call_with_retry(
                            guild.create_forum(
                                name=ch_data["name"], category=category,
                                topic=ch_data.get("topic"),
                                slowmode_delay=ch_data.get("slowmode", 0),
                                nsfw=ch_data.get("nsfw", False),
                                default_thread_slowmode_delay=ch_data.get("default_thread_slowmode", 60),
                            ),
                            operation_name=f"create_forum_ch {ch_data.get('name', '?')}"
                        )
                    else:
                        new_ch = await self._api_call_with_retry(
                            guild.create_text_channel(
                                name=ch_data["name"], category=category
                            ),
                            operation_name=f"create_ch_fallback {ch_data.get('name', '?')}"
                        )

                    if new_ch:
                        bot_tracker.mark_channel_created(guild.id, new_ch.id)
                        channel_protection.track_channel(guild.id, new_ch.id, new_ch.name)
                        gd.setdefault("channel_names", {})[str(new_ch.id)] = new_ch.name
                        created_channels[ch_data["id"]] = new_ch  # FIX: Track mapping

                        overwrites = ch_data.get("permissions", {})
                        if overwrites:
                            await self._apply_overwrites(new_ch, overwrites, guild)

                        results["channels_created"] += 1
                    # Adaptive sleep for channel creation
                    total_channels = len(channels_data)
                    await asyncio.sleep(0.25 if total_channels > 50 else 0.15)
                except Exception as e:
                    results["errors"].append(f"Channel {ch_data.get('name', '?')}: {e}")

            # ═══════════════════════════════════════════════
            # Phase 4: Fix role positions
            # BUG FIX #12: Set from HIGHEST to LOWEST position
            # Discord shifts items down when you set a low position,
            # so starting high prevents position conflicts
            # ═══════════════════════════════════════════════
            role_positions = sorted(snapshot.get("roles", []), key=lambda r: r["position"], reverse=True)
            for i, role_data in enumerate(role_positions):
                try:
                    role = guild.get_role(role_data["id"])
                    if not role:
                        role = created_roles.get(role_data["id"])
                    if role:
                        await self._api_call_with_retry(
                            role.edit(position=role_data["position"], reason=f"{BOT_NAME} Restore"),
                            operation_name=f"role_position {role_data.get('name', '?')} pos={role_data['position']}"
                        )
                        # Adaptive sleep for position fixing
                        await asyncio.sleep(0.1 if len(role_positions) > 50 else 0.05)
                except Exception:
                    continue

            # ═══════════════════════════════════════════════
            # Phase 5: Fix category positions
            # BUG FIX #12: Same - highest to lowest
            # ═══════════════════════════════════════════════
            cat_positions = sorted(snapshot.get("categories", []), key=lambda c: c["position"], reverse=True)
            for i, cat_data in enumerate(cat_positions):
                try:
                    cat = guild.get_channel(cat_data["id"])
                    if not cat:
                        cat = created_categories.get(cat_data["id"])
                    if cat:
                        await self._api_call_with_retry(
                            cat.edit(position=cat_data["position"], reason=f"{BOT_NAME} Restore"),
                            operation_name=f"cat_position {cat_data.get('name', '?')} pos={cat_data['position']}"
                        )
                        await asyncio.sleep(0.1 if len(cat_positions) > 20 else 0.05)
                except Exception:
                    continue

            # ═══════════════════════════════════════════════
            # Phase 6: Fix channel positions grouped by category
            # BUG FIX #12: Same - highest to lowest per category
            # ═══════════════════════════════════════════════
            ch_by_cat = {}
            for ch_data in snapshot.get("channels", []):
                cat_id = ch_data.get("category_id") or 0
                if cat_id not in ch_by_cat:
                    ch_by_cat[cat_id] = []
                ch_by_cat[cat_id].append(ch_data)

            for cat_id, cat_channels in ch_by_cat.items():
                # BUG FIX #12: Sort REVERSE (highest first) for correct positioning
                cat_channels.sort(key=lambda c: c["position"], reverse=True)
                for ch_data in cat_channels:
                    try:
                        ch = guild.get_channel(ch_data["id"])
                        if not ch:
                            ch = created_channels.get(ch_data["id"])
                        if ch:
                            await self._api_call_with_retry(
                                ch.edit(position=ch_data["position"], reason=f"{BOT_NAME} Restore"),
                                operation_name=f"ch_position {ch_data.get('name', '?')} pos={ch_data['position']}"
                            )
                            await asyncio.sleep(0.12 if len(cat_channels) > 20 else 0.08)
                    except Exception:
                        continue

        except Exception as e:
            results["errors"].append(str(e))
        finally:
            self.restoring.discard(guild.id)

        return results

snapshot_system = SnapshotSystem()

print("[OK] Core systems initialized")

# ═══════════════════════════════════════════════════════════════════════════════
#                         إعداد البوت - Bot Setup
# ═══════════════════════════════════════════════════════════════════════════════

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.presences = True
intents.voice_states = True
intents.guilds = True
intents.guild_messages = True
intents.webhooks = True
# FIX: Enable moderation intent for better audit log access (discord.py 2.0+)
if hasattr(intents, 'moderation'):
    intents.moderation = True

bot = commands.Bot(command_prefix="", intents=intents, help_command=None)

# ═══════════════════════════════════════════════════════════════════════════════
#                     دوال مساعدة - Helper Functions
# ═══════════════════════════════════════════════════════════════════════════════

def check_action_limit(guild: discord.Guild, user_id: int, action_type: str, gd: dict) -> bool:
    """التحقق مما إذا كان المستخدم تجاوز حد الإجراءات المسموح به"""
    an = gd.get("anti_nuke", {})
    if not an.get("enabled", True):
        return False
    if not is_protection_enabled(gd, "anti_nuke"):
        return False

    now = time.time()
    time_window = an.get("time_window", 600)
    limit = an.get(f"{action_type}_limit", 3)

    tracking = gd.setdefault("action_tracking", {})
    user_actions = tracking.setdefault(str(user_id), {}).setdefault(action_type, [])

    user_actions[:] = [t for t in user_actions if now - t < time_window]
    user_actions.append(now)

    db.mark_dirty()
    return len(user_actions) >= limit

async def punish_user(guild: discord.Guild, user_id: int, reason: str, gd: dict):
    """تطبيق العقاب على المستخدم المخالف"""
    punishment = gd.get("anti_nuke", {}).get("punishment", "ban")

    if guild.owner_id and user_id == guild.owner_id:
        return
    if bot.user and user_id == bot.user.id:
        return

    member = guild.get_member(user_id)

    if member and not member.bot and is_whitelisted(member, gd):
        return

    # فحص صلاحيات البوت قبل العقاب
    bot_member = guild.me if guild.me else None
    if not bot_member:
        print(f"[WARN] Cannot punish {user_id} - bot member not found in guild")
        return

    try:
        if punishment == "ban":
            # فحص إذا كان البوت يستطيع الباند
            if not bot_member.guild_permissions.ban_members:
                print(f"[WARN] Cannot ban {user_id} - Missing ban_members permission")
                return
            # فحص التسلسل الهرمي - البوت يجب أن يكون أعلى من الهدف
            if member and member.top_role >= bot_member.top_role:
                print(f"[WARN] Cannot ban {user_id} - Target has equal or higher role")
                return
            await guild.ban(discord.Object(id=user_id), reason=reason, delete_message_seconds=86400)
        elif punishment == "kick":
            if member:
                if not bot_member.guild_permissions.kick_members:
                    print(f"[WARN] Cannot kick {user_id} - Missing kick_members permission")
                    return
                if member.top_role >= bot_member.top_role:
                    print(f"[WARN] Cannot kick {user_id} - Target has equal or higher role")
                    return
                await member.kick(reason=reason)

        gd["stats"]["attacks_blocked"] = gd["stats"].get("attacks_blocked", 0) + 1
        if member and member.bot:
            gd["stats"]["malicious_bots_kicked"] = gd["stats"].get("malicious_bots_kicked", 0) + 1
        db.mark_dirty()
    except discord.NotFound:
        pass  # المستخدم غير موجود بالفعل
    except discord.Forbidden as e:
        print(f"[WARN] Punish error (403 Forbidden): {e}")
    except Exception as e:
        print(f"[WARN] Punish error: {e}")

async def kick_malicious_bot(guild: discord.Guild, bot_id: int, reason: str, gd: dict):
    """طرد بوت خبيث من السيرفر"""
    if bot.user and bot_id == bot.user.id:
        return
    if is_bot_whitelisted(bot_id, gd):
        return

    # فحص صلاحيات البوت
    bot_member = guild.me if guild.me else None
    if not bot_member or not bot_member.guild_permissions.ban_members:
        print(f"[WARN] Cannot ban bot {bot_id} - Missing ban_members permission")
        return

    try:
        await guild.ban(discord.Object(id=bot_id), reason=reason, delete_message_seconds=0)
        gd["stats"]["malicious_bots_kicked"] = gd["stats"].get("malicious_bots_kicked", 0) + 1
        gd["stats"]["attacks_blocked"] = gd["stats"].get("attacks_blocked", 0) + 1
        db.mark_dirty()
    except discord.NotFound:
        pass  # البوت غير موجود بالفعل
    except discord.Forbidden:
        print(f"[WARN] Cannot ban bot {bot_id} - Target has higher role or missing permissions")
    except Exception as e:
        print(f"[WARN] Failed to kick bot: {e}")

async def apply_timeout(member: discord.Member, duration_minutes: int, reason: str, gd: dict = None) -> bool:
    """تطبيق حظر مؤقت (Timeout) على عضو"""
    try:
        timeout_until = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=duration_minutes)
        await member.edit(timeout=timeout_until, reason=reason)
        return True
    except discord.Forbidden:
        print(f"[WARN] Cannot timeout {member.display_name} - Missing permissions")
        return False
    except Exception as e:
        print(f"[WARN] Timeout error for {member.display_name}: {e}")
        return False

async def remove_all_roles(member: discord.Member, reason: str) -> bool:
    """إزالة جميع رتب العضو"""
    try:
        roles_to_remove = [r for r in member.roles if not r.is_default() and not r.managed]
        if roles_to_remove:
            await member.remove_roles(*roles_to_remove, reason=reason)
        return True
    except Exception:
        return False

async def safe_get_audit_entry(guild: discord.Guild, action, target_id=None, limit=5):
    """الحصول على إدخال الـ audit log بأمان"""
    try:
        async for entry in guild.audit_logs(limit=limit, action=action):
            if target_id is None or entry.target.id == target_id:
                return entry
    except (discord.Forbidden, discord.HTTPException):
        pass
    except Exception:
        pass
    return None

# ═══════════════════════════════════════════════════════════════════════════════
#                         الأوامر - Slash Commands
# ═══════════════════════════════════════════════════════════════════════════════

# ---------- دالة مساعدة: التحقق من صاحب السيرفر ----------

def is_owner_check(interaction: discord.Interaction, gd: dict) -> Optional[discord.Member]:
    """التحقق من أن المستخدم هو صاحب السيرفر - تُستخدم في كل أوامر التحكم"""
    if not interaction.guild:
        return None
    member = interaction.guild.get_member(interaction.user.id)
    if not member:
        return None
    if member.id != interaction.guild.owner_id:
        return None
    return member


def is_admin_check(interaction: discord.Interaction, gd: dict):
    """Check if user is owner or admin"""
    if not interaction.guild:
        return None
    member = interaction.guild.get_member(interaction.user.id)
    if not member:
        return None
    if member.id == interaction.guild.owner_id:
        return member
    if member.guild_permissions.administrator:
        return member
    return None


def has_zalgo(text: str, max_chars: int = 15) -> bool:
    """Check if text contains zalgo characters"""
    combining = 0
    for c in text:
        if '\u0300' <= c <= '\u036F' or '\u1AB0' <= c <= '\u1AFF' or '\u20D0' <= c <= '\u20FF':
            combining += 1
    return combining > max_chars


def count_emojis(text: str) -> int:
    """Count emoji characters in text"""
    count = 0
    for c in text:
        cp = ord(c)
        if 0x1F600 <= cp <= 0x1F64F:
            count += 1
        elif 0x1F300 <= cp <= 0x1F5FF:
            count += 1
        elif 0x1F680 <= cp <= 0x1F6FF:
            count += 1
        elif 0x1F1E0 <= cp <= 0x1F1FF:
            count += 1
        elif 0x2600 <= cp <= 0x26FF:
            count += 1
        elif 0x2700 <= cp <= 0x27BF:
            count += 1
        elif 0xFE00 <= cp <= 0xFE0F:
            count += 1
        elif 0x1F900 <= cp <= 0x1F9FF:
            count += 1
        elif 0x1FA00 <= cp <= 0x1FA6F:
            count += 1
        elif 0x1FA70 <= cp <= 0x1FAFF:
            count += 1
        elif 0x200D == cp:
            count += 1
    # Also count custom emojis like <:name:id> or <a:name:id>
    count += len(re.findall(r'<a?:[a-zA-Z0-9_]+:[0-9]+>', text))
    return count


# ---------- لوحة التحكم الرئيسية ----------

@bot.tree.command(name="invite", description="Get the bot invite link")
async def invite_cmd(interaction: discord.Interaction):
    if bot.user:
        perms = discord.Permissions(
            administrator=True,
            manage_channels=True,
            manage_roles=True,
            manage_messages=True,
            kick_members=True,
            ban_members=True,
            manage_nicknames=True,
            manage_webhooks=True,
            manage_emojis_and_stickers=True,
            view_audit_log=True,
        )
        link = discord.utils.oauth_url(bot.user.id, permissions=perms)
        embed = discord.Embed(
            title=f"🤖 {BOT_NAME} - Invite Link",
            description=(
                f"[**Click here to invite {BOT_NAME}**]({link})\n\n"
                f"Required permissions: **Administrator**\n"
                f"Support: [Join Server]({SUPPORT_SERVER})"
            ),
            color=BLUE
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed, ephemeral=True)
    else:
        await interaction.response.send_message("❌ Bot is not ready yet.", ephemeral=True)

@bot.tree.command(name="panel", description="لوحة التحكم الرئيسية - صاحب السيرفر فقط")
async def panel_cmd(interaction: discord.Interaction):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    all_protections = [
        "anti_nuke", "name_guard", "admin_guard", "role_guard", "bot_guard",
        "anti_alt", "anti_mention_spam", "anti_message_spam",
        "anti_raid", "anti_link", "anti_webhook",
        "anti_caps", "anti_zalgo", "anti_emoji_spam", "anti_file_spam", "anti_mass_mention",
        "anti_perm_guard", "anti_server_name_guard"
    ]
    enabled_count = sum(1 for p in all_protections if is_protection_enabled(gd, p))
    total_count = len(all_protections)

    stats = gd.get("stats", {})
    snapshots = gd.get("snapshots", [])
    lockdown_status = "🔒 مقفل" if gd.get("lockdown_active") else "✅ طبيعي"

    embed = discord.Embed(
        title=f"🛡️ {BOT_NAME} - لوحة التحكم",
        description=(
            f"مرحباً **{member.display_name}**\n"
            f"الحماية: **{enabled_count}/{total_count}** مفعّلة | السيرفر: **{lockdown_status}**"
        ),
        color=BLUE
    )

    # حمايات في جدول مرتب
    prot_text = ""
    row1 = []
    row2 = []
    for i, p in enumerate(all_protections):
        icon = "✅" if is_protection_enabled(gd, p) else "❌"
        label = get_text(lang, p)
        item = f"{icon} {label}"
        if i < 8:
            row1.append(item)
        else:
            row2.append(item)
    prot_text = "  ".join(row1) + "\n" + "  ".join(row2)

    embed.add_field(
        name="🛡️ أنظمة الحماية",
        value=prot_text,
        inline=False
    )

    embed.add_field(
        name="📊 الإحصائيات",
        value=(
            f"🛡️ هجمات: **{stats.get('attacks_blocked', 0)}** | "
            f"🤖 بوتات: **{stats.get('malicious_bots_kicked', 0)}** | "
            f"👤 وهمية: **{stats.get('alts_blocked', 0)}**\n"
            f"🚫 سبام: **{stats.get('spam_blocked', 0)}** | "
            f"⚔️ غارات: **{stats.get('raids_blocked', 0)}** | "
            f"🌐 ويب هوك: **{stats.get('webhooks_blocked', 0)}**\n"
            f"🔐 صلاحيات: **{stats.get('perm_guard_blocked', 0)}** | "
            f"🔒 منع بوتات: **{stats.get('bot_add_blocked', 0)}** | "
            f"🔤 أسماء: **{stats.get('server_names_protected', 0)}**\n"
            f"📦 سناب شوت: **{len(snapshots)}** | "
            f"📋 لوق: **{stats.get('logs_sent', 0)}**"
        ),
        inline=False
    )

    embed.set_footer(text=f"{BOT_NAME} | {SUPPORT_SERVER}")

    # أزرار منظمة
    view = SafeView(timeout=300)

    # الصف الأول: الحماية الرئيسية
    btn_prot = Button(label="🛡️ الحماية", style=discord.ButtonStyle.primary, row=0)
    btn_prot.callback = show_protection_menu
    view.add_item(btn_prot)

    btn_wl = Button(label="📋 القائمة البيضاء", style=discord.ButtonStyle.success, row=0)
    btn_wl.callback = show_whitelist_menu
    view.add_item(btn_wl)

    btn_limits = Button(label="⚙️ حدود النيوك", style=discord.ButtonStyle.primary, row=0)
    btn_limits.callback = show_limit_settings
    view.add_item(btn_limits)

    # الصف الثاني: الحماية المتقدمة
    btn_webhook = Button(label="🌐 حماية الويب هوك", style=discord.ButtonStyle.danger, row=1)
    btn_webhook.callback = show_webhook_guard_panel
    view.add_item(btn_webhook)

    btn_permguard = Button(label="🔐 حماية الصلاحيات", style=discord.ButtonStyle.danger, row=1)
    btn_permguard.callback = show_permguard_panel
    view.add_item(btn_permguard)

    btn_name = Button(label="🔤 حماية اسم السيرفر", style=discord.ButtonStyle.danger, row=1)
    btn_name.callback = show_server_name_guard_panel
    view.add_item(btn_name)

    # الصف الثالث: إعدادات
    btn_log = Button(label="📋 اللوق", style=discord.ButtonStyle.secondary, row=2)
    btn_log.callback = show_logging_menu
    view.add_item(btn_log)

    btn_spam = Button(label="🚫 إعدادات السبام", style=discord.ButtonStyle.secondary, row=2)
    btn_spam.callback = show_spam_settings
    view.add_item(btn_spam)

    btn_restore = Button(label="🔄 الاستعادة الذكية", style=discord.ButtonStyle.secondary, row=2)
    btn_restore.callback = show_smart_restore_settings
    view.add_item(btn_restore)

    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


# ---------- بانل حماية الصلاحيات (تحكم كامل) ----------

async def show_permguard_panel(interaction: discord.Interaction):
    """عرض بانل التحكم الكامل بحماية الصلاحيات"""
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        if interaction.response.is_done():
            await interaction.followup.send(get_text(lang, "owner_only"), ephemeral=True)
        else:
            await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    apg = gd.setdefault("anti_perm_guard", {
        "enabled": True,
        "dangerous_perms": [
            "administrator", "manage_guild", "manage_channels",
            "manage_roles", "ban_members", "kick_members",
            "manage_messages", "mention_everyone",
            "manage_nicknames", "manage_webhooks",
            "manage_emojis_and_stickers",
        ],
        "punishment": "ban",
        "protect_everyone": True,
        "everyone_max_perms": 0,
    })

    is_on = apg.get("enabled", True)
    protect_ev = apg.get("protect_everyone", True)
    punishment = apg.get("punishment", "ban")

    embed = discord.Embed(
        title=f"🔐 {get_text(lang, 'perm_guard_settings')}",
        description=get_text(lang, "perm_guard_explanation"),
        color=BLUE
    )

    status_text = f"✅ {get_text(lang, 'enabled')}" if is_on else f"❌ {get_text(lang, 'disabled')}"
    embed.add_field(name=get_text(lang, "status"), value=status_text, inline=True)

    pun_text = f"🚫 **BAN**" if punishment == "ban" else f"👢 **KICK**"
    embed.add_field(name=get_text(lang, "ban"), value=pun_text, inline=True)

    ev_text = f"✅ {get_text(lang, 'enabled')}" if protect_ev else f"❌ {get_text(lang, 'disabled')}"
    embed.add_field(name=get_text(lang, "protect_everyone"), value=ev_text, inline=True)

    perms_list = apg.get("dangerous_perms", [])
    perms_text = ", ".join([f"`{p}`" for p in perms_list]) if perms_list else "None"
    embed.add_field(name=get_text(lang, "perm_guard_protected_perms"), value=perms_text, inline=False)

    embed.set_footer(text=BOT_NAME)

    view = SafeView(timeout=180)

    # زر تشغيل/إطفاء
    btn_toggle = Button(
        label=f"{'❌ إطفاء' if is_on else '✅ تفعيل'} حماية الصلاحيات",
        style=discord.ButtonStyle.success if not is_on else discord.ButtonStyle.danger,
        row=0
    )
    async def toggle_cb(inter):
        apg["enabled"] = not apg.get("enabled", True)
        new_status = get_text(gd.get("language", "en"), "enabled") if apg["enabled"] else get_text(gd.get("language", "en"), "disabled")
        db.mark_dirty()
        await db.save()
        icon = "✅" if apg["enabled"] else "❌"
        if inter.response.is_done():
            await inter.followup.send(f"{icon} {get_text(gd.get('language', 'en'), 'perm_guard_status')}: **{new_status}**", ephemeral=True)
        else:
            await inter.response.send_message(f"{icon} {get_text(gd.get('language', 'en'), 'perm_guard_status')}: **{new_status}**", ephemeral=True)
    btn_toggle.callback = toggle_cb
    view.add_item(btn_toggle)

    # زر حماية @everyone
    btn_everyone = Button(
        label=f"🛡️ حماية @everyone: {'✅' if protect_ev else '❌'}",
        style=discord.ButtonStyle.success if protect_ev else discord.ButtonStyle.secondary,
        row=0
    )
    async def everyone_cb(inter):
        apg["protect_everyone"] = not apg.get("protect_everyone", True)
        is_now = apg["protect_everyone"]
        db.mark_dirty()
        await db.save()
        if is_now:
            resp = get_text(gd.get("language", "en"), "perm_guard_everyone_ban")
        else:
            resp = get_text(gd.get("language", "en"), "disabled")
        icon = "✅" if is_now else "❌"
        if inter.response.is_done():
            await inter.followup.send(f"{icon} {get_text(gd.get('language', 'en'), 'perm_guard_everyone_status')}: {resp}", ephemeral=True)
        else:
            await inter.response.send_message(f"{icon} {get_text(gd.get('language', 'en'), 'perm_guard_everyone_status')}: {resp}", ephemeral=True)
    btn_everyone.callback = everyone_cb
    view.add_item(btn_everyone)

    # زر العقاب: باند
    btn_ban = Button(
        label="🚫 العقاب: BAN",
        style=discord.ButtonStyle.danger if punishment == "ban" else discord.ButtonStyle.secondary,
        row=1
    )
    async def ban_cb(inter):
        apg["punishment"] = "ban"
        db.mark_dirty()
        await db.save()
        resp = get_text(gd.get("language", "en"), "perm_guard_punishment_ban")
        if inter.response.is_done():
            await inter.followup.send(f"✅ {resp}", ephemeral=True)
        else:
            await inter.response.send_message(f"✅ {resp}", ephemeral=True)
    btn_ban.callback = ban_cb
    view.add_item(btn_ban)

    # زر العقاب: طرد
    btn_kick = Button(
        label="👢 العقاب: KICK",
        style=discord.ButtonStyle.primary if punishment == "kick" else discord.ButtonStyle.secondary,
        row=1
    )
    async def kick_cb(inter):
        apg["punishment"] = "kick"
        db.mark_dirty()
        await db.save()
        resp = get_text(gd.get("language", "en"), "perm_guard_punishment_kick")
        if inter.response.is_done():
            await inter.followup.send(f"✅ {resp}", ephemeral=True)
        else:
            await inter.response.send_message(f"✅ {resp}", ephemeral=True)
    btn_kick.callback = kick_cb
    view.add_item(btn_kick)

    # زر الإعدادات
    btn_settings = Button(label="📋 الإعدادات", style=discord.ButtonStyle.secondary, row=1)
    async def settings_cb(inter):
        gd2 = db.get(inter.guild.id)
        lang2 = gd2.get("language", "en")
        apg2 = gd2.get("anti_perm_guard", {})
        perms_list2 = apg2.get("dangerous_perms", [])
        perms_text2 = ", ".join([f"`{p}`" for p in perms_list2]) if perms_list2 else "None"
        msg = f"🔐 **{get_text(lang2, 'perm_guard_protected_perms')}**:\n{perms_text2}"
        if inter.response.is_done():
            await inter.followup.send(msg, ephemeral=True)
        else:
            await inter.response.send_message(msg, ephemeral=True)
    btn_settings.callback = settings_cb
    view.add_item(btn_settings)

    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


async def show_server_name_guard_panel(interaction: discord.Interaction):
    """بانل حماية اسم السيرفر"""
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        if interaction.response.is_done():
            await interaction.followup.send(get_text(lang, "owner_only"), ephemeral=True)
        else:
            await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    sng = gd.setdefault("anti_server_name_guard", {"enabled": True, "punishment": "ban"})
    is_on = sng.get("enabled", True)
    punishment = sng.get("punishment", "ban")

    embed = discord.Embed(
        title=f"🔤 {get_text(lang, 'anti_server_name_settings')}",
        description=get_text(lang, "server_name_guard_desc"),
        color=BLUE
    )
    status_text = f"✅ {get_text(lang, 'enabled')}" if is_on else f"❌ {get_text(lang, 'disabled')}"
    embed.add_field(name=get_text(lang, "status"), value=status_text, inline=True)
    pun_text = f"🚫 **BAN**" if punishment == "ban" else f"👢 **KICK**"
    embed.add_field(name=get_text(lang, "ban"), value=pun_text, inline=True)
    embed.set_footer(text=BOT_NAME)

    view = SafeView(timeout=180)

    btn_toggle = Button(
        label=f"{'❌ إطفاء' if is_on else '✅ تفعيل'} حماية اسم السيرفر",
        style=discord.ButtonStyle.success if not is_on else discord.ButtonStyle.danger,
        row=0
    )
    async def toggle_cb(inter):
        sng["enabled"] = not sng.get("enabled", True)
        new_status = get_text(gd.get("language", "en"), "enabled") if sng["enabled"] else get_text(gd.get("language", "en"), "disabled")
        db.mark_dirty()
        await db.save()
        icon = "✅" if sng["enabled"] else "❌"
        msg = f"{icon} {get_text(gd.get('language', 'en'), 'server_name_guard')}: **{new_status}**"
        if inter.response.is_done():
            await inter.followup.send(msg, ephemeral=True)
        else:
            await inter.response.send_message(msg, ephemeral=True)
    btn_toggle.callback = toggle_cb
    view.add_item(btn_toggle)

    btn_ban = Button(label="🚫 العقاب: BAN", style=discord.ButtonStyle.danger if punishment == "ban" else discord.ButtonStyle.secondary, row=0)
    async def ban_cb(inter):
        sng["punishment"] = "ban"
        db.mark_dirty()
        await db.save()
        msg = f"✅ {get_text(gd.get('language', 'en'), 'webhook_punishment')}: **BAN**"
        if inter.response.is_done():
            await inter.followup.send(msg, ephemeral=True)
        else:
            await inter.response.send_message(msg, ephemeral=True)
    btn_ban.callback = ban_cb
    view.add_item(btn_ban)

    btn_kick = Button(label="👢 العقاب: KICK", style=discord.ButtonStyle.primary if punishment == "kick" else discord.ButtonStyle.secondary, row=0)
    async def kick_cb(inter):
        sng["punishment"] = "kick"
        db.mark_dirty()
        await db.save()
        msg = f"✅ {get_text(gd.get('language', 'en'), 'webhook_punishment')}: **KICK**"
        if inter.response.is_done():
            await inter.followup.send(msg, ephemeral=True)
        else:
            await inter.response.send_message(msg, ephemeral=True)
    btn_kick.callback = kick_cb
    view.add_item(btn_kick)

    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


async def show_webhook_guard_panel(interaction: discord.Interaction):
    """بانل حماية الويب هوك"""
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        if interaction.response.is_done():
            await interaction.followup.send(get_text(lang, "owner_only"), ephemeral=True)
        else:
            await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    aw = gd.get("anti_webhook", {})
    is_on = aw.get("enabled", True) and is_protection_enabled(gd, "anti_webhook")

    embed = discord.Embed(
        title=f"🌐 {get_text(lang, 'webhook_settings')}",
        description=get_text(lang, "anti_webhook_panel_desc"),
        color=BLUE
    )
    punishment = aw.get("punishment", "ban")
    status_text = f"✅ {get_text(lang, 'enabled')}" if is_on else f"❌ {get_text(lang, 'disabled')}"
    embed.add_field(name=get_text(lang, "status"), value=status_text, inline=True)
    embed.add_field(name=get_text(lang, "webhook_punishment"), value=f"**{punishment.upper()}**", inline=True)
    embed.add_field(name="Stats", value=f"🌐 {gd['stats'].get('webhooks_blocked', 0)}", inline=True)
    embed.set_footer(text=BOT_NAME)

    view = SafeView(timeout=180)

    btn_toggle = Button(
        label=f"{'❌ إطفاء' if is_on else '✅ تفعيل'} حماية الويب هوك",
        style=discord.ButtonStyle.success if not is_on else discord.ButtonStyle.danger,
        row=0
    )
    async def toggle_cb(inter):
        gd2 = db.get(inter.guild.id)
        if is_on:
            if "anti_webhook" not in gd2.get("disabled_protections", []):
                gd2["disabled_protections"].append("anti_webhook")
            gd2["anti_webhook"]["enabled"] = False
        else:
            gd2["disabled_protections"] = [p for p in gd2.get("disabled_protections", []) if p != "anti_webhook"]
            if "all" in gd2["disabled_protections"]:
                gd2["disabled_protections"].remove("all")
            gd2["anti_webhook"]["enabled"] = True
        db.mark_dirty()
        await db.save()
        icon = "✅" if not is_on else "❌"
        msg = f"{icon} {get_text(gd2.get('language', 'en'), 'anti_webhook_panel')}"
        if inter.response.is_done():
            await inter.followup.send(msg, ephemeral=True)
        else:
            await inter.response.send_message(msg, ephemeral=True)
    btn_toggle.callback = toggle_cb
    view.add_item(btn_toggle)

    # زر تغيير العقاب
    btn_punish = Button(
        label=f"⚖️ العقاب: {punishment.upper()}",
        style=discord.ButtonStyle.primary,
        row=0
    )
    async def punish_cb(inter):
        gd2 = db.get(inter.guild.id)
        current = gd2.get("anti_webhook", {}).get("punishment", "ban")
        new_punishment = "kick" if current == "ban" else "ban"
        gd2["anti_webhook"]["punishment"] = new_punishment
        db.mark_dirty()
        await db.save()
        icon = "🔨" if new_punishment == "ban" else "👢"
        msg = f"{icon} عقاب الويب هوك: **{new_punishment.upper()}**"
        if inter.response.is_done():
            await inter.followup.send(msg, ephemeral=True)
        else:
            await inter.response.send_message(msg, ephemeral=True)
    btn_punish.callback = punish_cb
    view.add_item(btn_punish)

    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


# ---------- قائمة الحماية (أونر فقط) ----------

async def show_protection_menu(interaction: discord.Interaction):
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")

    # التحقق من المالك
    member = is_owner_check(interaction, gd)
    if not member:
        if interaction.response.is_done():
            await interaction.followup.send(get_text(lang, "owner_only"), ephemeral=True)
        else:
            await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    all_protections = [
        ("anti_nuke", "🛡️", get_text(lang, "anti_nuke")),
        ("name_guard", "📝", get_text(lang, "name_guard")),
        ("admin_guard", "👑", get_text(lang, "admin_guard")),
        ("role_guard", "🏷️", get_text(lang, "role_guard")),
        ("bot_guard", "🤖", get_text(lang, "bot_guard")),
        ("anti_perm_guard", "🔐", get_text(lang, "anti_perm_guard")),
        ("anti_server_name_guard", "🔤", get_text(lang, "server_name_guard")),
        ("anti_alt", "👤", get_text(lang, "anti_alt")),
        ("anti_mention_spam", "📢", get_text(lang, "anti_mention_spam")),
        ("anti_message_spam", "💬", get_text(lang, "anti_message_spam")),
        ("anti_raid", "⚔️", get_text(lang, "anti_raid")),
        ("anti_link", "🔗", get_text(lang, "anti_link")),
        ("anti_webhook", "🌐", get_text(lang, "anti_webhook")),
        ("anti_caps", "🔠", get_text(lang, "anti_caps")),
        ("anti_zalgo", "🌀", get_text(lang, "anti_zalgo")),
        ("anti_emoji_spam", "😀", get_text(lang, "anti_emoji_spam")),
        ("anti_file_spam", "📎", get_text(lang, "anti_file_spam")),
        ("anti_mass_mention", "📢", get_text(lang, "anti_mass_mention")),
    ]

    value_lines = []
    for ptype, icon, pname in all_protections:
        status = "✅ مفعّل" if is_protection_enabled(gd, ptype) else "❌ معطّل"
        value_lines.append(f"  {icon} **{pname}**: {status}")

    embed = discord.Embed(
        title="🛡️ تحكم بالحماية",
        description="اختر حماية من القائمة لتشغيلها أو إطفائها\nأو استخدم الأزرار السريعة أدناه",
        color=BLUE
    )
    embed.add_field(name="أنظمة الحماية", value="\n".join(value_lines), inline=False)
    embed.set_footer(text="صاحب السيرفر فقط")

    view = SafeView(timeout=120)

    # قائمة منسدلة لاختيار حماية معينة
    prot_select = Select(
        placeholder="اختر حماية لتشغيلها/إطفائها...",
        options=[
            discord.SelectOption(
                label=f"{'✅ ' if is_protection_enabled(gd, pt) else '❌ '}{pn}",
                value=pt,
                description=f"اضغط لتشغيل أو إطفاء"
            )
            for pt, icon, pn in all_protections
        ]
    )

    async def prot_select_cb(inter):
        chosen = prot_select.values[0]
        disabled = gd.get("disabled_protections", [])
        if chosen in disabled:
            disabled.remove(chosen)
            if "all" in disabled:
                disabled.remove("all")
            msg = f"✅ تم تفعيل **{chosen}**"
        else:
            disabled.append(chosen)
            msg = f"❌ تم إطفاء **{chosen}**"
        gd["disabled_protections"] = disabled

        # Bug Fix: Sync individual 'enabled' field for protections with own config
        if chosen in gd and isinstance(gd[chosen], dict) and "enabled" in gd[chosen]:
            is_enabling = chosen not in disabled
            gd[chosen]["enabled"] = is_enabling

        db.mark_dirty()
        await db.save()
        await inter.response.send_message(msg, ephemeral=True)

    prot_select.callback = prot_select_cb
    view.add_item(prot_select)

    # أزرار سريعة
    row1 = SafeView(timeout=120)

    btn_enable_all = Button(label="✅ تفعيل الكل", style=discord.ButtonStyle.success)
    async def enable_all_cb(inter):
        gd["disabled_protections"] = []
        db.mark_dirty()
        await db.save()
        await inter.response.send_message("✅ تم تفعيل جميع أنظمة الحماية", ephemeral=True)
    btn_enable_all.callback = enable_all_cb
    row1.add_item(btn_enable_all)

    btn_disable_all = Button(label="❌ إطفاء الكل", style=discord.ButtonStyle.danger)
    async def disable_all_cb(inter):
        gd["disabled_protections"] = ["all"]
        db.mark_dirty()
        await db.save()
        await inter.response.send_message("❌ تم إطفاء جميع أنظمة الحماية", ephemeral=True)
    btn_disable_all.callback = disable_all_cb
    row1.add_item(btn_disable_all)

    # دمج الأزرار مع القائمة (Discord يسمح بـ 5 عناصر max في View)
    # لذا نضيف الأزرار المهمة فقط
    btn_limits = Button(label="⚙️ حدود النيوك", style=discord.ButtonStyle.primary)
    async def limits_cb(inter):
        await show_limit_settings(inter)
    btn_limits.callback = limits_cb
    row1.add_item(btn_limits)

    btn_punish = Button(label="⚖️ العقاب", style=discord.ButtonStyle.primary)
    async def punish_cb(inter):
        await show_punishment_settings(inter)
    btn_punish.callback = punish_cb
    row1.add_item(btn_punish)

    # نجمع القائمة المنسدلة + الأزرار في رسالتين مرتبطتين
    # view فيه القائمة المنسدلة + زر
    btn_spam = Button(label="🚫 السبام", style=discord.ButtonStyle.secondary)
    async def spam_cb(inter):
        await show_spam_settings(inter)
    btn_spam.callback = spam_cb
    view.add_item(btn_spam)

    # نرسل view مع القائمة + زر السبام، ثم الأزرار الباقية في رسالة أخرى
    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
        await interaction.followup.send(view=row1, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        await interaction.followup.send(view=row1, ephemeral=True)


async def show_limit_settings(interaction: discord.Interaction):
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    an = gd.get("anti_nuke", {})

    embed = discord.Embed(title=get_text(lang, "limit_settings"), color=BLUE)
    embed.add_field(name=get_text(lang, "channel_create_limit"), value=str(an.get("channel_create_limit", 3)))
    embed.add_field(name=get_text(lang, "channel_delete_limit"), value=str(an.get("channel_delete_limit", 2)))
    embed.add_field(name=get_text(lang, "role_create_limit"), value=str(an.get("role_create_limit", 3)))
    embed.add_field(name=get_text(lang, "role_delete_limit"), value=str(an.get("role_delete_limit", 2)))
    embed.add_field(name="Name Change Action", value=str(an.get("name_change_action", "revert")))
    embed.add_field(name="Channel Delete Action", value=str(an.get("channel_delete_action", "punish_restore")))
    embed.add_field(name="Channel Create Action", value=str(an.get("channel_create_action", "punish_delete")))
    embed.add_field(name="Role Delete Action", value=str(an.get("role_delete_action", "punish_restore")))
    embed.add_field(name="Role Create Action", value=str(an.get("role_create_action", "punish_delete")))
    embed.add_field(name="Restore Deleted Channels", value="✅" if an.get("restore_deleted_channels", True) else "❌")
    embed.add_field(name="Restore Deleted Roles", value="✅" if an.get("restore_deleted_roles", True) else "❌")
    embed.add_field(name="Restore Deleted Categories", value="✅" if an.get("restore_deleted_categories", True) else "❌")
    embed.add_field(name="Delete Created Channels", value="✅" if an.get("delete_created_channels", True) else "❌")
    embed.add_field(name="Delete Created Roles", value="✅" if an.get("delete_created_roles", True) else "❌")
    embed.add_field(name="Delete Created Categories", value="✅" if an.get("delete_created_categories", True) else "❌")

    view = SafeView(timeout=120)

    select = Select(
        placeholder="Select limit or action to change",
        options=[
            discord.SelectOption(label=f"Channel Create: {an.get('channel_create_limit', 3)}", value="channel_create"),
            discord.SelectOption(label=f"Channel Delete: {an.get('channel_delete_limit', 2)}", value="channel_delete"),
            discord.SelectOption(label=f"Role Create: {an.get('role_create_limit', 3)}", value="role_create"),
            discord.SelectOption(label=f"Role Delete: {an.get('role_delete_limit', 2)}", value="role_delete"),
            discord.SelectOption(label=f"Name Change Action: {an.get('name_change_action', 'revert')}", value="name_change_action"),
            discord.SelectOption(label=f"Ch Delete Action: {an.get('channel_delete_action', 'punish_restore')}", value="channel_delete_action"),
            discord.SelectOption(label=f"Ch Create Action: {an.get('channel_create_action', 'punish_delete')}", value="channel_create_action"),
            discord.SelectOption(label=f"Role Delete Action: {an.get('role_delete_action', 'punish_restore')}", value="role_delete_action"),
            discord.SelectOption(label=f"Role Create Action: {an.get('role_create_action', 'punish_delete')}", value="role_create_action"),
            discord.SelectOption(label=f"Toggle Restore Channels: {'✅' if an.get('restore_deleted_channels', True) else '❌'}", value="toggle_restore_channels"),
            discord.SelectOption(label=f"Toggle Restore Roles: {'✅' if an.get('restore_deleted_roles', True) else '❌'}", value="toggle_restore_roles"),
            discord.SelectOption(label=f"Toggle Restore Categories: {'✅' if an.get('restore_deleted_categories', True) else '❌'}", value="toggle_restore_categories"),
            discord.SelectOption(label=f"Toggle Delete Created Ch: {'✅' if an.get('delete_created_channels', True) else '❌'}", value="toggle_delete_created_channels"),
            discord.SelectOption(label=f"Toggle Delete Created Roles: {'✅' if an.get('delete_created_roles', True) else '❌'}", value="toggle_delete_created_roles"),
            discord.SelectOption(label=f"Toggle Delete Created Cat: {'✅' if an.get('delete_created_categories', True) else '❌'}", value="toggle_delete_created_categories"),
        ]
    )

    async def sel_cb(inter):
        selected = select.values[0]

        # Handle toggle settings
        if selected.startswith("toggle_"):
            key = selected.replace("toggle_", "")
            gd["anti_nuke"][key] = not gd["anti_nuke"].get(key, True)
            db.mark_dirty()
            await db.save()
            status = "✅ ON" if gd["anti_nuke"][key] else "❌ OFF"
            await inter.response.send_message(f"✅ {key} set to {status}", ephemeral=True)
            return

        # Handle action settings (show sub-select dropdown)
        action_options = {
            "name_change_action": ["revert", "ban", "strip_roles", "ban_strip_roles"],
            "channel_delete_action": ["punish", "restore", "punish_restore"],
            "channel_create_action": ["punish", "punish_delete"],
            "role_delete_action": ["punish", "restore", "punish_restore"],
            "role_create_action": ["punish", "punish_delete"],
        }

        if selected in action_options:
            sub_view = SafeView(timeout=60)
            sub_select = Select(
                placeholder=f"Select {selected}",
                options=[
                    discord.SelectOption(label=opt, value=opt)
                    for opt in action_options[selected]
                ]
            )
            async def sub_sel_cb(inter2):
                chosen = sub_select.values[0]
                gd["anti_nuke"][selected] = chosen
                db.mark_dirty()
                await db.save()
                await inter2.response.send_message(f"✅ {selected} set to **{chosen}**", ephemeral=True)
            sub_select.callback = sub_sel_cb
            sub_view.add_item(sub_select)
            await inter.response.send_message(f"Choose **{selected}**:", view=sub_view, ephemeral=True)
            return

        # Handle numeric limit settings
        modal = Modal(title="Set Limit")
        input_field = TextInput(label=f"New limit for {selected}", style=discord.TextStyle.short,
                                placeholder="Enter number (1-20)", min_length=1, max_length=2)
        modal.add_item(input_field)

        async def on_submit(inter2):
            try:
                val = int(input_field.value)
                val = max(1, min(20, val))
                gd["anti_nuke"][f"{selected}_limit"] = val
                db.mark_dirty()
                await db.save()
                await inter2.response.send_message(f"✅ {selected}_limit set to {val}", ephemeral=True)
            except ValueError:
                await inter2.response.send_message("❌ Invalid number", ephemeral=True)

        modal.on_submit = on_submit
        await inter.response.send_modal(modal)

    select.callback = sel_cb
    view.add_item(select)

    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)




async def show_punishment_settings(interaction: discord.Interaction):
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    current = gd.get("anti_nuke", {}).get("punishment", "ban")

    embed = discord.Embed(title=get_text(lang, "punishment_settings"),
                         description=f"Current: **{current.upper()}**", color=BLUE)

    view = SafeView(timeout=120)

    btn_ban = Button(label="🔨 Set to Ban", style=discord.ButtonStyle.danger if current != "ban" else discord.ButtonStyle.success)
    async def ban_cb(inter):
        gd["anti_nuke"]["punishment"] = "ban"
        db.mark_dirty()
        await db.save()
        await inter.response.send_message("✅ Punishment set to **BAN**", ephemeral=True)
    btn_ban.callback = ban_cb
    view.add_item(btn_ban)

    btn_kick = Button(label="👢 Set to Kick", style=discord.ButtonStyle.danger if current != "kick" else discord.ButtonStyle.success)
    async def kick_cb(inter):
        gd["anti_nuke"]["punishment"] = "kick"
        db.mark_dirty()
        await db.save()
        await inter.response.send_message("✅ Punishment set to **KICK**", ephemeral=True)
    btn_kick.callback = kick_cb
    view.add_item(btn_kick)

    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


async def show_spam_settings(interaction: discord.Interaction):
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    ams = gd.get("anti_mention_spam", {})
    ams_msg = gd.get("anti_message_spam", {})

    embed = discord.Embed(title="🛡️ Anti-Spam Settings", color=BLUE)
    embed.add_field(
        name="📢 Anti-Mention Spam",
        value=f"Status: {'✅' if ams.get('enabled', True) else '❌'}\n"
              f"Limit: {ams.get('limit', 5)} mentions\n"
              f"Window: {ams.get('time_window', 10)}s\n"
              f"Timeout: {ams.get('timeout_duration', 10)} min\n"
              f"Remove roles: {'Yes' if ams.get('remove_roles', False) else 'No'}",
        inline=False
    )
    embed.add_field(
        name="💬 Anti-Message Spam",
        value=f"Status: {'✅' if ams_msg.get('enabled', True) else '❌'}\n"
              f"Limit: {ams_msg.get('limit', 5)} messages\n"
              f"Window: {ams_msg.get('time_window', 5)}s\n"
              f"Timeout: {ams_msg.get('timeout_duration', 10)} min",
        inline=False
    )

    view = SafeView(timeout=120)

    select = Select(
        placeholder="Select setting to change",
        options=[
            discord.SelectOption(label=f"Mention Limit: {ams.get('limit', 5)}", value="mention_limit"),
            discord.SelectOption(label=f"Message Limit: {ams_msg.get('limit', 5)}", value="message_limit"),
            discord.SelectOption(label=f"Mention Timeout: {ams.get('timeout_duration', 10)}min", value="mention_timeout"),
            discord.SelectOption(label=f"Message Timeout: {ams_msg.get('timeout_duration', 10)}min", value="message_timeout"),
            discord.SelectOption(label=f"Toggle Mention Remove Roles", value="toggle_remove_roles"),
            discord.SelectOption(label=f"Toggle Anti-Mention Spam", value="toggle_mention_spam"),
            discord.SelectOption(label=f"Toggle Anti-Message Spam", value="toggle_message_spam"),
        ]
    )

    async def sel_cb(inter):
        val = select.values[0]
        if val == "toggle_mention_spam":
            gd["anti_mention_spam"]["enabled"] = not gd["anti_mention_spam"].get("enabled", True)
        elif val == "toggle_message_spam":
            gd["anti_message_spam"]["enabled"] = not gd["anti_message_spam"].get("enabled", True)
        elif val == "toggle_remove_roles":
            gd["anti_mention_spam"]["remove_roles"] = not gd["anti_mention_spam"].get("remove_roles", False)
        else:
            modal = Modal(title="Set Value")
            input_field = TextInput(label="New value", style=discord.TextStyle.short,
                                    placeholder="Enter number (1-100)", min_length=1, max_length=3)
            modal.add_item(input_field)

            async def on_submit(inter2):
                try:
                    num = int(input_field.value)
                    num = max(1, min(100, num))
                    if val == "mention_limit":
                        gd["anti_mention_spam"]["limit"] = num
                    elif val == "message_limit":
                        gd["anti_message_spam"]["limit"] = num
                    elif val == "mention_timeout":
                        gd["anti_mention_spam"]["timeout_duration"] = num
                    elif val == "message_timeout":
                        gd["anti_message_spam"]["timeout_duration"] = num
                    db.mark_dirty()
                    await db.save()
                    await inter2.response.send_message(get_text(lang, "value_set") + f": {num}", ephemeral=True)
                except ValueError:
                    await inter2.response.send_message("❌ Invalid number", ephemeral=True)

            modal.on_submit = on_submit
            await inter.response.send_modal(modal)
            return

        db.mark_dirty()
        await db.save()
        await inter.response.send_message(get_text(lang, "done"), ephemeral=True)

    select.callback = sel_cb
    view.add_item(select)

    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


async def show_alt_settings(interaction: discord.Interaction):
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    aa = gd.get("anti_alt", {})
    enabled = aa.get("enabled", False)
    min_age = aa.get("min_account_age", 3)
    action = aa.get("action", "kick")

    embed = discord.Embed(
        title="👤 Anti-Alt Account Settings",
        description=f"Status: {'✅ Enabled' if enabled else '❌ Disabled'}\n"
                    f"Min Account Age: **{min_age} days**\n"
                    f"Action: **{action.upper()}**",
        color=BLUE
    )

    view = SafeView(timeout=120)

    btn_toggle = Button(label="Toggle Anti-Alt", style=discord.ButtonStyle.success if not enabled else discord.ButtonStyle.danger)
    async def toggle_cb(inter):
        gd["anti_alt"]["enabled"] = not enabled
        db.mark_dirty()
        await db.save()
        await inter.response.send_message(get_text(lang, "done"), ephemeral=True)
    btn_toggle.callback = toggle_cb
    view.add_item(btn_toggle)

    select = Select(
        placeholder="Change setting",
        options=[
            discord.SelectOption(label=f"Min Age: {min_age} days", value="age"),
            discord.SelectOption(label=f"Action: {action}", value="action"),
        ]
    )

    async def sel_cb(inter):
        val = select.values[0]
        if val == "age":
            modal = Modal(title="Set Min Account Age (days)")
            input_field = TextInput(label="Minimum days", style=discord.TextStyle.short, placeholder="1-365", min_length=1, max_length=3)
            modal.add_item(input_field)

            async def on_submit(inter2):
                try:
                    num = int(input_field.value)
                    gd["anti_alt"]["min_account_age"] = max(1, min(365, num))
                    db.mark_dirty()
                    await db.save()
                    await inter2.response.send_message(get_text(lang, "value_set") + f": {num} days", ephemeral=True)
                except ValueError:
                    await inter2.response.send_message("❌ Invalid number", ephemeral=True)

            modal.on_submit = on_submit
            await inter.response.send_modal(modal)
        elif val == "action":
            modal = Modal(title="Set Action")
            input_field = TextInput(label="kick or ban", style=discord.TextStyle.short, placeholder="kick / ban")
            modal.add_item(input_field)

            async def on_submit(inter2):
                action_val = input_field.value.strip().lower()
                if action_val in ("kick", "ban"):
                    gd["anti_alt"]["action"] = action_val
                    db.mark_dirty()
                    await db.save()
                    await inter2.response.send_message(get_text(lang, "value_set") + f": {action_val}", ephemeral=True)
                else:
                    await inter2.response.send_message("❌ Must be 'kick' or 'ban'", ephemeral=True)

            modal.on_submit = on_submit
            await inter.response.send_modal(modal)

    select.callback = sel_cb
    view.add_item(select)

    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


async def show_raid_settings(interaction: discord.Interaction):
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    ar = gd.get("anti_raid", {})
    enabled = is_protection_enabled(gd, "anti_raid")
    join_limit = ar.get("join_limit", 5)
    time_window = ar.get("time_window", 10)
    lockdown_duration = ar.get("lockdown_duration", 60)

    embed = discord.Embed(
        title=f"⚔️ {get_text(lang, 'raid_protection')}",
        description=f"Status: {'✅ Enabled' if enabled else '❌ Disabled'}\n"
                    f"Join Limit: **{join_limit}** members in **{time_window}s**\n"
                    f"Lockdown Duration: **{lockdown_duration}s**\n"
                    f"Current Lockdown: {'🔒 ACTIVE' if gd.get('lockdown_active') else '✅ None'}",
        color=BLUE
    )

    view = SafeView(timeout=120)

    # زر تفعيل/إطفاء
    btn_toggle = Button(label="Toggle Anti-Raid", style=discord.ButtonStyle.success if not enabled else discord.ButtonStyle.danger)
    async def toggle_cb(inter):
        if enabled:
            if "anti_raid" not in gd.get("disabled_protections", []):
                gd["disabled_protections"].append("anti_raid")
        else:
            gd["disabled_protections"] = [p for p in gd.get("disabled_protections", []) if p != "anti_raid"]
            if "all" in gd["disabled_protections"]:
                gd["disabled_protections"].remove("all")
        db.mark_dirty()
        await db.save()
        await inter.response.send_message(get_text(lang, "done"), ephemeral=True)
    btn_toggle.callback = toggle_cb
    view.add_item(btn_toggle)

    # زر إلغاء الإغلاق
    if gd.get("lockdown_active"):
        btn_unlock = Button(label="🔓 End Lockdown", style=discord.ButtonStyle.success)
        async def unlock_cb(inter):
            await anti_raid.deactivate_lockdown(interaction.guild, gd)
            await db.save()
            await inter.response.send_message("✅ Lockdown ended", ephemeral=True)
        btn_unlock.callback = unlock_cb
        view.add_item(btn_unlock)

    # إعدادات
    select = Select(
        placeholder="Change setting",
        options=[
            discord.SelectOption(label=f"Join Limit: {join_limit}", value="join_limit"),
            discord.SelectOption(label=f"Time Window: {time_window}s", value="time_window"),
            discord.SelectOption(label=f"Lockdown Duration: {lockdown_duration}s", value="duration"),
        ]
    )

    async def sel_cb(inter):
        val = select.values[0]
        modal = Modal(title="Set Value")
        input_field = TextInput(label="New value", style=discord.TextStyle.short, placeholder="Enter number", min_length=1, max_length=4)
        modal.add_item(input_field)

        async def on_submit(inter2):
            try:
                num = int(input_field.value)
                num = max(1, min(3600, num))
                if val == "join_limit":
                    gd["anti_raid"]["join_limit"] = max(1, min(50, num))
                elif val == "time_window":
                    gd["anti_raid"]["time_window"] = num
                elif val == "duration":
                    gd["anti_raid"]["lockdown_duration"] = num
                db.mark_dirty()
                await db.save()
                await inter2.response.send_message(get_text(lang, "value_set") + f": {num}", ephemeral=True)
            except ValueError:
                await inter2.response.send_message("❌ Invalid number", ephemeral=True)

        modal.on_submit = on_submit
        await inter.response.send_modal(modal)

    select.callback = sel_cb
    view.add_item(select)

    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


async def show_link_settings(interaction: discord.Interaction):
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    al = gd.get("anti_link", {})
    enabled = is_protection_enabled(gd, "anti_link")
    block_invites = al.get("block_discord_invites", True)
    action = al.get("action", "delete")

    embed = discord.Embed(
        title=f"🔗 {get_text(lang, 'link_protection')}",
        description=f"Status: {'✅ Enabled' if enabled else '❌ Disabled'}\n"
                    f"Block Discord Invites: {'✅' if block_invites else '❌'}\n"
                    f"Action: **{action}**\n\n"
                    f"⚠️ Only blocks non-whitelisted users",
        color=BLUE
    )

    view = SafeView(timeout=120)

    btn_toggle = Button(label="Toggle Anti-Link", style=discord.ButtonStyle.success if not enabled else discord.ButtonStyle.danger)
    async def toggle_cb(inter):
        if enabled:
            if "anti_link" not in gd.get("disabled_protections", []):
                gd["disabled_protections"].append("anti_link")
        else:
            gd["disabled_protections"] = [p for p in gd.get("disabled_protections", []) if p != "anti_link"]
            if "all" in gd["disabled_protections"]:
                gd["disabled_protections"].remove("all")
        db.mark_dirty()
        await db.save()
        await inter.response.send_message(get_text(lang, "done"), ephemeral=True)
    btn_toggle.callback = toggle_cb
    view.add_item(btn_toggle)

    select = Select(
        placeholder="Change setting",
        options=[
            discord.SelectOption(label=f"Block Invites: {'Yes' if block_invites else 'No'}", value="toggle_invites"),
            discord.SelectOption(label=f"Action: {action}", value="action"),
        ]
    )

    async def sel_cb(inter):
        val = select.values[0]
        if val == "toggle_invites":
            gd["anti_link"]["block_discord_invites"] = not block_invites
        elif val == "action":
            gd["anti_link"]["action"] = "warn" if action == "delete" else "delete"
        db.mark_dirty()
        await db.save()
        await inter.response.send_message(get_text(lang, "done"), ephemeral=True)

    select.callback = sel_cb
    view.add_item(select)

    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


# ---------- أوامر الحماية (Slash Commands) ----------

PROTECTION_TYPES = [
    "anti_nuke", "name_guard", "admin_guard", "role_guard", "bot_guard",
    "anti_alt", "anti_mention_spam", "anti_message_spam",
    "anti_raid", "anti_link", "anti_webhook",
    "anti_caps", "anti_zalgo", "anti_emoji_spam", "anti_file_spam", "anti_mass_mention"
]

@bot.tree.command(name="protect", description="Toggle a specific protection on/off")
@app_commands.describe(protection="The protection type to toggle")
@app_commands.choices(
    protection=[
        app_commands.Choice(name="🛡️ Anti-Nuke", value="anti_nuke"),
        app_commands.Choice(name="📝 Name Guard", value="name_guard"),
        app_commands.Choice(name="👑 Admin Guard", value="admin_guard"),
        app_commands.Choice(name="🏷️ Role Guard", value="role_guard"),
        app_commands.Choice(name="🤖 Bot Guard", value="bot_guard"),
        app_commands.Choice(name="👤 Anti-Alt", value="anti_alt"),
        app_commands.Choice(name="📢 Anti-Mention Spam", value="anti_mention_spam"),
        app_commands.Choice(name="💬 Anti-Message Spam", value="anti_message_spam"),
        app_commands.Choice(name="⚔️ Anti-Raid", value="anti_raid"),
        app_commands.Choice(name="🔗 Anti-Link", value="anti_link"),
        app_commands.Choice(name="🌐 Anti-Webhook", value="anti_webhook"),
        app_commands.Choice(name="🔠 Anti-Caps", value="anti_caps"),
        app_commands.Choice(name="🌀 Anti-Zalgo", value="anti_zalgo"),
        app_commands.Choice(name="😀 Anti-Emoji Spam", value="anti_emoji_spam"),
        app_commands.Choice(name="📎 Anti-File Spam", value="anti_file_spam"),
        app_commands.Choice(name="📢 Anti-Mass Mention", value="anti_mass_mention"),
    ]
)
async def protect_cmd(interaction: discord.Interaction, protection: str):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    if protection not in PROTECTION_TYPES:
        available = ", ".join(PROTECTION_TYPES)
        await interaction.response.send_message(f"❌ Available: {available}", ephemeral=True)
        return

    disabled = gd.get("disabled_protections", [])

    if protection in disabled:
        if "all" in disabled:
            disabled.remove("all")
        disabled.remove(protection)
        msg = get_text(lang, "protection_enabled")
    else:
        disabled.append(protection)
        msg = get_text(lang, "protection_disabled")

    gd["disabled_protections"] = disabled

    # Bug Fix: Sync individual 'enabled' field for protections that have their own config
    # Without this, protections like anti_caps (enabled: False by default) can NEVER be
    # enabled via /protect because is_protection_enabled checks BOTH disabled_protections
    # AND the individual enabled field.
    if protection in gd and isinstance(gd[protection], dict) and "enabled" in gd[protection]:
        is_enabling = protection not in disabled
        gd[protection]["enabled"] = is_enabling

    db.mark_dirty()
    await db.save()

    await interaction.response.send_message(f"{msg}: **{get_text(lang, protection)}**", ephemeral=True)


# ---------- القائمة البيضاء ----------

async def show_whitelist_menu(interaction: discord.Interaction):
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")

    embed = discord.Embed(title=get_text(lang, "whitelist_title"), color=BLUE)

    members = gd.get("whitelist", [])
    member_names = []
    for uid in members[:10]:
        member = interaction.guild.get_member(uid)
        if member:
            member_names.append(f"• {member.mention}")
        else:
            member_names.append(f"• `{uid}` (not found)")
    embed.add_field(
        name=f"👥 {get_text(lang, 'whitelist_members')} ({len(members)})",
        value="\n".join(member_names) if member_names else "None",
        inline=False
    )

    bots = gd.get("bot_whitelist", [])
    bot_names = []
    for bid in bots[:10]:
        bot_member = interaction.guild.get_member(bid)
        if bot_member:
            bot_names.append(f"• {bot_member.mention}")
        else:
            bot_names.append(f"• `{bid}` (not found)")
    embed.add_field(
        name=f"🤖 {get_text(lang, 'whitelist_bots')} ({len(bots)})",
        value="\n".join(bot_names) if bot_names else "None",
        inline=False
    )

    roles = gd.get("role_whitelist", [])
    role_names = []
    for rid in roles[:10]:
        role = interaction.guild.get_role(rid)
        if role:
            role_names.append(f"• {role.mention}")
        else:
            role_names.append(f"• `{rid}` (not found)")
    embed.add_field(
        name=f"🏷️ {get_text(lang, 'whitelist_roles')} ({len(roles)})",
        value="\n".join(role_names) if role_names else "None",
        inline=False
    )

    view = SafeView(timeout=120)

    select = Select(
        placeholder="Select action",
        options=[
            discord.SelectOption(label="➕ Add Member", value="add_member"),
            discord.SelectOption(label="➕ Add Bot", value="add_bot"),
            discord.SelectOption(label="➕ Add Role", value="add_role"),
            discord.SelectOption(label="🗑️ Remove Member", value="remove_member"),
            discord.SelectOption(label="🗑️ Remove Bot", value="remove_bot"),
            discord.SelectOption(label="🗑️ Remove Role", value="remove_role"),
        ]
    )

    async def sel_cb(inter):
        action = select.values[0]

        if action == "add_member":
            modal = Modal(title="Add Member to Whitelist")
            input_field = TextInput(label="User ID", style=discord.TextStyle.short, placeholder="Enter user ID")
            modal.add_item(input_field)

            async def on_submit(inter2):
                try:
                    uid = int(input_field.value.strip())
                    if uid in gd["whitelist"]:
                        await inter2.response.send_message("❌ Already in whitelist", ephemeral=True)
                        return

                    # تحذير خطير قبل الإضافة
                    warn_embed = discord.Embed(
                        title="⚠️ تحذير! - القائمة البيضاء",
                        description=(
                            f"**العضو:** `{uid}`\n\n"
                            f"🔴 **تحذير مهم:** عند إضافة عضو للقائمة البيضاء، **لن يتم تطبيق أي حماية عليه!**\n"
                            f"سيستطيع:\n"
                            f"- ❌ إنشاء/حذف قنوات ورتب بدون عقاب\n"
                            f"- ❌ إضافة بوتات دون حجب\n"
                            f"- ❌ إنشاء ويب هوك دون حذف\n"
                            f"- ❌ فك باند أي شخص دون معاقبة\n"
                            f"- ❌ تغيير أسماء القنوات دون استرجاع\n"
                            f"- ❌ سبام و منشن و رابط بدون حماية\n\n"
                            f"⚠️ **تأكد أنك تثق بهذا العضو تماماً قبل الإضافة!**"
                        ),
                        color=RED
                    )

                    warn_view = SafeView(timeout=60)

                    btn_yes = Button(label="✅ نعم، أضفه", style=discord.ButtonStyle.danger)
                    async def yes_add(inter3):
                        if uid not in gd["whitelist"]:
                            gd["whitelist"].append(uid)
                            db.mark_dirty()
                            await db.save()
                        await inter3.response.send_message(f"✅ تم إضافة `{uid}` للقائمة البيضاء", ephemeral=True)
                        await log_system.send_log(
                            inter3.guild, gd, "admin_given",
                            "⚠️ عضو جديد في القائمة البيضاء",
                            f"تم إضافة `{uid}` للقائمة البيضاء بواسطة {inter3.user.mention}",
                            ORANGE, user=inter3.user
                        )
                    btn_yes.callback = yes_add
                    warn_view.add_item(btn_yes)

                    btn_no = Button(label="❌ إلغاء", style=discord.ButtonStyle.secondary)
                    async def no_add(inter3):
                        await inter3.response.send_message("❌ تم الإلغاء", ephemeral=True)
                    btn_no.callback = no_add
                    warn_view.add_item(btn_no)

                    if inter2.response.is_done():
                        await inter2.followup.send(embed=warn_embed, view=warn_view, ephemeral=True)
                    else:
                        await inter2.response.send_message(embed=warn_embed, view=warn_view, ephemeral=True)
                except ValueError:
                    await inter2.response.send_message("❌ Invalid ID", ephemeral=True)

            modal.on_submit = on_submit
            await inter.response.send_modal(modal)

        elif action == "add_bot":
            modal = Modal(title="Add Bot to Whitelist")
            input_field = TextInput(label="Bot ID", style=discord.TextStyle.short, placeholder="Enter bot ID")
            modal.add_item(input_field)

            async def on_submit(inter2):
                try:
                    bid = int(input_field.value.strip())
                    if bid in gd["bot_whitelist"]:
                        await inter2.response.send_message("❌ Already in whitelist", ephemeral=True)
                        return

                    warn_embed = discord.Embed(
                        title="⚠️ تحذير! - وايت ليست بوت",
                        description=(
                            f"**البوت:** `{bid}`\n\n"
                            f"🔴 **تحذير:** البوت في القائمة البيضاء سيتجاوز جميع الحمايات!\n"
                            f"سيستطيع إنشاء ويب هوك وقنوات ورتب دون حذف."
                        ),
                        color=RED
                    )
                    warn_view = SafeView(timeout=60)
                    btn_yes = Button(label="✅ نعم، أضفه", style=discord.ButtonStyle.danger)
                    async def yes_bot(inter3):
                        if bid not in gd["bot_whitelist"]:
                            gd["bot_whitelist"].append(bid)
                            db.mark_dirty()
                            await db.save()
                        await inter3.response.send_message(f"✅ تم إضافة البوت `{bid}` للقائمة البيضاء", ephemeral=True)
                    btn_yes.callback = yes_bot
                    warn_view.add_item(btn_yes)
                    btn_no = Button(label="❌ إلغاء", style=discord.ButtonStyle.secondary)
                    async def no_bot(inter3):
                        await inter3.response.send_message("❌ تم الإلغاء", ephemeral=True)
                    btn_no.callback = no_bot
                    warn_view.add_item(btn_no)

                    if inter2.response.is_done():
                        await inter2.followup.send(embed=warn_embed, view=warn_view, ephemeral=True)
                    else:
                        await inter2.response.send_message(embed=warn_embed, view=warn_view, ephemeral=True)
                except ValueError:
                    await inter2.response.send_message("❌ Invalid ID", ephemeral=True)

            modal.on_submit = on_submit
            await inter.response.send_modal(modal)

        elif action == "add_role":
            modal = Modal(title="Add Role to Whitelist")
            input_field = TextInput(label="Role ID", style=discord.TextStyle.short, placeholder="Enter role ID")
            modal.add_item(input_field)

            async def on_submit(inter2):
                try:
                    rid = int(input_field.value.strip())
                    if rid in gd["role_whitelist"]:
                        await inter2.response.send_message("❌ Already in whitelist", ephemeral=True)
                        return

                    warn_embed = discord.Embed(
                        title="⚠️ تحذير! - وايت ليست رتبة",
                        description=(
                            f"**الرتبة:** `{rid}`\n\n"
                            f"🔴 **تحذير خطير:** **جميع** الأعضاء الذين يحملون هذه الرتبة سيتجاوزون كل الحمايات!\n"
                            f"سيستطيعون إنشاء/حذف قنوات ورتب، إضافة بوتات، إنشاء ويب هوك، فك باند، تغيير الأسماء - كل شيء بدون عقاب!\n\n"
                            f"⚠️ **تأكد أن الرتبة آمنة وموثوقة قبل الإضافة!**"
                        ),
                        color=RED
                    )
                    warn_view = SafeView(timeout=60)
                    btn_yes = Button(label="✅ نعم، أضفها", style=discord.ButtonStyle.danger)
                    async def yes_role(inter3):
                        if rid not in gd["role_whitelist"]:
                            gd["role_whitelist"].append(rid)
                            db.mark_dirty()
                            await db.save()
                        await inter3.response.send_message(f"✅ تم إضافة الرتبة `{rid}` للقائمة البيضاء", ephemeral=True)
                    btn_yes.callback = yes_role
                    warn_view.add_item(btn_yes)
                    btn_no = Button(label="❌ إلغاء", style=discord.ButtonStyle.secondary)
                    async def no_role(inter3):
                        await inter3.response.send_message("❌ تم الإلغاء", ephemeral=True)
                    btn_no.callback = no_role
                    warn_view.add_item(btn_no)

                    if inter2.response.is_done():
                        await inter2.followup.send(embed=warn_embed, view=warn_view, ephemeral=True)
                    else:
                        await inter2.response.send_message(embed=warn_embed, view=warn_view, ephemeral=True)
                except ValueError:
                    await inter2.response.send_message("❌ Invalid ID", ephemeral=True)

            modal.on_submit = on_submit
            await inter.response.send_modal(modal)

        elif action == "remove_member":
            modal = Modal(title="Remove Member from Whitelist")
            input_field = TextInput(label="User ID", style=discord.TextStyle.short, placeholder="Enter user ID")
            modal.add_item(input_field)

            async def on_submit(inter2):
                try:
                    uid = int(input_field.value.strip())
                    if uid in gd["whitelist"]:
                        gd["whitelist"].remove(uid)
                        db.mark_dirty()
                        await db.save()
                        await inter2.response.send_message(get_text(lang, "member_removed"), ephemeral=True)
                    else:
                        await inter2.response.send_message(get_text(lang, "not_in_list"), ephemeral=True)
                except ValueError:
                    await inter2.response.send_message("❌ Invalid ID", ephemeral=True)

            modal.on_submit = on_submit
            await inter.response.send_modal(modal)

        elif action == "remove_bot":
            modal = Modal(title="Remove Bot from Whitelist")
            input_field = TextInput(label="Bot ID", style=discord.TextStyle.short, placeholder="Enter bot ID")
            modal.add_item(input_field)

            async def on_submit(inter2):
                try:
                    bid = int(input_field.value.strip())
                    if bid in gd["bot_whitelist"]:
                        gd["bot_whitelist"].remove(bid)
                        db.mark_dirty()
                        await db.save()
                        await inter2.response.send_message(get_text(lang, "bot_removed"), ephemeral=True)
                    else:
                        await inter2.response.send_message(get_text(lang, "not_in_list"), ephemeral=True)
                except ValueError:
                    await inter2.response.send_message("❌ Invalid ID", ephemeral=True)

            modal.on_submit = on_submit
            await inter.response.send_modal(modal)

        elif action == "remove_role":
            modal = Modal(title="Remove Role from Whitelist")
            input_field = TextInput(label="Role ID", style=discord.TextStyle.short, placeholder="Enter role ID")
            modal.add_item(input_field)

            async def on_submit(inter2):
                try:
                    rid = int(input_field.value.strip())
                    if rid in gd["role_whitelist"]:
                        gd["role_whitelist"].remove(rid)
                        db.mark_dirty()
                        await db.save()
                        await inter2.response.send_message(get_text(lang, "role_removed"), ephemeral=True)
                    else:
                        await inter2.response.send_message(get_text(lang, "not_in_list"), ephemeral=True)
                except ValueError:
                    await inter2.response.send_message("❌ Invalid ID", ephemeral=True)

            modal.on_submit = on_submit
            await inter.response.send_modal(modal)

    select.callback = sel_cb
    view.add_item(select)

    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


@bot.tree.command(name="whitelist", description="Whitelist commands for members, bots, and roles")
@app_commands.describe(action="add or remove", target_type="member, bot, or role", target_id="The ID of the target")
async def whitelist_cmd(interaction: discord.Interaction, action: str, target_type: str, target_id: str):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    if action not in ("add", "remove"):
        await interaction.response.send_message("❌ Action must be 'add' or 'remove'", ephemeral=True)
        return

    if target_type not in ("member", "bot", "role"):
        await interaction.response.send_message("❌ Target type must be 'member', 'bot', or 'role'", ephemeral=True)
        return

    try:
        tid = int(target_id.strip())
    except ValueError:
        await interaction.response.send_message("❌ Invalid ID", ephemeral=True)
        return

    list_key = f"{target_type}_whitelist" if target_type in ("bot", "role") else "whitelist"

    if action == "add":
        if tid not in gd[list_key]:
            gd[list_key].append(tid)
            db.mark_dirty()
            await db.save()
        await interaction.response.send_message(f"✅ Added {target_type} `{tid}` to whitelist", ephemeral=True)
    else:
        if tid in gd[list_key]:
            gd[list_key].remove(tid)
            db.mark_dirty()
            await db.save()
        await interaction.response.send_message(f"✅ Removed {target_type} `{tid}` from whitelist", ephemeral=True)


# ---------- السناب شوت التلقائي والاستعادة الذكية ----------

async def auto_snapshot_guild(guild: discord.Guild) -> dict:
    """يأخذ سناب شوت تلقائي للسيرفر ويحفظه (استعادة تلقائية فقط)"""
    gd = db.get(guild.id)
    try:
        print(f"[INFO] Taking auto-snapshot for {guild.name}...")
        snapshot = await snapshot_system.create_snapshot(guild)
        snapshots = gd.get("snapshots", [])
        # نحتفظ بآخر 3 سناب شوت فقط (للاستعادة الذكية)
        snapshots.append(snapshot)
        if len(snapshots) > 3:
            snapshots = snapshots[-3:]
        gd["snapshots"] = snapshots
        gd["auto_backup"]["last_backup"] = time.time()
        db.mark_dirty()
        await db.save()
        st = snapshot.get("stats", {})
        print(f"[OK] Auto-snapshot for {guild.name}: {len(snapshot.get('categories', []))} cat, {len(snapshot.get('channels', []))} ch, {len(snapshot.get('roles', []))} roles")
        return snapshot
    except Exception as e:
        print(f"[WARN] Auto-snapshot error for {guild.name}: {e}")
        return {}


async def show_smart_restore_settings(interaction: discord.Interaction):
    """لوحة إعدادات الاستعادة الذكية - Smart Restore Settings Panel"""
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    an = gd.get("anti_nuke", {})

    snapshots = gd.get("snapshots", [])
    last_snap_time = "Never"
    if snapshots:
        try:
            ts = int(snapshots[-1].get("id", "").split("_")[-1])
            last_snap_time = f"<t:{ts}:R>"
        except Exception:
            last_snap_time = "Unknown"

    embed = discord.Embed(
        title="🔄 إعدادات الاستعادة الذكية",
        description=(
            "البوت يأخذ سناب شوت تلقائي للسيرفر عند التشغيل وكل 6 ساعات\n"
            "عند حذف/إنشاء قنوات أو رتب بدون صلاحية → يستعيد المحذوف تلقائياً\n\n"
            f"📦 آخر سناب شوت: **{last_snap_time}**\n"
            f"📊 عدد السناب شوت: **{len(snapshots)}/3**"
        ),
        color=BLUE
    )

    # Channel settings
    embed.add_field(
        name="📺 حماية القنوات",
        value=(
            f"استرجاع المحذوفة: {'✅' if an.get('restore_deleted_channels', True) else '❌'}\n"
            f"حذف المنشأة: {'✅' if an.get('delete_created_channels', True) else '❌'}\n"
            f"إجراء الحذف: `{an.get('channel_delete_action', 'punish_restore')}`\n"
            f"إجراء الإنشاء: `{an.get('channel_create_action', 'punish_delete')}`\n"
            f"تغيير الاسم: `{an.get('name_change_action', 'revert')}`"
        ),
        inline=False
    )

    # Category settings
    embed.add_field(
        name="📁 حماية الكاتيجوري",
        value=(
            f"استرجاع المحذوفة: {'✅' if an.get('restore_deleted_categories', True) else '❌'}\n"
            f"حذف المنشأة: {'✅' if an.get('delete_created_categories', True) else '❌'}"
        ),
        inline=False
    )

    # Role settings
    embed.add_field(
        name="🏷️ حماية الرتب",
        value=(
            f"استرجاع المحذوفة: {'✅' if an.get('restore_deleted_roles', True) else '❌'}\n"
            f"حذف المنشأة: {'✅' if an.get('delete_created_roles', True) else '❌'}\n"
            f"إجراء الحذف: `{an.get('role_delete_action', 'punish_restore')}`\n"
            f"إجراء الإنشاء: `{an.get('role_create_action', 'punish_delete')}`"
        ),
        inline=False
    )

    # Punishment
    embed.add_field(
        name="⚖️ العقاب",
        value=f"الافتراضي: **{an.get('punishment', 'ban').upper()}**",
        inline=False
    )

    embed.set_footer(text="اختر من القائمة لتعديل الإعدادات")

    view = SafeView(timeout=120)

    select = Select(
        placeholder="اختر إعداد...",
        options=[
            discord.SelectOption(label=f"استرجاع القنوات: {'✅' if an.get('restore_deleted_channels', True) else '❌'}", value="toggle_restore_channels"),
            discord.SelectOption(label=f"حذف القنوات المنشأة: {'✅' if an.get('delete_created_channels', True) else '❌'}", value="toggle_delete_channels"),
            discord.SelectOption(label=f"استرجاع الكاتيجوري: {'✅' if an.get('restore_deleted_categories', True) else '❌'}", value="toggle_restore_categories"),
            discord.SelectOption(label=f"حذف الكاتيجوري المنشأة: {'✅' if an.get('delete_created_categories', True) else '❌'}", value="toggle_delete_categories"),
            discord.SelectOption(label=f"استرجاع الرتب: {'✅' if an.get('restore_deleted_roles', True) else '❌'}", value="toggle_restore_roles"),
            discord.SelectOption(label=f"حذف الرتب المنشأة: {'✅' if an.get('delete_created_roles', True) else '❌'}", value="toggle_delete_roles"),
            discord.SelectOption(label=f"إجراء حذف روم: {an.get('channel_delete_action', 'punish_restore')}", value="ch_delete_action"),
            discord.SelectOption(label=f"إجراء إنشاء روم: {an.get('channel_create_action', 'punish_delete')}", value="ch_create_action"),
            discord.SelectOption(label=f"إجراء حذف رتبة: {an.get('role_delete_action', 'punish_restore')}", value="role_delete_action"),
            discord.SelectOption(label=f"إجراء إنشاء رتبة: {an.get('role_create_action', 'punish_delete')}", value="role_create_action"),
            discord.SelectOption(label=f"تغيير الاسم: {an.get('name_change_action', 'revert')}", value="name_change_action"),
            discord.SelectOption(label=f"العقاب: {an.get('punishment', 'ban')}", value="punishment"),
        ]
    )

    async def sel_cb(inter):
        selected = select.values[0]

        # Toggle settings
        if selected.startswith("toggle_"):
            key = selected.replace("toggle_", "")
            key_map = {
                "restore_channels": "restore_deleted_channels",
                "delete_channels": "delete_created_channels",
                "restore_categories": "restore_deleted_categories",
                "delete_categories": "delete_created_categories",
                "restore_roles": "restore_deleted_roles",
                "delete_roles": "delete_created_roles",
            }
            actual_key = key_map.get(key, key)
            gd["anti_nuke"][actual_key] = not gd["anti_nuke"].get(actual_key, True)
            db.mark_dirty()
            await db.save()
            status = "✅ ON" if gd["anti_nuke"][actual_key] else "❌ OFF"
            await inter.response.send_message(f"✅ `{actual_key}` -> {status}", ephemeral=True)
            return

        # Action settings with sub-dropdown
        action_options_map = {
            "ch_delete_action": ["punish", "restore", "punish_restore"],
            "ch_create_action": ["punish", "punish_delete"],
            "role_delete_action": ["punish", "restore", "punish_restore"],
            "role_create_action": ["punish", "punish_delete"],
            "name_change_action": ["revert", "ban", "strip_roles", "ban_strip_roles"],
        }

        if selected == "punishment":
            sub_view = SafeView(timeout=60)
            sub_select = Select(
                placeholder="Select punishment type",
                options=[
                    discord.SelectOption(label="Ban", value="ban"),
                    discord.SelectOption(label="Kick", value="kick"),
                ]
            )
            async def pun_sub_cb(inter2):
                chosen = sub_select.values[0]
                gd["anti_nuke"]["punishment"] = chosen
                db.mark_dirty()
                await db.save()
                await inter2.response.send_message(f"✅ Default punishment set to **{chosen.upper()}**", ephemeral=True)
            sub_select.callback = pun_sub_cb
            sub_view.add_item(sub_select)
            await inter.response.send_message("Choose punishment type:", view=sub_view, ephemeral=True)
            return

        if selected in action_options_map:
            sub_view = SafeView(timeout=60)
            sub_select = Select(
                placeholder=f"Select {selected}",
                options=[
                    discord.SelectOption(label=opt, value=opt)
                    for opt in action_options_map[selected]
                ]
            )
            async def sub_sel_cb(inter2):
                chosen = sub_select.values[0]
                gd["anti_nuke"][selected] = chosen
                db.mark_dirty()
                await db.save()
                await inter2.response.send_message(f"✅ {selected} set to **{chosen}**", ephemeral=True)
            sub_select.callback = sub_sel_cb
            sub_view.add_item(sub_select)
            await inter.response.send_message(f"Choose **{selected}**:", view=sub_view, ephemeral=True)
            return

    select.callback = sel_cb
    view.add_item(select)

    # Quick action buttons
    btn_enable_all_restore = Button(label="✅ Enable All Restore", style=discord.ButtonStyle.success)
    async def enable_all_cb(inter):
        gd["anti_nuke"]["restore_deleted_channels"] = True
        gd["anti_nuke"]["restore_deleted_categories"] = True
        gd["anti_nuke"]["restore_deleted_roles"] = True
        gd["anti_nuke"]["delete_created_channels"] = True
        gd["anti_nuke"]["delete_created_categories"] = True
        gd["anti_nuke"]["delete_created_roles"] = True
        db.mark_dirty()
        await db.save()
        await inter.response.send_message("✅ All restore settings enabled!", ephemeral=True)
    btn_enable_all_restore.callback = enable_all_cb
    view.add_item(btn_enable_all_restore)

    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


# ---------- نظام اللوق ----------

async def show_logging_menu(interaction: discord.Interaction):
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    log_config = gd.get("logging", {})
    channel_id = log_config.get("channel_id")

    channel_name = "Not set"
    if channel_id:
        try:
            ch = interaction.guild.get_channel(int(channel_id))
            if ch:
                channel_name = ch.mention
        except (ValueError, TypeError):
            channel_name = "Invalid"

    events = log_config.get("events", {})

    embed = discord.Embed(title=get_text(lang, "logging_title"), color=BLUE)
    embed.add_field(name="Status", value="✅ Enabled" if log_config.get("enabled", True) else "❌ Disabled", inline=True)
    embed.add_field(name="Channel", value=channel_name, inline=True)

    event_lines = []
    for event, enabled in events.items():
        event_lines.append(f"{'✅' if enabled else '❌'} `{event}`")
    embed.add_field(name="Events", value="\n".join(event_lines), inline=False)

    view = SafeView(timeout=120)

    btn_channel = Button(label="📍 Set Log Channel", style=discord.ButtonStyle.primary)
    async def channel_cb(inter):
        channel_select = Select(
            placeholder="Select log channel",
            options=[
                discord.SelectOption(label=ch.name, value=str(ch.id))
                for ch in interaction.guild.text_channels[:25]
            ]
        )

        async def ch_sel_cb(inter2):
            gd["logging"]["channel_id"] = int(channel_select.values[0])
            gd["logging"]["enabled"] = True
            db.mark_dirty()
            await db.save()
            await inter2.response.send_message(get_text(lang, "logging_set"), ephemeral=True)

        channel_select.callback = ch_sel_cb
        v = SafeView(timeout=60)
        v.add_item(channel_select)
        await inter.response.send_message("Select log channel:", view=v, ephemeral=True)

    btn_channel.callback = channel_cb
    view.add_item(btn_channel)

    btn_disable = Button(label="❌ Disable Logging", style=discord.ButtonStyle.danger)
    async def disable_cb(inter):
        gd["logging"]["enabled"] = False
        db.mark_dirty()
        await db.save()
        await inter.response.send_message(get_text(lang, "logging_disabled"), ephemeral=True)
    btn_disable.callback = disable_cb
    view.add_item(btn_disable)

    btn_enable = Button(label="✅ Enable Logging", style=discord.ButtonStyle.success)
    async def enable_cb(inter):
        gd["logging"]["enabled"] = True
        db.mark_dirty()
        await db.save()
        await inter.response.send_message("✅ Logging enabled", ephemeral=True)
    btn_enable.callback = enable_cb
    view.add_item(btn_enable)

    if interaction.response.is_done():
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)


@bot.tree.command(name="logset", description="Set the logging channel")
@app_commands.describe(channel="The channel for security logs")
async def logset_cmd(interaction: discord.Interaction, channel: discord.TextChannel):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return
    gd["logging"]["channel_id"] = channel.id
    gd["logging"]["enabled"] = True
    db.mark_dirty()
    await db.save()

    await interaction.response.send_message(f"✅ Log channel set to {channel.mention}", ephemeral=True)


# ---------- أوامر الرومات - Room Commands ----------

@bot.tree.command(name="lockall", description="Lock all text and voice channels")
async def lockall_cmd(interaction: discord.Interaction):
    """قفل جميع الرومات - منع الإرسال والاتصال"""
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)
    locked_text = 0
    locked_voice = 0
    errors = 0

    for channel in interaction.guild.text_channels:
        try:
            await channel.set_permissions(
                interaction.guild.default_role,
                send_messages=False,
                add_reactions=False,
                reason=f"{BOT_NAME}: Locked all channels by {interaction.user}"
            )
            locked_text += 1
        except (discord.Forbidden, discord.HTTPException):
            errors += 1

    for channel in interaction.guild.voice_channels:
        try:
            await channel.set_permissions(
                interaction.guild.default_role,
                connect=False,
                speak=False,
                reason=f"{BOT_NAME}: Locked all channels by {interaction.user}"
            )
            locked_voice += 1
        except (discord.Forbidden, discord.HTTPException):
            errors += 1

    embed = discord.Embed(
        title="🔒 تم قفل جميع الرومات",
        description=f"**بواسطة:** {interaction.user.mention}",
        color=RED
    )
    embed.add_field(name="📝 رومات نصية", value=f"{locked_text} روم مقفول")
    embed.add_field(name="🔊 رومات صوتية", value=f"{locked_voice} روم مقفول")
    if errors > 0:
        embed.add_field(name="⚠️ أخطاء", value=f"{errors} روم لم يتم قفله")
    embed.set_footer(text=BOT_NAME)

    await interaction.followup.send(embed=embed)
    await log_system.send_log(
        interaction.guild, gd, "channel_update",
        "🔒 All Channels Locked",
        f"Locked {locked_text} text + {locked_voice} voice channels",
        RED, user=interaction.user
    )


@bot.tree.command(name="unlockall", description="Unlock all text and voice channels")
async def unlockall_cmd(interaction: discord.Interaction):
    """فتح جميع الرومات - السماح بالإرسال والاتصال"""
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)
    unlocked_text = 0
    unlocked_voice = 0
    errors = 0

    for channel in interaction.guild.text_channels:
        try:
            await channel.set_permissions(
                interaction.guild.default_role,
                send_messages=None,
                add_reactions=None,
                reason=f"{BOT_NAME}: Unlocked all channels by {interaction.user}"
            )
            unlocked_text += 1
        except (discord.Forbidden, discord.HTTPException):
            errors += 1

    for channel in interaction.guild.voice_channels:
        try:
            await channel.set_permissions(
                interaction.guild.default_role,
                connect=None,
                speak=None,
                reason=f"{BOT_NAME}: Unlocked all channels by {interaction.user}"
            )
            unlocked_voice += 1
        except (discord.Forbidden, discord.HTTPException):
            errors += 1

    embed = discord.Embed(
        title="🔓 تم فتح جميع الرومات",
        description=f"**بواسطة:** {interaction.user.mention}",
        color=GREEN
    )
    embed.add_field(name="📝 رومات نصية", value=f"{unlocked_text} روم مفتوح")
    embed.add_field(name="🔊 رومات صوتية", value=f"{unlocked_voice} روم مفتوح")
    if errors > 0:
        embed.add_field(name="⚠️ أخطاء", value=f"{errors} روم لم يتم فتحه")
    embed.set_footer(text=BOT_NAME)

    await interaction.followup.send(embed=embed)
    await log_system.send_log(
        interaction.guild, gd, "channel_update",
        "🔓 All Channels Unlocked",
        f"Unlocked {unlocked_text} text + {unlocked_voice} voice channels",
        GREEN, user=interaction.user
    )


@bot.tree.command(name="hideall", description="Hide all channels from everyone")
async def hideall_cmd(interaction: discord.Interaction):
    """إخفاء جميع الرومات عن الجميع"""
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)
    hidden = 0
    errors = 0

    for channel in interaction.guild.channels:
        if isinstance(channel, discord.CategoryChannel):
            continue
        try:
            await channel.set_permissions(
                interaction.guild.default_role,
                view_channel=False,
                reason=f"{BOT_NAME}: Hidden all channels by {interaction.user}"
            )
            hidden += 1
        except (discord.Forbidden, discord.HTTPException):
            errors += 1

    embed = discord.Embed(
        title="👁️ تم إخفاء جميع الرومات",
        description=f"**بواسطة:** {interaction.user.mention}",
        color=DARK_RED
    )
    embed.add_field(name="📥 رومات مخفية", value=f"{hidden} روم تم إخفاؤه")
    if errors > 0:
        embed.add_field(name="⚠️ أخطاء", value=f"{errors} روم لم يتم إخفاؤه")
    embed.set_footer(text=BOT_NAME)

    await interaction.followup.send(embed=embed)
    await log_system.send_log(
        interaction.guild, gd, "channel_update",
        "👁️ All Channels Hidden",
        f"Hidden {hidden} channels from @everyone",
        DARK_RED, user=interaction.user
    )


@bot.tree.command(name="showall", description="Show all channels to everyone")
async def showall_cmd(interaction: discord.Interaction):
    """إظهار جميع الرومات للجميع"""
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)
    shown = 0
    errors = 0

    for channel in interaction.guild.channels:
        if isinstance(channel, discord.CategoryChannel):
            continue
        try:
            await channel.set_permissions(
                interaction.guild.default_role,
                view_channel=None,
                reason=f"{BOT_NAME}: Showed all channels by {interaction.user}"
            )
            shown += 1
        except (discord.Forbidden, discord.HTTPException):
            errors += 1

    embed = discord.Embed(
        title="👁️‍🗨️ تم إظهار جميع الرومات",
        description=f"**بواسطة:** {interaction.user.mention}",
        color=GREEN
    )
    embed.add_field(name="📤 رومات ظاهرة", value=f"{shown} روم تم إظهاره")
    if errors > 0:
        embed.add_field(name="⚠️ أخطاء", value=f"{errors} روم لم يتم إظهاره")
    embed.set_footer(text=BOT_NAME)

    await interaction.followup.send(embed=embed)
    await log_system.send_log(
        interaction.guild, gd, "channel_update",
        "👁️‍🗨️ All Channels Shown",
        f"Made {shown} channels visible to @everyone",
        GREEN, user=interaction.user
    )


@bot.tree.command(name="lock", description="Lock a specific channel")
@app_commands.describe(channel="The channel to lock")
async def lock_cmd(interaction: discord.Interaction, channel: discord.abc.GuildChannel):
    """قفل روم واحد"""
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    try:
        if isinstance(channel, discord.TextChannel):
            await channel.set_permissions(
                interaction.guild.default_role,
                send_messages=False,
                add_reactions=False,
                reason=f"{BOT_NAME}: Locked by {interaction.user}"
            )
        elif isinstance(channel, discord.VoiceChannel):
            await channel.set_permissions(
                interaction.guild.default_role,
                connect=False,
                speak=False,
                reason=f"{BOT_NAME}: Locked by {interaction.user}"
            )
        elif isinstance(channel, discord.StageChannel):
            await channel.set_permissions(
                interaction.guild.default_role,
                connect=False,
                speak=False,
                reason=f"{BOT_NAME}: Locked by {interaction.user}"
            )
        else:
            await interaction.response.send_message("❌ لا يمكن قفل هذا النوع من القنوات", ephemeral=True)
            return

        embed = discord.Embed(
            title="🔒 تم قفل الروم",
            description=f"**الروم:** {channel.mention}\n**بواسطة:** {interaction.user.mention}",
            color=RED
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "channel_update",
            "🔒 Channel Locked",
            f"{channel.mention} locked by {interaction.user}",
            RED, user=interaction.user
        )
    except discord.Forbidden:
        await interaction.response.send_message("❌ ليس لدي صلاحية لتعديل هذا الروم", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ حدث خطأ: {e}", ephemeral=True)


@bot.tree.command(name="unlock", description="Unlock a specific channel")
@app_commands.describe(channel="The channel to unlock")
async def unlock_cmd(interaction: discord.Interaction, channel: discord.abc.GuildChannel):
    """فتح روم واحد"""
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    try:
        if isinstance(channel, discord.TextChannel):
            await channel.set_permissions(
                interaction.guild.default_role,
                send_messages=None,
                add_reactions=None,
                reason=f"{BOT_NAME}: Unlocked by {interaction.user}"
            )
        elif isinstance(channel, (discord.VoiceChannel, discord.StageChannel)):
            await channel.set_permissions(
                interaction.guild.default_role,
                connect=None,
                speak=None,
                reason=f"{BOT_NAME}: Unlocked by {interaction.user}"
            )
        else:
            await interaction.response.send_message("❌ لا يمكن فتح هذا النوع من القنوات", ephemeral=True)
            return

        embed = discord.Embed(
            title="🔓 تم فتح الروم",
            description=f"**الروم:** {channel.mention}\n**بواسطة:** {interaction.user.mention}",
            color=GREEN
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "channel_update",
            "🔓 Channel Unlocked",
            f"{channel.mention} unlocked by {interaction.user}",
            GREEN, user=interaction.user
        )
    except discord.Forbidden:
        await interaction.response.send_message("❌ ليس لدي صلاحية لتعديل هذا الروم", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ حدث خطأ: {e}", ephemeral=True)


@bot.tree.command(name="hide", description="Hide a specific channel from everyone")
@app_commands.describe(channel="The channel to hide")
async def hide_cmd(interaction: discord.Interaction, channel: discord.abc.GuildChannel):
    """إخفاء روم واحد"""
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    if isinstance(channel, discord.CategoryChannel):
        await interaction.response.send_message("❌ لا يمكن إخفاء التصنيفات بهذا الأمر", ephemeral=True)
        return

    try:
        await channel.set_permissions(
            interaction.guild.default_role,
            view_channel=False,
            reason=f"{BOT_NAME}: Hidden by {interaction.user}"
        )

        embed = discord.Embed(
            title="👁️ تم إخفاء الروم",
            description=f"**الروم:** {channel.mention}\n**بواسطة:** {interaction.user.mention}",
            color=DARK_RED
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "channel_update",
            "👁️ Channel Hidden",
            f"{channel.mention} hidden by {interaction.user}",
            DARK_RED, user=interaction.user
        )
    except discord.Forbidden:
        await interaction.response.send_message("❌ ليس لدي صلاحية لتعديل هذا الروم", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ حدث خطأ: {e}", ephemeral=True)


@bot.tree.command(name="show", description="Show a specific channel to everyone")
@app_commands.describe(channel="The channel to show")
async def show_cmd(interaction: discord.Interaction, channel: discord.abc.GuildChannel):
    """إظهار روم واحد"""
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    if isinstance(channel, discord.CategoryChannel):
        await interaction.response.send_message("❌ لا يمكن إظهار التصنيفات بهذا الأمر", ephemeral=True)
        return

    try:
        await channel.set_permissions(
            interaction.guild.default_role,
            view_channel=None,
            reason=f"{BOT_NAME}: Shown by {interaction.user}"
        )

        embed = discord.Embed(
            title="👁️‍🗨️ تم إظهار الروم",
            description=f"**الروم:** {channel.mention}\n**بواسطة:** {interaction.user.mention}",
            color=GREEN
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "channel_update",
            "👁️‍🗨️ Channel Shown",
            f"{channel.mention} shown by {interaction.user}",
            GREEN, user=interaction.user
        )
    except discord.Forbidden:
        await interaction.response.send_message("❌ ليس لدي صلاحية لتعديل هذا الروم", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ حدث خطأ: {e}", ephemeral=True)




# ---------- أوامر الإشراف - Moderation Commands ----------

@bot.tree.command(name="ban", description="Ban a member from the server")
@app_commands.describe(user="The member to ban", reason="Reason for the ban", delete_messages_days="Delete messages from recent days (0-7)")
async def ban_cmd(interaction: discord.Interaction, user: discord.Member, reason: str = None, delete_messages_days: int = 1):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    if user.top_role.position >= member.top_role.position:
        await interaction.response.send_message(get_text(lang, "cannot_moderate"), ephemeral=True)
        return
    if interaction.guild.owner_id and user.id == interaction.guild.owner_id:
        await interaction.response.send_message(get_text(lang, "cannot_moderate"), ephemeral=True)
        return

    delete_days = max(0, min(7, delete_messages_days))
    ban_reason = reason or get_text(lang, "no_reason")

    try:
        await interaction.guild.ban(user, reason=f"{BOT_NAME}: {ban_reason} by {interaction.user}", delete_message_seconds=delete_days * 86400)
        gd["stats"]["bans_manual"] = gd["stats"].get("bans_manual", 0) + 1
        db.mark_dirty()
        await db.save()

        embed = discord.Embed(
            title=f"🔨 {get_text(lang, 'banned')}",
description=f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {ban_reason} \n **{get_text(lang, 'moderator')}:** {interaction.user.mention}",
            color=RED
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "member_ban",
            f"🔨 {get_text(lang, 'banned')}",
            f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {ban_reason}",
            RED, user=interaction.user
        )
    except discord.Forbidden:
        await interaction.response.send_message("❌ لا أملك صلاحية لحظر هذا العضو", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ {get_text(lang, 'error')}: {e}", ephemeral=True)


@bot.tree.command(name="unban", description="Unban a member from the server")
@app_commands.describe(user_id="The ID of the user to unban", reason="Reason for the unban")
async def unban_cmd(interaction: discord.Interaction, user_id: str, reason: str = None):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    unban_reason = reason or get_text(lang, "no_reason")

    try:
        uid = int(user_id.strip())
        target_user = await bot.fetch_user(uid)
        await interaction.guild.unban(target_user, reason=f"{BOT_NAME}: {unban_reason} by {interaction.user}")

        embed = discord.Embed(
            title=f"🔓 {get_text(lang, 'unbanned')}",
description=f"**{get_text(lang, 'member')}:** {target_user.mention} (`{uid}`) \n **{get_text(lang, 'reason')}:** {unban_reason} \n **{get_text(lang, 'moderator')}:** {interaction.user.mention}",
            color=GREEN
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "member_ban",
            f"🔓 {get_text(lang, 'unbanned')}",
            f"**{get_text(lang, 'member')}:** {target_user.mention} \n **{get_text(lang, 'reason')}:** {unban_reason}",
            GREEN, user=interaction.user
        )
    except ValueError:
        await interaction.response.send_message("❌ معرف المستخدم غير صالح", ephemeral=True)
    except discord.NotFound:
        await interaction.response.send_message("❌ المستخدم غير محظور أو غير موجود", ephemeral=True)
    except discord.Forbidden:
        await interaction.response.send_message("❌ لا أملك صلاحية لإلغاء الحظر", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ {get_text(lang, 'error')}: {e}", ephemeral=True)


@bot.tree.command(name="kick", description="Kick a member from the server")
@app_commands.describe(user="The member to kick", reason="Reason for the kick")
async def kick_cmd(interaction: discord.Interaction, user: discord.Member, reason: str = None):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    if user.top_role.position >= member.top_role.position:
        await interaction.response.send_message(get_text(lang, "cannot_moderate"), ephemeral=True)
        return
    if interaction.guild.owner_id and user.id == interaction.guild.owner_id:
        await interaction.response.send_message(get_text(lang, "cannot_moderate"), ephemeral=True)
        return

    kick_reason = reason or get_text(lang, "no_reason")

    try:
        await user.kick(reason=f"{BOT_NAME}: {kick_reason} by {interaction.user}")
        gd["stats"]["kicks_manual"] = gd["stats"].get("kicks_manual", 0) + 1
        db.mark_dirty()
        await db.save()

        embed = discord.Embed(
            title=f"👢 {get_text(lang, 'kicked')}",
description=f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {kick_reason} \n **{get_text(lang, 'moderator')}:** {interaction.user.mention}",
            color=ORANGE
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "member_leave",
            f"👢 {get_text(lang, 'kicked')}",
            f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {kick_reason}",
            ORANGE, user=interaction.user
        )
    except discord.Forbidden:
        await interaction.response.send_message("❌ لا أملك صلاحية لطرد هذا العضو", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ {get_text(lang, 'error')}: {e}", ephemeral=True)


@bot.tree.command(name="mute", description="Mute (timeout) a member for 28 days")
@app_commands.describe(user="The member to mute", reason="Reason for the mute")
async def mute_cmd(interaction: discord.Interaction, user: discord.Member, reason: str = None):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    if user.top_role.position >= member.top_role.position:
        await interaction.response.send_message(get_text(lang, "cannot_moderate"), ephemeral=True)
        return
    if interaction.guild.owner_id and user.id == interaction.guild.owner_id:
        await interaction.response.send_message(get_text(lang, "cannot_moderate"), ephemeral=True)
        return

    mute_reason = reason or get_text(lang, "no_reason")

    try:
        timeout_until = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=28)
        await user.edit(timeout=timeout_until, reason=f"{BOT_NAME}: {mute_reason} by {interaction.user}")
        gd["stats"]["mutes_manual"] = gd["stats"].get("mutes_manual", 0) + 1
        db.mark_dirty()
        await db.save()

        embed = discord.Embed(
            title=f"🔇 {get_text(lang, 'muted')}",
description=f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {mute_reason} \n **{get_text(lang, 'duration')}:** 28 {get_text(lang, 'days')} \n **{get_text(lang, 'moderator')}:** {interaction.user.mention}",
            color=ORANGE
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "member_ban",
            f"🔇 {get_text(lang, 'muted')}",
            f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {mute_reason}",
            ORANGE, user=interaction.user
        )
    except discord.Forbidden:
        await interaction.response.send_message("❌ لا أملك صلاحية لكتم هذا العضو", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ {get_text(lang, 'error')}: {e}", ephemeral=True)


@bot.tree.command(name="unmute", description="Unmute (remove timeout) a member")
@app_commands.describe(user="The member to unmute", reason="Reason for the unmute")
async def unmute_cmd(interaction: discord.Interaction, user: discord.Member, reason: str = None):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    unmute_reason = reason or get_text(lang, "no_reason")

    try:
        await user.edit(timeout=None, reason=f"{BOT_NAME}: {unmute_reason} by {interaction.user}")

        embed = discord.Embed(
            title=f"🔊 {get_text(lang, 'unmuted')}",
description=f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {unmute_reason} \n **{get_text(lang, 'moderator')}:** {interaction.user.mention}",
            color=GREEN
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "member_ban",
            f"🔊 {get_text(lang, 'unmuted')}",
            f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {unmute_reason}",
            GREEN, user=interaction.user
        )
    except discord.Forbidden:
        await interaction.response.send_message("❌ لا أملك صلاحية لإلغاء كتم هذا العضو", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ {get_text(lang, 'error')}: {e}", ephemeral=True)


@bot.tree.command(name="timeout", description="Timeout a member for a specific duration")
@app_commands.describe(user="The member to timeout", duration="Duration in minutes (1-40320)", reason="Reason for the timeout")
async def timeout_cmd(interaction: discord.Interaction, user: discord.Member, duration: int, reason: str = None):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    if user.top_role.position >= member.top_role.position:
        await interaction.response.send_message(get_text(lang, "cannot_moderate"), ephemeral=True)
        return
    if interaction.guild.owner_id and user.id == interaction.guild.owner_id:
        await interaction.response.send_message(get_text(lang, "cannot_moderate"), ephemeral=True)
        return

    if duration < 1 or duration > 40320:
        await interaction.response.send_message(get_text(lang, "invalid_duration") + " (1-40320)", ephemeral=True)
        return

    timeout_reason = reason or get_text(lang, "no_reason")

    try:
        timeout_until = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=duration)
        await user.edit(timeout=timeout_until, reason=f"{BOT_NAME}: {timeout_reason} by {interaction.user}")
        gd["stats"]["mutes_manual"] = gd["stats"].get("mutes_manual", 0) + 1
        db.mark_dirty()
        await db.save()

        embed = discord.Embed(
            title=f"⏰ {get_text(lang, 'timed_out')}",
description=f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {timeout_reason} \n **{get_text(lang, 'duration')}:** {duration} {get_text(lang, 'minutes')} \n **{get_text(lang, 'moderator')}:** {interaction.user.mention}",
            color=ORANGE
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "member_ban",
            f"⏰ {get_text(lang, 'timed_out')}",
            f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'duration')}:** {duration} {get_text(lang, 'minutes')} \n **{get_text(lang, 'reason')}:** {timeout_reason}",
            ORANGE, user=interaction.user
        )
    except discord.Forbidden:
        await interaction.response.send_message("❌ لا أملك صلاحية لحظر هذا العضو مؤقتاً", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ {get_text(lang, 'error')}: {e}", ephemeral=True)


@bot.tree.command(name="untimeout", description="Remove timeout from a member")
@app_commands.describe(user="The member to untimeout", reason="Reason for the untimeout")
async def untimeout_cmd(interaction: discord.Interaction, user: discord.Member, reason: str = None):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    untimeout_reason = reason or get_text(lang, "no_reason")

    try:
        await user.edit(timeout=None, reason=f"{BOT_NAME}: {untimeout_reason} by {interaction.user}")

        embed = discord.Embed(
            title=f"✅ {get_text(lang, 'untimed_out')}",
description=f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {untimeout_reason} \n **{get_text(lang, 'moderator')}:** {interaction.user.mention}",
            color=GREEN
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "member_ban",
            f"✅ {get_text(lang, 'untimed_out')}",
            f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {untimeout_reason}",
            GREEN, user=interaction.user
        )
    except discord.Forbidden:
        await interaction.response.send_message("❌ لا أملك صلاحية لإلغاء الحظر المؤقت", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ {get_text(lang, 'error')}: {e}", ephemeral=True)


@bot.tree.command(name="warn", description="Warn a member")
@app_commands.describe(user="The member to warn", reason="Reason for the warning")
async def warn_cmd(interaction: discord.Interaction, user: discord.Member, reason: str):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    if not reason.strip():
        await interaction.response.send_message("❌ يجب تقديم سبب للتحذير", ephemeral=True)
        return

    warnings = gd.setdefault("warnings", {})
    user_warnings = warnings.setdefault(str(user.id), [])
    user_warnings.append({
        "reason": reason,
        "moderator_id": interaction.user.id,
        "timestamp": int(time.time()),
    })

    gd["stats"]["warnings_given"] = gd["stats"].get("warnings_given", 0) + 1
    db.mark_dirty()
    await db.save()

    warn_count = len(user_warnings)

    embed = discord.Embed(
        title=f"⚠️ {get_text(lang, 'warned')}",
description=f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {reason} \n **{get_text(lang, 'warn_count')}:** {warn_count} \n **{get_text(lang, 'moderator')}:** {interaction.user.mention}",
        color=YELLOW
    )
    embed.set_footer(text=BOT_NAME)
    await interaction.response.send_message(embed=embed)

    try:
        await user.send(
            f"⚠️ **{get_text(lang, 'warned')}** in **{interaction.guild.name}** \n "
            f"**{get_text(lang, 'reason')}:** {reason} \n "
            f"**{get_text(lang, 'warn_count')}:** {warn_count}"
        )
    except Exception:
        pass

    await log_system.send_log(
        interaction.guild, gd, "member_ban",
        f"⚠️ {get_text(lang, 'warned')}",
        f"**{get_text(lang, 'member')}:** {user.mention} \n **{get_text(lang, 'reason')}:** {reason} \n **{get_text(lang, 'warn_count')}:** {warn_count}",
        YELLOW, user=interaction.user
    )


@bot.tree.command(name="warnings", description="Show warnings for a member")
@app_commands.describe(user="The member to check warnings for")
async def warnings_cmd(interaction: discord.Interaction, user: discord.Member):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    warnings = gd.get("warnings", {})
    user_warnings = warnings.get(str(user.id), [])

    if not user_warnings:
        embed = discord.Embed(
            title=f"⚠️ {get_text(lang, 'warnings')} - {user.display_name}",
            description=get_text(lang, "no_warnings"),
            color=GREEN
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    embed = discord.Embed(
        title=f"⚠️ {get_text(lang, 'warnings')} - {user.display_name}",
        description=f"**{get_text(lang, 'warn_count')}:** {len(user_warnings)}",
        color=YELLOW
    )

    for i, warn in enumerate(user_warnings[-10:], 1):
        moderator = interaction.guild.get_member(warn.get("moderator_id", 0))
        mod_name = moderator.mention if moderator else f"`{warn.get('moderator_id', 'Unknown')}`"
        ts = warn.get("timestamp", 0)
        time_str = f"<t:{ts}:R>" if ts else "Unknown"
        embed.add_field(
            name=f"#{i} - {time_str}",
value=f"**{get_text(lang, 'reason')}:** {warn.get('reason', 'N/A')} \n **{get_text(lang, 'moderator')}:** {mod_name}",
            inline=False
        )

    embed.set_footer(text=BOT_NAME)
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="clear", description="Clear messages in a channel")
@app_commands.describe(amount="Number of messages to delete (1-100)", user="Optional: only delete messages from this user")
async def clear_cmd(interaction: discord.Interaction, amount: int, user: discord.Member = None):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    if amount < 1 or amount > 100:
        await interaction.response.send_message("❌ المقدار يجب أن يكون بين 1 و 100", ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)

    try:
        deleted = 0
        async for msg in interaction.channel.history(limit=amount + 10):
            if deleted >= amount:
                break
            if msg.created_at < (discord.utils.utcnow() - datetime.timedelta(days=14)):
                continue
            if user and msg.author.id != user.id:
                continue
            if msg.author.bot:
                continue
            try:
                await msg.delete()
                deleted += 1
            except Exception:
                pass

        embed = discord.Embed(
            title=f"🗑️ {get_text(lang, 'messages_cleared')}",
description=f"**{get_text(lang, 'moderator')}:** {interaction.user.mention} \n **{get_text(lang, 'amount')}:** {deleted} {get_text(lang, 'clear')}" + (f" \n **{get_text(lang, 'member')}:** {user.mention}" if user else ""),
            color=GREEN
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.followup.send(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "message_delete",
            f"🗑️ {get_text(lang, 'messages_cleared')}",
            f"**{get_text(lang, 'amount')}:** {deleted} \n **{get_text(lang, 'moderator')}:** {interaction.user.mention}" + (f" \n **{get_text(lang, 'member')}:** {user.mention}" if user else ""),
            GREEN, user=interaction.user
        )
    except discord.Forbidden:
        await interaction.followup.send("❌ لا أملك صلاحية لحذف الرسائل", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"❌ {get_text(lang, 'error')}: {e}", ephemeral=True)


@bot.tree.command(name="slowmode", description="Set slowmode for the current channel")
@app_commands.describe(seconds="Slowmode delay in seconds (0-21600)")
async def slowmode_cmd(interaction: discord.Interaction, seconds: int):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    if seconds < 0 or seconds > 21600:
        await interaction.response.send_message("❌ المقدار يجب أن يكون بين 0 و 21600 ثانية", ephemeral=True)
        return

    try:
        await interaction.channel.edit(slowmode_delay=seconds, reason=f"{BOT_NAME}: Slowmode set by {interaction.user}")

        embed = discord.Embed(
            title=f"⏱️ {get_text(lang, 'slowmode_set')}",
description=f"**{get_text(lang, 'slowmode')}:** {seconds} {'ثانية' if lang == 'ar' else 'seconds'} \n **{get_text(lang, 'moderator')}:** {interaction.user.mention}",
            color=GREEN if seconds == 0 else ORANGE
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed)

        await log_system.send_log(
            interaction.guild, gd, "channel_update",
            f"⏱️ {get_text(lang, 'slowmode_set')}",
            f"**{interaction.channel.mention}**: {seconds}s \n **{get_text(lang, 'moderator')}:** {interaction.user.mention}",
            GREEN if seconds == 0 else ORANGE, user=interaction.user
        )
    except discord.Forbidden:
        await interaction.response.send_message("❌ لا أملك صلاحية لتعديل هذا الروم", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ {get_text(lang, 'error')}: {e}", ephemeral=True)


@bot.tree.command(name="setlang", description="Set bot language")
@app_commands.describe(language="Language code: ar or en")
async def setlang_cmd(interaction: discord.Interaction, language: str):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_admin_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "admin_only"), ephemeral=True)
        return

    if language not in ("ar", "en"):
        await interaction.response.send_message("❌ اللغة المدعومة: ar أو en", ephemeral=True)
        return

    gd["language"] = language
    db.mark_dirty()
    await db.save()

    lang_text = "العربية 🇸🇦" if language == "ar" else "English 🇬🇧"
    embed = discord.Embed(
        title=f"🌐 {get_text(language, 'setlang')}",
        description=f"**{get_text(language, 'setlang')}:** {lang_text}",
        color=GREEN
    )
    embed.set_footer(text=BOT_NAME)
    await interaction.response.send_message(embed=embed)

# ---------- الإحصائيات ----------

@bot.tree.command(name="stats", description="Show NexSecurity statistics")
async def stats_cmd(interaction: discord.Interaction):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return
    stats = gd.get("stats", {})

    embed = discord.Embed(
        title=f"📊 {BOT_NAME} - {get_text(lang, 'stats_title')}",
        color=BLUE
    )
    embed.add_field(name="🛡️", value=f"{get_text(lang, 'attacks_blocked')}: {stats.get('attacks_blocked', 0)}")
    embed.add_field(name="🤖", value=f"{get_text(lang, 'bots_kicked')}: {stats.get('malicious_bots_kicked', 0)}")
    embed.add_field(name="👤", value=f"{get_text(lang, 'alts_blocked')}: {stats.get('alts_blocked', 0)}")
    embed.add_field(name="🚫", value=f"{get_text(lang, 'spam_blocked')}: {stats.get('spam_blocked', 0)}")
    embed.add_field(name="⚔️", value=f"{get_text(lang, 'raids_blocked')}: {stats.get('raids_blocked', 0)}")
    embed.add_field(name="🔗", value=f"{get_text(lang, 'links_blocked')}: {stats.get('links_blocked', 0)}")
    embed.add_field(name="🔐", value=f"Perms Removed: {stats.get('perms_removed', 0)}")
    embed.add_field(name="📝", value=f"{get_text(lang, 'names_restored')}: {stats.get('channel_names_restored', 0)}")
    embed.add_field(name="🏷️", value=f"Roles Blocked: {stats.get('roles_given_blocked', 0)}")
    embed.add_field(name="📋", value=f"{get_text(lang, 'logs_sent')}: {stats.get('logs_sent', 0)}")
    embed.add_field(name="📦", value=f"Snapshots: {len(gd.get('snapshots', []))}")
    embed.add_field(name="🔗", value=f"Webhooks Blocked: {stats.get('webhooks_blocked', 0)}")
    embed.add_field(name="🔨", value=f"{get_text(lang, 'ban')}: {stats.get('bans_manual', 0)}")
    embed.add_field(name="👢", value=f"{get_text(lang, 'kick')}: {stats.get('kicks_manual', 0)}")
    embed.add_field(name="🔇", value=f"{get_text(lang, 'mute')}: {stats.get('mutes_manual', 0)}")
    embed.add_field(name="⚠️", value=f"{get_text(lang, 'warnings')}: {stats.get('warnings_given', 0)}")
    embed.add_field(name="🔄", value=f"Channels Restored: {stats.get('channels_restored', 0)}")
    embed.add_field(name="🔄", value=f"Roles Restored: {stats.get('roles_restored', 0)}")
    embed.add_field(name="🔄", value=f"Categories Restored: {stats.get('categories_restored', 0)}")

    embed.set_footer(text=BOT_NAME)
    await interaction.response.send_message(embed=embed, ephemeral=True)


# ---------- المساعدة ----------

@bot.tree.command(name="help", description="Show NexSecurity help and commands")
@app_commands.describe(system="Optional: protection, backup, whitelist, logging, security, moderation, rooms")
async def help_cmd(interaction: discord.Interaction, system: str = None):
    lang = "en"
    if interaction.guild:
        lang = db.get(interaction.guild.id).get("language", "en")

    embed = discord.Embed(
        title=f"🛡️ {BOT_NAME} - دليل الاستخدام",
        description="بوت حماية ونسخ احتياطي متقدم - كل الحمايات مفعّلة تلقائياً!",
        color=BLUE
    )

    if system == "protection" or system is None:
        embed.add_field(
            name="🛡️ الحماية - التحكم",
            value=(
                "`/panel` - لوحة التحكم الرئيسية (صاحب السيرفر فقط)\n"
                "`/protect [type]` - تشغيل/إطفاء حماية معينة"
            ),
            inline=False
        )
        embed.add_field(
            name="🛡️ الحماية - الأنظمة المفعّلة تلقائياً",
            value=(
                "• **Anti-Nuke** - حماية من التخريب (حذف/إنشاء قنوات ورتب)\n"
                "• **Admin Guard** - حماية من منح صلاحية أدمن\n"
                "• **Role Guard** - حماية من إعطاء رتب كثيرة\n"
                "• **Bot Guard** - حماية من إضافة بوتات غير مصرح بها\n"
                "• **Permission Guard** - حماية من منح صلاحيات خطيرة\n"
                "• **Name Guard** - حماية أسماء القنوات من التغيير\n"
                "• **Anti-Raid** - حماية من الغارات والانضمام الجماعي\n"
                "• **Anti-Link** - حماية من الروابط الضارة\n"
                "• **Anti-Webhook** - حماية من الويب هوك غير المصرح\n"
                "• **Anti-Alt** - حماية من الحسابات الوهمية الجديدة\n"
                "• **Anti-Mention Spam** - حماية من سبام المنشن\n"
                "• **Anti-Message Spam** - حماية من سبام الرسائل\n"
                "• **Anti-Caps** - حماية من الأحرف الكبيرة المفرطة\n"
                "• **Anti-Zalgo** - حماية من النصوص المشوهة\n"
                "• **Anti-Emoji Spam** - حماية من سبام الإيموجي\n"
                "• **Anti-File Spam** - حماية من سبام الملفات\n"
                "• **Anti-Mass Mention** - حماية من المنشن الجماعي"
            ),
            inline=False
        )

    if system == "security" or system is None:
        embed.add_field(
            name="🔒 منع إضافة بوتات - `/antibotadd`",
            value=(
                "قائمة سوداء نهائية - أشخاص محظورين من إضافة أي بوت\n"
                "• `/antibotadd` ➕ Add - إضافة شخص للقائمة السوداء\n"
                "• `/antibotadd` ➖ Remove - إزالة شخص من القائمة\n"
                "• `/antibotadd` 📋 View - عرض المحظورين\n"
                "• `/antibotadd` 🗑️ Clear - مسح القائمة\n\n"
                "⚠️ إذا حاول شخص محظور إضافة بوت → يتم **حظر البوت + باند الشخص**"
            ),
            inline=False
        )
        embed.add_field(
            name="🔐 حماية الصلاحيات - `/permguard`",
            value=(
                "منع منح صلاحيات خطيرة لأي رتبة، خاصة **@everyone**\n"
                "• `/permguard` Toggle - تشغيل/إطفاء الحماية\n"
                "• `/permguard` Protect @everyone - باند مباشر لمن يعدل @everyone\n"
                "• `/permguard` BAN/KICK - تحديد العقاب\n"
                "• `/permguard` Settings - عرض الإعدادات\n\n"
                "⚠️ صلاحيات خطيرة: Admin, Ban, Kick, Manage Roles, Manage Channels...\n"
                "⚠️ إذا أحد عدّل @everyone → **باند مباشر بدون تحذير**\n"
                "✅ صاحب السيرفر والقائمة البيضاء مستثنيين دائماً"
            ),
            inline=False
        )

    if system == "whitelist" or system is None:
        embed.add_field(
            name="📋 القائمة البيضاء - `/whitelist`",
            value=(
                "الأشخاص والرتب والبوتات المستثنيين من الحماية\n"
                "• `/whitelist add member @user` - إضافة عضو\n"
                "• `/whitelist remove member @user` - إزالة عضو\n"
                "• `/whitelist add bot @bot` - إضافة بوت مسموح\n"
                "• `/whitelist remove bot @bot` - إزالة بوت\n"
                "• `/whitelist add role @role` - إضافة رتبة\n"
                "• `/whitelist remove role @role` - إزالة رتبة"
            ),
            inline=False
        )

    if system == "backup" or system is None:
        embed.add_field(
            name="🔄 الاستعادة الذكية",
            value=(
                "البوت يأخذ سناب شوت تلقائي للسيرفر عند التشغيل وكل 6 ساعات\n"
                "عند اكتشاف تخريب (حذف قنوات/رتب) → يستعيد تلقائياً من السناب شوت\n"
                "• من `/panel` → الاستعادة الذكية ← تعديل إعدادات الحماية"
            ),
            inline=False
        )

    if system == "moderation" or system is None:
        embed.add_field(
            name="👮 الإشراف - أوامر المشرفين",
            value=(
                "• `/ban @user [reason]` - حظر عضو\n"
                "• `/unban user_id` - إلغاء الحظر\n"
                "• `/kick @user [reason]` - طرد عضو\n"
                "• `/mute @user [reason]` - كتم (تايم أوت)\n"
                "• `/unmute @user` - إلغاء الكتم\n"
                "• `/timeout @user minutes` - حظر مؤقت\n"
                "• `/untimeout @user` - إلغاء الحظر المؤقت\n"
                "• `/warn @user reason` - تحذير عضو\n"
                "• `/warnings @user` - عرض تحذيرات عضو\n"
                "• `/clear amount` - مسح رسائل\n"
                "• `/slowmode seconds` - وضع بطيء"
            ),
            inline=False
        )

    if system == "rooms" or system is None:
        embed.add_field(
            name="🏠 التحكم بالرومات",
            value=(
                "• `/lockall` - قفل جميع الرومات\n"
                "• `/unlockall` - فتح جميع الرومات\n"
                "• `/hideall` - إخفاء جميع الرومات\n"
                "• `/showall` - إظهار جميع الرومات\n"
                "• `/lock <channel>` - قفل روم معين\n"
                "• `/unlock <channel>` - فتح روم معين\n"
                "• `/hide <channel>` - إخفاء روم معين\n"
                "• `/show <channel>` - إظهار روم معين"
            ),
            inline=False
        )

    if system == "logging" or system is None:
        embed.add_field(
            name="⚙️ إعدادات أخرى",
            value=(
                "• `/logset <channel>` - تعيين قناة اللوق\n"
                "• `/stats` - عرض إحصائيات الحماية\n"
                "• `/setlang ar` أو `/setlang en` - تغيير اللغة\n"
                "• `/panel` → الاستعادة الذكية ← إعدادات الحماية"
            ),
            inline=False
        )

    embed.set_footer(text=f"{BOT_NAME} | {SUPPORT_SERVER}")
    await interaction.response.send_message(embed=embed, ephemeral=True)


# ═══════════════════════════════════════════════════════════════════════════════
#          أوامر القائمة السوداء والحماية - Blacklist & Perm Guard Commands
# ═══════════════════════════════════════════════════════════════════════════════

# ---------- أمر إدارة القائمة السوداء لمنع إضافة البوتات ----------

@bot.tree.command(name="antibotadd", description="Manage the bot-add blacklist - permanently ban users from adding bots")
@app_commands.describe(
    action="Add or remove a user from the blacklist",
    user="The user to add/remove from the blacklist"
)
@app_commands.choices(action=[
    app_commands.Choice(name="➕ Add to Blacklist", value="add"),
    app_commands.Choice(name="➖ Remove from Blacklist", value="remove"),
    app_commands.Choice(name="📋 View Blacklist", value="list"),
    app_commands.Choice(name="🗑️ Clear Blacklist", value="clear"),
])
async def antibotadd_cmd(interaction: discord.Interaction, action: str, user: discord.Member = None):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    blacklist = gd.get("bot_add_blacklist", [])

    if action == "list":
        embed = discord.Embed(
            title=f"🔒 {get_text(lang, 'blacklist_title')}",
            color=RED
        )
        if not blacklist:
            embed.description = f"📋 {get_text(lang, 'blacklist_empty')}"
        else:
            lines = []
            for uid in blacklist:
                u = interaction.guild.get_member(uid)
                name = u.display_name if u else f"Unknown ({uid})"
                lines.append(f"  • {name} (`{uid}`)")
            embed.description = f"{get_text(lang, 'blacklist_info')}\n\n" + "\n".join(lines)
            embed.add_field(name=get_text(lang, "amount"), value=str(len(blacklist)))
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    if action == "clear":
        gd["bot_add_blacklist"] = []
        db.mark_dirty()
        await db.save()
        await interaction.response.send_message(f"🗑️ {get_text(lang, 'blacklist_cleared')}", ephemeral=True)
        return

    if not user:
        await interaction.response.send_message(f"❌ {get_text(lang, 'blacklist_specify_user')}", ephemeral=True)
        return

    # لا نسمح بإضافة صاحب السيرفر للقائمة السوداء
    if user.id == interaction.guild.owner_id:
        await interaction.response.send_message(f"❌ {get_text(lang, 'blacklist_cannot_add_owner')}", ephemeral=True)
        return

    if user.id == bot.user.id:
        await interaction.response.send_message(f"❌ {get_text(lang, 'blacklist_cannot_add_bot')}", ephemeral=True)
        return

    if action == "add":
        if user.id in blacklist:
            await interaction.response.send_message(get_text(lang, "already_in_blacklist"), ephemeral=True)
            return
        blacklist.append(user.id)
        gd["bot_add_blacklist"] = blacklist
        db.mark_dirty()
        await db.save()

        # إذا كان العضو موجود حالياً نرسل له تنبيه
        embed = discord.Embed(
            title=f"🔒 {get_text(lang, 'blacklist_add_title')}",
            description=(
                f"**{user.display_name}** ({user.id})\n"
                f"{get_text(lang, 'blacklist_add_desc')}"
            ),
            color=RED
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed, ephemeral=True)

        await log_system.send_log(
            interaction.guild, gd, "admin_given",
            "🔒 User Added to Bot-Add Blacklist",
            f"**{user.display_name}** ({user.id})\n"
            f"Action: Permanently banned from adding any bot.",
            RED, user=user
        )

    elif action == "remove":
        if user.id not in blacklist:
            await interaction.response.send_message(get_text(lang, "not_in_blacklist"), ephemeral=True)
            return
        blacklist.remove(user.id)
        gd["bot_add_blacklist"] = blacklist
        db.mark_dirty()
        await db.save()

        embed = discord.Embed(
            title=f"✅ {get_text(lang, 'blacklist_remove_title')}",
            description=f"**{user.display_name}** ({user.id})\n{get_text(lang, 'blacklist_remove_desc')}",
            color=GREEN
        )
        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed, ephemeral=True)


# ---------- أمر إعدادات حماية الصلاحيات ----------

@bot.tree.command(name="permguard", description="Manage permission guard - block dangerous permissions on roles")
@app_commands.describe(
    action="Toggle or configure the permission guard"
)
@app_commands.choices(action=[
    app_commands.Choice(name="Toggle Enable/Disable", value="toggle"),
    app_commands.Choice(name="Protect @everyone (ban on ANY perm)", value="protect_everyone"),
    app_commands.Choice(name="Set Punishment to BAN", value="ban"),
    app_commands.Choice(name="Set Punishment to KICK", value="kick"),
    app_commands.Choice(name="View Current Settings", value="settings"),
])
async def permguard_cmd(interaction: discord.Interaction, action: str):
    if not interaction.guild:
        return
    gd = db.get(interaction.guild.id)
    lang = gd.get("language", "en")
    member = is_owner_check(interaction, gd)
    if not member:
        await interaction.response.send_message(get_text(lang, "owner_only"), ephemeral=True)
        return

    apg = gd.setdefault("anti_perm_guard", {
        "enabled": True,
        "dangerous_perms": [
            "administrator", "manage_guild", "manage_channels",
            "manage_roles", "ban_members", "kick_members",
            "manage_messages", "mention_everyone",
            "manage_nicknames", "manage_webhooks",
            "manage_emojis_and_stickers",
        ],
        "punishment": "ban",
        "protect_everyone": True,
        "everyone_max_perms": 0,
    })

    if action == "toggle":
        apg["enabled"] = not apg.get("enabled", True)
        status = get_text(lang, "enabled") if apg["enabled"] else get_text(lang, "disabled")
        db.mark_dirty()
        await db.save()
        await interaction.response.send_message(f"🔐 {get_text(lang, 'perm_guard_status')}: **{status}**", ephemeral=True)

    elif action == "protect_everyone":
        apg["protect_everyone"] = not apg.get("protect_everyone", True)
        status = f"✅ {get_text(lang, 'perm_guard_everyone_ban')}" if apg["protect_everyone"] else f"❌ {get_text(lang, 'disabled')}"
        db.mark_dirty()
        await db.save()
        await interaction.response.send_message(f"🛡️ {get_text(lang, 'perm_guard_everyone_status')}: **{status}**", ephemeral=True)

    elif action == "ban":
        apg["punishment"] = "ban"
        db.mark_dirty()
        await db.save()
        await interaction.response.send_message(f"✅ {get_text(lang, 'perm_guard_punishment_ban')}", ephemeral=True)

    elif action == "kick":
        apg["punishment"] = "kick"
        db.mark_dirty()
        await db.save()
        await interaction.response.send_message(f"✅ {get_text(lang, 'perm_guard_punishment_kick')}", ephemeral=True)

    elif action == "settings":
        embed = discord.Embed(
            title=f"🛡️ {get_text(lang, 'perm_guard_settings')}",
            color=BLUE
        )

        enabled = f"✅ {get_text(lang, 'enabled')}" if apg.get("enabled", True) else f"❌ {get_text(lang, 'disabled')}"
        protect_ev = f"✅ {get_text(lang, 'perm_guard_everyone_ban')}" if apg.get("protect_everyone", True) else f"❌ {get_text(lang, 'disabled')}"
        punishment = apg.get("punishment", "ban").upper()

        perms_list = apg.get("dangerous_perms", [])
        perms_text = ", ".join([f"`{p}`" for p in perms_list]) if perms_list else "None"

        embed.add_field(name=get_text(lang, "status"), value=enabled, inline=True)
        embed.add_field(name=get_text(lang, "ban"), value=punishment, inline=True)
        embed.add_field(name=get_text(lang, "protect_everyone"), value=protect_ev, inline=True)
        embed.add_field(
            name=get_text(lang, "perm_guard_protected_perms"),
            value=perms_text,
            inline=False
        )
        embed.add_field(
            name=get_text(lang, "reason"),
            value=get_text(lang, "perm_guard_explanation"),
            inline=False
        )

        embed.set_footer(text=BOT_NAME)
        await interaction.response.send_message(embed=embed, ephemeral=True)


# ═══════════════════════════════════════════════════════════════════════════════
#                     الأحداث - Events
# ═══════════════════════════════════════════════════════════════════════════════

@bot.event
async def on_guild_channel_create(channel):
    if not channel.guild:
        return

    guild_id = channel.guild.id
    gd = db.get(guild_id)
    an = gd.get("anti_nuke", {})

    if channel.guild.id in snapshot_system.restoring:
        return

    if bot_tracker.is_bot_created_channel(guild_id, channel.id):
        bot_tracker.cleanup_channel(guild_id, channel.id)
        channel_protection.track_channel(guild_id, channel.id, channel.name)
        gd.setdefault("channel_names", {})[str(channel.id)] = channel.name
        return

    if not is_protection_enabled(gd, "anti_nuke"):
        channel_protection.track_channel(guild_id, channel.id, channel.name)
        gd.setdefault("channel_names", {})[str(channel.id)] = channel.name
        db.mark_dirty()
        return

    channel_protection.track_channel(guild_id, channel.id, channel.name)
    gd.setdefault("channel_names", {})[str(channel.id)] = channel.name
    db.mark_dirty()

    try:
        entry = await safe_get_audit_entry(channel.guild, discord.AuditLogAction.channel_create, channel.id)
        if not entry or not entry.user:
            return

        user_id = entry.user.id
        user = channel.guild.get_member(user_id)

        if bot.user and user_id == bot.user.id:
            bot_tracker.mark_channel_created(guild_id, channel.id)
            return

        if user and not is_whitelisted(user, gd) and not is_guild_owner(user):
            # تتبع القنوات التي أنشأها هذا المستخدم
            user_created_tracker.track_channel(guild_id, user_id, channel.id)

            # إذا تم معاقبة هذا المستخدم مؤخراً - احذف القناة فقط بصمت
            if user_created_tracker.was_punished(guild_id, user_id):
                bot_tracker.mark_channel_deleted(guild_id, channel.id)
                try:
                    await channel.delete(reason=BOT_NAME)
                except Exception:
                    pass
                return

            is_category = isinstance(channel, discord.CategoryChannel)
            action_type = "channel_create"

            should_punish = check_action_limit(channel.guild, user_id, action_type, gd)
            if should_punish:
                create_action = an.get("channel_create_action", "punish_delete")
                should_delete = "delete" in create_action

                # تعليم المستخدم كمعاقب لمنع المعالجة المتكررة
                user_created_tracker.mark_punished(guild_id, user_id)

                if user.bot:
                    await kick_malicious_bot(channel.guild, user_id, BOT_NAME, gd)
                if should_delete:
                    if is_category:
                        should_delete = an.get("delete_created_categories", True)
                    else:
                        should_delete = an.get("delete_created_channels", True)
                    if should_delete:
                        # حذف فقط القنوات التي أنشأها هذا المستخدم (من التراكر، ليس الـ audit log)
                        user_channels = user_created_tracker.get_user_channels(guild_id, user_id)
                        for cid in list(user_channels):
                            ch = channel.guild.get_channel(cid)
                            if ch and not bot_tracker.is_bot_created_channel(guild_id, cid):
                                bot_tracker.mark_channel_deleted(guild_id, cid)
                                try:
                                    await ch.delete(reason=BOT_NAME)
                                except Exception:
                                    pass
                        user_created_tracker.clear_user(guild_id, user_id)
                if not user.bot:
                    await punish_user(channel.guild, user_id, BOT_NAME, gd)
                return

        type_str = "Category" if isinstance(channel, discord.CategoryChannel) else "Channel"
        await log_system.send_log(channel.guild, gd, "channel_create", f"📺 {type_str} Created", f"{channel.mention}", GREEN, user=entry.user)
    except Exception:
        pass


@bot.event
async def on_guild_channel_delete(channel):
    if not channel.guild:
        return

    guild_id = channel.guild.id
    gd = db.get(guild_id)
    an = gd.get("anti_nuke", {})

    # Cache the channel/category data BEFORE any cleanup for potential restore
    is_category = isinstance(channel, discord.CategoryChannel)
    if is_category:
        cache_category_for_restore(channel, gd)
    else:
        cache_channel_for_restore(channel, gd)

    # BUG FIX #9: Check if bot deleted FIRST, before cleanup removes the tracking!
    if channel.guild.id in snapshot_system.restoring:
        return

    if bot_tracker.is_bot_deleted_channel(guild_id, channel.id):
        bot_tracker.cleanup_channel(guild_id, channel.id)
        user_created_tracker.cleanup_channel(guild_id, channel.id)
        return

    # Now safe to clean up remaining tracking
    bot_tracker.cleanup_channel(guild_id, channel.id)
    user_created_tracker.cleanup_channel(guild_id, channel.id)
    if guild_id in channel_protection.tracked_channels:
        channel_protection.tracked_channels[guild_id].pop(channel.id, None)
    gd.setdefault("channel_names", {}).pop(str(channel.id), None)

    if not is_protection_enabled(gd, "anti_nuke"):
        return

    old_name = channel.name

    try:
        entry = await safe_get_audit_entry(channel.guild, discord.AuditLogAction.channel_delete, channel.id)
        if not entry or not entry.user:
            return

        user_id = entry.user.id
        user = channel.guild.get_member(user_id)

        if bot.user and user_id == bot.user.id:
            return

        abuse_detected = False
        is_mass_delete = False  # تتبع النيوك الجماعي

        if user and not is_whitelisted(user, gd) and not is_guild_owner(user):
            if user.bot:
                await kick_malicious_bot(channel.guild, user_id, BOT_NAME, gd)
                abuse_detected = True
            else:
                action_type = "channel_delete"
                if is_category:
                    action_type = "channel_delete"  # uses same limit for simplicity
                should_punish = check_action_limit(channel.guild, user_id, action_type, gd)
                if should_punish:
                    abuse_detected = True
                    await punish_user(channel.guild, user_id, BOT_NAME, gd)

                # ═══════════════════════════════════════════════════════════
                # كشف النيوك الجماعي - تفعيل الاستعادة الكاملة من السناب شوت
                # ═══════════════════════════════════════════════════════════
                is_mass_delete = snapshot_system.track_delete(guild_id, user_id)
                if is_mass_delete and channel.guild.id not in snapshot_system.restoring:
                    snapshots = gd.get("snapshots", [])
                    if snapshots:
                        snapshot_system.clear_delete_tracker(guild_id, user_id)
                        print(f"[INFO] MASS NUKE DETECTED in {channel.guild.name} by {user_id} - triggering full snapshot restore!")
                        gd["stats"]["attacks_blocked"] = gd["stats"].get("attacks_blocked", 0) + 1
                        db.mark_dirty()

                        # تشغيل الاستعادة الكاملة في الخلفية
                        async def do_mass_restore():
                            try:
                                results = await snapshot_system.smart_restore(channel.guild, snapshots[-1], gd)
                                await log_system.send_log(
                                    channel.guild, gd, "channel_delete",
                                    "🔄 MASS NUKE - Full Snapshot Restore",
                                    f"User: **{user}** ({user_id})\n"
                                    f"Roles: {results.get('roles_created', 0)} created, {results.get('roles_updated', 0)} updated\n"
                                    f"Categories: {results.get('categories_created', 0)} created\n"
                                    f"Channels: {results.get('channels_created', 0)} created, {results.get('channels_updated', 0)} updated"
                                    + (f"\n⚠️ Errors: {len(results.get('errors', []))}" if results.get('errors') else ""),
                                    RED, user=user
                                )
                            except Exception as e:
                                print(f"[ERROR] Mass restore failed: {e}")

                        asyncio.create_task(do_mass_restore())
                    else:
                        # لا يوجد سناب شوت - نستخدم الاستعادة الفردية
                        pass

        # Handle restore based on action config (فقط إذا لم يتم تفعيل الاستعادة الكاملة)
        if not is_mass_delete:
            delete_action = an.get("channel_delete_action", "punish_restore")
        # "restore" = always restore | "punish_restore" = restore + punish | "punish" = punish only
        should_restore = "restore" in delete_action

        # BUG FIX #10: Don't restore deletions by owner or whitelisted members
        if user and (is_guild_owner(user) or is_whitelisted(user, gd)):
            should_restore = False

        if should_restore and channel.guild.id not in snapshot_system.restoring:
            if is_category:
                cat_cache = gd.get("deleted_category_cache", {}).pop(str(channel.id), None)
                db.mark_dirty()
                if cat_cache:
                    restored = await restore_deleted_category(channel.guild, cat_cache, gd)
                    if restored:
                        await log_system.send_log(
                            channel.guild, gd, "channel_delete",
                            "🔄 Category Auto-Restored",
                            f"**{old_name}** restored successfully",
                            GREEN, user=entry.user
                        )
            else:
                ch_cache = gd.get("deleted_channel_cache", {}).pop(str(channel.id), None)
                db.mark_dirty()
                if ch_cache:
                    restored = await restore_deleted_channel(channel.guild, ch_cache, gd)
                    if restored:
                        await log_system.send_log(
                            channel.guild, gd, "channel_delete",
                            "🔄 Channel Auto-Restored",
                            f"**{old_name}** ({restored.mention}) restored successfully",
                            GREEN, user=entry.user
                        )

        type_str = "Category" if is_category else "Channel"
        await log_system.send_log(
            channel.guild, gd, "channel_delete",
            f"🗑️ {type_str} Deleted",
            f"**{old_name}**", RED, user=entry.user
        )
    except Exception:
        pass


@bot.event
async def on_guild_channel_update(before, after):
    if not before.guild:
        return

    guild_id = before.guild.id
    gd = db.get(guild_id)

    if before.guild.id in snapshot_system.restoring:
        return

    if bot_tracker.is_bot_renaming(after.id):
        bot_tracker.clear_renaming(after.id)
        channel_protection.track_channel(guild_id, after.id, after.name)
        gd.setdefault("channel_names", {})[str(after.id)] = after.name
        db.mark_dirty()
        return

    restored = False
    an = gd.get("anti_nuke", {})

    # Detect permission changes on channels
    if before.overwrites != after.overwrites:
        try:
            entry = await safe_get_audit_entry(before.guild, discord.AuditLogAction.channel_update, after.id, limit=5)
            if entry and entry.user:
                user = before.guild.get_member(entry.user.id)
                if user and not is_whitelisted(user, gd) and not is_guild_owner(user):
                    if bot.user and entry.user.id == bot.user.id:
                        pass
                    else:
                        await log_system.send_log(
                            before.guild, gd, "channel_update",
                            "⚠️ Channel Permissions Changed",
                            f"{after.mention} permissions modified by {user.mention}",
                            ORANGE, user=entry.user
                        )
        except Exception:
            pass

    if before.name != after.name:
        old_name = channel_protection.get_old_name(before.guild.id, before.id) or before.name

        try:
            entry = await safe_get_audit_entry(before.guild, discord.AuditLogAction.channel_update, after.id)
            if not entry or not entry.user:
                pass
            else:
                user = before.guild.get_member(entry.user.id)

                await log_system.send_log(
                    before.guild, gd, "channel_update", "📝 Channel Renamed", f"{after.mention}", ORANGE,
                    user=entry.user,
                    fields=[{"name": "Before", "value": old_name}, {"name": "After", "value": after.name}]
                )

                if is_protection_enabled(gd, "name_guard"):
                    if user and not is_whitelisted(user, gd) and not is_guild_owner(user):
                        if bot.user and entry.user.id == bot.user.id:
                            pass
                        else:
                            # حماية تغيير أسماء الرومات = باند فوري + استرجاع الاسم
                            restored = await channel_protection.restore_name(after, old_name, gd)
                            await punish_user(before.guild, user.id, f"{BOT_NAME}: Unauthorized channel name change ({old_name} -> {after.name})", gd)

                            if restored:
                                await log_system.send_log(before.guild, gd, "channel_update", "🔒 Name Changed - BANNED", f"{after.mention} **{old_name}** → **{after.name}**\nتم استرجاع الاسم + باند {user.mention}", RED, user=entry.user)
        except Exception:
            pass

        if not restored:
            channel_protection.track_channel(before.guild.id, after.id, after.name)
            gd.setdefault("channel_names", {})[str(after.id)] = after.name
            db.mark_dirty()


@bot.event
async def on_guild_role_create(role):
    if not role.guild:
        return

    guild_id = role.guild.id
    gd = db.get(guild_id)
    an = gd.get("anti_nuke", {})

    if role.guild.id in snapshot_system.restoring:
        return

    if bot_tracker.is_bot_created_role(guild_id, role.id):
        bot_tracker.cleanup_role(guild_id, role.id)
        return

    if not is_protection_enabled(gd, "anti_nuke"):
        return

    try:
        entry = await safe_get_audit_entry(role.guild, discord.AuditLogAction.role_create, role.id)
        if not entry or not entry.user:
            return

        user_id = entry.user.id
        user = role.guild.get_member(user_id)

        if bot.user and user_id == bot.user.id:
            bot_tracker.mark_role_created(guild_id, role.id)
            return

        if user and not is_whitelisted(user, gd) and not is_guild_owner(user):
            # تتبع الرتب التي أنشأها هذا المستخدم
            user_created_tracker.track_role(guild_id, user_id, role.id)

            # إذا تم معاقبة هذا المستخدم مؤخراً - احذف الرتبة فقط بصمت
            if user_created_tracker.was_punished(guild_id, user_id):
                bot_tracker.mark_role_deleted(guild_id, role.id)
                try:
                    await role.delete(reason=BOT_NAME)
                except Exception:
                    pass
                return

            if user.bot:
                await kick_malicious_bot(role.guild, user_id, BOT_NAME, gd)
                if an.get("delete_created_roles", True):
                    bot_tracker.mark_role_deleted(guild_id, role.id)
                    try:
                        await role.delete(reason=BOT_NAME)
                    except Exception:
                        pass
                return

            should_punish = check_action_limit(role.guild, user_id, "role_create", gd)
            if should_punish:
                role_create_action = an.get("role_create_action", "punish_delete")
                should_delete = "delete" in role_create_action and an.get("delete_created_roles", True)

                # تعليم المستخدم كمعاقب لمنع المعالجة المتكررة
                user_created_tracker.mark_punished(guild_id, user_id)

                if should_delete:
                    # حذف فقط الرتب التي أنشأها هذا المستخدم (من التراكر، ليس الـ audit log)
                    user_roles = user_created_tracker.get_user_roles(guild_id, user_id)
                    for rid in list(user_roles):
                        r = role.guild.get_role(rid)
                        if r and not bot_tracker.is_bot_created_role(guild_id, rid):
                            bot_tracker.mark_role_deleted(guild_id, rid)
                            try:
                                await r.delete(reason=BOT_NAME)
                            except Exception:
                                pass
                    user_created_tracker.clear_user(guild_id, user_id)

                await punish_user(role.guild, user_id, BOT_NAME, gd)
                return

        await log_system.send_log(role.guild, gd, "role_create", "🏷️ Role Created", f"{role.mention}", GREEN, user=entry.user)
    except Exception:
        pass


@bot.event
async def on_guild_role_delete(role):
    if not role.guild:
        return

    guild_id = role.guild.id
    gd = db.get(guild_id)
    an = gd.get("anti_nuke", {})

    # Cache role data for potential restore
    cache_role_for_restore(role, gd)

    # BUG FIX #9: Check if bot deleted FIRST, before cleanup removes the tracking!
    if role.guild.id in snapshot_system.restoring:
        return

    if bot_tracker.is_bot_deleted_role(guild_id, role.id):
        bot_tracker.cleanup_role(guild_id, role.id)
        user_created_tracker.cleanup_role(guild_id, role.id)
        return

    # Now safe to clean up remaining tracking
    bot_tracker.cleanup_role(guild_id, role.id)
    user_created_tracker.cleanup_role(guild_id, role.id)

    if not is_protection_enabled(gd, "anti_nuke"):
        return

    try:
        entry = await safe_get_audit_entry(role.guild, discord.AuditLogAction.role_delete, role.id)
        if not entry or not entry.user:
            return

        user_id = entry.user.id
        user = role.guild.get_member(user_id)

        if bot.user and user_id == bot.user.id:
            return

        abuse_detected = False

        if user and not is_whitelisted(user, gd) and not is_guild_owner(user):
            if user.bot:
                await kick_malicious_bot(role.guild, user_id, BOT_NAME, gd)
                abuse_detected = True
            else:
                should_punish = check_action_limit(role.guild, user_id, "role_delete", gd)
                if should_punish:
                    abuse_detected = True
                    await punish_user(role.guild, user_id, BOT_NAME, gd)

        # Handle restore based on action config
        role_delete_action = an.get("role_delete_action", "punish_restore")
        # "restore" = always restore | "punish_restore" = restore + punish | "punish" = punish only
        should_restore = "restore" in role_delete_action

        # BUG FIX #10: Don't restore deletions by owner or whitelisted members
        if user and (is_guild_owner(user) or is_whitelisted(user, gd)):
            should_restore = False

        if should_restore and role.guild.id not in snapshot_system.restoring:
            role_cache = gd.get("deleted_role_cache", {}).pop(str(role.id), None)
            db.mark_dirty()
            if role_cache:
                restored = await restore_deleted_role(role.guild, role_cache, gd)
                if restored:
                    await log_system.send_log(
                        role.guild, gd, "role_delete",
                        "🔄 Role Auto-Restored",
                        f"**{role.name}** ({restored.mention}) restored successfully",
                        GREEN, user=entry.user
                    )

        await log_system.send_log(role.guild, gd, "role_delete", "🗑️ Role Deleted", f"**{role.name}**", RED, user=entry.user)
    except Exception:
        pass


@bot.event
async def on_guild_role_update(before, after):
    if not before.guild:
        return

    guild_id = before.guild.id
    gd = db.get(guild_id)
    lang = gd.get("language", "en")

    if before.guild.id in snapshot_system.restoring:
        return

    # ═══════════════════════════════════════════════════════════════
    # حماية منح صلاحيات خطيرة (Anti-Permission Guard)
    # ═══════════════════════════════════════════════════════════════
    apg = gd.get("anti_perm_guard", {})
    if apg.get("enabled", True):
        # تحديد الصلاحيات الجديدة الخطيرة
        before_perms = before.permissions
        after_perms = after.permissions

        dangerous_flags = {
            "administrator": discord.Permissions(administrator=True),
            "manage_guild": discord.Permissions(manage_guild=True),
            "manage_channels": discord.Permissions(manage_channels=True),
            "manage_roles": discord.Permissions(manage_roles=True),
            "ban_members": discord.Permissions(ban_members=True),
            "kick_members": discord.Permissions(kick_members=True),
            "manage_messages": discord.Permissions(manage_messages=True),
            "mention_everyone": discord.Permissions(mention_everyone=True),
            "manage_nicknames": discord.Permissions(manage_nicknames=True),
            "manage_webhooks": discord.Permissions(manage_webhooks=True),
            "manage_emojis_and_stickers": discord.Permissions(manage_emojis_and_stickers=True),
        }

        # الصلاحيات الخطيرة المفعّلة حديثاً
        new_dangerous = []
        for perm_name, perm_flag in dangerous_flags.items():
            if perm_name in apg.get("dangerous_perms", []):
                if not getattr(before_perms, perm_name, False) and getattr(after_perms, perm_name, False):
                    new_dangerous.append(perm_name)

        is_everyone = after.is_default()

        # حماية خاصة لـ @everyone - أي صلاحية خطيرة = باند مباشر
        if new_dangerous and (apg.get("protect_everyone", True) or not is_everyone):
            try:
                entry = await safe_get_audit_entry(before.guild, discord.AuditLogAction.role_update, after.id, limit=3)
                if not entry or not entry.user:
                    pass  # لا نستطيع تحديد من قام بالتغيير
                else:
                    user_id = entry.user.id
                    user = before.guild.get_member(user_id)

                    # لا نعاقب البوت نفسه أو صاحب السيرفر
                    if bot.user and user_id == bot.user.id:
                        pass
                    elif user and is_guild_owner(user):
                        pass  # صاحب السيرفر يمكنه فعل أي شيء
                    elif user and not is_whitelisted(user, gd):
                        # التراجع عن الصلاحيات الخطيرة
                        try:
                            new_perms = discord.Permissions(after_perms.value)
                            for perm_name in new_dangerous:
                                setattr(new_perms, perm_name, False)
                            await after.edit(permissions=new_perms, reason=f"{BOT_NAME}: Dangerous permission reverted")
                        except Exception as e:
                            print(f"[WARN] Could not revert permissions on {after.name}: {e}")

                        # عقاب الشخص الذي أعطى الصلاحيات
                        punishment = apg.get("punishment", "ban")
                        is_everyone_violation = is_everyone and apg.get("protect_everyone", True)

                        # إذا كانت @everyone، العقاب مباشر بدون تحقق من العدد
                        if is_everyone_violation:
                            try:
                                await before.guild.ban(
                                    discord.Object(id=user_id),
                                    reason=f"{BOT_NAME}: Granted dangerous perms to @everyone ({', '.join(new_dangerous)})",
                                    delete_message_seconds=86400
                                )
                            except (discord.Forbidden, discord.HTTPException):
                                try:
                                    if user:
                                        await user.kick(reason=f"{BOT_NAME}: Granted dangerous perms to @everyone")
                                except Exception:
                                    pass
                        else:
                            await punish_user(before.guild, user_id, f"{BOT_NAME}: Granted dangerous perms ({', '.join(new_dangerous)})", gd)

                        gd["stats"]["perm_guard_blocked"] = gd["stats"].get("perm_guard_blocked", 0) + 1
                        gd["stats"]["attacks_blocked"] = gd["stats"].get("attacks_blocked", 0) + 1
                        db.mark_dirty()

                        # إرسال لوق
                        perm_names_str = ", ".join(new_dangerous)
                        log_title = get_text(lang, "perm_guard_banned_for_everyone") if is_everyone else get_text(lang, "perm_guard_banned_for_perms")
                        log_desc = (
                            f"Role: **{after.name}** ({after.mention})\n"
                            f"Dangerous perms: **{perm_names_str}**\n"
                            f"Permissions reverted.\n"
                            f"Action taken: **{'BAN' if is_everyone_violation else punishment.upper()}**"
                        )
                        await log_system.send_log(
                            before.guild, gd, "admin_given",
                            f"🚫 {log_title}", log_desc, RED, user=user
                        )
            except Exception as e:
                print(f"[WARN] Anti-perm-guard error: {e}")

    # ═══════════════════════════════════════════════════════════════
    # حماية الأدمن القديمة (Admin Guard)
    # ═══════════════════════════════════════════════════════════════
    # إذا anti_perm_guard فعّل ومعطّل admin_guard يتخطى (anti_perm_guard أشمل)
    if is_protection_enabled(gd, "anti_perm_guard") and apg.get("enabled", True):
        if "administrator" in apg.get("dangerous_perms", []):
            return  # anti_perm_guard يتعامل مع administrator بالفعل

    had_admin = before.permissions.administrator
    has_admin = after.permissions.administrator

    if not had_admin and has_admin:
        if not is_protection_enabled(gd, "admin_guard"):
            return

        try:
            entry = await safe_get_audit_entry(before.guild, discord.AuditLogAction.role_update, after.id, limit=3)
            if not entry or not entry.user:
                return

            user_id = entry.user.id
            user = before.guild.get_member(user_id)

            if bot.user and user_id == bot.user.id:
                return

            if user and not is_whitelisted(user, gd) and not is_guild_owner(user):
                try:
                    perms = after.permissions
                    perms.administrator = False
                    await after.edit(permissions=perms, reason=BOT_NAME)
                    gd["stats"]["perms_removed"] = gd["stats"].get("perms_removed", 0) + 1
                    db.mark_dirty()
                except Exception:
                    pass

                if user.bot:
                    await kick_malicious_bot(before.guild, user_id, BOT_NAME, gd)
                else:
                    await punish_user(before.guild, user_id, BOT_NAME, gd)

            log_user = entry.user if not bot.user or entry.user.id != bot.user.id else None
            await log_system.send_log(before.guild, gd, "admin_given", "🛡️ Admin Grant Blocked",
                                     f"Admin to {after.mention}", RED, user=log_user)
        except Exception:
            pass

    # ═══════════════════════════════════════════════════════════════
    # حماية تغيير اسم الرتب = باند فوري + استرجاع الاسم
    # ═══════════════════════════════════════════════════════════════
    if before.name != after.name:
        try:
            entry = await safe_get_audit_entry(before.guild, discord.AuditLogAction.role_update, after.id, limit=5)
            if entry and entry.user:
                user = before.guild.get_member(entry.user.id)
                if user and not is_whitelisted(user, gd) and not is_guild_owner(user):
                    if not (bot.user and entry.user.id == bot.user.id):
                        # استرجاع الاسم القديم
                        try:
                            await after.edit(name=before.name, reason=f"{BOT_NAME}: Role name restored")
                        except Exception:
                            pass
                        # باند فوري
                        await punish_user(before.guild, entry.user.id, f"{BOT_NAME}: Unauthorized role name change ({before.name} -> {after.name})", gd)
                        await log_system.send_log(
                            before.guild, gd, "role_update",
                            "🔒 Role Name Changed - BANNED",
                            f"**{before.name}** → **{after.name}**\nتم استرجاع الاسم + باند {user.mention if user else entry.user.mention}",
                            RED, user=entry.user
                        )
        except Exception:
            pass


@bot.event
async def on_member_update(before, after):
    if not before.guild:
        return

    guild_id = before.guild.id
    gd = db.get(guild_id)

    if before.guild.id in snapshot_system.restoring:
        return

    if not is_protection_enabled(gd, "role_guard"):
        return

    new_roles = set(after.roles) - set(before.roles)
    if not new_roles:
        return

    try:
        entry = await safe_get_audit_entry(before.guild, discord.AuditLogAction.member_role_update, after.id, limit=5)
        if not entry or not entry.user:
            return

        user_id = entry.user.id
        user = before.guild.get_member(user_id)

        if bot.user and user_id == bot.user.id:
            return

        if after.bot:
            return

        if user and not is_whitelisted(user, gd) and not is_guild_owner(user):
            if user.bot:
                await kick_malicious_bot(before.guild, user_id, BOT_NAME, gd)
            else:
                tracking = gd.setdefault("role_give_tracking", {})
                now = time.time()
                window = gd.get("anti_nuke", {}).get("time_window", 600)

                ut = tracking.setdefault(str(user_id), {"count": 0, "last": 0})
                if now - ut.get("last", 0) > window:
                    ut["count"] = 0

                ut["count"] += len(new_roles)
                ut["last"] = now

                limit = gd.get("anti_nuke", {}).get("role_give_limit", 3)

                if ut["count"] >= limit:
                    await punish_user(before.guild, user_id, BOT_NAME, gd)
                    gd["stats"]["roles_given_blocked"] = gd["stats"].get("roles_given_blocked", 0) + 1
                    db.mark_dirty()

            db.mark_dirty()

        roles_text = ", ".join([r.mention for r in new_roles])
        await log_system.send_log(before.guild, gd, "role_given", "🏷️ Roles Given",
                                 f"{after.mention}: {roles_text}", BLUE, user=user)
    except Exception:
        pass


@bot.event
async def on_webhook_create(webhook):
    if not webhook.guild:
        return

    guild = webhook.guild
    gd = db.get(guild.id)

    if guild.id in snapshot_system.restoring:
        return

    if not is_protection_enabled(gd, "anti_webhook"):
        return

    aw = gd.get("anti_webhook", {})
    if not aw.get("enabled", True):
        return

    lang = gd.get("language", "en")
    punishment = aw.get("punishment", "ban")  # ban or kick

    try:
        # ═══ حذف الويب هوك الجديد أولاً ═══
        webhook_deleted = False
        try:
            await webhook.delete(reason=f"{BOT_NAME}: Unauthorized webhook")
            webhook_deleted = True
        except discord.Forbidden:
            print(f"[ERROR] Cannot delete webhook {webhook.name} - Missing 'Manage Webhooks' permission!")
        except discord.HTTPException as e:
            print(f"[ERROR] Failed to delete webhook {webhook.name}: {e}")
        except Exception as e:
            print(f"[ERROR] Webhook delete error: {e}")

        # ═══ حذف كل الويب هوكات الموجودة في السيرفر ═══
        all_webhooks_deleted = 0
        try:
            async for wh in guild.webhooks():
                try:
                    await wh.delete(reason=f"{BOT_NAME}: All webhooks cleared")
                    all_webhooks_deleted += 1
                except Exception:
                    pass
        except Exception:
            pass

        if webhook_deleted:
            gd["stats"]["webhooks_blocked"] = gd["stats"].get("webhooks_blocked", 0) + 1
        gd["stats"]["webhooks_blocked"] = gd["stats"].get("webhooks_blocked", 0) + all_webhooks_deleted
        db.mark_dirty()

        # ═══ البحث عن من صنع الويب هوك من Audit Log مع إعادة المحاولة ═══
        creator = None
        creator_member = None

        for attempt in range(5):
            if attempt > 0:
                await asyncio.sleep(0.8)
            try:
                entry = await safe_get_audit_entry(guild, discord.AuditLogAction.webhook_create, webhook.id, limit=10)
                if entry and entry.user:
                    creator = entry.user
                    creator_member = guild.get_member(creator.id)
                    break
                # محاولة بديلة: البحث بدون target_id
                if not creator:
                    async for alt_entry in guild.audit_logs(limit=5, action=discord.AuditLogAction.webhook_create):
                        if alt_entry.user and alt_entry.target:
                            try:
                                if str(alt_entry.target.id) == str(webhook.id):
                                    creator = alt_entry.user
                                    creator_member = guild.get_member(creator.id)
                                    break
                            except Exception:
                                pass
                    if creator:
                        break
            except Exception:
                pass

        # ═══ التحقق من الصانع ومعاقبته ═══
        if creator:
            if bot.user and creator.id == bot.user.id:
                # البوت نفسه صنع الويب هوك - لا شيء
                return
            if creator_member and creator_member.id == guild.owner_id:
                # صاحب السيرفر - نحذف الويب هوكات بس بدون عقاب
                await log_system.send_log(
                    guild, gd, "webhook_create",
                    "🌐 All Webhooks Deleted (Owner Created)",
                    f"تم حذف **{all_webhooks_deleted}** ويب هوك (صاحب السيرفر صنع ويب هوك جديد)",
                    ORANGE
                )
                return
            if creator_member and is_whitelisted(creator_member, gd):
                # بالقائمة البيضاء - نحذف الويب هوكات بس بدون عقاب
                await log_system.send_log(
                    guild, gd, "webhook_create",
                    "🌐 All Webhooks Deleted (Whitelisted)",
                    f"تم حذف **{all_webhooks_deleted}** ويب هوك ({creator.mention} بالقائمة البيضاء)",
                    ORANGE, user=creator
                )
                return

            # ═══ معاقبة من صنع الويب هوك ═══
            bot_member = guild.get_member(bot.user.id) if bot.user else None

            if creator_member and creator_member.bot:
                await kick_malicious_bot(guild, creator.id, BOT_NAME, gd)
            elif creator_member and not creator_member.bot:
                if guild.owner_id and creator.id != guild.owner_id:
                    try:
                        if punishment == "ban":
                            if not bot_member or not bot_member.guild_permissions.ban_members:
                                print(f"[WARN] Bot lacks ban_members permission for webhook creator")
                            elif creator_member.top_role and bot_member.top_role and creator_member.top_role.position >= bot_member.top_role.position:
                                print(f"[WARN] Cannot ban webhook creator {creator.name} - higher/equal role")
                            else:
                                await guild.ban(discord.Object(id=creator.id), reason=f"{BOT_NAME}: Unauthorized webhook created", delete_message_seconds=86400)
                        elif punishment == "kick":
                            if not bot_member or not bot_member.guild_permissions.kick_members:
                                print(f"[WARN] Bot lacks kick_members permission for webhook creator")
                            elif creator_member.top_role and bot_member.top_role and creator_member.top_role.position >= bot_member.top_role.position:
                                print(f"[WARN] Cannot kick webhook creator {creator.name} - higher/equal role")
                            else:
                                await creator_member.kick(reason=f"{BOT_NAME}: Unauthorized webhook created")
                    except discord.NotFound:
                        pass
                    except discord.Forbidden:
                        print(f"[WARN] Cannot punish {creator.name} for webhook creation - Missing permissions or hierarchy")
                    except Exception as e:
                        print(f"[WARN] Punish webhook creator error: {e}")
            elif not creator_member:
                try:
                    if punishment == "ban" and bot_member and bot_member.guild_permissions.ban_members:
                        await guild.ban(discord.Object(id=creator.id), reason=f"{BOT_NAME}: Unauthorized webhook created", delete_message_seconds=86400)
                except Exception as e:
                    print(f"[WARN] Punish webhook creator (not in guild) error: {e}")

            await log_system.send_log(
                guild, gd, "webhook_create",
                "🌐 All Webhooks Deleted & Creator Punished",
                f"تم حذف **{all_webhooks_deleted}** ويب هوك" +
                (f"\nCreator: {creator.mention} ({creator.id}) → **{punishment.upper()}**" if creator else ""),
                RED, user=creator
            )
        else:
            print(f"[WARN] Could not find audit entry for webhook {webhook.name} after retries")
            await log_system.send_log(
                guild, gd, "webhook_create",
                "🌐 All Webhooks Deleted",
                f"تم حذف **{all_webhooks_deleted}** ويب هوك (صانع الويب هوك: غير معروف)",
                ORANGE
            )
    except Exception as e:
        print(f"[WARN] Webhook protection error in {guild.name}: {e}")


async def delete_all_webhooks(guild: discord.Guild, gd: dict = None):
    """حذف كل الويب هوكات الموجودة في السيرفر (تُستدعى عند التشغيل وعند الانضمام)"""
    if not gd:
        gd = db.get(guild.id)

    if not is_protection_enabled(gd, "anti_webhook"):
        return

    aw = gd.get("anti_webhook", {})
    if not aw.get("enabled", True):
        return

    if guild.id in snapshot_system.restoring:
        return

    deleted_count = 0
    try:
        async for wh in guild.webhooks():
            try:
                await wh.delete(reason=f"{BOT_NAME}: Webhook protection - cleared all webhooks")
                deleted_count += 1
            except discord.Forbidden:
                print(f"[WARN] Cannot delete webhook {wh.name} in {guild.name} - Missing Manage Webhooks permission")
            except Exception:
                pass
    except Exception:
        pass

    if deleted_count > 0:
        gd["stats"]["webhooks_blocked"] = gd["stats"].get("webhooks_blocked", 0) + deleted_count
        db.mark_dirty()
        lang = gd.get("language", "en")
        print(f"[OK] Deleted {deleted_count} existing webhooks in {guild.name}")
        try:
            await log_system.send_log(
                guild, gd, "webhook_create",
                "🌐 Webhook Cleanup",
                f"تم حذف **{deleted_count}** ويب هوك موجودة مسبقاً (تنظيف تلقائي)",
                ORANGE
            )
        except Exception:
            pass
    return deleted_count


@bot.event
async def on_member_unban(guild: discord.Guild, user):
    """حماية فك الباند - اذا شخص شال باند يبنده و يرجع الباند"""
    if guild.id in snapshot_system.restoring:
        return

    gd = db.get(guild.id)

    if not is_protection_enabled(gd, "anti_nuke"):
        return

    an = gd.get("anti_nuke", {})
    if not an.get("enabled", True):
        return

    try:
        # البحث عن من شال الباند من Audit Log
        entry = await safe_get_audit_entry(guild, discord.AuditLogAction.member_unban, user.id, limit=10)

        if not entry or not entry.user:
            return

        unbanner = entry.user

        # تجاهل البوت وصاحب السيرفر والقائمة البيضاء
        if bot.user and unbanner.id == bot.user.id:
            return
        if unbanner.id == guild.owner_id:
            return

        unbanner_member = guild.get_member(unbanner.id)
        if unbanner_member and is_whitelisted(unbanner_member, gd):
            return

        # اعادة الباند للشخص اللي تم فك بانده
        try:
            await guild.ban(
                discord.Object(id=user.id),
                reason=f"{BOT_NAME}: Anti-Unban - Re-banned {user.name}, unbanned by {unbanner.name}",
                delete_message_seconds=0
            )
        except Exception:
            pass

        # معاقبة من شال الباند
        if unbanner_member and unbanner_member.bot:
            await kick_malicious_bot(guild, unbanner.id, BOT_NAME, gd)
        elif unbanner_member:
            await punish_user(guild, unbanner.id, f"{BOT_NAME}: Anti-Unban Protection", gd)

        gd["stats"]["attacks_blocked"] = gd["stats"].get("attacks_blocked", 0) + 1
        db.mark_dirty()

        await log_system.send_log(
            guild, gd, "member_ban",
            "🔒 Anti-Unban Triggered",
            f"**{unbanner.mention}** ({unbanner.id}) فك باند **{user.name}** ({user.id})\n"
            f"تم اعادة باند {user.mention} ومعاقبة {unbanner.mention}",
            RED, user=unbanner
        )
        print(f"[OK] Anti-Unban: {unbanner.name} tried to unban {user.name} in {guild.name}")
    except Exception as e:
        print(f"[WARN] Anti-Unban error in {guild.name}: {e}")


@bot.event
async def on_member_join(member: discord.Member):
    if not member.guild:
        return

    guild = member.guild
    gd = db.get(guild.id)

    # التحقق من الإغلاق المؤقت - حظر (لا طرد) الأعضاء الجدد مع استثناء المالك والقائمة البيضاء
    if gd.get("lockdown_active"):
        # لا نحظر البوت نفسه أو صاحب السيرفر
        if bot.user and member.id == bot.user.id:
            return
        if member.id == guild.owner_id:
            return
        if is_whitelisted(member, gd):
            return
        try:
            await guild.ban(
                discord.Object(id=member.id),
                reason=f"{BOT_NAME} Lockdown Active",
                delete_message_seconds=0
            )
        except (discord.Forbidden, discord.HTTPException):
            try:
                await member.kick(reason=f"{BOT_NAME} Lockdown Active")
            except Exception:
                pass
        return

    # حماية الغارات
    if is_protection_enabled(gd, "anti_raid"):
        raid_detected = anti_raid.check_raid(guild.id, gd)
        if raid_detected:
            await anti_raid.activate_lockdown(guild, gd)
            await db.save()
            return

    # حماية الحسابات الوهمية
    if is_protection_enabled(gd, "anti_alt"):
        aa = gd.get("anti_alt", {})
        if aa.get("enabled", False) and not member.bot:
            min_age = aa.get("min_account_age", 3)
            try:
                age_seconds = (datetime.datetime.now(datetime.timezone.utc) - member.created_at).total_seconds()
                age = age_seconds / 86400  # Convert to days with decimals for accurate comparison
            except Exception:
                age = 0

            if age < min_age:
                action = aa.get("action", "kick")
                try:
                    if action == "ban":
                        await member.ban(reason=f"{BOT_NAME}: Alt account ({age} days)")
                    else:
                        await member.kick(reason=f"{BOT_NAME}: Alt account ({age} days)")

                    gd["stats"]["alts_blocked"] = gd["stats"].get("alts_blocked", 0) + 1
                    db.mark_dirty()

                    await log_system.send_log(member.guild, gd, "member_join", "👤 Alt Account Blocked",
                        f"**{member}** (age: {age}d)", RED)
                except Exception:
                    pass
                return

    await log_system.send_log(member.guild, gd, "member_join", "👋 Member Joined", f"{member.mention}", GREEN,
        thumbnail=member.display_avatar.url if member.display_avatar else None)

    # حماية البوتات - أي شخص يضيف بوت (ما عدا المالك) يُطرد + البوت يُتبند
    if not member.bot:
        return

    if not is_protection_enabled(gd, "bot_guard"):
        return

    if is_bot_whitelisted(member.id, gd):
        return

    try:
        entry = await safe_get_audit_entry(member.guild, discord.AuditLogAction.bot_add, member.id, limit=3)

        if entry and entry.user:
            adder_id = entry.user.id
            adder = member.guild.get_member(adder_id)

            # صاحب السيرفر فقط يسمح له بإضافة بوتات
            if adder_id == member.guild.owner_id:
                return

            # إذا كان المضيف هو البوت نفسه (استعادة) - نسمح
            if bot.user and adder_id == bot.user.id:
                return

            # إذا كان المضيف في القائمة البيضاء - نسمح
            if adder and is_whitelisted(adder, gd):
                return

            # ═══════════════════════════════════════════════════
            # أي شخص آخر = طرد + باند البوت فوري
            # ═══════════════════════════════════════════════════

            # 1) باند البوت الذي تم إضافته
            try:
                await member.ban(reason=f"{BOT_NAME}: Unauthorized bot added by {adder_id}")
                gd["stats"]["bots_banned"] = gd["stats"].get("bots_banned", 0) + 1
                gd["stats"]["bot_add_blocked"] = gd["stats"].get("bot_add_blocked", 0) + 1
                db.mark_dirty()
            except Exception:
                pass

            # 2) طرد/باند الشخص الذي أضاف البوت
            await punish_user(member.guild, adder_id, f"{BOT_NAME}: Added unauthorized bot ({member.name})", gd)

            gd["stats"]["attacks_blocked"] = gd["stats"].get("attacks_blocked", 0) + 1
            db.mark_dirty()

            await log_system.send_log(
                member.guild, gd, "member_join",
                "🚫 Bot Add BLOCKED",
                f"Bot **{member.name}** تم حظره\n"
                f"الشخص: **{entry.user}** ({adder_id})\n"
                f"تم طرد/باند الشخص + حظر البوت",
                RED, user=entry.user
            )
        else:
            # لا نستطيع تحديد من أضاف البوت - نحظره فقط
            await member.ban(reason=f"{BOT_NAME}: Unauthorized bot (unknown adder)")
            gd["stats"]["bots_banned"] = gd["stats"].get("bots_banned", 0) + 1
            db.mark_dirty()
    except Exception:
        pass


@bot.event
async def on_member_remove(member: discord.Member):
    if not member.guild:
        return

    gd = db.get(member.guild.id)
    await log_system.send_log(member.guild, gd, "member_leave", "👋 Member Left", f"**{member}**", ORANGE,
        thumbnail=member.display_avatar.url if member.display_avatar else None)


@bot.event
async def on_member_ban(guild, user):
    if not guild:
        return

    guild_id = guild.id
    gd = db.get(guild_id)

    if guild.id in snapshot_system.restoring:
        return

    # FIX: Get audit log once and use it for both protection check and logging
    try:
        entry = await safe_get_audit_entry(guild, discord.AuditLogAction.ban, user.id)
        if not entry or not entry.user:
            return

        user_id = entry.user.id
        banner = guild.get_member(user_id)

        # Anti-nuke: Check if ban was malicious
        if is_protection_enabled(gd, "anti_nuke"):
            if bot.user and user_id == bot.user.id:
                return

            if banner and not is_whitelisted(banner, gd) and not is_guild_owner(banner):
                should_punish = check_action_limit(guild, user_id, "ban", gd)
                if should_punish:
                    if banner.bot:
                        await kick_malicious_bot(guild, user_id, BOT_NAME, gd)
                    else:
                        await punish_user(guild, user_id, BOT_NAME, gd)

        # Log the ban event
        await log_system.send_log(guild, gd, "member_ban", "🔨 Banned", f"**{user}**", RED,
            user=entry.user, fields=[{"name": "Reason", "value": entry.reason or "No reason"}])
    except Exception:
        pass


@bot.event
async def on_message_delete(message: discord.Message):
    if not message.guild or message.author.bot:
        return

    gd = db.get(message.guild.id)
    cached = log_system.message_cache.get(message.id, {})

    content = (cached.get("content") or message.content or "Empty")[:500]
    attachments_text = ""
    cached_attachments = cached.get("attachments", [])
    if cached_attachments:
        attachments_text = "\n📎 Attachments: " + ", ".join(cached_attachments[:3])

    await log_system.send_log(message.guild, gd, "message_delete", "🗑️ Message Deleted",
        f"In {message.channel.mention}", RED,
        user=message.author, fields=[{"name": "Content", "value": content + attachments_text}])


@bot.event
async def on_message(message: discord.Message):
    if not message.guild:
        return

    gd = db.get(message.guild.id)
    content = message.content.strip()
    lang = gd.get("language", "en")

    # ═══════════════════════════════════════════════════════════════
    # حماية رسائل البوتات - حذف فوري أي رسالة بوت تحتوي رابط أو منشن
    # ═══════════════════════════════════════════════════════════════
    if message.author.bot:
        if bot.user and message.author.id == bot.user.id:
            return
        if is_bot_whitelisted(message.author.id, gd):
            return
        if not is_protection_enabled(gd, "bot_guard"):
            return

        # حذف رسالة البوت إذا تحتوي رابط أو منشن
        has_link = contains_malicious_links(content)
        has_mention = len(message.mentions) > 0 or message.mention_everyone or "@everyone" in content or "@here" in content

        if has_link or has_mention:
            try:
                await message.delete()
            except Exception:
                pass

            # إذا البوت يرسل منشن = باند فوري + حذف كل رسائله في كل الرومات
            if has_mention:
                bot_to_ban = message.author
                # حذف كل رسائل البوت في كل القنوات (حتى 100 روم)
                deleted_bot_msgs = 0
                for ch in message.guild.text_channels:
                    if deleted_bot_msgs >= 500:
                        break
                    try:
                        async for msg in ch.history(limit=50):
                            if msg.author.id == bot_to_ban.id:
                                try:
                                    await msg.delete()
                                    deleted_bot_msgs += 1
                                except Exception:
                                    pass
                    except Exception:
                        pass

                # باند البوت
                await kick_malicious_bot(message.guild, bot_to_ban.id, f"{BOT_NAME}: Bot sending mentions/links", gd)

                gd["stats"]["spam_blocked"] = gd["stats"].get("spam_blocked", 0) + 1
                db.mark_dirty()

                await log_system.send_log(
                    message.guild, gd, "message_delete",
                    "🤖 Bot Message DELETED & Bot BANNED",
                    f"Bot **{bot_to_ban.name}** sent message with mention/link\n"
                    f"Deleted **{deleted_bot_msgs}** messages across all channels\n"
                    f"Bot has been **BANNED**",
                    RED, user=bot_to_ban
                )
        return

    log_system.cache_message(message)

    # تخطي الأعضاء المصرح لهم (القائمة البيضاء فقط - الإدارة تخضع لحد المنشن)
    member_check = message.guild.get_member(message.author.id)
    if member_check and is_whitelisted(member_check, gd):
        return

    # ═══════════════════════════════════════════════════════════════
    # حماية سبام المنشن - تطبق على الكل حتى الإدارة (2 خلال 10 ثواني = باند فوري)
    # ═══════════════════════════════════════════════════════════════
    ams = gd.get("anti_mention_spam", {})
    if ams.get("enabled", True) and is_protection_enabled(gd, "anti_mention_spam"):
        mention_count = len(message.mentions)
        if "@everyone" in content or "@here" in content:
            mention_count += content.count("@everyone") + content.count("@here")

        if mention_count > 0:
            now = time.time()
            tracking = gd.setdefault("mention_tracking", {})
            user_id = str(message.author.id)

            if user_id not in tracking:
                tracking[user_id] = {"count": 0, "last": 0}

            ut = tracking[user_id]
            time_window = ams.get("time_window", 10)

            if now - ut["last"] > time_window:
                ut["count"] = 0

            ut["count"] += mention_count
            ut["last"] = now

            limit = ams.get("limit", 2)

            if ut["count"] >= limit:
                # حذف رسالة المنشن فوراً
                try:
                    await message.delete()
                except Exception:
                    pass

                # تخطي صاحب السيرفر - لا نعاقبه
                if message.author.id == message.guild.owner_id:
                    return

                # عقاب: باند فوري (مع تايم اوت كبديل لو فشل الباند)
                banned = False
                bot_member = message.guild.me if message.guild.me else None
                try:
                    if bot_member and bot_member.guild_permissions.ban_members:
                        # فحص الرتب: لا نقدر نبند شخص رتبته أعلى أو تساوي رتبة البوت
                        author_member = message.guild.get_member(message.author.id)
                        if not author_member or not author_member.top_role or \
                           (bot_member.top_role and author_member.top_role.position < bot_member.top_role.position):
                            await message.guild.ban(
                                discord.Object(id=message.author.id),
                                reason=f"{BOT_NAME}: Mention Spam ({ut['count']} mentions in {time_window}s)",
                                delete_message_seconds=86400
                            )
                            banned = True
                except discord.NotFound:
                    banned = False
                except discord.Forbidden:
                    banned = False
                except Exception as e:
                    print(f"[WARN] Ban for mention spam failed: {e}")
                    banned = False

                # لو الباند فشل (رتبة أعلى) → تايم اوت كبديل
                if not banned:
                    timeout_duration = ams.get("timeout_duration", 60)
                    timeout_ok = await apply_timeout(message.author, timeout_duration, "Mention Spam", gd)
                    if not timeout_ok:
                        # لو حتى التايم اوت فشل → نزع كل الرتب كبديل أخير
                        author_member = message.guild.get_member(message.author.id)
                        if author_member:
                            await remove_all_roles(author_member, f"{BOT_NAME}: Mention Spam")

                gd["stats"]["spam_blocked"] = gd["stats"].get("spam_blocked", 0) + 1
                gd["stats"]["mention_spam_blocked"] = gd["stats"].get("mention_spam_blocked", 0) + 1
                db.mark_dirty()

                warn_msg = await message.channel.send(
                    f"🚨 {message.author.mention} {get_text(lang, 'spam_detected')}!"
                )
                await asyncio.sleep(3)
                try:
                    await warn_msg.delete()
                except Exception:
                    pass
                return

    # ═══════════════════════════════════════════════════════════════
    # تخطي الإدارة من هنا فصاعداً (روابط، كابس، إلخ - لكن NOT سبام المنشن)
    # ═══════════════════════════════════════════════════════════════
    if message.author.guild_permissions.administrator:
        return

    # حماية الروابط
    al = gd.get("anti_link", {})
    if is_protection_enabled(gd, "anti_link") and al.get("enabled", False):
        if contains_malicious_links(content):
            member = message.guild.get_member(message.author.id)
            if member and not is_whitelisted(member, gd):
                try:
                    await message.delete()
                except Exception:
                    pass

                gd["stats"]["links_blocked"] = gd["stats"].get("links_blocked", 0) + 1
                db.mark_dirty()

                await log_system.send_log(
                    message.guild, gd, "link_blocked",
                    "🔗 Malicious Link Blocked",
                    f"Message by {message.author.mention} in {message.channel.mention}\n"
                    f"Content: {content[:200]}",
                    ORANGE, user=message.author
                )

                warn_msg = await message.channel.send(
                    f"⚠️ {message.author.mention} {get_text(lang, 'link_blocked_msg')}"
                )
                await asyncio.sleep(3)
                try:
                    await warn_msg.delete()
                except Exception:
                    pass
                return

    # حماية سبام الرسائل
    ams_msg = gd.get("anti_message_spam", {})
    if ams_msg.get("enabled", True):
        now = time.time()
        spam_tracking = gd.setdefault("spam_tracking", {})
        user_id = str(message.author.id)

        if user_id not in spam_tracking:
            spam_tracking[user_id] = {"messages": [], "warned": False, "last_action": 0}

        ut = spam_tracking[user_id]

        # تجاهل إذا تم معاقبته مؤخراً (خلال 10 ثواني) لمنع الرate limit
        if now - ut.get("last_action", 0) < 10:
            return

        time_window = ams_msg.get("time_window", 5)

        ut["messages"] = [t for t in ut["messages"] if now - t < time_window]
        ut["messages"].append(now)

        limit = ams_msg.get("limit", 5)

        if len(ut["messages"]) > limit:
            # تسجيل وقت المعاقبة
            ut["last_action"] = now

            # حذف الرسائل بحد أقصى 5 مع تأخير بسيط بين كل حذف
            deleted_count = 0
            try:
                async for msg in message.channel.history(limit=limit + 2):
                    if msg.author.id == message.author.id and deleted_count < limit:
                        try:
                            await msg.delete()
                            deleted_count += 1
                        except discord.NotFound:
                            pass
                        except Exception:
                            pass
            except Exception:
                pass

            timeout_duration = ams_msg.get("timeout_duration", 10)
            await apply_timeout(message.author, timeout_duration, "Message Spam", gd)

            gd["stats"]["spam_blocked"] = gd["stats"].get("spam_blocked", 0) + 1
            db.mark_dirty()

            try:
                warn_msg = await message.channel.send(
                    f"🚨 {message.author.mention} {get_text(lang, 'spam_detected')} - {get_text(lang, 'timeout_applied')}: {timeout_duration} min"
                )
                await asyncio.sleep(3)
                try:
                    await warn_msg.delete()
                except Exception:
                    pass
            except Exception:
                pass

            ut["messages"] = []
            return

    # حماية الأحرف الكبيرة (anti_caps)
    ac = gd.get("anti_caps", {})
    if ac.get("enabled", False) and is_protection_enabled(gd, "anti_caps"):
        if len(content) >= ac.get("min_length", 10):
            alpha_chars = [c for c in content if c.isalpha()]
            if alpha_chars:
                caps_ratio = sum(1 for c in alpha_chars if c.isupper()) / len(alpha_chars) * 100
                if caps_ratio >= ac.get("min_caps_percent", 70):
                    action = ac.get("action", "delete")
                    if action == "delete":
                        try:
                            await message.delete()
                        except Exception:
                            pass
                    elif action == "timeout":
                        await apply_timeout(message.author, ac.get("timeout_duration", 5), "Caps Spam", gd)
                    elif action == "warn":
                        warnings = gd.setdefault("warnings", {})
                        user_warnings = warnings.setdefault(str(message.author.id), [])
                        user_warnings.append({
                            "reason": get_text(lang, "caps_detected"),
                            "moderator_id": bot.user.id if bot.user else 0,
                            "timestamp": int(time.time()),
                        })
                        db.mark_dirty()
                    gd["stats"]["spam_blocked"] = gd["stats"].get("spam_blocked", 0) + 1
                    db.mark_dirty()
                    await log_system.send_log(
                        message.guild, gd, "caps_detected",
                        f"🔠 {get_text(lang, 'caps_detected')}",
                        f"By {message.author.mention} in {message.channel.mention}\nCaps ratio: {caps_ratio:.0f}%",
                        ORANGE, user=message.author
                    )
                    warn_msg = await message.channel.send(f"🔠 {message.author.mention} {get_text(lang, 'caps_detected')}")
                    await asyncio.sleep(3)
                    try:
                        await warn_msg.delete()
                    except Exception:
                        pass
                    return

    # حماية النص المشوه (anti_zalgo)
    az = gd.get("anti_zalgo", {})
    if az.get("enabled", True) and is_protection_enabled(gd, "anti_zalgo"):
        max_chars = az.get("max_combining_chars", 15)
        if has_zalgo(content, max_chars):
            try:
                await message.delete()
            except Exception:
                pass
            gd["stats"]["spam_blocked"] = gd["stats"].get("spam_blocked", 0) + 1
            db.mark_dirty()
            await log_system.send_log(
                message.guild, gd, "zalgo_detected",
                f"🌀 {get_text(lang, 'zalgo_detected')}",
                f"By {message.author.mention} in {message.channel.mention}",
                ORANGE, user=message.author
            )
            warn_msg = await message.channel.send(f"🌀 {message.author.mention} {get_text(lang, 'zalgo_detected')}")
            await asyncio.sleep(3)
            try:
                await warn_msg.delete()
            except Exception:
                pass
            return

    # حماية سبام الإيموجي (anti_emoji_spam)
    aes = gd.get("anti_emoji_spam", {})
    if aes.get("enabled", False) and is_protection_enabled(gd, "anti_emoji_spam"):
        emoji_count = count_emojis(content)
        if emoji_count > aes.get("max_emojis", 15):
            action = aes.get("action", "delete")
            if action == "delete":
                try:
                    await message.delete()
                except Exception:
                    pass
            elif action == "timeout":
                await apply_timeout(message.author, 5, "Emoji Spam", gd)
            gd["stats"]["spam_blocked"] = gd["stats"].get("spam_blocked", 0) + 1
            db.mark_dirty()
            await log_system.send_log(
                message.guild, gd, "emoji_spam_detected",
                f"😀 {get_text(lang, 'emoji_spam_detected')}",
                f"By {message.author.mention} in {message.channel.mention}\nEmojis: {emoji_count}",
                ORANGE, user=message.author
            )
            warn_msg = await message.channel.send(f"😀 {message.author.mention} {get_text(lang, 'emoji_spam_detected')}")
            await asyncio.sleep(3)
            try:
                await warn_msg.delete()
            except Exception:
                pass
            return

    # حماية سبام الملفات (anti_file_spam)
    afs = gd.get("anti_file_spam", {})
    if afs.get("enabled", False) and is_protection_enabled(gd, "anti_file_spam"):
        file_count = len(message.attachments) if message.attachments else 0
        if file_count > afs.get("max_files", 5):
            action = afs.get("action", "delete")
            if action == "delete":
                try:
                    await message.delete()
                except Exception:
                    pass
            elif action == "timeout":
                await apply_timeout(message.author, 5, "File Spam", gd)
            gd["stats"]["spam_blocked"] = gd["stats"].get("spam_blocked", 0) + 1
            db.mark_dirty()
            await log_system.send_log(
                message.guild, gd, "file_spam_detected",
                f"📎 {get_text(lang, 'file_spam_detected')}",
                f"By {message.author.mention} in {message.channel.mention}\nFiles: {file_count}",
                ORANGE, user=message.author
            )
            warn_msg = await message.channel.send(f"📎 {message.author.mention} {get_text(lang, 'file_spam_detected')}")
            await asyncio.sleep(3)
            try:
                await warn_msg.delete()
            except Exception:
                pass
            return

    # حماية المنشن الجماعي (anti_mass_mention)
    amm = gd.get("anti_mass_mention", {})
    if amm.get("enabled", True) and is_protection_enabled(gd, "anti_mass_mention"):
        has_mass = False
        if amm.get("block_everyone", True) and ("@everyone" in content or "@here" in content):
            has_mass = True
        if not has_mass and message.mention_everyone:
            has_mass = True
        if has_mass:
            try:
                await message.delete()
            except Exception:
                pass
            await apply_timeout(message.author, 5, "Mass Mention", gd)
            gd["stats"]["spam_blocked"] = gd["stats"].get("spam_blocked", 0) + 1
            db.mark_dirty()
            await log_system.send_log(
                message.guild, gd, "mass_mention_detected",
                f"📢 {get_text(lang, 'mass_mention_detected')}",
                f"By {message.author.mention} in {message.channel.mention}",
                RED, user=message.author
            )
            warn_msg = await message.channel.send(f"📢 {message.author.mention} {get_text(lang, 'mass_mention_detected')}")
            await asyncio.sleep(3)
            try:
                await warn_msg.delete()
            except Exception:
                pass
            return


@bot.event
async def on_guild_update(before: discord.Guild, after: discord.Guild):
    """حماية تغيير اسم السيرفر - باند فوري"""
    if before.name == after.name:
        return

    gd = db.get(after.id)
    lang = gd.get("language", "en")

    sng = gd.get("anti_server_name_guard", {})
    if not sng.get("enabled", True):
        return

    if after.id in snapshot_system.restoring:
        return

    old_name = before.name

    try:
        entry = await safe_get_audit_entry(after, discord.AuditLogAction.guild_update, after.id, limit=5)
        if not entry or not entry.user:
            return

        user_id = entry.user.id
        user = after.get_member(user_id)

        if bot.user and user_id == bot.user.id:
            return

        if user and is_guild_owner(user):
            return

        if user and is_whitelisted(user, gd):
            return

        # Ban the person who changed the server name
        punishment = sng.get("punishment", "ban")
        if user and not user.bot:
            if punishment == "ban":
                try:
                    await after.ban(
                        discord.Object(id=user_id),
                        reason=f"{BOT_NAME}: Server name changed from '{old_name}' to '{after.name}'",
                        delete_message_seconds=86400
                    )
                except (discord.Forbidden, discord.HTTPException):
                    try:
                        await user.kick(reason=f"{BOT_NAME}: Server name changed")
                    except Exception:
                        pass
            elif punishment == "kick":
                try:
                    await user.kick(reason=f"{BOT_NAME}: Server name changed")
                except Exception:
                    pass

        gd["stats"]["attacks_blocked"] = gd["stats"].get("attacks_blocked", 0) + 1
        gd["stats"]["server_names_protected"] = gd["stats"].get("server_names_protected", 0) + 1
        db.mark_dirty()

        # Try to revert the server name
        try:
            await after.edit(name=old_name, reason=f"{BOT_NAME}: Server name restored")
            await log_system.send_log(
                after, gd, "channel_update",
                f"🔤 {get_text(lang, 'server_name_changed')}",
                f"Old name: **{old_name}**\nNew name: **{after.name}** (reverted)\n"
                f"User: {user.mention if user else f'`{user_id}`'}\n"
                f"Action: **{punishment.upper()}**",
                RED, user=user
            )
        except (discord.Forbidden, discord.HTTPException) as e:
            await log_system.send_log(
                after, gd, "channel_update",
                f"🔤 {get_text(lang, 'server_name_changed')}",
                f"Old name: **{old_name}**\nNew name: **{after.name}** (could not revert: {e})\n"
                f"User: {user.mention if user else f'`{user_id}`'}\n"
                f"Action: **{punishment.upper()}**",
                RED, user=user
            )
    except Exception as e:
        print(f"[WARN] Server name guard error: {e}")


@bot.event
async def on_guild_join(guild: discord.Guild):
    gd = db.get(guild.id)

    # FIX: Fetch channels from API for complete data instead of using cache
    try:
        channels = await guild.fetch_channels()
    except Exception:
        channels = guild.channels

    # تتبع جميع القنوات الموجودة
    for channel in channels:
        if not isinstance(channel, discord.CategoryChannel):
            channel_protection.track_channel(guild.id, channel.id, channel.name)
            gd.setdefault("channel_names", {})[str(channel.id)] = channel.name

    db.mark_dirty()
    print(f"[INFO] Joined guild: {guild.name} ({guild.id}) - Tracked {len(channels)} channels")

    # حذف كل الويب هوكات الموجودة عند الانضمام
    try:
        await delete_all_webhooks(guild, gd)
    except Exception as e:
        print(f"[WARN] Webhook cleanup error for {guild.name}: {e}")


@bot.event
async def on_guild_remove(guild):
    gid = str(guild.id)
    if gid in db.data.get("guilds", {}):
        del db.data["guilds"][gid]
        db.mark_dirty()
    if guild.id in channel_protection.tracked_channels:
        del channel_protection.tracked_channels[guild.id]
    snapshot_system.restoring.discard(guild.id)
    anti_raid.lockdown_active.pop(guild.id, None)
    anti_raid.locked_text_channels.pop(guild.id, None)
    anti_raid.locked_voice_channels.pop(guild.id, None)
    anti_raid.join_cache.pop(guild.id, None)
    print(f"[INFO] Cleaned up data for guild: {guild.name} ({guild.id})")


@bot.event
async def on_error(event, *args, **kwargs):
    import traceback
    print(f"[ERROR] Event error in {event}: {args} {kwargs}")
    traceback.print_exc()
    # أيضاً طباعة الـ traceback كاملاً في سطر واحد لتسهيل القراءة
    try:
        tb_str = traceback.format_exc()
        print(f"[ERROR] Full traceback: {tb_str}")
    except Exception:
        pass


# ═══════════════════════════════════════════════════════════════════════════════
#                     تشغيل البوت - Bot Startup
# ═══════════════════════════════════════════════════════════════════════════════

@bot.event
async def on_ready():
    print("=" * 60)
    print(f"     {BOT_NAME} - Security & Backup Bot")
    print("=" * 60)
    print(f"  Bot: {bot.user.name}")
    print(f"  Servers: {len(bot.guilds)}")
    print(f"  Users: {len(bot.users)}")
    print(f"  Support: {SUPPORT_SERVER}")
    print("=" * 60)

    # تتبع القنوات في كل السيرفرات + معالجة القفل العالق + حذف كل الويب هوكات
    for guild in bot.guilds:
        gd = db.get(guild.id)
        # FIX: Fetch channels from API for complete data
        try:
            channels = await guild.fetch_channels()
        except Exception:
            channels = guild.channels
        for channel in channels:
            if not isinstance(channel, discord.CategoryChannel):
                channel_protection.track_channel(guild.id, channel.id, channel.name)
                gd.setdefault("channel_names", {})[str(channel.id)] = channel.name
        # حذف كل الويب هوكات الموجودة عند التشغيل
        try:
            await delete_all_webhooks(guild, gd)
        except Exception as e:
            print(f"[WARN] Webhook cleanup error for {guild.name}: {e}")
        # معالجة القفل العالق (إذا أُعيد تشغيل البوت أثناء القفل)
        anti_raid.sync_from_db(guild.id, gd)
        if gd.get("lockdown_active") and anti_raid.is_lockdown_active(guild.id):
            print(f"[WARN] Active lockdown detected for {guild.name} - restoring...")
        elif gd.get("lockdown_active") and not anti_raid.is_lockdown_active(guild.id):
            # القفل انتهى لكن البيانات لم تُحدث
            print(f"[INFO] Stale lockdown cleaned up for {guild.name}")
            try:
                await anti_raid.deactivate_lockdown(guild, gd)
            except Exception as e:
                print(f"[WARN] Could not deactivate stale lockdown for {guild.name}: {e}")
    db.mark_dirty()
    await db.save()

    # تسجيل أوامر Slash
    try:
        synced = await bot.tree.sync()
        print(f"[OK] Synced {len(synced)} slash commands")
    except Exception as e:
        print(f"[WARN] Command sync error: {e}")

    # حالة متحركة
    async def rotating_status():
        while not bot.is_closed():
            try:
                guild_count = len(bot.guilds)
                statuses = [
                    f"🛡️ Protecting {guild_count} servers",
                    f"📊 {guild_count} servers secured",
                    f"💾 Auto-Restore ready",
                    f"🔒 Security active",
                ]
                for status in statuses:
                    if bot.is_closed():
                        break
                    activity = discord.Activity(type=discord.ActivityType.watching, name=status)
                    await bot.change_presence(status=discord.Status.online, activity=activity)
                    await asyncio.sleep(15)
            except Exception:
                await asyncio.sleep(30)

    asyncio.create_task(rotating_status())

    # حفظ تلقائي كل 30 ثانية
    async def auto_save_loop():
        while not bot.is_closed():
            await asyncio.sleep(30)
            await db.save()

    asyncio.create_task(auto_save_loop())

    # فحص انتهاء الإغلاق المؤقت
    async def lockdown_check_loop():
        while not bot.is_closed():
            await asyncio.sleep(10)
            for guild in bot.guilds:
                gd = db.get(guild.id)
                if gd.get("lockdown_active"):
                    until = gd.get("lockdown_until")
                    if until and time.time() > until:
                        await anti_raid.deactivate_lockdown(guild, gd)
                        await db.save()

    asyncio.create_task(lockdown_check_loop())

    # سناب شوت تلقائي عند التشغيل + كل 6 ساعات
    async def auto_snapshot_loop():
        await asyncio.sleep(60)  # انتظر دقيقة بعد التشغيل
        for guild in bot.guilds:
            try:
                await auto_snapshot_guild(guild)
            except Exception as e:
                print(f"[WARN] Initial snapshot error for {guild.name}: {e}")
        # ثم كل 6 ساعات
        while not bot.is_closed():
            await asyncio.sleep(6 * 3600)
            for guild in bot.guilds:
                try:
                    await auto_snapshot_guild(guild)
                except Exception as e:
                    print(f"[WARN] Periodic snapshot error for {guild.name}: {e}")

    asyncio.create_task(auto_snapshot_loop())

    print("[OK] Bot is ready!")


# ═══════════════════════════════════════════════════════════════════════════════
#                         تشغيل - Run
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print(f"[START] {BOT_NAME} starting...")
    try:
        bot.run(TOKEN)
    except Exception as e:
        print(f"[FATAL] Failed to start: {e}")
