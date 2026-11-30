# C4 4-daraja — Kod (Code)

**Nimani ko'rsatadi:** uchta komponent ichidagi asosiy klasslar.

**Nega kerak:** C4 bu darajani ixtiyoriy deb hisoblaydi va odatda u koddan chiziladi. OnMeeting'da hali kod yo'q, shuning uchun bular noto'g'ri dizayn tizimning va'dasini buzadigan uchta joy uchun **dizayn eskizlari**:

| Diagramma | Qaysi va'dani himoya qiladi |
| --- | --- |
| 1. Recap tasdig'i | Tasdiqsiz hech qanday email yuborilmaydi va hech biri ikki marta yuborilmaydi |
| 2. Tekshirilgan topilmalar | Transkriptda haqiqiy iqtibos bo'lmasa, hech narsa "tasdiqlangan" bo'lmaydi |
| 3. Meeting bot port'i | Attendee'ni almashtirish mumkin va bitta so'rov faqat bitta bot yuboradi |

Klass nomlari — takliflar va implementatsiyada o'zgarishi mumkin.

## 1. Recap tasdig'i

```mermaid
classDiagram
    direction TB
    class ApprovalRequest {
        +version
        +payload_hash
        +status
    }
    class ApprovalDecision {
        +approver
        +decision
    }
    class ExecutionLedger {
        +claim_once()
    }
    class EmailSender {
        <<interface>>
        +send(email, key)
    }
    class RealEmailSender
    class MockEmailSender

    ApprovalRequest "1" --> "0..1" ApprovalDecision : har versiyaga bitta
    ApprovalRequest --> ExecutionLedger : tasdiqdan keyin
    ExecutionLedger --> EmailSender : bir marta yuboradi
    EmailSender <|.. RealEmailSender
    EmailSender <|.. MockEmailSender
```

- **Tahrir — bu yangi versiya.** Emailni tahrirlash yangi versiya yaratadi va u yangi tasdiq talab qiladi.
- **`claim_once`.** U ikki marta bosilganda yoki qayta ishga tushgandan keyin ham faqat bitta yuborishga ruxsat beradi.

## 2. Tekshirilgan topilmalar

```mermaid
classDiagram
    direction TB
    class Finding {
        +claim
        +status
    }
    class Evidence {
        +quote
        +speaker
        +start_ms
    }
    class EvidenceVerifier {
        +verify(finding)
    }
    class QuoteMatcher {
        +quote_exists()
    }
    class MeaningJudge {
        <<interface>>
        +supports_claim()
    }

    Finding "1" --> "1..*" Evidence
    EvidenceVerifier --> Finding : holatni belgilaydi
    EvidenceVerifier --> QuoteMatcher : 1-qadam
    EvidenceVerifier --> MeaningJudge : 2-qadam
```

- **"Tekshirilgan"dan oldin ikki tekshiruv.** Iqtibos transkriptda bo'lishi va uning ma'nosi da'voni qo'llab-quvvatlashi kerak. "Mayadan so'rashim mumkin" degan gap Mayani mas'ul qilmaydi.
- **Spiker va vaqt** doim transkriptdan olinadi, hech qachon AI modeldan emas.

## 3. Meeting bot port'i

```mermaid
classDiagram
    direction TB
    class BotService {
        +request_capture()
    }
    class CaptureRequest {
        +meeting_url
        +deduplication_key
        +state
    }
    class MeetingBotProvider {
        <<interface>>
        +create_bot()
        +get_recording()
    }
    class AttendeeAdapter
    class MockBotProvider

    BotService --> CaptureRequest : yaratadi
    BotService --> MeetingBotProvider : ishlatadi
    MeetingBotProvider <|.. AttendeeAdapter
    MeetingBotProvider <|.. MockBotProvider
```

- **Almashtiriladigan provayder.** Kodning qolgan qismi faqat `MeetingBotProvider`'ni biladi. Testlar mock'dan foydalanadi, keyinroq Attendee o'rniga Recall.ai yoki Vexa qo'yilishi mumkin ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)).
- **Bir so'rovga bitta bot.** `deduplication_key` xuddi shu so'rov uchun ikkinchi botni to'xtatadi.
