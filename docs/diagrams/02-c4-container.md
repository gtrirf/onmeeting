# C4 2-daraja — Konteynerlar (Container)

**Nimani ko'rsatadi:** OnMeeting ichida alohida ishlaydigan qismlar, ular nimani saqlashi, qaysi port va protokol orqali gaplashishi va uchrashuv ular orqali qanday o'tishi. "Konteyner" — bu ishlab turgan ilova, jarayon yoki ma'lumotlar ombori. Barcha backend qismlari bitta Python kod bazasidan keladi (modulli monolit, [ADR-0001](../adr/0001-modular-monolith-architecture.md)) va `docker-compose.yml` bilan ishga tushadi. Holat: 2026-12-01 ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).

## 1. Umumiy ko'rinish

```mermaid
flowchart TB
    user["<b>Owner / Member</b><br/>Brauzer"]

    subgraph OnMeeting["OnMeeting (docker-compose.yml)"]
        web["<b>web</b> · :3000<br/>nginx + React build"]
        api["<b>api</b> · :8080<br/>FastAPI · uvicorn<br/>REST · WSS · media oqimi"]
        worker["<b>worker</b><br/>Celery · LangGraph · FFmpeg<br/>process_meeting · index_document · poll_bots"]
        beat["<b>beat</b><br/>Celery beat · har 20 s"]
        db[("<b>db</b> · :5433<br/>PostgreSQL 17 + pgvector")]
        redis[("<b>redis</b> · :6380<br/>Celery broker")]
        minio[("<b>minio</b> · :9100 / :9101<br/>S3-mos fayl ombori")]
    end

    attendee["<b>Attendee API va S3</b>"]
    ai["<b>Kompaniya AI serveri</b>"]

    user -->|"HTTPS"| web
    user -->|"REST + JWT"| api
    api -->|"SQL (asyncpg)"| db
    api -->|"job yuborish"| redis
    api -->|"S3"| minio
    beat -->|"poll_bots"| redis
    redis -->|"job olish"| worker
    worker -->|"SQL, checkpoint"| db
    worker -->|"S3"| minio
    worker -->|"REST, yozuv"| attendee
    worker -->|"STT, LLM, TTS, embedding"| ai
    api -->|"bot, holat"| attendee
    api -->|"chat: LLM, TTS"| ai
    attendee -.->|"WSS ovoz, webhook"| api

    classDef app fill:#2563eb,stroke:#1e40af,color:#fff
    classDef data fill:#1e293b,stroke:#475569,color:#fff
    classDef ext fill:#64748b,stroke:#475569,color:#fff
    class user,web,api,worker,beat app
    class db,redis,minio data
    class attendee,ai ext
```

Port raqamlari kompyuterdagi portlar. Konteynerlar bir-biriga ichki nomlar bilan ulanadi: `db:5432`, `redis:6379`, `minio:9000`.

## 2. Konteynerlar

| Konteyner | Texnologiya | Vazifasi | Ishga tushish buyrug'i |
| --- | --- | --- | --- |
| web | React 18, Vite, TypeScript, nginx | Sahifalar: kirish, yangi meeting (bot, mikrofon, fayl), meeting'lar, meeting sahifasi (jonli panel, xulosa, transkript, qatnashchilar, pleyer), chat, hujjatlar, workspace. API manzili build paytida beriladi (`VITE_API_URL`). | nginx |
| api | Python 3.12, FastAPI, SQLAlchemy async, Alembic | 34 ta HTTP endpoint va 1 ta websocket ([C3](03-c4-components.md)). JWT, workspace ruxsati, fayl yuklash (diskka bo'lib yozish), imzolangan media havolasi va HTTP Range oqimi, Attendee webhook'i, ishtirokchilar ovozi websocket'i, chat (Assistant graph'i). | `alembic upgrade head && uvicorn onmeeting.main:app` |
| worker | Celery 5, LangGraph, FFmpeg (`imageio-ffmpeg`) | Uchta vazifa: `process_meeting`, `index_document`, `poll_bots`. Parallellik 2. | `celery -A onmeeting.worker worker --concurrency=2` |
| beat | Celery beat (xotirada) | Har 20 soniyada `poll_bots` ni navbatga qo'yadi. Jadval fayli yozilmaydi. | `celery -A onmeeting.worker beat` |
| db | PostgreSQL 17 + pgvector 0.8 | 11 ta ilova jadvali ([ER](06-er-diagram.md)), 1024 o'lchamli vektorlar (HNSW, cosine), LangGraph checkpoint jadvallari. | — |
| redis | Redis 8 | Celery broker va natijalar, graph'ning joriy qadami (`onmeeting:meeting:<id>:step`, 6 soat). | — |
| minio | MinIO (hozircha `latest`) | Fayllar (pastdagi jadval). Bucket API ishga tushganda yaratiladi. | `server /data --console-address :9001` |

## 3. MinIO'da nima saqlanadi

| Kalit | Nima | Kim yozadi |
| --- | --- | --- |
| `meetings/<id>/recording.mp3` | Bot yozuvi | worker (`fetch_recording`) |
| `meetings/<id>/recording.<ext>` | Mikrofon yozuvi yoki yuklangan audio | api (yuklash) |
| `meetings/<id>/video.<ext>` | Yuklangan video (sahifada ko'rsatiladi, AI faqat ovozini oladi) | api (yuklash) |
| `meetings/<id>/participants/<uuid>/<epoch_ms>.wav` | Ishtirokchilar ovozi bo'laklari | api (websocket) |
| `meetings/<id>/summary.mp3` | Ovozli xulosa | worker (`speak_summary`) |
| `documents/<workspace>/<uuid>.<ext>` | Yuklangan hujjat | api (yuklash) |

Meeting o'chirilganda `meetings/<id>/` ostidagi hamma fayl o'chiriladi.

## 4. Asosiy oqimlar

**Bot meeting:**
1. web → api: `POST /meetings`.
2. api → Attendee: bot yaratadi (`recording_settings.format = mp3`, ochiq manzil bo'lsa `per_participant_audio`).
3. beat → worker: `poll_bots` bot holatini meeting holatiga moslaydi. Meeting sahifasi ochiq bo'lsa, api `/live` orqali har 3 soniyada o'zi ham tekshiradi.
4. Bot `ended` bo'lganda meeting `PROCESSING` ga bir marta o'tadi va `process_meeting` navbatga qo'yiladi.
5. Meeting davomida, ochiq manzil bo'lsa, Attendee → api ishtirokchilar ovozini WSS orqali yuboradi va u MinIO'ga WAV bo'laklar bo'lib yoziladi.

**Mikrofon yoki fayl:**
1. web brauzerda yozadi yoki fayl tanlaydi → api: `POST /meetings/recordings`.
2. api faylni diskka yozadi, video bor-yo'qligini tekshiradi, MinIO'ga qo'yadi va `process_meeting` ni navbatga qo'yadi.

**Qayta ishlash** (`process_meeting`, Meeting Intelligence graph'i): yozuv → qatnashchilar → transkript va speakerlar → qidiruv indeksi → topilmalar va iqtibos tekshiruvi → MP3 xulosa. Holat har qadamdan keyin db'da saqlanadi.

**Hujjat:** web → api: `POST /documents` → MinIO → `index_document` (matn ajratish, bo'laklash, embedding → `chunks`).

**Chat:** web → api: `POST /chats` yoki `/messages` → Assistant graph'i (tarix, meeting katalogi, vektor qidiruv, rerank, LLM) → javob db'ga yoziladi. "Eshitish" → api → TTS.

**Media:** web → api: `/media/{kind}` imzolangan havola beradi (2 soat). Brauzer `/api/media/{token}` dan Range bilan o'qiydi.

## 5. Sozlamalar (`.env`)

| O'zgaruvchi | Kim ishlatadi |
| --- | --- |
| `DATABASE_URL`, `REDIS_URL`, `S3_*` | api, worker, beat (Compose ularni ichki manzillarga almashtiradi) |
| `JWT_SECRET` | api (login, media va ovoz oqimi tokenlari) |
| `ATTENDEE_BASE_URL`, `ATTENDEE_API_KEY` | api, worker |
| `PUBLIC_BASE_URL`, `ATTENDEE_WEBHOOK_SECRET` | api (botga WSS va webhook manzilini berish) |
| `COMPANY_LLM`, `ZEHN_*` | api (chat), worker |
| `CORS_ORIGINS` | api |

Chizilmagan: LiveKit va meeting agent (Phase B). Dastlabki dizayndagi Realtime Gateway, uchta worker, reverse proxy va lokal AI hozir yo'q ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).
