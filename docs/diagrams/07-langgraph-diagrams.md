# LangGraph diagrammalari

**Nimani ko'rsatadi:** OnMeeting'dagi ikkita LangGraph graph'i, ularning qadamlari, qarorlari va qayerda saqlashi yoki qayta urinishi. Holat: 2026-12-01, kod: `backend/src/onmeeting/graphs/` ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).

Belgilar:
- yumaloq quti: boshlanish yoki tugash;
- romb: qaror;
- punktir strelka: **qayta urinish**;
- yashil quti: natijani saqlaydigan qadam.

## 1. Meeting Intelligence (uchrashuvni qayta ishlash)

Yozuvdan tekshirilgan xulosa va xulosa audiosigacha. Celery worker'da ishlaydi (`graphs/meeting.py`).

```mermaid
flowchart TB
    start([Boshlanish]) --> fetch["fetch_recording<br/>Yozuvni MinIO'ga olish"]
    fetch --> people["save_participants<br/>Qatnashchilar"]
    people --> stt["transcribe<br/>Transkript va speakerlar"]
    stt --> index["index_transcript<br/>Qidiruv bo'laklari"]
    index --> propose["propose_findings<br/>Xulosa, qarorlar, vazifalar"]
    propose --> verify["verify_findings<br/>Iqtiboslarni transkriptda qidirish"]
    verify --> ok{"Hamma iqtibos topildimi?"}
    ok -->|"yo'q, urinish qoldi"| propose
    ok -->|"ha yoki urinishlar tugadi"| save["save_findings"]
    save --> tts["speak_summary<br/>MP3 xulosa"]
    tts --> done([finish])

    linkStyle 7 stroke:#f59e0b,stroke-dasharray:5 5
    classDef step fill:#2563eb,stroke:#1e40af,color:#fff
    classDef save fill:#14532d,stroke:#22c55e,color:#fff
    class fetch,people,stt,index,propose,verify step
    class save,tts save
```

| Saqlanadigan holat (`MeetingState`) | Misol |
| --- | --- |
| Qaysi uchrashuv | `meeting_id` |
| Til | `uz`, `ru` yoki `en` |
| Taklif qilingan topilmalar | xulosa, qarorlar, vazifalar (iqtibos, `verified`, `start_ms`, `speaker` bilan) |
| Topilmagan iqtiboslar | qayta so'rashda modelga beriladi |
| Urinishlar soni | ko'pi bilan 2 |

- **Checkpoint.** Holat har bir qadamdan keyin PostgreSQL'ga saqlanadi (`AsyncPostgresSaver`, thread `meeting-<id>`). Xato yoki worker to'xtasa, keyingi ishga tushirish o'sha qadamdan davom etadi.
- **Haqiqat manbai — OnMeeting jadvallari.** Har bir qadam natijasi allaqachon saqlanganini tekshiradi (segmentlar, bo'laklar, xulosa, audio) va bo'lsa, ishni o'tkazib yuboradi.
- **Urinishlar tugasa,** topilma o'chirilmaydi, "tekshirilmagan" belgisi bilan saqlanadi.
- **Joriy qadam** Redis'ga yoziladi va meeting sahifasida ko'rsatiladi.
- Bot meeting'ida `fetch_recording` Attendee'dan oladi. Mikrofon yoki fayl yozuvi oldindan saqlangan, shuning uchun bu qadam o'tkazib yuboriladi.

## 2. Assistant (chat savollari)

Savolga manbalar bilan javob beradi. API ichida ishlaydi (`graphs/assistant.py`). "Eshitish" (TTS) javobdan keyin alohida chaqiruv.

```mermaid
flowchart TB
    start([Savol]) --> ctx["load_context<br/>Chat tarixi va oxirgi meeting'lar (sana bilan)"]
    ctx --> search["search<br/>Workspace ichida vektor qidiruv va rerank"]
    search --> enough{"Manba bormi?"}
    enough -->|"ha"| answer["answer<br/>Raqamlangan manbalardan javob"]
    enough -->|"yo'q"| unsure["not_enough<br/>Ma'lumot topilmadi"]
    answer --> done([Javob va manbalar])
    unsure --> done

    classDef step fill:#2563eb,stroke:#1e40af,color:#fff
    class ctx,search,answer,unsure step
```

| Holat (`AssistantState`) | Misol |
| --- | --- |
| Savol va chat | `question`, `chat_id`, `workspace_id` |
| Tarix | oxirgi 6 ta xabar |
| Manbalar | topilgan bo'laklar va oxirgi 20 ta meeting katalogi, raqamlangan |
| Javob | matn va iqtibos qilingan manbalar |

- **Checkpointer yo'q.** Chat tarixi `chats` va `chat_messages` jadvallarida saqlanadi, graph har savolda yangidan ishlaydi.
- **Sana.** Bugungi sana (Toshkent vaqti) va meeting'larning sanasi kontekstga qo'shiladi, shunda "bugun", "oxirgi meeting" kabi savollarga javob beriladi.
- **Manba belgilari** (`[1]`) javob matnidan olib tashlanadi, manbalar alohida ko'rsatiladi.

## Dastlabki dizayndan farqlar

- **Recap Approval graph'i olib tashlangan** ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)). Shu sababli inson tasdig'i uchun `interrupt()` pauzasi yo'q. Asl topshiriq LangGraph dizaynida tasdiq interrupt'ini kutadi, bu yozib qo'yilgan og'ish.
- **Ma'no tekshiruvi** ("iqtibos da'voni qo'llaydimi") yo'q: faqat iqtibos tekshiriladi.
- **Media qadamlari** (yozuv, transkript, indeks) dizaynda alohida worker'larda edi, endi Meeting Intelligence graph'ining tugunlari.
