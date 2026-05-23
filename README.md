# Grand Royal - Mehmonxona Band Qilish Tizimi (OOP & Exception Handling)

Ushbu loyiha **Mehmonxonalarni band qilish tizimi** bo'lib, **FastAPI** backend va zamonaviy **Glassmorphic** dizayndagi Vanilla HTML/CSS/JS frontend interfeysi yordamida ishlab chiqilgan.

Loyiha OYT (Ob'ektga yo'naltirilgan dasturlash) tamoyillari (Abstraksiya, Vorislik, Polimorfizm, Agregatsiya) va ilg'or Exception Handling (Istisnolarni qayta ishlash) qoidalariga to'liq rioya qilgan holda qurilgan.

---

## 🚀 OYT (OOP) Tamoyillari Qo'llanilishi

### 1. Abstraksiya (Abstraction)
* **`Room` (Xona)** mavhum asbob klassi (`abc.ABC` orqali) yaratildi. Unda `get_room_type()` va `get_amenities()` mavhum metodlari aniqlangan bo'lib, barcha turdagi xonalar uchun qat'iy interfeys vazifasini o'taydi.
* **`Person` (Shaxs)** mavhum klassi yaratilib, unda shaxsning turi (`get_role()`) mavhum metod sifatida belgilangan.

### 2. Vorislik (Inheritance)
* **`StandardRoom`**, **`DeluxeRoom`** va **`SuiteRoom`** klasslari mavhum `Room` klassidan voris oladi.
* **`Customer` (Mijoz)** va **`Staff` (Xodim)** klasslari mavhum `Person` klassidan vorislik oladi va har biri o'zining shaxsiy atributlarini (masalan, mijoz uchun `passport_id`, xodim uchun `position`, `salary`) kengaytiradi.

### 3. Polimorfizm (Polymorphism)
* Har bir xona klassi `get_room_type()` va `get_amenities()` metodlarini o'ziga xos tarzda qayta yuklaydi (Override). Bu esa tizimga xona turiga qarab dinamik xizmatlar va qulayliklar ro'yxatini shakllantirish imkonini beradi.

---

## 🛡️ Exception Handling (Istisnolarni qayta ishlash)

Bitta xonani bir vaqtning o'zida ikki marta band qilish (kesishuvchi sanalar bilan) muammosi maxsus istisnolar yordamida to'liq bartaraf etildi:
* **`RoomAlreadyBookedException`**: Agar band qilinayotgan xona tanlangan sanalarda boshqa mijoz tomonidan band qilingan bo'lsa, tizim ushbu istisnoni tashlaydi.
* **`InvalidBookingException`**: Sanalar diapazoni noto'g'ri bo'lsa (masalan, ketish sanasi kelish sanasidan oldin bo'lsa), ushbu istisno tashlanadi.
* **`RoomNotFoundException`**: Tizimda mavjud bo'lmagan xona tanlansa.

Backend bu xatoliklarni tutib olib, front-endga maxsus formatda qaytaradi, front-end esa foydalanuvchiga **Double Booking Test** sahifasida o'ta chiroyli neon-qizil istisno darchasi orqali buni ko'rsatadi!

---

## 🛠️ Loyiha Strukturasi

```text
hotel_booking_system/
├── backend/
│   ├── main.py        # FastAPI API endpoints va istisnolarni tutuvchi handlerlar
│   ├── models.py      # OOP klasslar (Room, Person, Booking) va Custom Exceptionlar
│   ├── database.py    # SQLite MB bilan bog'lanish va sanalarni tekshirish algoritmi
│   └── schemas.py     # Pydantic ma'lumotlar sxemasi va validatsiyasi
├── frontend/
│   ├── index.html     # Glassmorphic interaktiv foydalanuvchi interfeysi
│   ├── style.css      # Dark-mode va neon effektlarga boy styling
│   └── app.js         # API so'rovlar, dynamic narxlar va Double Booking testi ssenariysi
├── requirements.txt   # Kerakli kutubxonalar
├── zip_project.py     # Azurega deploy uchun loyihani zip formatda arxivlovchi script
└── deploy.bat         # Azure Web Appga config-zip orqali deploy qiluvchi bat fayl
```

---

## 💻 Mahalliy Kompyuterda Ishga Tushirish

1. **Backendni ishga tushirish:**
   ```bash
   pip install -r requirements.txt
   uvicorn backend.main:app --reload
   ```
2. **Frontendni ko'rish:**
   FastAPI frontend static fayllarini o'zi taqdim etadi. Shunchaki brauzerda **`http://127.0.0.1:8000`** manziliga kiring.

---

## ☁️ Azure Web App Serveriga Deploy Qilish

Azurega deploy qilish o'ta sodda, shunchaki loyiha papkasida `deploy.bat` faylini ishga tushiring. U loyihani `zip_project.py` orqali arxivlab, avtomatik ravishda Azure Web Appga yuklaydi.
