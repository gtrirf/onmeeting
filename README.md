# OnMeeting

OnMeeting meeting'larni yozib oladi va ularni matnga aylantiradi. So'ng xulosa, qarorlar va vazifalarni chiqaradi, hamda meeting'lar va hujjatlar bo'yicha savollarga manbali javob beradi.

## Mundarija

- [Imkoniyatlar](#imkoniyatlar)
- [Qanday ishlaydi](#qanday-ishlaydi)
- [Texnologiyalar](#texnologiyalar)
- [Tez boshlash (Docker)](#tez-boshlash-docker)
- [Sozlamalar (.env)](#sozlamalar-env)
- [Docker bilan boshqarish](#docker-bilan-boshqarish)
- [Development (Docker'siz ishlash)](#development-dockersiz-ishlash)
- [Ishtirokchilar ovozini alohida olish (ngrok)](#ishtirokchilar-ovozini-alohida-olish-ngrok)
- [Loyiha tuzilishi](#loyiha-tuzilishi)
- [Muammolar va yechimlar](#muammolar-va-yechimlar)

## Imkoniyatlar

| Imkoniyat | Tavsif |
|---|---|
| Onlayn meeting | Google Meet, Microsoft Teams yoki Zoom havolasi beriladi. [Attendee](https://attendee.dev) boti meeting'ga kirib, uni audio (MP3) sifatida yozib oladi. |
| Offline meeting | Xonadagi meeting brauzerda mikrofon bilan yoziladi (ovoz to'lqini real vaqtda ko'rinadi). Audio yoki video faylni yuklash ham mumkin. |
| Jonli holat | Bot kirayotganda, kutish zalida yoki yozib olayotganda ishtirokchilar va kim gapirayotgani ko'rinadi. Qayta ishlashning har bir qadami ham ko'rsatiladi. |
| Transkript | Kim nima deganini vaqti bilan ko'rsatadi. Bot meeting'larida ism platformadan olinadi, mikrofon yozuvlarida ovozlar Speaker 1, 2… deb ajratiladi. Natijani JSON fayl sifatida yuklab olish mumkin. |
| Qatnashchilar | Kim qatnashgani, qachon kirib-chiqqani va qancha gapirgani saqlanadi. |
| Xulosa | Xulosa, qarorlar va vazifalar chiqariladi. Har biri transkriptdagi iqtibos bilan tekshiriladi ("Tasdiqlangan" belgisi). Ovozli MP3 xulosa ham bor. |
| Hujjatlar | PDF, DOCX, TXT va Markdown fayllar yuklanadi, ulardan qidiruv uchun indeks yaratiladi. |
| Chat | Meeting'lar va hujjatlar bo'yicha suhbat. Javob manbalari bilan beriladi, sanalarni tushunadi ("bugun meeting bo'ldimi?") va ovoz chiqarib o'qiladi. |
| Workspace | Owner va Member rollari bor. Har bir workspace'ning ma'lumotlari alohida. |

## Qanday ishlaydi

```
Bot meeting:    havola -> Attendee bot -> meeting tugadi -> worker
Offline:        mikrofon / fayl -> API -> worker

worker (LangGraph "Meeting Intelligence"):
  fetch_recording -> save_participants -> transcribe -> index_transcript
  -> propose_findings -> verify_findings -> save_findings -> speak_summary -> finish
```

- **transcribe:**
  - ngrok yoqilgan bo'lsa, har bir ishtirokchi ovozi alohida transkript qilinadi, ism Attendee'dan olinadi;
  - aks holda umumiy yozuv so'zma-so'z transkript qilinadi va har bir so'z o'sha paytda gapirgan odamga beriladi. Bot meeting'larida bu ma'lumot platforma hodisalaridan, mikrofon yozuvlarida ovoz diarizatsiyasidan olinadi.
- **verify_findings:** qaror yoki vazifaning iqtibosi transkriptda so'zma-so'z topilmasa, model qayta so'raladi (ko'pi bilan 2 marta).
- **Qayta urinish:** har bir qadamdan keyin holat PostgreSQL'ga saqlanadi (LangGraph checkpointer). Xato bo'lsa, ish aynan o'sha qadamdan davom etadi.
- **Chat** (LangGraph "Assistant"): `load_context -> search -> answer`. Qidiruv pgvector orqali, so'ng rerank qilinadi. Kontekstga bugungi sana va oxirgi meeting'lar ro'yxati qo'shiladi.
- **Bot holati:** har 20 soniyada beat tekshiradi. Meeting sahifasi ochiq bo'lsa, har 3 soniyada.

## Texnologiyalar

| Qism | Texnologiya | Nima uchun |
|---|---|---|
| API | FastAPI, Uvicorn | REST endpointlar, websocket, media oqimi |
| Fon ishlari | Celery + Redis (worker, beat) | Yozuvni qayta ishlash, hujjat indekslash, bot holatini kuzatish |
| AI oqimlari | LangGraph + PostgresSaver | Meeting'ni qayta ishlash va chat graph'lari, qayta urinish |
| Ma'lumotlar bazasi | PostgreSQL 17 + pgvector, SQLAlchemy, Alembic | Ma'lumotlar, vektor qidiruv, migratsiyalar |
| Fayllar | MinIO (S3) | Yozuvlar, hujjatlar, ovozli xulosalar |
| Audio | ffmpeg (`imageio-ffmpeg`) | Normallashtirish, pauzalardan bo'lish, video aniqlash |
| Meeting bot | Attendee (`attendee.i37.uz`) | Meet, Teams va Zoom'ga kirish, yozish, ishtirokchilar |
| AI | Kompaniya serveri (`api.zehnmind.com`) | STT (`zehn-whisper`), TTS (`omnivoice`), LLM, embedding, rerank, diarizatsiya |
| Frontend | React 18, Vite, TypeScript, react-markdown | Ilova, maxsus audio/video pleyer, mikrofon yozuvchi |
| Muhit | Docker Compose, uv, npm | Ishga tushirish va bog'liqliklar |

## Tez boshlash (Docker)

Kerak bo'ladi: Docker Desktop.

```bash
cp .env.example .env          # kalitlarni to'ldiring (pastdagi jadvalga qarang)
docker compose up -d --build
```

| Manzil | Nima |
|---|---|
| http://localhost:3000 | Ilova |
| http://localhost:8080/docs | API hujjati (Swagger) |
| http://localhost:9101 | MinIO konsoli (login va parol `.env` dagi `S3_ACCESS_KEY` va `S3_SECRET_KEY`) |

Birinchi kirishda ro'yxatdan o'ting va workspace yarating.

## Sozlamalar (.env)

`.env` git'ga tushmaydi. `.env.example` da faqat namunalar bor, unga haqiqiy kalit yozmang.

| O'zgaruvchi | Majburiy | Tavsif |
|---|---|---|
| `JWT_SECRET` | ha | Login tokenlari uchun maxfiy kalit (48+ belgi) |
| `ATTENDEE_BASE_URL` | ha | Attendee manzili, `https://attendee.i37.uz` |
| `ATTENDEE_API_KEY` | ha | Attendee loyihasining API kaliti |
| `COMPANY_LLM` | ha | Kompaniya AI serverining kaliti (`zm_prj_...`) |
| `ZEHN_LLM_MODEL` | yo'q | LLM modeli, standart `glm-5.3-flash` |
| `PUBLIC_BASE_URL` | yo'q | API'ning ochiq `https://` manzili (ngrok). Ishtirokchilar ovozini alohida olish uchun |
| `ATTENDEE_WEBHOOK_SECRET` | yo'q | Attendee webhook imzosi. Bo'sh bo'lsa, holat polling bilan olinadi |
| `DATABASE_URL`, `REDIS_URL`, `S3_*` | yo'q | Docker'siz ishlaganda kerak. Docker Compose ularni o'zi beradi |
| `CORS_ORIGINS` | yo'q | Frontend manzillari |

## Docker bilan boshqarish

Barcha buyruqlar loyiha papkasida ishga tushiriladi.

### Servislar

| Servis | Vazifasi | Port |
|---|---|---|
| `web` | Frontend (nginx) | 3000 |
| `api` | FastAPI; ishga tushganda migratsiyalarni qo'llaydi | 8080 |
| `worker` | Celery: meeting va hujjatlarni qayta ishlaydi | — |
| `beat` | Celery: har 20 s bot holatini tekshiradi | — |
| `db` | PostgreSQL + pgvector | 5433 |
| `redis` | Navbat | 6380 |
| `minio` | Fayllar | 9100 (S3), 9101 (konsol) |

### Ishga tushirish va to'xtatish

```bash
docker compose up -d                 # ishga tushirish
docker compose up -d --build         # kod o'zgargandan keyin: qayta build va ishga tushirish
docker compose down                  # to'xtatish (ma'lumotlar saqlanib qoladi)
docker compose restart               # hammasini qayta yuklash
docker compose restart worker        # faqat bitta servisni
docker compose ps                    # nima ishlab turibdi
```

### `.env` o'zgarganda

`restart` yangi `.env` ni o'qimaydi, konteynerni qayta yaratish kerak:

```bash
docker compose up -d --force-recreate api worker beat
```

### Faqat bitta qismni yangilash

```bash
docker compose up -d --build api worker beat   # faqat backend
docker compose up -d --build web               # faqat frontend
```

### Loglar

```bash
docker compose logs -f api               # API loglari (Ctrl+C bilan chiqish)
docker compose logs -f worker            # qayta ishlash jarayoni, xatolar
docker compose logs --tail 100 beat      # oxirgi 100 qator
```

### Konteyner ichida buyruq bajarish

```bash
docker compose exec api alembic upgrade head        # migratsiyalarni qo'llash
docker compose exec api alembic current             # joriy migratsiya
docker compose exec db psql -U onmeeting            # ma'lumotlar bazasiga kirish
docker compose exec api python -c "from onmeeting.worker import process_meeting; process_meeting.delay(12)"
                                                    # 12-meeting'ni qayta ishlashga yuborish
```

### Zaxira nusxa va tiklash

```bash
docker compose exec -T db pg_dump -U onmeeting onmeeting > backup.sql     # zaxira
docker compose exec -T db psql -U onmeeting onmeeting < backup.sql        # tiklash
```

### Hammasini noldan boshlash

> **Ehtiyot bo'ling:** `-v` bazani va barcha yuklangan fayllarni butunlay o'chiradi.

```bash
docker compose down -v
docker compose up -d --build
```

## Development (Docker'siz ishlash)

Kerak bo'ladi: Python 3.12 + [uv](https://docs.astral.sh/uv/), Node.js 20+.

Avval Docker'da faqat infratuzilmani ishga tushiring (Postgres, Redis, MinIO):

```bash
docker compose -f docker-compose.dev.yml up -d
cd backend && uv sync && uv run alembic upgrade head
```

So'ng har birini **alohida terminalda** ishga tushiring:

```bash
# 1. API (kod o'zgarsa o'zi qayta yuklanadi)
cd backend && uv run uvicorn onmeeting.main:app --port 8080 --reload --reload-dir src

# 2. Worker (Windows'da --pool=solo kerak)
cd backend && uv run celery -A onmeeting.worker worker --pool=solo --loglevel=INFO

# 3. Beat
cd backend && uv run celery -A onmeeting.worker beat --loglevel=INFO

# 4. Frontend: http://localhost:5173
cd frontend && npm install && npm run dev
```

Tekshiruvlar:

```bash
cd backend && uv run pytest                   # testlar (pullik AI chaqiruvlarisiz)
cd backend && uv run ruff check src tests     # lint
cd frontend && npm run build                  # TypeScript tekshiruvi va build
```

Yangi migratsiya yaratish:

```bash
cd backend && uv run alembic revision --autogenerate -m "qisqa tavsif"
```

## Ishtirokchilar ovozini alohida olish (ngrok)

Standart holatda transkript meeting'ning umumiy yozuvidan qilinadi. Attendee har bir ishtirokchi ovozini alohida yuborishi uchun API internetdan `https://` orqali ochiq bo'lishi kerak. Shunda kim nima degani aniq ajratiladi.

```bash
ngrok http 8080
```

1. ngrok bergan manzilni `.env` ga yozing: `PUBLIC_BASE_URL=https://<id>.ngrok-free.app`.
2. `docker compose up -d --force-recreate api worker beat`.
3. Shundan keyin yaratilgan botlar ovozni `wss://<id>.ngrok-free.app/ws/attendee/audio/...` manziliga yuboradi.

Bepul ngrok har ishga tushganda yangi manzil beradi, shuning uchun 1–2 qadamlarni takrorlash kerak.

## Loyiha tuzilishi

```
onmeeting/
├── backend/
│   ├── src/onmeeting/
│   │   ├── main.py                 FastAPI ilovasi, routerlar
│   │   ├── worker.py               Celery vazifalari va beat jadvali
│   │   ├── api/                    HTTP va websocket endpointlar
│   │   │   ├── auth.py             ro'yxatdan o'tish, login
│   │   │   ├── workspaces.py       workspace va a'zolar
│   │   │   ├── meetings.py         bot yuborish, yozuv yuklash, transkript, live holat
│   │   │   ├── documents.py        hujjat yuklash va boshqarish
│   │   │   ├── chat.py             chatlar va ovozli javob
│   │   │   ├── media.py            audio/video oqimi (Range, imzolangan havola)
│   │   │   ├── streams.py          Attendee'dan ishtirokchilar ovozi (websocket)
│   │   │   ├── webhooks.py         Attendee webhook'lari
│   │   │   └── deps.py             auth va workspace ruxsatlari
│   │   ├── graphs/                 LangGraph
│   │   │   ├── meeting.py          Meeting Intelligence graph'i
│   │   │   └── assistant.py        chat graph'i
│   │   ├── services/
│   │   │   ├── meetings.py         bot holatini meeting holatiga moslash, polling
│   │   │   ├── audio.py            ffmpeg: normallashtirish, bo'lish, video aniqlash
│   │   │   ├── speakers.py         speakerlarni so'zma-so'z ajratish, qatnashchilar
│   │   │   ├── participant_audio.py  ishtirokchilar ovozini yig'ish va saqlash
│   │   │   ├── findings.py         xulosa, qarorlar, vazifalar, iqtibos tekshiruvi
│   │   │   ├── knowledge.py        bo'laklash, embedding, qidiruv va rerank
│   │   │   ├── documents.py        PDF/DOCX/TXT dan matn ajratish
│   │   │   └── chat.py             til aniqlash, manba belgilari
│   │   ├── integrations/
│   │   │   ├── attendee.py         Attendee API klienti
│   │   │   └── zehn.py             kompaniya AI klienti (STT, TTS, LLM…)
│   │   ├── models/                 jadvallar: user, workspace, member, meetings,
│   │   │                           transcript_segments, meeting_summaries,
│   │   │                           meeting_participants, documents, chunks, chats
│   │   └── core/                   sozlamalar, DB, xavfsizlik, fayllar, vaqt
│   ├── migrations/                 Alembic migratsiyalari
│   ├── tests/                      unit testlar
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/                  sahifalar: yangi meeting, meeting, chat, hujjatlar…
│   │   ├── components/             pleyer, mikrofon yozuvchi, live panel, Markdown
│   │   └── lib/                    API klienti, sessiya, turlar
│   ├── Dockerfile                  build + nginx
│   └── nginx.conf
├── docs/                           talablar, ADR, arxitektura, diagrammalar, tadqiqot
├── docker-compose.yml              to'liq stek
├── docker-compose.dev.yml          faqat Postgres, Redis, MinIO
└── .env.example                    sozlamalar namunasi
```

## Muammolar va yechimlar

| Muammo | Yechim |
|---|---|
| `port is already allocated` (5432 yoki 6379) | Kompyuterda o'z Postgres yoki Redis'ingiz ishlayapti. Bizning portlar shuning uchun 5433 va 6380. |
| 8080 band | Lokal ishlayotgan `uvicorn` ni to'xtating yoki Docker o'rniga development rejimidan foydalaning. |
| Meeting "Qayta ishlanmoqda" holatida qotib qoldi | Worker to'xtagan bo'lishi mumkin. 15 daqiqadan keyin beat uni avtomatik qayta navbatga qo'yadi, yoki `docker compose restart worker` qiling. |
| Zoom: "Zoom App credentials are required" | Attendee'da Zoom ilova kalitlari (Client ID va Secret) kiritilmagan: Attendee → Settings → Credentials. |
| Transkriptda ismlar noaniq | Bot meeting'larida ismlar ngrok'siz ham platforma hodisalaridan olinadi, lekin aniqroq bo'lishi uchun ngrok va `PUBLIC_BASE_URL` ni sozlang. Mikrofon yozuvida ism bo'lmaydi, faqat Speaker 1, 2… |
| Celery Windows'da ishlamaydi | Worker'ni `--pool=solo` bilan ishga tushiring. |
