# ADR-0012: Barcha AI qobiliyatlari uchun kompaniya AI serveri

- **Holat** — Qabul qilingan (dasturchi qarori)
- **Sana** — 2026-12-01
- **Nimani o'zgartiradi** — [ADR-0002](0002-hybrid-ai-provider-architecture.md): gibrid va ko'p provayderli arxitektura kelajak tamoyili bo'lib qoladi, hozir esa bitta provayder ishlatiladi. [ADR-0008](0008-meeting-output-files.md) va DEC-015: TTS provayderi shu serverning bir qismi.
- **Hal qiladi** — DEC-010 ning provayder tanlovi qismi.

## Kontekst

[ADR-0002](0002-hybrid-ai-provider-architecture.md):
- har bir AI qobiliyati uchun alohida port;
- provayderlar orasida fallback;
- lokal va bulutli modellarni aralashtirishni taklif qilgan edi.

DEC-010 STT, diarizatsiya, embedding, reranking, LLM va TTS provayderlarini tanlashni ochiq qoldirgan edi. DEC-015 da TTS uchun kompaniyaning o'zi joylashtirgan AI serveri tanlangan edi.

Kompaniya serveri (`zehn/api`) endi barcha kerakli qobiliyatlarni bitta API orqali beradi. API OpenAI formatida, kirish bitta loyiha kaliti bilan.

## Qaror

1. **Barcha AI qobiliyatlari uchun yagona provayder: kompaniya AI serveri.**

| Qobiliyat | Model | Endpoint |
| --- | --- | --- |
| STT (so'z va segment vaqtlari bilan) | `zehn-whisper` | `POST /v1/audio/transcriptions` |
| Diarizatsiya | `zehn-whisper` xizmati | `POST /v1/audio/diarizations` |
| TTS | `omnivoice` | `POST /v1/audio/speech` |
| LLM (JSON schema bilan) | `glm-5.3-flash` (sozlamada o'zgartiriladi) | `POST /v1/chat/completions` |
| Embedding (1024 o'lcham) | `zehn-embed` | `POST /v1/embeddings` |
| Reranking | `zehn-rerank` | `POST /v1/rerank` |

2. **Server qo'llanmasidagi qoidalarga amal qilinadi.**
   - Har bir xizmat uchun bir vaqtda ko'pi bilan 4 ta so'rov. LLM, embedding va rerank bitta xizmat hisoblanadi.
   - 429 javobida `Retry-After` kutiladi.
   - 503 va 504 javoblarida 1, 2, 4 soniyadan keyin qayta uriniladi.
   - Audio fayl 50 MB gacha. 5 daqiqadan uzun yozuv pauzalardan bo'linadi (hozir ~2 daqiqalik bo'laklar).
   - TTS'ga bir so'rovda 4096 belgigacha matn yuboriladi.
   - Xatolarda `X-Request-Id` loglanadi.
3. **Kalit va manzil faqat muhit sozlamasida saqlanadi** (`COMPANY_LLM`, `ZEHN_*`) va hech qachon commit qilinmaydi.
4. **Tillar:** o'zbek, rus va ingliz (DEC-015). STT tilni avtomatik aniqlay oladi.
5. **Klient:** `backend/src/onmeeting/integrations/zehn.py` dagi bitta `ZehnClient`. Alohida port interfeysi, ikkinchi provayder va avtomatik fallback **hozir yo'q**. Testlar HTTP darajasida mock qilinadi (`respx`), pullik chaqiruv qilinmaydi.

## Oqibatlar

- **Ijobiy.**
  - Ma'lumotlar kompaniya infratuzilmasidan chiqmaydi (`NFR-PRIV-003`).
  - Bitta kalit, bitta klient, bitta xato formati.
  - Ovoz, matn va qidiruv modellari bir manbadan.
- **Salbiy.**
  - Server ishlamasa, yangi meeting'lar qayta ishlanmaydi, chunki fallback yo'q (`NFR-REL-003`). Meeting "xato" holatiga o'tadi va keyin qayta ishlanadi.
  - 2026-12-01 da bir marta STT juda sekin ishladi (2 daqiqalik yozuvga ~6 daqiqa). Keyingi o'lchovlarda u tez ishladi (73 soniyalik yozuvga 5–14 soniya). Barqarorlik hali o'lchanmagan.
- **Ochiq qoladi** (`NFR-AIQ-*`): WER va DER, ajratib olish sifati, qidiruv sifati va TTS sifatini o'lchash. Provayder tanlangan, lekin uning sifati benchmark qilinmagan. Qabul chegaralari ham hali belgilanmagan.

## Bog'liq talablar

`FR-STT-002`, `FR-SPK-001`, `FR-INT-001`, `FR-RAG-001`, `FR-AST-006`, `FR-AST-007`, `FR-OUT-002`, `NFR-PRIV-003`, `NFR-REL-002`, `NFR-REL-003`, `NFR-MAINT-001`, `NFR-TEST-001`, `NFR-AIQ-001`–`NFR-AIQ-011`. DEC-010 ning provayder qismini hal qiladi, DEC-015'ni tasdiqlaydi.
