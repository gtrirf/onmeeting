# C4 3-daraja — Komponentlar (Component)

**Nimani ko'rsatadi:** mantiq joylashgan ikki konteyner, **api** va **worker** ichidagi komponentlar: qaysi fayl, qaysi funksiya va ular qanday tartibda chaqiriladi. Kod yo'llari `backend/src/onmeeting/` ga nisbatan. Holat: 2026-12-01.

Mundarija:
1. API — so'rovlar yo'li
2. API — endpointlar
3. API — Attendee bilan aloqa
4. API — chat (Assistant graph'i)
5. Worker — vazifalar
6. Worker — `process_meeting` (Meeting Intelligence graph'i)
7. Worker — `transcribe` tuguni ichida
8. Worker — `index_document`
9. Worker — `poll_bots`
10. Umumiy klientlar

## 1. API — so'rovlar yo'li

Har bir so'rov biror modulga yetishidan oldin bir xil kirish va workspace tekshiruvidan o'tadi.

```mermaid
flowchart TB
    web["Web App"] --> main["<b>main.py</b><br/>FastAPI ilovasi, CORS, xato formati"]
    main --> routers["<b>Routerlar</b> (api/)<br/>auth · workspaces · meetings · documents<br/>chat · media · webhooks · streams"]
    routers --> deps["<b>Kirish va ruxsat</b> (api/deps.py)<br/>JWT → foydalanuvchi → workspace a'zoligi → Owner"]
    deps --> services["<b>Servislar</b> (services/)<br/>meetings · documents · knowledge · audio"]
    deps --> assistant["<b>Assistant graph</b><br/>(graphs/assistant.py)"]
    deps --> jobs["<b>Job yuborish</b> (worker.py)<br/>queue_processing · queue_document"]
    services --> data[("db · redis · minio")]
    assistant --> data
    jobs --> data

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef key fill:#1e3a8a,stroke:#3b82f6,color:#fff
    classDef ext fill:#64748b,stroke:#475569,color:#fff
    class main,routers,services,assistant,jobs ours
    class deps key
    class web,data ext
```

| Komponent | Fayl | Vazifasi |
| --- | --- | --- |
| Ilova | `main.py` | Routerlarni ulaydi, CORS, `AppError` ni `{"error": {code, message}}` ga aylantiradi, ishga tushganda MinIO bucket'ini yaratadi. |
| Kirish va ruxsat | `api/deps.py`, `core/security.py` | Bearer JWT (24 soat), parol Argon2. `get_workspace_access` a'zolikni tekshiradi, a'zo bo'lmasa 404. `require_owner()` Owner amallari uchun. |
| Xatolar | `core/errors.py` | `NotFound`, `Forbidden`, `Conflict`, `Unauthorized`, `UpstreamError` (Attendee yoki AI xatosi, 502). |
| Ma'lumotga kirish | `core/db.py`, `core/storage.py` | Async SQLAlchemy sessiyasi. MinIO: `put_file`, `get_bytes`, `iter_range`, `list_keys`, `delete`. |
| Vaqt | `core/clock.py` | Sarlavha va chat sanalari Toshkent vaqtida (server UTC bo'lsa ham). |

## 2. API — endpointlar

| Router | Endpointlar | Kim |
| --- | --- | --- |
| `auth.py` | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` | hamma |
| `workspaces.py` | `GET/POST /workspaces`, `PATCH /workspaces/{id}`, `GET/POST /workspaces/{id}/members`, `DELETE .../members/{user}` | a'zo; o'zgartirish faqat Owner |
| `meetings.py` | `GET/POST .../meetings` (ro'yxat, bot yuborish), `POST .../meetings/recordings` (mikrofon yoki fayl), `GET .../{id}` (tafsilot, xulosa, qatnashchilar), `GET .../{id}/live` (holat, ishtirokchilar, graph qadami), `GET .../{id}/transcript`, `GET .../{id}/transcript.json`, `GET .../{id}/media/{kind}` (imzolangan havola), `POST .../{id}/leave`, `POST .../{id}/retry`, `DELETE .../{id}` | a'zo; o'chirish muallif yoki Owner |
| `documents.py` | `GET/POST .../documents`, `POST .../{id}/retry`, `GET .../{id}/file`, `DELETE .../{id}` | a'zo; o'chirish yuklagan odam yoki Owner |
| `chat.py` | `GET/POST .../chats`, `GET/POST .../chats/{id}/messages`, `POST .../messages/{mid}/speech`, `DELETE .../chats/{id}` | faqat chat egasi |
| `media.py` | `GET /api/media/{token}` (HTTP Range, 206) | imzolangan token bilan |
| `webhooks.py` | `POST /api/webhooks/attendee` | HMAC imzo bilan |
| `streams.py` | `WS /ws/attendee/audio/{meeting_id}?token=` | meeting tokeni bilan |

## 3. API — Attendee bilan aloqa

Attendee'dan uch yo'l bilan ma'lumot keladi.

```mermaid
flowchart TB
    attendee["Attendee"] --> hook["<b>Webhook</b> (api/webhooks.py)<br/>HMAC imzo, ixtiyoriy"]
    attendee --> ws["<b>Ishtirokchilar ovozi</b> (api/streams.py)<br/>wss + token"]
    poll["<b>Polling</b> (beat, 20 s)"] --> attendee
    hook --> state["<b>Bot holatini moslash</b><br/>(services/meetings.py)"]
    poll --> state
    ws --> pieces["<b>Ovoz bo'laklari</b><br/>(services/participant_audio.py)"]
    pieces --> s3[("MinIO")]
    state --> queue["Qayta ishlashni navbatga qo'yish"]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef ext fill:#64748b,stroke:#475569,color:#fff
    class hook,ws,poll,state,pieces,queue ours
    class attendee,s3 ext
```

| Komponent | Funksiya | Tafsilot |
| --- | --- | --- |
| Bot yuborish | `services/meetings.start_bot_meeting` | Meeting yozadi, `deduplication_key`, MP3, gapirish hodisalari yoqilgan. `PUBLIC_BASE_URL` bo'lsa `per_participant_audio` WSS manzili (va sir bo'lsa webhook) qo'shiladi. |
| Holatni moslash | `apply_bot_state` | Attendee holati → meeting holati. `ended` da shartli UPDATE bilan bir marta `PROCESSING` va `process_meeting`. `fatal_error` da xato sababi o'zbekcha. |
| Chiqarish | `POST .../leave` | Avval `get_bot`. Faqat ruxsat etilgan holatlarda `leave`, aks holda faqat holatni moslaydi. |
| Jonli panel | `GET .../live`, `live_participants` | Holatni moslaydi, `participant_events` dan kim ichkarida va kim gapirayotganini, Redis'dan graph qadamini qaytaradi. |
| Ovoz oqimi | `api/streams.py`, `ParticipantAudioCollector` | Har bir ishtirokchi PCM'ini yig'adi. 1,2 s dan ortiq pauza yoki 20 s da WAV bo'lak, 0,6 s dan qisqa yoki jim (RMS < 200) bo'lak tashlanadi. Ulanish uzilsa ham qolganlari saqlanadi. |

## 4. API — chat (Assistant graph'i)

```mermaid
flowchart TB
    q["POST .../chats yoki .../messages"] --> ctx["<b>load_context</b><br/>oxirgi 6 xabar · oxirgi 20 meeting<br/>(sana, holat, xulosa)"]
    ctx --> search["<b>search</b><br/>oldingi savol + yangi savol → embed<br/>pgvector top 30 → rerank top 5 (≥ 0,3)"]
    search --> enough{"Manba bormi?"}
    enough -->|"ha"| answer["<b>answer</b><br/>bugungi sana + raqamlangan manbalar → LLM<br/>[n] belgilarini olib tashlash"]
    enough -->|"yo'q"| none["<b>not_enough</b>"]
    answer --> save["chat_messages: savol, javob, manbalar"]
    none --> save

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef done fill:#14532d,stroke:#22c55e,color:#fff
    class ctx,search,answer,none ours
    class save done
```

"Eshitish": `POST .../speech` → `plain_text` (Markdown belgilarisiz) → `guess_language` → `ZehnClient.speak`.

## 5. Worker — vazifalar

```mermaid
flowchart TB
    redis[("Redis")] --> t1["<b>process_meeting</b>(meeting_id)"]
    redis --> t2["<b>index_document</b>(document_id)"]
    redis --> t3["<b>poll_bots</b>()"]
    t1 --> g["run_meeting_graph<br/>(graphs/meeting.py)"]
    t2 --> d["index_document<br/>(services/documents.py)"]
    t3 --> p["poll_active_bots +<br/>requeue_stuck_processing<br/>(services/meetings.py)"]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef ext fill:#1e293b,stroke:#475569,color:#fff
    class t1,t2,t3,g,d,p ours
    class redis ext
```

| Vazifa | Kim navbatga qo'yadi | Nima qiladi |
| --- | --- | --- |
| `onmeeting.process_meeting` | bot `ended` bo'lganda, yozuv yuklanganda, "Qayta ishlash" tugmasi, qotib qolgan meeting | Meeting Intelligence graph'i (6–7-bo'lim) |
| `onmeeting.index_document` | hujjat yuklanganda yoki "Qayta" | Hujjat matnini qidiruvga qo'shadi (8-bo'lim) |
| `onmeeting.poll_bots` | beat, har 20 s | Bot holatlari va qotib qolgan meeting'lar (9-bo'lim) |

Har bir vazifa o'z event loop'ida (`SelectorEventLoop`, psycopg uchun) va o'z DB ulanishida (`task_session`, NullPool) ishlaydi. `task_acks_late` va `prefetch_multiplier=1`: worker to'xtasa, vazifa qayta yetkaziladi.

## 6. Worker — `process_meeting` (Meeting Intelligence graph'i)

```mermaid
flowchart TB
    run["<b>run_meeting_graph</b><br/>status = PROCESSING · checkpoint'ni o'qish<br/>davom etish yoki yangidan boshlash"] --> fetch["<b>fetch_recording</b><br/>Attendee /recording → yuklab olish → MinIO<br/>(yozuv bor bo'lsa o'tkaziladi)"]
    fetch --> people["<b>save_participants</b><br/>/participants + /participant_events<br/>→ speakers.attendance → meeting_participants"]
    people --> stt["<b>transcribe</b><br/>(7-bo'lim) → transcript_segments"]
    stt --> index["<b>index_transcript</b><br/>transcript_passages → embed → chunks"]
    index --> propose["<b>propose_findings</b><br/>findings.propose_findings → LLM (JSON schema)"]
    propose --> verify["<b>verify_findings</b><br/>findings.verify: iqtibos transkriptda bormi"]
    verify --> ok{"Topilmagan iqtibos bor<br/>va urinish < 2?"}
    ok -->|"ha"| propose
    ok -->|"yo'q"| save["<b>save_findings</b><br/>meeting_summaries"]
    save --> tts["<b>speak_summary</b><br/>spoken_summary → plain_text → TTS → summary.mp3"]
    tts --> fin["<b>finish</b><br/>status = COMPLETED"]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef done fill:#14532d,stroke:#22c55e,color:#fff
    class run,fetch,people,stt,index,propose,verify ours
    class save,tts,fin done
```

| Tugun | Asosiy funksiyalar | Natija allaqachon bo'lsa |
| --- | --- | --- |
| `fetch_recording` | `AttendeeClient.get_recording`, `download`, `storage.put_file` | `recording_key` bor → o'tkaziladi (mikrofon va fayl yozuvlari) |
| `save_participants` | `list_participants`, `list_participant_events`, `speakers.attendance` | Bot yo'q → o'tkaziladi. Bor → qayta yoziladi |
| `transcribe` | 7-bo'limga qarang | Segmentlar bor → o'tkaziladi |
| `index_transcript` | `knowledge.transcript_passages` (~1200 belgi, speaker va vaqt bilan), `replace_chunks` | Bo'laklar bor → o'tkaziladi |
| `propose_findings` | `findings.propose_findings`: uzun transkript 60 000 belgidan bo'linib, bo'laklar alohida xulosalanadi va birlashtiriladi; `checked_findings` JSON'ni tekshiradi | Xulosa bor → o'tkaziladi |
| `verify_findings` | `findings.verify`: iqtibosni bitta yoki ikki ketma-ket segmentda so'zma-so'z qidiradi, `start_ms` va `speaker` ni transkriptdan oladi | — |
| `save_findings` | `MeetingSummary` | Bor → yozilmaydi |
| `speak_summary` | `spoken_summary`, `plain_text`, `ZehnClient.speak` (4096 belgidan bo'linadi) | Audio bor → o'tkaziladi |

- **Checkpoint:** `AsyncPostgresSaver`, thread `meeting-<id>`. Har tugundan keyin saqlanadi. Xato bo'lsa, meeting `FAILED` (sababi bilan), keyingi ishga tushirish o'sha tugundan davom etadi.
- **Joriy qadam:** har tugun `progress.set_step` bilan Redis'ga yozadi, jonli panel uni ko'rsatadi.
- **Vaqtinchalik fayllar:** har ishga tushirish uchun alohida vaqtinchalik papka, oxirida o'chiriladi.

## 7. Worker — `transcribe` tuguni ichida

```mermaid
flowchart TB
    start["transcribe"] --> has{"Ishtirokchilar ovozi<br/>bo'laklari bormi?"}
    has -->|"ha"| pp["<b>_participant_segments</b><br/>stored_pieces → har bir WAV → STT<br/>ism: participant_uuid → Attendee<br/>vaqt: bo'lak boshi − yozuv boshi"]
    has -->|"yo'q"| mix["<b>_mixed_segments</b>"]
    mix --> norm["audio.normalize<br/>mono 16 kHz MP3"]
    norm --> split["audio.split<br/>silencedetect → plan_cuts (~2 daqiqa)"]
    split --> stt["ZehnClient.transcribe × N<br/>(4 tadan parallel, so'z vaqtlari)"]
    stt --> who{"Bot meeting'imi?"}
    who -->|"ha"| ev["speakers.platform_intervals<br/>speech_start / speech_stop"]
    who -->|"yo'q"| dia["speakers.diarized_intervals<br/>butun yozuv bo'yicha diarizatsiya"]
    ev --> words["<b>lines_from_words</b><br/>join_word_parts → har so'zga speaker<br/>→ qatorlar → qisqa xatolarni silliqlash"]
    dia --> words
    pp --> out["transcript_segments + til"]
    words --> out

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef done fill:#14532d,stroke:#22c55e,color:#fff
    class pp,mix,norm,split,stt,ev,dia,words ours
    class out done
```

| Qadam | Tafsilot |
| --- | --- |
| Ishtirokchilar ovozi | Har bir bo'lak bitta odamning ovozi, shuning uchun har bir qatorning speakeri aniq. Ism `list_participants` va `list_participant_events` dan. |
| Normallashtirish | `ffmpeg -ac 1 -ar 16000 -b:a 48k`. Video bo'lsa, faqat ovozi olinadi. |
| Bo'lish | 2 daqiqadan uzun bo'lsa: `silencedetect` (−35 dB, 0,4 s), har ~120 s belgidan ±30 s ichidagi eng yaqin pauzada kesiladi. |
| STT | `zehn-whisper`, `verbose_json`, segment va so'z vaqtlari, 180 s chegara. Bo'lak ofseti vaqtga qo'shiladi. |
| Speaker manbai | Bot: platformaning gapirish hodisalari. Mikrofon: butun yozuvga bitta diarizatsiya, shunda "Speaker 1" butun meeting davomida bir xil odam. |
| So'zga biriktirish | So'z o'sha vaqtda eng ko'p gapirgan odamga beriladi (1 s gacha yaqin navbat ham hisoblanadi). `yo` + `'q` kabi bo'lingan so'zlar birlashtiriladi. Yangi qator: speaker almashganda, 1,5 s pauzada yoki 30 s da. Mikrofonda 1,2 s dan qisqa adashgan qator qo'shnisiga qo'shiladi. Nomsiz speakerlar birinchi gapirish tartibida raqamlanadi. |

## 8. Worker — `index_document`

```mermaid
flowchart TB
    a["status = processing"] --> b["storage.get_bytes"]
    b --> c["extract_pages<br/>PDF: pypdf (bet) · DOCX: python-docx · TXT/MD"]
    c --> d["to_passages → split_text<br/>~1200 belgi, 150 ustma-ust, bet raqami"]
    d --> e{"Matn bormi?"}
    e -->|"yo'q"| f["status = failed<br/>(skan rasm bo'lishi mumkin)"]
    e -->|"ha"| g["replace_chunks<br/>embed (32 tadan) → chunks"]
    g --> h["status = ready"]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef done fill:#14532d,stroke:#22c55e,color:#fff
    class a,b,c,d ours
    class f,g,h done
```

## 9. Worker — `poll_bots`

```mermaid
flowchart TB
    tick["beat: har 20 s"] --> poll["<b>poll_active_bots</b><br/>bot_id bor va holati joining, waiting_room,<br/>recording yoki bot_finishing"]
    poll --> get["AttendeeClient.get_bot"]
    get --> apply["<b>apply_bot_state</b><br/>holatni moslash; ended → bir marta process_meeting"]
    tick --> stuck["<b>requeue_stuck_processing</b><br/>PROCESSING va 15 daqiqa o'zgarmagan<br/>→ qayta process_meeting"]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    class tick,poll,get,apply,stuck ours
```

| Attendee holati | Meeting holati |
| --- | --- |
| `ready`, `scheduled`, `staged`, `joining` | `JOINING` (1) |
| `waiting_room` | `WAITING_ROOM` (2) |
| `joined_*`, breakout holatlari | `RECORDING` (3) |
| `leaving`, `post_processing` | `BOT_FINISHING` (4) |
| `ended` | `PROCESSING` (5) → graph → `COMPLETED` (6) |
| `fatal_error`, `data_deleted` | `FAILED` (7) |

## 10. Umumiy klientlar

| Klient | Fayl | Qoidalar |
| --- | --- | --- |
| `ZehnClient` | `integrations/zehn.py` | `transcribe`, `diarize`, `speak`, `chat`, `chat_json`, `embed`, `rerank`. Hammasi `_call` orqali: har xizmat (stt, tts, llm) uchun 4 tadan ortiq parallel so'rov yo'q; 429 da `Retry-After`; 503/504 da 1, 2, 4 s; xatoda `X-Request-Id`. |
| `AttendeeClient` | `integrations/attendee.py` | `create_bot`, `get_bot`, `leave`, `get_recording`, `list_participants`, `list_participant_events` (cursor pagination), `delete_data`, `download` (oqim bilan). Xato → `AttendeeError` (502). |
| `verify_webhook_signature` | `integrations/attendee.py` | Kanonik JSON ustida HMAC-SHA256, base64. |

Ranglar: ko'k — qadam, yashil — natijani saqlaydigan qadam, to'q ko'k — kirish va ruxsat.

Chizilmagan: Web App ichki tuzilishi. Dastlabki dizayndagi Realtime Gateway va Integration Worker (tasdiq va recap email) yo'q ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md), [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).
