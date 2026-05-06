# accounts/sms.py
import requests
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

def get_eskiz_token():
    """Email va password orqali token olish"""
    url = "https://notify.eskiz.uz/api/auth/login"
    
    payload = {
        "email": 'mustafoyevalibek90@gmall.com',
        "password": 'S6Jpo5EKWY72AnIe7OU9z1mP79ahZmNMTPpBibHo'
    }
    
    try:
        response = requests.post(url, data=payload, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("status") == "success" or "token" in data.get("data", {}):
            token = data["data"]["token"]
            # Tokenni settings yoki cache ga saqlash mumkin (ixtiyoriy)
            return token
        else:
            logger.error(f"Eskiz token olishda xato: {data}")
            return None
            
    except Exception as e:
        logger.error(f"Eskiz token olishda xatolik: {e}")
        return None


def send_otp_sms(phone, otp_code):
    """
    OTP kodni SMS orqali yuborish
    """
    token = get_eskiz_token()
    if not token:
        logger.error("SMS yuborilmadi: Token olinmadi")
        return False

    url = "https://notify.eskiz.uz/api/message/sms/send"
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    payload = {
        "mobile_phone": str(phone).replace("+", ""),  # +998901234567 → 998901234567
        "message": f"Kodni hech kimga bermang! Kamarbastaman tizimidan ro'yxatdan o'tish uchun tasdiqlash kodi: {otp_code}",
        "from": "4546",   # yoki o'zingizning ro'yxatdan o'tgan sender nomi
        "callback_url": None
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=15)
        result = response.json()
        
        if response.status_code == 200 and result.get("status") == "success":
            logger.info(f"SMS muvaffaqiyatli yuborildi: {phone}")
            return True
        else:
            logger.error(f"SMS yuborishda xato: {result}")
            return False
            
    except Exception as e:
        logger.error(f"SMS yuborishda xatolik: {e}")
        return False