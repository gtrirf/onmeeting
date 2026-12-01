# Sequence diagrammalar

**Nimani ko'rsatadi:** beshta asosiy oqimda OnMeeting qismlari orasidagi xabarlar tartibi. Vaqt yuqoridan pastga yuradi. Qism nomlari [container diagrammasi](02-c4-container.md)ga mos. Holat: 2026-12-01.

| # | Oqim | Asosiy talab |
| --- | --- | --- |
| 1 | Meeting bot orqali yozib olish | `FR-CAP-004`, `FR-MED-003` |
| 2 | Mikrofon bilan yozish va yuklash | `FR-CAP-001` (qisman), `FR-CAP-002` |
| 3 | Meeting'ni qayta ishlash | `FR-MED-002`, `FR-SPK-001`, `FR-INT-002`, `FR-OUT-001`, `FR-OUT-002` |
| 4 | Ishtirokchilar ovozini alohida olish | `FR-SPK-001`, `FR-SPK-004` |
| 5 | Chatda savol va tinglash | `FR-AST-001`, `FR-AST-005`, `FR-AST-007` |

Dastlabki dizayndagi "Recap tasdig'i va email" oqimi olib tashlandi ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)). Jonli mikrofonda qayta ulanish keyinga qoldirildi ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).

## 1. Meeting bot orqali yozib olish

```mermaid
sequenceDiagram
    autonumber
    actor U as Foydalanuvchi
    participant API
    participant A as Attendee
    participant B as Beat
    participant W as Worker

    U->>API: Meeting havolasi
    API->>A: Bot yaratish (mp3, deduplication key)
    API-->>U: Meeting sahifasi (jonli panel)
    loop Har 20 soniyada
        B->>A: Bot holati?
        A-->>B: joining, waiting_room, recording...
    end
    A-->>B: ended
    B->>W: Qayta ishlash job'i (bir marta)
```

- Meeting sahifasi ochiq bo'lsa, API holatni har 3 soniyada o'zi ham so'raydi, ishtirokchilar va kim gapirayotganini oladi.
- Webhook faqat ochiq manzil va sir berilganda ishlatiladi. Kelganda ham bot holati qayta o'qiladi.

## 2. Mikrofon bilan yozish va yuklash

```mermaid
sequenceDiagram
    autonumber
    actor U as Brauzer
    participant API
    participant S as MinIO
    participant W as Worker

    U->>U: Mikrofon bilan yozish (chastotalar ko'rinadi)
    U->>U: Tugatish va tinglab ko'rish
    U->>API: Yozuv yoki faylni yuklash
    API->>API: Diskka bo'lib yozish, video bormi tekshirish
    API->>S: Asl faylni saqlash
    API->>W: Qayta ishlash job'i
    API-->>U: Meeting sahifasi (jonli panel)
```

- Video yuklansa, meeting sahifasida video ko'rsatiladi. AI faqat ovozi bilan ishlaydi.
- Yozuv yuklanmaguncha brauzerda turadi: oqim bilan yuborish va qayta ulanish keyinga qoldirilgan.

## 3. Meeting'ni qayta ishlash

```mermaid
sequenceDiagram
    autonumber
    participant W as Worker (LangGraph)
    participant A as Attendee
    participant S as MinIO
    participant L as AI serveri
    participant DB as PostgreSQL

    W->>A: Yozuv havolasi va qatnashchilar (bot bo'lsa)
    W->>S: Yozuvni saqlash
    W->>L: Bo'laklarni transkript qilish (so'z vaqtlari bilan)
    W->>L: Diarizatsiya (mikrofon yozuvi bo'lsa)
    W->>DB: Spikerli transkript
    W->>L: Embedding va topilmalarni ajratish
    W->>W: Iqtiboslarni transkriptda tekshirish
    W->>L: Xulosani nutqqa aylantirish
    W->>DB: Topilmalar, MP3 kaliti, holat "tayyor"
```

- Holat har qadamdan keyin saqlanadi (checkpoint). Xato bo'lsa, qayta ishga tushirish o'sha qadamdan davom etadi.
- Uzun yozuv pauzalardan ~2 daqiqalik bo'laklarga bo'linadi, bo'laklar 4 tadan parallel yuboriladi.

## 4. Ishtirokchilar ovozini alohida olish

```mermaid
sequenceDiagram
    autonumber
    participant A as Attendee bot
    participant API
    participant S as MinIO
    participant W as Worker

    A->>API: wss ulanish (meeting tokeni bilan)
    loop Meeting davomida
        A->>API: Ishtirokchi ovozi bo'lagi (uuid, PCM)
        API->>S: Pauzada yoki 20 s da WAV bo'lak
    end
    A->>API: Ulanish yopildi
    W->>S: Bo'laklarni olish
    W->>W: Har birini alohida transkript, ism uuid bo'yicha
```

- Faqat API internetdan ochiq bo'lganda ishlaydi (`PUBLIC_BASE_URL`, lokalda ngrok). Aks holda 3-oqim umumiy yozuvdan va platformaning gapirish hodisalaridan foydalanadi.

## 5. Chatda savol va tinglash

```mermaid
sequenceDiagram
    autonumber
    actor U as Foydalanuvchi
    participant API as API (Assistant graph)
    participant DB as PostgreSQL
    participant L as AI serveri

    U->>API: Savol (yangi yoki mavjud chat)
    API->>DB: Chat tarixi va oxirgi meeting'lar (sana bilan)
    API->>L: Savolni embedding qilish
    API->>DB: Workspace ichida vektor qidiruv
    API->>L: Rerank va manbalardan javob yozish
    API-->>U: Javob (Markdown) va manbalar
    U->>API: "Eshitish"
    API->>L: Matnni nutqqa aylantirish
    API-->>U: Audio
```

- Qidiruv faqat foydalanuvchining workspace'ini ko'radi. Dalil yetarli bo'lmasa, javob taxmin qilish o'rniga buni aytadi.
