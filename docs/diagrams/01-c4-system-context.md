# C4 1-daraja — Tizim konteksti (System Context)

**Nimani ko'rsatadi:** OnMeeting'dan kim foydalanadi, kimlar yozib olinadi va OnMeeting qaysi tashqi tizimlar bilan qanday protokol orqali gaplashadi. Bu yerda OnMeeting bitta quti sifatida ko'rsatilgan. Holat: 2026-12-01 dagi ishlaydigan versiya.

```mermaid
flowchart TB
    owner["<b>Owner</b><br/>Workspace yaratadi,<br/>a'zolarni qo'shadi va chiqaradi"]
    member["<b>Member</b><br/>Bot yuboradi, mikrofon bilan yozadi,<br/>fayl yuklaydi, chatda so'raydi"]
    people["<b>Uchrashuv ishtirokchilari</b><br/>OnMeeting foydalanuvchisi<br/>bo'lishi shart emas"]

    onmeeting["<b>OnMeeting</b><br/>Spikerli transkript · Tekshirilgan xulosa<br/>JSON transkript · MP3 xulosa<br/>Qatnashchilar · Hujjatlar · Manbali chat"]

    platforms["<b>Zoom · Google Meet · Teams</b><br/>Tashqi meeting platformalari"]
    attendee["<b>Attendee API</b><br/>attendee.i37.uz<br/>Meeting bot xizmati"]
    s3["<b>Attendee S3</b><br/>s3.attendee.i37.uz<br/>Bot yozuvlari"]
    tunnel["<b>ngrok</b><br/>Ixtiyoriy ochiq HTTPS manzil"]
    ai["<b>Kompaniya AI serveri</b><br/>api.zehnmind.com<br/>STT · diarizatsiya · TTS · LLM · embedding · rerank"]

    owner -->|"Brauzer, HTTPS"| onmeeting
    member -->|"Brauzer, HTTPS"| onmeeting
    people -->|"Gapiradi"| platforms
    onmeeting -->|"Bot yaratish, holat, chiqarish,<br/>qatnashchilar [REST, Token]"| attendee
    attendee -->|"Bot qo'shiladi, audio yozadi"| platforms
    attendee --> s3
    onmeeting -->|"MP3 yozuvni yuklab olish<br/>[imzolangan HTTPS havola]"| s3
    attendee -.->|"Ishtirokchilar ovozi [WSS],<br/>webhook [HTTPS, HMAC]"| tunnel
    tunnel -.-> onmeeting
    onmeeting -->|"AI so'rovlari<br/>[HTTPS, Bearer kalit]"| ai

    classDef person fill:#2563eb,stroke:#1e40af,color:#fff
    classDef system fill:#1d4ed8,stroke:#1e3a8a,color:#fff
    classDef ext fill:#64748b,stroke:#475569,color:#fff
    classDef opt fill:#64748b,stroke:#cbd5e1,color:#fff,stroke-dasharray:5 5
    class owner,member,people person
    class onmeeting system
    class platforms,attendee,s3,ai ext
    class tunnel opt
```

## Odamlar

| Kim | Nima qiladi | Izoh |
| --- | --- | --- |
| Owner | Workspace yaratadi, nomini o'zgartiradi, ro'yxatdan o'tgan odamni email orqali qo'shadi va chiqaradi, istalgan meeting yoki hujjatni o'chiradi. Member qila oladigan hamma narsani ham qiladi. | Workspace'ni yaratgan odam, bitta. ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)) |
| Member | Botni meeting'ga yuboradi va chiqaradi, mikrofon bilan yozadi, audio, video va hujjat yuklaydi, natijalarni ko'radi va yuklab oladi, chatda savol beradi. O'z meeting va hujjatlarini o'chiradi. | |
| Uchrashuv ishtirokchilari | Tashqi meeting'da gapiradi. Bot ularning ovozini va platformadagi ismini oladi. | OnMeeting'da akkaunti bo'lmasligi mumkin. Ismlari tekshirilmagan yorliq. Rozilik siyosati keyinga qoldirilgan (DEC-005). |

## Tashqi tizimlar

| Tizim | OnMeeting undan nima oladi | Protokol va kirish | Qaror |
| --- | --- | --- | --- |
| Zoom, Google Meet, Teams | To'g'ridan-to'g'ri hech narsa: faqat bot orqali | — | Meet va Teams tasdiqlangan. Zoom'ga Attendee'da Zoom ilova kalitlari kerak. |
| Attendee API | Bot yaratish (`POST /bots`), holat (`GET /bots/{id}`), chiqarish (`/leave`), yozuv havolasi (`/recording`), qatnashchilar va hodisalar (`/participants`, `/participant_events`), o'chirish (`/delete_data`) | HTTPS REST, `Authorization: Token`, kalit `.env` da (`ATTENDEE_API_KEY`) | [ADR-0013](../adr/0013-attendee-integration-in-practice.md) |
| Attendee S3 | Meeting tugagach MP3 yozuv | Vaqtinchalik imzolangan havola (`GET /bots/{id}/recording` beradi) | Yozuv OnMeeting'ning MinIO'siga ko'chiriladi |
| Attendee → OnMeeting | Ishtirokchilar ovozi (real vaqtda), ixtiyoriy webhook | WSS (meeting tokeni bilan), HTTPS (HMAC imzo) | Faqat `PUBLIC_BASE_URL` berilganda |
| ngrok | Lokal kompyuterdagi API uchun ochiq `https://` manzil | Tunnel | Ixtiyoriy. Bepul manzil har ishga tushganda o'zgaradi. |
| Kompaniya AI serveri | STT (`zehn-whisper`), diarizatsiya, TTS (`omnivoice`), LLM (`glm-5.3-flash`), embedding (`zehn-embed`), rerank (`zehn-rerank`) | HTTPS, OpenAI formati, `Bearer` kalit (`COMPANY_LLM`) | [ADR-0012](../adr/0012-company-ai-server-provider.md) |

## Chegaradan nima o'tadi

- **Tashqariga chiqadi:** uchrashuv audiosi va matni, faqat kompaniya AI serveriga (kompaniya infratuzilmasi ichida). Boshqa tashqi AI yoki email xizmati yo'q.
- **Ichkariga keladi:** bot yozuvi, ishtirokchilar ovozi, ismlar va gapirish hodisalari.
- **Kalitlar:** faqat `.env` da, brauzerga hech qachon berilmaydi.

Chizilmagan:
- LiveKit orqali o'zimizning uchrashuvlar, ular Phase B'da ([ADR-0007](../adr/0007-phase-a-scope-refocus.md));
- email xizmati, recap email 2026-12-01 da olib tashlangan ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).
