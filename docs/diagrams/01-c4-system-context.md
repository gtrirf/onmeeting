# C4 1-daraja — Tizim konteksti (System Context)

**Nimani ko'rsatadi:** OnMeeting'dan kim foydalanadi va u qaysi tashqi tizimlar bilan gaplashadi. Bu yerda OnMeeting bitta quti sifatida ko'rsatilgan.

```mermaid
flowchart TB
    owner["<b>Owner</b><br/>Workspace'ni boshqaradi,<br/>recap emaillarni tasdiqlaydi"]
    member["<b>Member</b><br/>Yozadi, yuklaydi, ko'rib chiqadi"]

    onmeeting["<b>OnMeeting</b><br/>Spikerli transkript · Tekshirilgan xulosa<br/>Transkript fayli · Xulosa audiosi · Recap email"]

    attendee["<b>Attendee</b><br/>Meeting bot"]
    ai["<b>Kompaniya AI API'lari</b><br/>Ixtiyoriy"]
    email["<b>Email xizmati (SMTP)</b>"]
    platforms["<b>Zoom · Google Meet · Teams</b>"]

    owner --> onmeeting
    member --> onmeeting
    onmeeting -->|"Bot yuborish, yozuvni olish"| attendee
    onmeeting -.->|"AI so'rovlari"| ai
    onmeeting -->|"Tasdiqlangan recap'lar"| email
    attendee -->|"Qo'shiladi va yozadi"| platforms

    classDef person fill:#2563eb,stroke:#1e40af,color:#fff
    classDef system fill:#1d4ed8,stroke:#1e3a8a,color:#fff
    classDef ext fill:#64748b,stroke:#475569,color:#fff
    classDef opt fill:#64748b,stroke:#cbd5e1,color:#fff,stroke-dasharray:5 5
    class owner,member person
    class onmeeting system
    class attendee,email,platforms ext
    class ai opt
```

| Quti | Ma'nosi |
| --- | --- |
| Owner, Member | Ikki workspace roli ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)) |
| OnMeeting | Biz quradigan tizim |
| Attendee | Tashqi uchrashuvlarga qo'shilib, ularni yozib oladigan, o'zimiz joylashtirgan bot ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)) |
| Kompaniya AI API'lari | Hosted AI, faqat ma'lumotlar siyosati ruxsat bergan joyda ishlatiladi. Lokal AI OnMeeting ichida ishlaydi ([ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md)) |
| Email xizmati | Recap'larni inson tasdig'idan keyin yuboradi. Provayder — SMTP (DEC-014, [ADR-0009](../adr/0009-output-delivery.md)) |

Chizilmagan: LiveKit orqali o'zimizning uchrashuvlar, ular Phase B'da ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)).
