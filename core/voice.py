"""Spoken result in Bengali, Hindi or English (needs internet for gTTS).

Ask a native speaker to check these sentences before field use.
"""
import io

LANGS = {"Bengali": "bn", "Hindi": "hi", "English": "en"}

MESSAGES = {
    "green": {
        "en": "Routine. Continue regular check-ups.",
        "hi": "सामान्य। नियमित जाँच जारी रखें।",
        "bn": "স্বাভাবিক। নিয়মিত চেক-আপ চালিয়ে যান।",
    },
    "yellow": {
        "en": "Recheck soon. Please repeat the check or get a test within a week.",
        "hi": "जल्द दोबारा जाँच करें। एक सप्ताह के भीतर जाँच दोहराएँ।",
        "bn": "শীঘ্রই আবার পরীক্ষা করুন। এক সপ্তাহের মধ্যে পরীক্ষাটি আবার করুন।",
    },
    "red": {
        "en": "Refer now to the nearest PHC or CHC.",
        "hi": "तुरंत नज़दीकी पीएचसी या सीएचसी भेजें।",
        "bn": "এখনই নিকটতম পিএইচসি বা সিএইচসি-তে পাঠান।",
    },
    None: {
        "en": "Not enough results yet.",
        "hi": "अभी पर्याप्त परिणाम नहीं हैं।",
        "bn": "এখনও যথেষ্ট ফলাফল নেই।",
    },
}


def message(status, lang_code: str) -> str:
    return MESSAGES.get(status, MESSAGES[None])[lang_code]


def speak(status, lang_code: str):
    """MP3 bytes, or None if gTTS is not installed or offline."""
    try:
        from gtts import gTTS
        buf = io.BytesIO()
        gTTS(message(status, lang_code), lang=lang_code).write_to_fp(buf)
        return buf.getvalue()
    except Exception:
        return None
