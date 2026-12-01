# Ma'lumotlar bazasi ER diagrammasi

**Nimani ko'rsatadi:** PostgreSQL'dagi 11 ta jadval va ular qanday bog'langani. U jadvallarni bo'lishadigan uchta kichik rasmga bo'lingan. Faqat asosiy ustunlar ko'rsatilgan, to'liq ustunlar `backend/src/onmeeting/models/` va Alembic migratsiyalarida. Holat: 2026-12-01 ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).

Uchrashuv ma'lumotlarini saqlaydigan har bir jadvalda `workspace_id` bor: to'g'ridan-to'g'ri yoki uchrashuv yoki chat orqali. Har bir so'rov u bo'yicha filtrlanadi. Workspace ajratilishi shunday ishlaydi ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).

## 1. Foydalanuvchilar va workspace'lar

```mermaid
erDiagram
    USER ||--o{ MEMBER : "a'zo"
    WORKSPACE ||--o{ MEMBER : has
    USER ||--o{ WORKSPACE : owns

    USER {
        bigint id PK
        string email UK
        string name
        string password "Argon2 xesh"
    }
    WORKSPACE {
        bigint id PK
        string name
        bigint owner_id FK
    }
    MEMBER {
        bigint id PK
        bigint member_id FK
        bigint workspace_id FK
        timestamp joined_at
    }
```

## 2. Uchrashuvlar va natijalar

```mermaid
erDiagram
    WORKSPACE ||--o{ MEETINGS : contains
    MEETINGS ||--o{ TRANSCRIPT_SEGMENTS : has
    MEETINGS ||--o| MEETING_SUMMARIES : has
    MEETINGS ||--o{ MEETING_PARTICIPANTS : had

    MEETINGS {
        bigint id PK
        bigint workspace_id FK
        bigint created_by FK
        string title
        string platform "google_meet, zoom, teams, offline"
        bigint status "1 joining ... 6 completed, 7 failed"
        string bot_id UK
        string recording_key
    }
    TRANSCRIPT_SEGMENTS {
        bigint id PK
        bigint meeting_id FK
        int position
        string speaker
        int start_ms
        text text
    }
    MEETING_SUMMARIES {
        bigint id PK
        bigint meeting_id FK,UK
        text summary
        jsonb decisions "iqtibos, verified"
        jsonb action_items "egasi, iqtibos, verified"
        string audio_key
    }
    MEETING_PARTICIPANTS {
        bigint id PK
        bigint meeting_id FK
        string platform_uuid
        string name
        bool is_host
        int speaking_ms
    }
```

## 3. Hujjatlar, qidiruv va chat

```mermaid
erDiagram
    WORKSPACE ||--o{ DOCUMENTS : contains
    WORKSPACE ||--o{ CHUNKS : "qidiruv indeksi"
    DOCUMENTS ||--o{ CHUNKS : "bo'laklar"
    MEETINGS ||--o{ CHUNKS : "bo'laklar"
    WORKSPACE ||--o{ CHATS : has
    CHATS ||--o{ CHAT_MESSAGES : has

    DOCUMENTS {
        bigint id PK
        bigint workspace_id FK
        bigint uploaded_by FK
        string filename
        string storage_key
        string status "queued, processing, ready, failed"
    }
    CHUNKS {
        bigint id PK
        bigint workspace_id FK
        bigint document_id FK "yoki"
        bigint meeting_id FK "yoki"
        text text
        jsonb locator "page yoki start_ms, speaker"
        vector embedding "1024"
        string embedding_model
    }
    CHATS {
        bigint id PK
        bigint workspace_id FK
        bigint user_id FK
        string title
    }
    CHAT_MESSAGES {
        bigint id PK
        bigint chat_id FK
        string role "user yoki assistant"
        text content
        jsonb citations
    }
```

Jadval va ustun nomlari kodga mos bo'lishi uchun inglizcha qoldirilgan.

## Ma'lumotlar bazasidagi asosiy qoidalar

| Qoida | Qanday |
| --- | --- |
| Workspace'da bir kishiga bitta a'zolik | Unique (`member_id`, `workspace_id`) |
| Bir meeting'ga bitta bot | `meetings.bot_id` unique, Attendee'da `deduplication_key` |
| Bitta meeting'ga bitta xulosa | `meeting_summaries.meeting_id` unique |
| Qatnashchi meeting'da bir marta | Unique (`meeting_id`, `platform_uuid`) |
| Bo'lak bitta manbaga tegishli | `chunks` da check: `document_id` yoki `meeting_id`, faqat bittasi |
| O'chirish hosilalarni ham o'chiradi | Meeting, hujjat va chat FK'larida `ON DELETE CASCADE` |
| Tez qidiruv | `chunks.embedding` ustida HNSW (cosine) indeksi, hamma joyda `workspace_id` ustida indeks |

Chizilmagan:
- LangGraph o'zi yaratadigan checkpoint jadvallari (`checkpoints`, `checkpoint_blobs`, `checkpoint_writes`, `checkpoint_migrations`). Alembic ularga tegmaydi.
- Fayllar ma'lumotlar bazasida emas, MinIO'da saqlanadi: yozuvlar, ishtirokchilar ovozi bo'laklari, hujjatlar, xulosa audiosi.

Dastlabki dizayndagi `TRANSCRIPT_REVISION`, `SPEAKER`, `FINDING_SET`, `FINDING`, `EVIDENCE`, `OUTPUT_FILE`, `RECORDING`, `CAPTURE_REQUEST`, `VOICE_PROFILE`, `INVITATION`, `WEBHOOK_EVENT`, `APPROVAL_*` va `EMAIL_DELIVERY` hozir yo'q:
- topilmalar va dalil `meeting_summaries` dagi JSON ustunlarda;
- tasdiq va email olib tashlangan ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md));
- transkript versiyalari, speaker obyektlari, ovoz profillari va taklifnomalar keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).
