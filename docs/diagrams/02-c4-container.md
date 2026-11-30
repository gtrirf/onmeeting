# C4 2-daraja — Konteynerlar (Container)

**Nimani ko'rsatadi:** OnMeeting ichida alohida ishlaydigan qismlar va uchrashuv ular orqali yuqoridan pastga qanday o'tishi. "Konteyner" — bu ishlab turgan ilova, jarayon yoki ma'lumotlar bazasi. Barcha backend qismlari bitta Python kod bazasidan keladi (modulli monolit, [ADR-0001](../adr/0001-modular-monolith-architecture.md)) va Docker Compose bilan ishga tushadi.

```mermaid
flowchart TB
    user["<b>Owner / Member</b>"]

    subgraph OnMeeting["OnMeeting"]
        web["<b>Web App</b><br/>React + TypeScript"]
        api["<b>API</b><br/>FastAPI"]
        rt["<b>Realtime Gateway</b><br/>Jonli mic va chat WebSocket'lari"]
        db[("<b>PostgreSQL</b><br/>+ pgvector")]
        redis[("<b>Redis</b><br/>Job navbati")]
        s3[("<b>MinIO</b><br/>Media va fayllar")]
        mw["<b>Media Worker</b><br/>STT, spikerlar"]
        aw["<b>AI Worker</b><br/>Xulosa, fayllar, RAG"]
        iw["<b>Integration Worker</b><br/>Botlar, recap email"]
        local["<b>Lokal AI</b><br/>LLM, STT, TTS"]
    end

    attendee["<b>Attendee</b><br/>Meeting bot"]
    email["<b>Email xizmati</b>"]
    cloud["<b>Kompaniya AI API'lari</b>"]

    user --> web
    web --> api & rt
    api --> db & redis & s3
    redis --> mw & aw & iw
    mw --> local
    aw --> local
    aw -.-> cloud
    iw --> attendee
    iw --> email

    classDef app fill:#2563eb,stroke:#1e40af,color:#fff
    classDef data fill:#1e293b,stroke:#475569,color:#fff
    classDef ai fill:#0f766e,stroke:#115e59,color:#fff
    classDef ext fill:#64748b,stroke:#475569,color:#fff
    classDef opt fill:#64748b,stroke:#cbd5e1,color:#fff,stroke-dasharray:5 5
    class user,web,api,rt,mw,aw,iw app
    class db,redis,s3 data
    class local ai
    class attendee,email ext
    class cloud opt
```

## Uchrashuv qanday o'tadi

1. Foydalanuvchi **Web App**'da bot yuboradi, mikrofondan yozadi yoki fayl yuklaydi.
2. **API** so'rovni **PostgreSQL**'ga saqlaydi, mediani **Object Storage**'ga qo'yadi va **Redis**'ga job qo'yadi.
3. **Integration Worker** **Attendee** botini yuboradi va uning yozuvini import qiladi.
4. **Media Worker** audioni matnga aylantiradi va spikerlarni ajratadi.
5. **AI Worker** tekshirilgan xulosa, JSON transkript va MP3 xulosa audiosini yozadi hamda matnni qidiruv uchun indekslaydi.
6. Tasdiqdan keyin **Integration Worker** recap emailni yuboradi.

## Konteynerlar

| Konteyner | Texnologiya | Vazifasi |
| --- | --- | --- |
| Web App | React, Vite, TypeScript | Barcha ekranlar |
| API | Python, FastAPI | Kirish, workspace'lar, uchrashuvlar, natijalar, tasdiqlar, webhook'lar |
| Realtime Gateway | FastAPI WebSockets | Jonli mikrofondan yozish, matnli chat |
| PostgreSQL | PostgreSQL + pgvector | Barcha yozuvlar, qidiruv vektorlari, LangGraph checkpoint'lari |
| Redis | Redis | Celery uchun job navbati |
| Object Storage | MinIO (S3-mos) | Yozuvlar, hujjatlar, natija fayllari |
| Media Worker | Celery, FFmpeg | Audioni tayyorlash, STT, spikerlar, vaqt belgilari |
| AI Worker | Celery, LangGraph | Xulosa va tekshiruv, JSON va MP3 fayllar, RAG indekslash |
| Integration Worker | Celery, HTTPX | Attendee botlari, tasdiq va recap email |
| Lokal AI | vLLM, faster-whisper, pyannote, TTS (nomzodlar) | Ixtiyoriy lokal modellar |

Rasmni sodda saqlash uchun chizilmagan:
- API oldidagi reverse proxy;
- tiklash tekshiruvlari uchun Celery scheduler;
- LiveKit va meeting agent, ular Phase B'da keladi.
