# Sequence diagrammalar

**Nimani ko'rsatadi:** beshta asosiy oqimda OnMeeting qismlari orasidagi xabarlar tartibi. Vaqt yuqoridan pastga yuradi. Qism nomlari [container diagrammasi](02-c4-container.md)ga mos.

| # | Oqim | Asosiy talab |
| --- | --- | --- |
| 1 | Meeting bot orqali yozib olish | `FR-CAP-004`, `FR-CAP-008` |
| 2 | Qayta ulanish bilan jonli mikrofon | `FR-CAP-001`, `NFR-REL-001` |
| 3 | Yuklash va uzun audioni qayta ishlash | `FR-CAP-002`, `FR-MED-002`, `FR-INT-002`, `FR-OUT-001`, `FR-OUT-002` |
| 4 | Recap tasdig'i va email | `FR-APR-001`–`FR-APR-003`, `FR-OUT-004` |
| 5 | Matnli savol va tinglash | `FR-AST-001`, `FR-AST-007` |

## 1. Meeting bot orqali yozib olish

```mermaid
sequenceDiagram
    autonumber
    actor U as Foydalanuvchi
    participant API
    participant W as Integration Worker
    participant A as Attendee
    participant S as MinIO

    U->>API: Uchrashuv URL'iga bot yuborish
    API->>API: Workspace roli va rozilikni tekshirish
    API->>W: Job: bot yaratish
    W->>A: Bot yaratish (deduplication key)
    A-->>API: Webhook: qo'shilmoqda, kutmoqda, yozmoqda
    API->>API: Imzoni tekshirish, takrorlarni tashlash
    A-->>API: Webhook: uchrashuv tugadi
    W->>A: Yozuv havolasini olish
    W->>S: Aslini yuklab olish va saqlash
    W->>W: Media qayta ishlashni boshlash (3-oqim)
```

- Bot yaratish timeout bo'lsa, worker avval Attendee'ni tekshiradi, shuning uchun hech qachon ikkinchi bot yubormaydi.
- Webhook'lar o'tkazib yuborilishi mumkin, shuning uchun worker bot holatini so'rab ham turadi.

## 2. Qayta ulanish bilan jonli mikrofon

```mermaid
sequenceDiagram
    autonumber
    actor U as Brauzer
    participant R as Realtime Gateway
    participant S as MinIO

    U->>R: WebSocket ochish (tizimga kirilgan)
    loop Yozish davomida
        U->>R: Audio bo'lagi n
        R->>S: n-bo'lakni saqlash
        R-->>U: n tasdiqlandi + qoralama transkript
    end
    Note over U,R: Aloqa uzildi, brauzer bo'laklarni saqlab turadi
    U->>R: Qayta ulanish (oxirgi tasdiqlangan n)
    R-->>U: n + 1 dan davom etish
    U->>R: To'xtatish
    R->>R: Media qayta ishlashni boshlash (3-oqim)
```

- Faqat tasdiqlangan bo'laklar saqlangan deb hisoblanadi, shuning uchun qayta ulanishdan keyin hech narsa yo'qolmaydi va takrorlanmaydi.

## 3. Yuklash va uzun audioni qayta ishlash

```mermaid
sequenceDiagram
    autonumber
    actor U as Foydalanuvchi
    participant API
    participant M as Media Worker
    participant AI as AI Worker
    participant L as AI Server
    participant DB as PostgreSQL

    U->>API: Audio yoki video yuklash
    API->>API: Tur va hajmni tekshirish, aslini MinIO'ga saqlash
    API->>M: Job: mediani qayta ishlash
    M->>L: Har bir segment uchun nutqni matnga aylantirish
    M->>L: Spikerlarni ajratish
    M->>DB: Spikerlar va vaqtlar bilan transkriptni saqlash
    M->>AI: Job: uchrashuv tahlili
    AI->>L: Topilmalarni ajratib olish va tekshirish (LangGraph)
    AI->>DB: Tekshirilgan topilmalarni saqlash
    AI->>L: Xulosa uchun matnni nutqqa aylantirish
    AI->>DB: JSON transkript va MP3 xulosani ro'yxatga olish
    API-->>U: Uchrashuv tayyor
```

- Uzun audio pauzalarda segmentlarga bo'linadi, shuning uchun xotira kichik qoladi va vaqt belgilari butun uchrashuv uchun qayta tiklanadi.

## 4. Recap tasdig'i va email

```mermaid
sequenceDiagram
    autonumber
    actor M as Member
    actor O as Owner
    participant API
    participant W as Integration Worker
    participant DB as PostgreSQL
    participant E as SMTP

    M->>API: Recap email taklif qilish
    API->>DB: So'rovning 1-versiyasini saqlash
    API->>W: Tasdiq graph'ini boshlash
    W->>DB: Pauza va kutish (saqlangan)
    Note over W,DB: Bu yerda qayta ishga tushish kutish holatini saqlaydi
    O->>API: 1-versiyani tasdiqlash
    API->>DB: Qarorni saqlash
    API->>W: Davom ettirish
    W->>DB: Owner huquqlari va email mazmunini qayta tekshirish
    W->>DB: Yuborishni bir marta band qilish
    W->>E: Email yuborish
    W->>DB: Yuborildi deb belgilash
```

- Owner emailni tahrirlasa, u 2-versiyaga aylanadi va yangi tasdiq talab qiladi.
- SMTP timeout bo'lsa, natija "noma'lum" deb belgilanadi va har qanday qayta urinishdan oldin tekshiriladi, shuning uchun email hech qachon ikki marta yuborilmaydi.

## 5. Matnli savol va tinglash

```mermaid
sequenceDiagram
    autonumber
    actor U as Foydalanuvchi
    participant R as Realtime Gateway
    participant DB as PostgreSQL
    participant L as AI Server

    U->>R: Savol berish
    R->>DB: Ruxsat berilgan uchrashuv va hujjatlardan qidirish
    R->>L: Topilgan parchalardan javob yozish
    R-->>U: Manbalar bilan javob
    U->>R: "Tinglash"ni bosish
    R->>L: Matnni nutqqa aylantirish
    R-->>U: Audioni ijro qilish
```

- Qidiruv faqat foydalanuvchining workspace'ini ko'radi. Dalil yetarli bo'lmasa, javob taxmin qilish o'rniga buni aytadi.
