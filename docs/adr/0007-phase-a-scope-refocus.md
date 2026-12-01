# ADR-0007: Doirani meeting bot orqali yozib olishga (Phase A) jamlash va Tasks modulini olib tashlash

- **Holat** — Qabul qilingan (mentor ko'rib chiqqandan keyin dasturchi qarori)
- **Sana** — 2026-11-27
- **Nimaning o'rnini egallaydi** — [ADR-0004](0004-native-tasks-module.md) (o'zimizning Tasks moduli) to'liq
- **Nimani o'zgartiradi** — [ADR-0003](0003-livekit-plane-and-recall-integrations.md): LiveKit Phase B'ga o'tadi. [ADR-0006](0006-attendee-meeting-bot-provider.md): Attendee orqali yozib olish P2 dan Phase A asosiy oqimiga o'tadi.
- **O'zgartirilgan (2026-12-01)** — [ADR-0011](0011-remove-recap-email-and-approval.md): natijalar faqat platforma ichida yetkaziladi, recap email va tasdiq olib tashlangan. [ADR-0014](0014-phase-a-implementation-baseline.md): jadvaldagi bir nechta P0 bandi keyinga qoldirilgan.

## Kontekst

Mentor ko'rib chiqqandan keyin dasturchi OnMeeting'ni bitta asosiy oqim atrofida qurilgan bitta platformaga toraytirdi. Oldingi talablar bu o'zgarishdan oldin yozilgan edi. Majburiy asos uchun [original-task.md](../requirements/original-task.md) asosiy manba bo'lib qoladi.

## Qaror

### Phase A — asosiy oqim (birinchi yetkaziladi)

1. OnMeeting Zoom, Google Meet va Microsoft Teams'dagi tashqi uchrashuvlarga meeting bot API orqali ulanadi. Birinchi navbatda ADR-0006'dagi provider adapter ortidagi **Attendee**.
2. Bot uchrashuvni yozib oladi. Keyin OnMeeting:
   - uni matnga aylantiradi;
   - spikerlarni ajratadi;
   - tekshirilgan uchrashuv tahlilini ajratib oladi (xulosa, qarorlar, vazifalar, xavflar, ochiq savollar);
   - ikkita natija fayli yaratadi: **transkript fayli** va text-to-speech bilan yaratilgan **xulosa audio fayli** ([ADR-0008](0008-meeting-output-files.md)).
3. Natijalar **platforma ichida** yoki inson tasdig'idan keyin **email orqali** yetkaziladi ([ADR-0009](0009-output-delivery.md)).

### Phase A bilan birga saqlanadigan majburiy asos

| Imkoniyat | Qaror | Kelib chiqishi |
| --- | --- | --- |
| WebSocket orqali brauzer mikrofonidan jonli yozish | Saqlanadi (P0) | original-task §2.1 |
| Audio va video fayl yuklash | Saqlanadi (P0) | original-task §2.1 |
| Diarization, spikerni qayta nomlash va birlashtirish, transkriptni tuzatish, sinxron pleyer | Saqlanadi (P0) | original-task §2.2, §1 |
| Ovozni ro'yxatdan o'tkazish va moslashtirish | Saqlanadi (P0). Bot uchrashuvlari uchun ixtiyoriy, u yerda meeting platformasidagi ishtirokchi ismlari tekshirilmagan ko'rsatiladigan nom bo'ladi | original-task §2.2 |
| Iqtibos tekshiruvi bilan vazifa va qarorlarni ajratib olish | Saqlanadi (P0) | original-task §2.3, §6 |
| Side-effect'lardan oldin inson tasdig'i | Saqlanadi (P0). Task-board'ga yuborish o'rniga tasdiqlangan recap email keladi. | original-task §2.3 |
| Manbali **matnli** Q&A bilan uchrashuvlararo va hujjatlar bo'yicha RAG | Saqlanadi (P0) | original-task §2.4 |
| **Jonli ovozli Q&A (WebSocket STT va TTS, bo'lib qo'yish bilan)** | **Keyinga qoldirilgan**, keyin **2026-11-28 da hozirgi doiradan olib tashlangan** (DEC-016 yopilgan). Bu original-task §2.4 va §8.6 dan yozib qo'yilgan og'ish. Javoblarni ovozda o'qib berish (`FR-AST-007`) TTS qismini saqlaydi. | original-task §2.4 |

### Phase B — keyinroq, alohida hal qilinadi

- LiveKit orqali o'zimizning uchrashuvlar va xona ichidagi meeting agent Phase B'ga qoldiriladi.
- Phase A Phase B'ga to'sqinlik qilmasligi kerak:
  - Yozib olish manbasi yozuvning atributi bo'lib qoladi.
  - Qabul qilish yagona bo'lib qoladi.
  - ADR-0003'dagi LiveKit qarori rejalashtirilgan yo'nalish bo'lib qoladi.

### Olib tashlangan

| Band | Ta'sirlangan ID'lar |
| --- | --- |
| Tasks moduli va task-board'ga yuborish | `FR-TSK-001`, `FR-TSK-002`, `FR-TSK-004`, `FR-TSK-005`, `FR-TSK-006`, `FR-AST-004`, `FR-ANA-002`, `NFR-AIQ-010`, `UF-014`, `UF-019`, `EC-TSK-001`–`EC-TSK-006`, DEC-007. `FR-TSK-003` o'rniga `FR-OUT-004` keldi. |
| Chrome extension | `FR-CAP-005`, `UF-006` |
| Yo'q a'zolar o'rniga AI gapirishi | `FR-REP-001`–`FR-REP-003`, `UF-018`, `EC-TSK-007`, `EC-TSK-008` |
| Analitika | `FR-ANA-001`, `FR-ANA-003` |

Talab ID'lari hech qachon o'chirilmaydi yoki qayta raqamlanmaydi. Olib tashlangan bandlar o'z matnini holat izohi bilan saqlaydi. Project Manager roli vazifa majburiyatlarisiz, tasdiqlovchi rol sifatida qoladi. (Keyinroq 2026-11-28 da faqat Owner va Member rollarini qoldirgan [ADR-0010](0010-simplified-workspaces-and-roles.md) bilan olib tashlandi.)

## Oqibatlar

- **Ijobiy.**
  - Bitta aniq, namoyish qilsa bo'ladigan oqim.
  - Kamroq modul: vazifa ma'lumotlar modeli, vazifa UI yoki vazifa hisobotlari yo'q.
  - Tashqi uchrashuvni yozib olish asosiy demoga aylanadi, yuklash va jonli mikrofon yo'llari bilan qo'llab-quvvatlanadi.
- **Salbiy.** Attendee P0 bog'liqligiga aylanadi. Uning amaliy tekshiruvi (DEC-006) va Elastic License 2.0'ni ko'rib chiqish (DEC-013) endi muhim yo'lda. Yuklash va jonli mikrofon demo uchun zaxira bo'lib qoladi.
- **Salbiy.** Jonli ovozli Q&A'ni keyinga qoldirish asl topshiriqdan og'ish. Mentor buni yozma ravishda tasdiqlamaguncha, §8.6 demo bandi ("cross-meeting voice Q&A") va ovoz kechikishini baholash (`NFR-AIQ-009`) qamralmaydi.
- **Keyingi ishlar.**
  - Talablar, MVP rejasi, tadqiqot qaydlari, arxitektura hujjatlari va C4 diagrammalari shu doiraga moslab yangilanadi.
  - Yangi natijalar va yetkazish talablari `FR-OUT` prefiksidan foydalanadi.

## Bog'liq talablar

`FR-CAP-001`, `FR-CAP-002`, `FR-CAP-004`, `FR-CAP-006`, `FR-CAP-007`, `FR-CAP-008`, `FR-SPK-002`, `FR-SPK-004`, `FR-INT-001`, `FR-INT-002`, `FR-APR-001`, `FR-AST-001`, `FR-AST-002`, `FR-OUT-001`–`FR-OUT-004`, `NFR-AIQ-009`. DEC-001, DEC-006 va DEC-007'ni yangilaydi hamda DEC-014, DEC-015 va DEC-016'ni qo'shadi.
