<<<<<<< HEAD
# kamarbastaman.uz — Ko'p tarmoqli Xizmatlar Agregatori

## 🚀 Loyiha haqida

Django + django-parler asosida qurilgan **3 tilli** (O'zbek, Rus, Ingliz) xizmatlar platformasi.

## 📦 O'rnatish

```bash
# 1. Virtual muhit yarating
python -m venv venv
source venv/bin/activate  # Linux/Mac
# yoki
venv\Scripts\activate  # Windows

# 2. Kerakli kutubxonalarni o'rnating
pip install django django-parler Pillow

# 3. Ma'lumotlar bazasini yarating
python manage.py migrate

# 4. Boshlang'ich ma'lumotlarni yuklang (barcha 12 kategoriya + 60+ xizmat)
python manage.py seed_data

# 5. Admin foydalanuvchi yarating
python manage.py createsuperuser

# 6. Serverni ishga tushiring
python manage.py runserver
```

## 🔑 Admin kirish

- **URL:** http://127.0.0.1:8000/uz/admin/
- **Login:** admin
- **Parol:** admin123

## 🌐 Tillar

| URL | Til |
|-----|-----|
| `/uz/` | O'zbekcha |
| `/ru/` | Русский |
| `/en/` | English |

## 📋 Kategoriyalar (12 ta)

1. 🏥 Salomatlik xizmatlari (5 ta xizmat)
2. 📚 Ta'lim xizmatlari (5 ta xizmat)
3. 🤝 Ijtimoiy xizmatlar (5 ta xizmat)
4. 🔌 Maishiy xizmatlar (6 ta xizmat)
5. 🏠 Uy xizmatlari (7 ta xizmat)
6. 🌿 Qishloq xo'jaligi xizmatlari (6 ta xizmat)
7. 🏗️ Qurilish xizmatlari (5 ta xizmat)
8. 🚗 Transport xizmati (5 ta xizmat)
9. 💻 Kompyuter xizmatlari (5 ta xizmat)
10. 🎉 Tadbirlar xizmati (5 ta xizmat)
11. ✈️ Sayohat xizmatlari (5 ta xizmat)
12. ♻️ Qo'shimcha xizmatlar (5 ta xizmat)

## ⚙️ Admin imkoniyatlari

### Kategoriyalar
- ✅ Qo'shish / Tahrirlash / O'chirish
- ✅ 3 tilda (UZ/RU/EN) nom va tavsif
- ✅ Tartib raqami (drag-like ordering)
- ✅ Faol/Nofaol holat
- ✅ Ikonka (emoji)
- ✅ Inline xizmatlar ko'rinishi

### Xizmatlar
- ✅ Qo'shish / Tahrirlash / O'chirish
- ✅ 3 tilda nom, qisqa tavsif, to'liq tavsif
- ✅ Kategoriyaga bog'lash
- ✅ Narx diapazoni (dan-gacha)
- ✅ "Tavsiya etilgan" belgisi
- ✅ Inline tarkiblar (features)

### Xizmat Tarkiblari
- ✅ Qo'shish / Tahrirlash / O'chirish
- ✅ 3 tilda sarlavha va tavsif
- ✅ Ikonka

## 🛠️ Texnologiyalar

- **Backend:** Python 3.x + Django
- **Ko'p tillilik:** django-parler (TranslatableModel)
- **Ma'lumotlar bazasi:** SQLite (PostgreSQL uchun settings.py ni o'zgartiring)
- **Frontend:** Vanilla HTML/CSS (responsive)
=======
# KamarBastaman
>>>>>>> 6d62ea9ba8656b9d017e3382bd98d03be14315c5
