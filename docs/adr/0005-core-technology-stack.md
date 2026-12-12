# ADR-0005: Worker'lar, vektor qidiruv, AI orkestratsiyasi va frontend uchun asosiy texnologiyalar

- **Holat** — Qabul qilingan (dasturchi qarori)
- **Sana** — 2026-11-27
- **Doira** — 2-bosqichdagi container ko'rinishi va implementatsiya uchun texnologiya nomlari
- **O'zgartirilgan (2026-12-01)** — [ADR-0011](0011-remove-recap-email-and-approval.md): recap email va Action Approval graph'i olib tashlandi. [ADR-0012](0012-company-ai-server-provider.md): AI provayderi tanlandi. [ADR-0014](0014-phase-a-implementation-baseline.md): ikkita graph, bitta worker, MinIO hali `latest`.

## Kontekst

[ADR-0001](0001-modular-monolith-architecture.md) jarayonlar modelini belgilagan, lekin worker kutubxonasi, vektor ombori, AI orkestratsiya framework'i va frontend yondashuvini nomzod sifatida qoldirgan edi. Bu tanlovlar C4 container diagrammasida ko'rinadi va sequence, ER hamda LangGraph diagrammalariga ta'sir qiladi. Barcha tanlangan variantlar asl topshiriqdagi stack ro'yxatlaridan olingan ([asl topshiriq](../requirements/original-task.md) § 4).

## Qaror

| Masala | Qaror | Asosiy sabab |
| --- | --- | --- |
| Fondagi job'lar va broker | Broker sifatida **Redis** bilan **Celery** | Yetuk va keng hujjatlashtirilgan. [Tizim arxitekturasi yo'nalishi](../architecture/01-system-architecture-direction.md) § 5 talab qilganidek, ish yuki turlari (media, AI batch, integratsiyalar, rejalashtirilgan) uchun alohida navbatlarni qo'llab-quvvatlaydi. |
| Vektor qidiruv | Asosiy **PostgreSQL** bazasi ichida **pgvector** | Qo'shimcha xizmat yo'q. Ruxsat filtrlari, metama'lumotlar va leksik qidiruv bitta baza va tranzaksiya chegarasini bo'lishadi. Bu [RAG va qidiruv](../research/05-rag-and-retrieval.md) tadqiqotida aniqlangan boshlang'ich nuqta. |
| AI orkestratsiyasi | **PostgreSQL checkpointer** (`PostgresSaver` / `AsyncPostgresSaver`) bilan **LangGraph** | Topshiriqdagi LangGraph dizayn talablariga mos. To'xtatib-davom ettirish (interrupt va resume) va checkpoint orqali saqlanishni beradi ([LangGraph va AI workflow'lar](../research/06-langgraph-and-ai-workflows.md)). |
| Frontend | **React + Vite + TypeScript** bir sahifali ilova (SPA) | Backend FastAPI, shuning uchun qo'shimcha Node server kerak emas. UI nomzodlari: TanStack Query, shadcn/ui, WaveSurfer.js va dnd-kit ([ADR-0004](0004-native-tasks-module.md)). |

LangGraph'dan foydalanish qoidalari 06-tadqiqotga asoslanadi:

- Uchta alohida graph ishlatiladi: Meeting Intelligence, Assistant Turn va Action Approval.
- Topilmalar, tasdiqlar va bajarish daftari (ledger) uchun haqiqat manbai OnMeeting jadvallari bo'lib qoladi. Checkpoint'lar — bajarish jurnali.
- Meeting Intelligence va Action Approval uchun `sync` durability ishlatiladi.
- Side-effect'lar faqat interrupt va qayta tekshiruvlardan keyin, idempotency kalitlari himoyasida bo'ladi.
- Checkpoint'lar uchun qat'iy msgpack deserializatsiyasi va saqlash muddati job'i yoqiladi.

## Oqibatlar

- **Ijobiy.** Container ko'rinishida aniq nomlar bor: `api`, `realtime` va Celery worker'lari, hamda `postgres` (ilova ma'lumotlari, pgvector, LangGraph checkpoint'lari), `redis` (Celery broker, kesh, signallar) va object storage.
- **Ijobiy.** Bitta PostgreSQL nusxasi ilova ma'lumotlari, vektorlar va checkpoint'lar bo'yicha zaxira nusxa, tiklash va o'chirishni soddalashtiradi (`NFR-DUR-003`, `NFR-PRIV-004`).
- **Salbiy.**
  - Celery asosan sinxron, shuning uchun asinxron LangGraph tugunlari va provayder klientlari task ichida aniq event-loop strategiyasini talab qiladi. Buni birinchi bo'lakda tekshirish kerak.
  - Xato holatlarida Celery yetkazishi "kamida bir marta" (at-least-once), shuning uchun task handler'lari idempotent bo'lishi va 06-tadqiqotda taklif qilingan yagona-bajaruvchi lease'dan foydalanishi kerak.
- **Salbiy.** PostgreSQL tranzaksion, vektor va checkpoint yuklamasini birga ko'taradi. Indeks hajmi va so'rov kechikishini benchmark qilish kerak (DEC-011). [Tizim arxitekturasi yo'nalishi](../architecture/01-system-architecture-direction.md) § 7 qidiruvni ajratib olishni kelajakdagi yo'l sifatida ko'rsatadi.
- **Salbiy.** Redis haqiqat manbai emas. Yo'qolgan broker xabarlari `scheduler` tekshiruvlari orqali PostgreSQL holatidan tiklanishi kerak.

## Bog'liq integratsiya qarorlari

| Masala | Qaror |
| --- | --- |
| O'zimizning uchrashuvlar | Mustaqil joylashtirilgan LiveKit ([ADR-0003](0003-livekit-plane-and-recall-integrations.md)). 2026-11-27 dan Phase B. |
| Tashqi meeting botlar | O'zimiz joylashtirgan va mustaqil ishlaydigan Attendee. REST API va **HTTPX** orqali provider adapter bilan ulanadi. Dasturchi tasdiqlagan asosiy provayder, tekshiruv kutilmoqda ([ADR-0006](0006-attendee-meeting-bot-provider.md)). |
| Vazifalarni boshqarish | **Olib tashlangan (2026-11-27).** ADR-0004 o'rniga [ADR-0007](0007-phase-a-scope-refocus.md) keldi. |
| Natijalarni yetkazish | JSON transkript va MP3 xulosa audiosi ([ADR-0008](0008-meeting-output-files.md)). Platforma ichida yetkazish va tasdiqlangan recap email, email provayderi ochiq ([ADR-0009](0009-output-delivery.md)). |
| Provider adapterlari uchun HTTP klient | HTTPX (topshiriqdagi variant), har bir provayder uchun timeout va qayta urinish profillari bilan ([ADR-0002](0002-hybrid-ai-provider-architecture.md)) |

## Bu ADR'da hal qilinmagan masalalar

| Masala | Holat |
| --- | --- |
| Object storage | **Hal qilindi (2026-11-28): MinIO, so'nggi stable reliz, aniq versiya sozlashda qotiriladi (pin).** Ogohlantirish: ommaviy xabarlarga ko'ra MinIO 2025-yil oktabrida rasmiy Community Edition Docker image'lari va binary'larini chiqarishni to'xtatgan va community repozitoriysi texnik xizmat rejimida. Shuning uchun MinIO image'ini manbadan quramiz yoki tekshirilgan mavjud image'ni qotiramiz va aniq versiyani yozib qo'yamiz. Versiya qotirilganda MinIO litsenziyasi (AGPL-3.0) va qo'llab-quvvatlash holati tekshirilishi kerak. U o'zgartirilmagan holda alohida xizmat sifatida ishlaydi, repozitoriyga MinIO kodi ko'chirilmaydi. LiveKit Egress `https://` S3 endpoint talab qiladi ([ADR-0003](0003-livekit-plane-and-recall-integrations.md)). Attendee saqlash konfiguratsiyasi AWS uchun hujjatlashtirilgan, S3-mos omborni qo'llab-quvvatlashi tekshirilishi kerak ([ADR-0006](0006-attendee-meeting-bot-provider.md)). |
| ORM va migratsiyalar | Taklif: SQLAlchemy 2.x va Alembic, validatsiya uchun Pydantic (topshiriqdagi variantlar). LangGraph checkpointer jadvallarini sozlashni ham qamrashi kerak. |
| Reverse proxy | Nginx, Caddy va Traefik orasidan taklif qilinadi. Asosiy talablar — TLS va WebSocket upgrade. |
| Autentifikatsiya yondashuvi | DEC-003 ostidagi sessiya va token modeli. |
| AI provayderlari va modellari | DEC-010 ([ADR-0002](0002-hybrid-ai-provider-architecture.md)). |

## Bog'liq talablar

`NFR-PORT-001`, `NFR-PORT-002`, `NFR-SCALE-002`, `NFR-DUR-002`, `NFR-CONS-001`, `NFR-CONS-003`, `FR-RAG-001`, `FR-RAG-003`, `FR-APR-002`, `FR-INT-002`. DEC-002'ning orkestratsiya, worker, vektor ombori va frontend qismlarini hal qiladi.
