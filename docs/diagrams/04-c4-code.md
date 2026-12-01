# C4 4-daraja — Kod (Code)

**Nimani ko'rsatadi:** uchta muhim joydagi asosiy klass va funksiyalar. Holat: 2026-12-01, `backend/src/onmeeting/` dagi koddan chizilgan.

**Nega kerak:** C4 bu darajani ixtiyoriy deb hisoblaydi. Bu yerda faqat noto'g'ri kod tizimning va'dasini buzadigan uchta joy ko'rsatilgan:

| Diagramma | Qaysi va'dani himoya qiladi |
| --- | --- |
| 1. Tekshirilgan topilmalar | Transkriptda haqiqiy iqtibos bo'lmasa, hech narsa "tasdiqlangan" bo'lmaydi |
| 2. Attendee boti | Bitta meeting uchun bitta bot, va bot tugaganda qayta ishlash faqat bir marta boshlanadi |
| 3. AI klienti | Kompaniya serveri qoidalari (parallellik, qayta urinish) hamma joyda bir xil bajariladi |

Dastlabki dizayndagi "Recap tasdig'i" diagrammasi olib tashlandi ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).

## 1. Tekshirilgan topilmalar

```mermaid
classDiagram
    direction TB
    class findings {
        <<module>>
        +propose_findings(ai, title, segments, language, unfound_quotes)
        +checked_findings(result)
        +verify(item, segments)
    }
    class MeetingSummary {
        +summary
        +decisions
        +action_items
        +audio_key
    }
    class TranscriptSegment {
        +speaker
        +start_ms
        +text
    }

    findings --> TranscriptSegment : iqtibosni qidiradi
    findings --> MeetingSummary : verified, start_ms, speaker
```

- **Iqtibos so'zma-so'z topilishi kerak.** `verify` iqtibosni bitta yoki ikkita ketma-ket segmentda qidiradi. Topilmasa, graph modelni topilmagan iqtiboslar ro'yxati bilan qayta so'raydi (ko'pi bilan 2 urinish).
- **Spiker va vaqt** doim transkriptdan olinadi, hech qachon AI modeldan emas.
- **Ma'no tekshiruvi** (`MeaningJudge`) hali yo'q.

## 2. Attendee boti

```mermaid
classDiagram
    direction TB
    class AttendeeClient {
        +create_bot(url, deduplication_key, per_participant_audio_url)
        +get_bot(bot_id)
        +leave(bot_id)
        +get_recording(bot_id)
        +list_participants(bot_id)
        +list_participant_events(bot_id)
        +delete_data(bot_id)
    }
    class meetings {
        <<module>>
        +start_bot_meeting()
        +apply_bot_state(meeting, bot, on_ended)
        +poll_active_bots()
    }
    class Meeting {
        +bot_id
        +status
        +recording_key
    }

    meetings --> AttendeeClient : ishlatadi
    meetings --> Meeting : holatni o'zgartiradi
```

- **Bir meeting'ga bitta bot.** `deduplication_key = onmeeting-meeting-<id>`.
- **Qayta ishlash bir marta boshlanadi.** Bot `ended` bo'lganda `apply_bot_state` meeting'ni shartli UPDATE bilan `PROCESSING` ga o'tkazadi. Webhook va polling bir vaqtda kelsa ham, job faqat bir marta yuboriladi.
- **Port interfeysi yo'q.** Provayder bitta, testlar HTTP darajasida mock qilinadi ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)).

## 3. AI klienti

```mermaid
classDiagram
    direction TB
    class ZehnClient {
        +transcribe(audio, language)
        +diarize(audio)
        +chat(messages)
        +chat_json(messages, schema)
        +embed(texts)
        +rerank(query, documents, top_n)
        +speak(text, language)
        -_call(service, method, url)
    }
    class ZehnError {
        +upstream_status
        +request_id
    }

    ZehnClient --> ZehnError : xato bo'lsa
```

- **Bitta transport.** Hamma metodlar `_call` orqali o'tadi:
  - har bir xizmat (stt, tts, llm) uchun 4 tadan ortiq parallel so'rov yuborilmaydi;
  - 429 da `Retry-After` kutiladi, 503 va 504 da 1, 2, 4 soniyadan keyin qayta uriniladi.
- **Xatoda `X-Request-Id` saqlanadi,** shunda muammoni server egalariga aniq ko'rsatish mumkin ([ADR-0012](../adr/0012-company-ai-server-provider.md)).
