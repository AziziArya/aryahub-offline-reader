"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Minimal translation layer (Persian + English). Add a language by adding a dict to _T.
"""
from __future__ import annotations

_lang = "en"

_T: dict[str, dict[str, str]] = {
"en": {
 "subtitle": "Offline neural voice · 100% local",
 "ready": "Ready", "loading": "Loading voice engine…", "processing": "Processing", "reading": "Reading",
 "paused": "Paused", "error": "Error", "stopped": "Stopped",
 "play": "Play", "pause": "Pause", "resume": "Resume", "stop": "Stop", "restart": "Restart", "next": "Next passage",
 "settings": "Settings", "about": "About", "speech_rate": "Speech Rate", "voice": "Voice", "volume": "Volume",
 "hotkey": "Hotkey", "text_title": "Text", "text_placeholder": "Select English text in any PDF reader and press {hotkey} — or paste text here and press Play.",
 "chars": "{n} characters", "passage": "Passage {i} / {n}",
 "read_selection": "Read Selection", "show_window": "Show Window", "exit": "Exit",
 "privacy_badge": "🔒 100% local — no internet needed",
 "privacy1": "All speech processing is performed locally on this device.",
 "privacy2": "No internet connection is required for speech generation.",
 "privacy3": "Your text is never sent anywhere, never logged and never stored.",
 "developed_by": "Developed by", "website": "Website", "all_rights": "All Rights Reserved.", "version": "Version",
 "third_party": "Third-party components keep their own licenses (see THIRD_PARTY_NOTICES.txt).",
 "open_logs": "Open Logs", "close": "Close", "ok": "OK", "cancel": "Cancel",
 "err_engine_title": "Voice engine unavailable",
 "err_engine": "TTS engine could not be initialized.\n\nPlease verify that the local voice model is installed correctly.",
 "err_no_selection": "No selected text was detected. Select some text first, then press {hotkey}.",
 "err_nontext": "The selection is not text (image or file). Select text instead.",
 "err_keys_held": "Please release the hotkey keys and try again.",
 "err_busy": "The clipboard is busy. Try again.",
 "err_audio": "Audio output failed. Check your speakers/output device.",
 "err_no_text": "There is no text to read.",
 "err_hotkey_conflict": "This hotkey is already used by another application. Choose another one.",
 "err_hotkey_invalid": "Invalid hotkey. Use at least one modifier (Ctrl/Alt/Shift) plus a key.",
 "err_hotkey_startup": "The global hotkey {hotkey} could not be registered (used by another app?). Change it in Settings.",
 "err_generic": "Something went wrong. Details were written to the log.",
 "general": "General", "tts_tab": "Voice", "hotkey_tab": "Hotkey", "appearance": "Appearance", "text_tab": "Text", "privacy": "Privacy",
 "start_with_windows": "Start with Windows", "start_dev_only": "(available in the installed EXE only)",
 "minimize_to_tray": "Minimize to tray", "close_to_tray": "Close to tray", "launch_minimized": "Launch minimized",
 "device": "Device", "device_auto": "Auto", "device_cpu": "CPU", "device_gpu": "GPU",
 "device_note": "Applied on next launch. GPU needs the onnxruntime GPU build; otherwise CPU is used automatically.",
 "pitch_note": "Pitch control is not offered: the Kokoro engine does not support it.",
 "theme": "Theme", "theme_dark": "Dark", "theme_light": "Light", "theme_system": "System",
 "accent": "Accent", "accent_blue": "Blue", "accent_purple": "Purple", "accent_green": "Green", "accent_orange": "Orange",
 "language": "Language", "lang_auto": "Auto (Windows)", "lang_fa": "فارسی", "lang_en": "English",
 "lang_note": "Language changes fully apply after restart.",
 "read_hotkey": "Read-selection hotkey", "hotkey_hint": "Press the new key combination",
 "restore_clipboard": "Restore my clipboard after reading",
 "dehyphenate": "Join words split by hyphenation (inter-/national)", "strip_page_numbers": "Ignore page numbers",
 "remove_headers": "Ignore repeated headers/footers",
 "tray_tip": "{app} — {state}", "engine_info": "Engine: {name} · {device}",
 "logs_folder": "Open logs folder", "apply": "Apply",
 "shortcuts": "Space: pause/resume · Esc: stop · {settings}: settings",
},
"fa": {
 "subtitle": "صدای عصبی آفلاین · کاملاً محلی",
 "ready": "آماده", "loading": "در حال بارگذاری موتور صدا…", "processing": "در حال پردازش", "reading": "در حال خواندن",
 "paused": "مکث", "error": "خطا", "stopped": "توقف",
 "play": "پخش", "pause": "مکث", "resume": "ادامه", "stop": "توقف", "restart": "شروع مجدد", "next": "بخش بعدی",
 "settings": "تنظیمات", "about": "درباره برنامه", "speech_rate": "سرعت خواندن", "voice": "صدا", "volume": "بلندی صدا",
 "hotkey": "میانبر", "text_title": "متن", "text_placeholder": "متن انگلیسی را در هر PDF Reader انتخاب کنید و {hotkey} را بزنید — یا متن را اینجا Paste کنید و پخش را بزنید.",
 "chars": "{n} کاراکتر", "passage": "بخش {i} از {n}",
 "read_selection": "خواندن متن انتخاب‌شده", "show_window": "نمایش پنجره", "exit": "خروج",
 "privacy_badge": "🔒 کاملاً محلی — بدون نیاز به اینترنت",
 "privacy1": "تمام پردازش گفتار روی همین دستگاه انجام می‌شود.",
 "privacy2": "برای تولید صدا نیازی به اتصال اینترنت نیست.",
 "privacy3": "متن شما هرگز ارسال، ثبت در لاگ یا ذخیره نمی‌شود.",
 "developed_by": "طراحی و توسعه", "website": "وب‌سایت", "all_rights": "تمامی حقوق محفوظ است.", "version": "نسخه",
 "third_party": "اجزای شخص ثالث لایسنس خودشان را حفظ می‌کنند (THIRD_PARTY_NOTICES.txt).",
 "open_logs": "باز کردن لاگ‌ها", "close": "بستن", "ok": "تأیید", "cancel": "انصراف",
 "err_engine_title": "موتور صدا در دسترس نیست",
 "err_engine": "موتور TTS راه‌اندازی نشد.\n\nلطفاً بررسی کنید مدل صدای محلی به‌درستی نصب شده باشد.",
 "err_no_selection": "متن انتخاب‌شده‌ای پیدا نشد. ابتدا متن را انتخاب کنید، سپس {hotkey} را بزنید.",
 "err_nontext": "انتخاب شما متن نیست (تصویر یا فایل). لطفاً متن انتخاب کنید.",
 "err_keys_held": "لطفاً کلیدهای میانبر را رها کنید و دوباره تلاش کنید.",
 "err_busy": "کلیپ‌بورد در حال استفاده است. دوباره تلاش کنید.",
 "err_audio": "پخش صدا ناموفق بود. خروجی صدا را بررسی کنید.",
 "err_no_text": "متنی برای خواندن وجود ندارد.",
 "err_hotkey_conflict": "این میانبر توسط برنامه دیگری استفاده می‌شود. میانبر دیگری انتخاب کنید.",
 "err_hotkey_invalid": "میانبر نامعتبر است. حداقل یک کلید Ctrl/Alt/Shift و یک کلید دیگر لازم است.",
 "err_hotkey_startup": "میانبر سراسری {hotkey} ثبت نشد (شاید برنامه دیگری از آن استفاده می‌کند). از تنظیمات تغییرش دهید.",
 "err_generic": "مشکلی رخ داد. جزئیات در لاگ ثبت شد.",
 "general": "عمومی", "tts_tab": "صدا", "hotkey_tab": "میانبر", "appearance": "ظاهر", "text_tab": "متن", "privacy": "حریم خصوصی",
 "start_with_windows": "اجرا همراه ویندوز", "start_dev_only": "(فقط در نسخه EXE نصب‌شده)",
 "minimize_to_tray": "کوچک‌سازی به System Tray", "close_to_tray": "بستن به System Tray", "launch_minimized": "اجرا به‌صورت کوچک‌شده",
 "device": "دستگاه پردازش", "device_auto": "خودکار", "device_cpu": "CPU", "device_gpu": "GPU",
 "device_note": "با اجرای بعدی اعمال می‌شود. GPU به نسخه‌ی GPU کتابخانه onnxruntime نیاز دارد؛ در غیر این صورت خودکار CPU استفاده می‌شود.",
 "pitch_note": "کنترل Pitch ارائه نمی‌شود: موتور Kokoro از آن پشتیبانی نمی‌کند.",
 "theme": "پوسته", "theme_dark": "تیره", "theme_light": "روشن", "theme_system": "سیستم",
 "accent": "رنگ تأکید", "accent_blue": "آبی", "accent_purple": "بنفش", "accent_green": "سبز", "accent_orange": "نارنجی",
 "language": "زبان", "lang_auto": "خودکار (ویندوز)", "lang_fa": "فارسی", "lang_en": "English",
 "lang_note": "تغییر زبان پس از راه‌اندازی مجدد کاملاً اعمال می‌شود.",
 "read_hotkey": "میانبر خواندن انتخاب", "hotkey_hint": "ترکیب کلید جدید را فشار دهید",
 "restore_clipboard": "بازگرداندن کلیپ‌بورد پس از خواندن",
 "dehyphenate": "اتصال کلمات شکسته‌شده با خط‌تیره (inter-/national)", "strip_page_numbers": "نادیده گرفتن شماره صفحه",
 "remove_headers": "نادیده گرفتن Header/Footer تکراری",
 "tray_tip": "{app} — {state}", "engine_info": "موتور: {name} · {device}",
 "logs_folder": "باز کردن پوشه لاگ‌ها", "apply": "اعمال",
 "shortcuts": "Space: مکث/ادامه · Esc: توقف · {settings}: تنظیمات",
},
}


def set_language(lang: str) -> None:
    global _lang
    _lang = lang if lang in _T else "en"


def language() -> str:
    return _lang


def tr(key: str, **kw) -> str:
    s = _T[_lang].get(key) or _T["en"].get(key) or key
    return s.format(**kw) if kw else s
