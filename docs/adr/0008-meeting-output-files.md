# ADR-0008: Uchrashuv natija fayllari — JSON transkript va MP3 xulosa audiosi

- **Holat** — Qabul qilingan (dasturchi qarori). Batafsil sxema va provayder tanlovlari — takliflar.
- **Sana** — 2026-11-27
- **Doira** — OnMeeting har bir qayta ishlangan uchrashuv uchun yaratadigan ikkita fayl (`FR-OUT-001`, `FR-OUT-002`)
- **Amalga oshirilgan (2026-12-01)** — JSON transkript (`GET .../transcript.json`) va MP3 xulosa (kompaniya serverining `omnivoice` TTS'i, [ADR-0012](0012-company-ai-server-provider.md)) ishlaydi.

## Kontekst

Phase A oqimi ([ADR-0007](0007-phase-a-scope-refocus.md)) ikkita natija bilan tugaydi:

- **transkript fayli** — spikerlar va vaqt belgilari bilan speech-to-text natijasi;
- text-to-speech bilan yaratilgan **uchrashuv xulosasining audio fayli**.

Ikkalasi ham aniq transkript versiyasi va topilmalar to'plamidan qayta yaratsa bo'ladigan bo'lishi va workspace kirish huquqlariga amal qilishi kerak ([06-tadqiqot](../research/06-langgraph-and-ai-workflows.md) § 3.6).

## Qaror

1. **Transkript fayli: JSON.** Har bir transkript versiyasi uchun bitta fayl. Taklif qilingan mazmun:
   - uchrashuv metama'lumotlari: uchrashuv ID, sarlavha, boshlanish vaqti, yozib olish manbasi;
   - `transcript_revision_id`;
   - spikerlar ro'yxati: nom (label), ko'rsatiladigan ism va **nom manbasi** (`diarization`, `enrollment`, `meeting_platform_name` yoki `manual`);
   - tartiblangan segmentlar: `start_ms`, `end_ms`, spikerga havola, matn.
   Aniq sxema 2-bosqich dizaynida (ER va API) belgilanadi.
2. **Xulosa audio fayli: MP3.**
   - U faol topilmalar to'plamining saqlangan **xulosa matnidan** sintez qilinadi: qisqa umumiy xulosa hamda tekshirilgan qarorlar va vazifalar.
   - Ishlatilgan matn audio yonida saqlanadi, shuning uchun foydalanuvchi nima o'qilganini doim o'qiy oladi.
   - TTS AI provider gateway orqali, ma'lumotlar siyosatiga ko'ra lokal yoki kompaniya TTS'i bilan batch TTS profilidan foydalanadi ([ADR-0002](0002-hybrid-ai-provider-architecture.md)). MP3'ni FFmpeg kodlaydi.
3. **Qayta yaratish.**
   - Yangi transkript versiyasi yangi JSON fayl yaratadi.
   - Yangi yoki tahrirlangan xulosa yangi MP3 yaratadi.
   - Oldingi fayllar ustidan yozilmaydi, balki eskirgan deb belgilanadi, shuning uchun yuborilgan havolalarni kuzatish mumkin bo'lib qoladi (`NFR-CONS-001`).
4. **Belgilash.**
   - MP3 va uning pleyeri AI yaratgan nutq deb belgilanadi.
   - Tasdiqlanmagan topilmalar hech qachon tasdiqlangan deb o'qilmaydi (`FR-INT-002`).

## Oqibatlar

- **Ijobiy.** JSON barcha spiker va vaqt ma'lumotlarini saqlaydi, uni tekshirish va keyinroq boshqa formatlarga aylantirish mumkin. MP3 hamma joyda ijro bo'ladi va email havolalari uchun qulay.
- **Salbiy.** JSON fayl sifatida odamlar uchun o'qishga noqulay. O'qiladigan transkriptni platforma ko'rsatadi. TXT yoki DOCX eksportini bu qarorni o'zgartirmasdan keyinroq qo'shish mumkin.
- **Ochiq.**
  - TTS provayderi: kompaniyaning o'zi joylashtirgan AI serveri, ichki endpoint va API kalit orqali (2026-11-28 da hal qilingan, DEC-015). Kalit faqat muhit konfiguratsiyasida saqlanadi. Talab qilinadigan tillar: o'zbek, rus va ingliz, uchalasini ham kompaniya serveri qo'llab-quvvatlaydi (2026-11-28 da tasdiqlangan). Hali ochiq: ovozni tanlash va har bir til bo'yicha o'lchangan sifat.
  - Xuddi shu TTS yordamchi javoblarini ham ovozda o'qib beradi (`FR-AST-007`).
  - Audio uchun xulosaning maksimal uzunligi.

## Bog'liq talablar

`FR-OUT-001`, `FR-OUT-002`, `FR-STT-002`, `FR-SPK-001`, `FR-SPK-004`, `FR-INT-001`, `FR-INT-002`, `NFR-CONS-001`, `NFR-PRIV-003`, `NFR-AIQ-011`. DEC-015'ni qo'shadi.
