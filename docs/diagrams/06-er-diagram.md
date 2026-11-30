# Ma'lumotlar bazasi ER diagrammasi

**Nimani ko'rsatadi:** asosiy PostgreSQL jadvallari va ular qanday bog'langani. U ba'zi jadvallarni bo'lishadigan uchta kichik rasmga bo'lingan. Faqat asosiy ustunlar ko'rsatilgan; to'liq ustunlar migratsiyalar bilan keladi.

Uchrashuv ma'lumotlarini saqlaydigan har bir jadvalda `workspace_id` bor — to'g'ridan-to'g'ri yoki uchrashuvi orqali. Har bir so'rov u bo'yicha filtrlanadi. Workspace ajratilishi shunday ishlaydi ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).

## 1. Foydalanuvchilar va workspace'lar

```mermaid
erDiagram
    USER ||--o{ MEMBERSHIP : has
    WORKSPACE ||--o{ MEMBERSHIP : has
    WORKSPACE ||--o{ INVITATION : sends
    USER ||--o| VOICE_PROFILE : owns

    USER {
        uuid id PK
        string email UK
        string name
    }
    WORKSPACE {
        uuid id PK
        string name
        uuid created_by FK
    }
    MEMBERSHIP {
        uuid workspace_id FK
        uuid user_id FK
        string role "owner yoki member"
    }
    INVITATION {
        uuid id PK
        uuid workspace_id FK
        string email
        string status
    }
    VOICE_PROFILE {
        uuid id PK
        uuid user_id FK
        string embedding_ref
    }
```

## 2. Uchrashuvlar, transkriptlar va topilmalar

```mermaid
erDiagram
    WORKSPACE ||--o{ MEETING : contains
    MEETING ||--o| CAPTURE_REQUEST : "bot capture"
    MEETING ||--o{ RECORDING : has
    MEETING ||--o{ TRANSCRIPT_REVISION : has
    TRANSCRIPT_REVISION ||--o{ SPEAKER : has
    TRANSCRIPT_REVISION ||--o{ SEGMENT : has
    SPEAKER ||--o{ SEGMENT : says
    TRANSCRIPT_REVISION ||--o{ FINDING_SET : "analyzed into"
    FINDING_SET ||--o{ FINDING : has
    FINDING ||--o{ EVIDENCE : "proved by"
    SEGMENT ||--o{ EVIDENCE : quoted
    MEETING ||--o{ OUTPUT_FILE : produces

    MEETING {
        uuid id PK
        uuid workspace_id FK
        string title
        string source "bot, mic, upload"
        string project_tag
    }
    CAPTURE_REQUEST {
        uuid id PK
        uuid meeting_id FK
        string dedup_key UK
        string bot_id
        string state
    }
    RECORDING {
        uuid id PK
        uuid meeting_id FK
        string object_key
        string checksum
    }
    TRANSCRIPT_REVISION {
        uuid id PK
        uuid meeting_id FK
        int revision_no
    }
    SPEAKER {
        uuid id PK
        uuid revision_id FK
        string label
        string label_source
    }
    SEGMENT {
        uuid id PK
        uuid revision_id FK
        uuid speaker_id FK
        int start_ms
        int end_ms
        text text
    }
    FINDING_SET {
        uuid id PK
        uuid revision_id FK
        bool active
    }
    FINDING {
        uuid id PK
        uuid finding_set_id FK
        string category
        string status "proposed, verified, unverified, stale"
    }
    EVIDENCE {
        uuid id PK
        uuid finding_id FK
        uuid segment_id FK
        text quote
    }
    OUTPUT_FILE {
        uuid id PK
        uuid meeting_id FK
        string kind "transcript_json, summary_mp3"
        string object_key
    }
```

## 3. Tasdiq, qidiruv va chat

```mermaid
erDiagram
    MEETING ||--o{ APPROVAL_REQUEST : "recap for"
    APPROVAL_REQUEST ||--o{ APPROVAL_DECISION : "decided by"
    APPROVAL_REQUEST ||--o{ EMAIL_DELIVERY : "sent as"
    WORKSPACE ||--o{ DOCUMENT : contains
    WORKSPACE ||--o{ CHUNK : "search index"
    WORKSPACE ||--o{ CONVERSATION : has
    CONVERSATION ||--o{ MESSAGE : has
    CAPTURE_REQUEST ||--o{ WEBHOOK_EVENT : receives

    APPROVAL_REQUEST {
        uuid id PK
        uuid meeting_id FK
        int version
        string payload_hash
        string status
    }
    APPROVAL_DECISION {
        uuid id PK
        uuid request_id FK
        int version
        uuid approver_id FK
        string decision
    }
    EMAIL_DELIVERY {
        uuid id PK
        uuid request_id FK
        string idempotency_key UK
        string status
    }
    DOCUMENT {
        uuid id PK
        uuid workspace_id FK
        string object_key
        string status
    }
    CHUNK {
        uuid id PK
        uuid workspace_id FK
        string source_type "segment yoki document"
        vector embedding
    }
    CONVERSATION {
        uuid id PK
        uuid workspace_id FK
        uuid user_id FK
    }
    MESSAGE {
        uuid id PK
        uuid conversation_id FK
        text text
        json citations
    }
    WEBHOOK_EVENT {
        uuid id PK
        string idempotency_key UK
        uuid capture_request_id FK
    }
```

Jadval va ustun nomlari kodga mos bo'lishi uchun inglizcha qoldirilgan.

## Ma'lumotlar bazasidagi asosiy qoidalar

| Qoida | Qanday |
| --- | --- |
| Har bir workspace'da bir kishiga bitta a'zolik | Unique (`workspace_id`, `user_id`) |
| Bir yozib olishga bitta faol bot | Unique `dedup_key` |
| Webhook bir marta qayta ishlanadi | `WEBHOOK_EVENT`da unique `idempotency_key` |
| Versiyalar bir-birining ustidan yozilmaydi | Unique (`meeting_id`, `revision_no`) |
| Qayta ishlash topilmalarni takrorlamaydi | Har bir versiya uchun faqat bitta `FINDING_SET` `active` |
| Har bir recap versiyasiga bitta qaror | `APPROVAL_DECISION`da unique (`request_id`, `version`) |
| Recap email ko'pi bilan bir marta yuboriladi | `EMAIL_DELIVERY`da unique `idempotency_key` |
| Tez qidiruv | `CHUNK.embedding` ustida pgvector indeksi, chunk matni ustida full-text indeks, hamma joyda `workspace_id` ustida indeks |

Chizilmagan: kutubxona o'zi yaratadigan LangGraph checkpoint jadvallari (`PostgresSaver`) va audit log jadvali.
