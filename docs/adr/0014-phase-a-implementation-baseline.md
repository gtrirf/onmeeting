# ADR-0014: Phase A amalga oshirish asosi va keyinga qoldirilgan P0 bandlari

- **Holat** — Qabul qilingan (dasturchi qarori)
- **Sana** — 2026-12-01
- **Nimani o'zgartiradi** — [ADR-0001](0001-modular-monolith-architecture.md), [ADR-0005](0005-core-technology-stack.md), [ADR-0007](0007-phase-a-scope-refocus.md), [tizim arxitekturasi](../architecture/01-system-architecture-direction.md) va `docs/diagrams/` dagi dizayn to'plami.

## Kontekst

Phase 2 dizayn to'plami ko'rib chiqilgach, dasturchi kod yozishni boshlashga ruxsat berdi (2026-11-30). Birinchi ishlaydigan versiya (2026-12-01) dizayndagi tamoyillarni saqlagan, lekin ba'zi qismlarni soddaroq qurgan. Ba'zi P0 bandlari esa hali qilinmagan.

Bu ADR koddagi haqiqatni yozib qo'yadi va qolgan bandlarning holatini belgilaydi.

## Qaror

### 1. Ishlab turgan qismlar

| Dizaynda | Amalda |
| --- | --- |
| API va alohida Realtime Gateway | **Bitta FastAPI jarayoni.** REST, websocket (ishtirokchilar ovozi) va media oqimi (HTTP Range) shu yerda. |
| Media, AI va Integration worker'lar | **Bitta Celery worker** barcha ishlarni bajaradi, hamda **Celery beat** (bot polling, qotib qolgan meeting'larni qayta navbatga qo'yish). |
| API oldida reverse proxy | **Yo'q.** Nginx faqat frontend'ning statik fayllarini beradi. |
| Lokal AI | **Kompaniya AI serveri** ([ADR-0012](0012-company-ai-server-provider.md)). |
| Uchta LangGraph graph'i | **Ikkita** ([ADR-0011](0011-remove-recap-email-and-approval.md)): Meeting Intelligence va Assistant. |
| Object storage | MinIO, `minio/minio:latest`. Aniq versiyaga qotirish **hali qilinmagan**. |

Kod tuzilishi:
- `backend/src/onmeeting/`: `api/`, `graphs/`, `services/`, `integrations/`, `models/`, `core/`;
- `frontend/src/`: `pages/`, `components/`, `lib/`.

Ishga tushirish: `docker-compose.yml` (to'liq stek) va `docker-compose.dev.yml` (faqat infratuzilma).

### 2. LangGraph graph'lari

- **Meeting Intelligence** (`graphs/meeting.py`):
  `fetch_recording → save_participants → transcribe → index_transcript → propose_findings → verify_findings → save_findings → speak_summary → finish`.
  - `verify_findings` iqtiboslarni transkriptda so'zma-so'z qidiradi. Topilmagan iqtibos bo'lsa, `propose_findings` ga qaytaradi (ko'pi bilan 2 urinish). Urinishlar tugasa, topilma "tekshirilmagan" belgisi bilan saqlanadi.
  - Holat `AsyncPostgresSaver` bilan har bir tugundan keyin saqlanadi (thread `meeting-<id>`). Xato bo'lsa, keyingi ishga tushirish o'sha tugundan davom etadi.
  - Har bir tugun natijasi allaqachon saqlanganini tekshiradi va bo'lsa, ishni o'tkazib yuboradi. OnMeeting jadvallari haqiqat manbai bo'lib qoladi.
  - Durability rejimi alohida belgilanmagan, LangGraph'ning standart rejimi ishlatiladi.
  - Joriy qadam Redis'da saqlanadi va UI'da ko'rsatiladi.
  - Dizaynda alohida bo'lgan media qadamlari (yozuvni olish, STT, speakerlar) ham shu graph'ga kiritilgan.
- **Assistant** (`graphs/assistant.py`): `load_context → search → answer | not_enough`.
  - Kontekstga bugungi sana (Toshkent vaqti) va workspace'ning oxirgi 20 ta meeting'i (sana va xulosa bilan) qo'shiladi.
  - Checkpointer yo'q: suhbat tarixi `chats` va `chat_messages` jadvallarida.

### 3. Ma'lumotlar modeli

Dasturchi tasdiqlagan soddalashtirilgan sxema, 11 ta jadval:
- `user`, `workspace`, `member`, `meetings` — dasturchi chizgan asos;
- `transcript_segments`, `meeting_summaries`, `meeting_participants`, `documents`, `chunks`, `chats`, `chat_messages` — so'rab qo'shilganlar.

ER diagrammadagi `TRANSCRIPT_REVISION`, `SPEAKER`, `FINDING_SET`, `FINDING`, `EVIDENCE`, `OUTPUT_FILE`, `RECORDING`, `CAPTURE_REQUEST`, `VOICE_PROFILE`, `INVITATION`, `WEBHOOK_EVENT` hozir yo'q. Ularning vazifasi soddaroq yo'l bilan bajariladi yoki keyinga qoldirilgan:
- topilmalar `meeting_summaries` dagi JSON ustunlarda;
- natija fayllari MinIO kalitlarida;
- LangGraph checkpoint jadvallarini LangGraph o'zi yaratadi.

### 4. Keyinga qoldirilgan P0 bandlari (2026-12-01)

Quyidagilar P0 dan **keyinga qoldirilgan** (Deferred). ID'lar saqlanadi.

| Talab | Qilingan qismi | Qoldirilgan qismi | Asl topshiriq |
| --- | --- | --- | --- |
| `FR-CAP-001`, `FR-STT-001`: jonli mikrofon | Brauzerda yozish (chastotalar real vaqtda ko'rinadi), keyin yuklash va qayta ishlash | WebSocket oqimi, qisman transkript, uzilishdan tiklanish | §1 (1-qadam), §2.1 |
| `FR-RAG-001`: gibrid qidiruv | Vektor qidiruv va rerank | Kalit so'z (full-text) qidiruvi | §2.4 |
| `FR-RAG-002`: metama'lumot filtrlari | — | Sana, speaker, teg, manba turi filtrlari | §2.4 |
| `FR-AST-003`: so'rov doirasi | Butun workspace bo'yicha | Bitta meeting doirasi | — |
| `FR-TRN-001`: sinxron ijro | Maxsus pleyer, iqtibosdan transkriptga o'tish | Transkript va pleyerni bog'lash (qatorga bosib ijroga o'tish) | §1 (3-qadam) |
| `FR-TRN-002`, `FR-TRN-003`: transkriptni tuzatish, versiyalar | — | Hammasi | §1 (3-qadam) |
| `FR-SPK-003`: speakerni qayta nomlash va birlashtirish | — | Hammasi | §2.2 |
| `FR-SPK-002`: ovozni ro'yxatdan o'tkazish | — | Hammasi (kompaniya serveri `speaker_embeddings` ni qo'llaydi) | §1 (2-qadam), §2.2 |
| `FR-CAP-006`, `FR-CAP-008`, `NFR-PRIV-001`, `NFR-PRIV-004`: rozilik, oshkor qilish, saqlash muddati | Bot meeting'ga "OnMeeting yozuvchi" nomi bilan kiradi; meeting o'chirilsa, uning fayllari va Attendee ma'lumoti o'chadi | Rozilik dalili, chatdagi ogohlantirish, saqlash muddati siyosati (DEC-005) | §5 |

Bu bandlar asl topshiriqdan **yozib qo'yilgan chetlanishlar**. Himoyada shunday aytiladi: asosiy oqim (yozish → transkript → tekshirilgan xulosa → manbali chat) ishlaydi, qolgan bandlar navbatda.

### 5. Ustuvorligi o'zgarmagan, lekin hali qilinmagan bandlar

| Talab | Holat |
| --- | --- |
| `FR-INT-002` ma'no tekshiruvi | Iqtibos tekshiruvi bor, ma'no tekshiruvi yo'q |
| `FR-INT-003` muddatlarni ajratib olish | Yo'q |
| `FR-RAG-004` bosiladigan manba | Meeting yoki hujjat sahifasini ochadi, transkriptdagi aniq vaqtga o'tkazmaydi |
| `FR-WS-003` taklifnomalar | Faqat ro'yxatdan o'tgan foydalanuvchini email bo'yicha qo'shish mumkin |
| `FR-AUTH-003` sessiya hayot sikli | JWT bor, uni chaqirib olish (logout) va yangilash yo'q |
| `NFR-AIQ-*` baholash | O'lchovlar o'tkazilmagan |
| `NFR-OBS-*`, rate limit | Oddiy loglar bor, izlar (trace) va rate limit yo'q |

## Oqibatlar

- **Ijobiy.**
  - Kamroq jarayon va jadval: ishga tushirish, sinash va tushuntirish oson.
  - Asosiy oqim ikkala manbada ham boshidan oxirigacha ishlaydi: bot va mikrofon/fayl.
- **Salbiy.**
  - Bitta worker'da uzun meeting boshqa ishlarni kechiktirishi mumkin.
  - Realtime Gateway yo'qligi jonli streaming qo'shilganda qayta ko'rib chiqishni talab qiladi.
  - Soddalashtirilgan sxemada transkript versiyalari va speaker obyektlari yo'q. Tahrirlash qo'shilganda sxema kengayadi.
- **Hujjatlar.** Talablar, arxitektura va diagrammalar shu ADR'ga moslab yangilanadi. Tarixiy tadqiqot matni o'zgarmaydi, faqat eslatma qo'shiladi.

## Bog'liq talablar

`FR-CAP-001`, `FR-CAP-006`, `FR-CAP-008`, `FR-STT-001`, `FR-SPK-002`, `FR-SPK-003`, `FR-TRN-001`–`FR-TRN-003`, `FR-RAG-001`, `FR-RAG-002`, `FR-RAG-004`, `FR-AST-003`, `FR-INT-002`, `FR-INT-003`, `FR-WS-003`, `FR-AUTH-003`, `NFR-PRIV-001`, `NFR-PRIV-004`, `NFR-AIQ-001`–`NFR-AIQ-011`, `NFR-PORT-001`. DEC-002 (arxitektura tasdig'i) ni hal qiladi, DEC-005 ochiq qoladi.
