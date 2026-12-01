# OnMeeting mahsulot g'oyasi (Product Vision)

> **Doiradagi o'zgarish (2026-11-27).** Mentor ko'rib chiqqandan keyin loyiha doirasi bitta platforma va bitta asosiy oqimga (Phase A) jamlandi. LiveKit orqali o'zimizning uchrashuvlar keyinroq, Phase B'da bo'ladi. Tasks moduli, Chrome extension, yo'q a'zolar o'rniga AI gapirishi va analitika olib tashlandi. Jonli ovozli Q&A mentorning yozma roziligi kelguncha keyinga qoldirildi. Qarang: [ADR-0007](../adr/0007-phase-a-scope-refocus.md). Majburiy asos (mandatory baseline) uchun asl topshiriq asosiy manba bo'lib qoladi.
>
> **Amalga oshirish holati (2026-12-01).** Birinchi ishlaydigan versiya tayyor.
> - Recap email va inson tasdig'i olib tashlandi, natijalar faqat platforma ichida yetkaziladi ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).
> - Barcha AI qobiliyatlari kompaniya AI serveridan olinadi ([ADR-0012](../adr/0012-company-ai-server-provider.md)).
> - Attendee Google Meet va Teams'da amalda sinaldi ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)).
> - Bir nechta P0 bandi keyinga qoldirildi ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).

## 1. Mahsulot haqida

- **Mahsulot** — OnMeeting
- **Loyiha ID** — AI-APP-02
- **Mahsulot turi** — Uchrashuvlarni tahlil qiladigan to'liq (full-stack) AI web ilova
- **Asosiy foydalanuvchilar** — Uchrashuvda nima deyilgani va nima qaror qilinganini ishonchli yozuv sifatida ko'rishi kerak bo'lgan ishtirokchilar va tekshiruvchilar.
- **Ishlab chiqish bosqichi** — Implementatsiya (asl topshiriqdagi 3-bosqich). Birinchi ishlaydigan versiya 2026-12-01 da `develop` branch'ida.

## 2. Mahsulot g'oyasi

OnMeeting uchrashuvlarni tekshirilgan yozuvga aylantiradi. U tashqi uchrashuvlarga yozib oluvchi bot orqali kiradi, brauzerda mikrofon bilan yozib oladi yoki yuklangan audio yoki video faylni qabul qiladi. Keyin quyidagilarni tayyorlaydi:

- kim gapirgani belgilangan transkript;
- dalil bilan tekshirilgan xulosa (qarorlar va vazifalar bilan);
- xulosaning ovozli varianti;
- qatnashchilar ro'yxati (bot uchrashuvlarida).

Foydalanuvchilar natijani platformaning o'zida ko'rib chiqadi. Barcha uchrashuvlar va loyiha hujjatlari bo'yicha chatda savol berib, manbasi ko'rsatilgan javob ham olishi mumkin. Chat sanalarni ham tushunadi, masalan: "bugun meeting bo'ldimi?".

## 3. Muammo

Qarorlar, xavflar va va'dalar ko'pincha uzun yozuvlar yoki tarqoq qaydlar ichida ko'milib qoladi. Va'dani kim va qaysi daqiqada aytganini topish vaqt oladi. Uchrashuvni o'tkazib yuborgan odamga esa tez va ishonchli qisqacha ma'lumot kerak. AI yozgan xulosaga ishonish uchun har bir qaror va vazifa aytilgan so'zga bog'langan bo'lishi kerak.

## 4. Yechim — Phase A asosiy oqimi

1. **Kirish va yozib olish.**
   - Workspace a'zosi OnMeeting botini Zoom, Google Meet yoki Microsoft Teams uchrashuviga yuboradi. Botni Attendee taqdim etadi ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md), [ADR-0013](../adr/0013-attendee-integration-in-practice.md)). Bot faqat audio yozadi.
   - Brauzerda mikrofon bilan yozish va audio yoki video fayl yuklash ham xuddi shu oqimdan o'tadi.
2. **Matnga aylantirish va spikerlarni ajratish.** Nutqni matnga aylantirish (speech-to-text) va diarization (kim qachon gapirganini ajratish). Spiker har bir so'zga alohida biriktiriladi.
   - **Bot uchrashuvlari:** ismlar meeting platformasidan olinadi. Bu tekshirilmagan (unverified) ko'rinadigan nomlar. API ochiq manzilda bo'lsa, har bir ishtirokchining ovozi alohida keladi va alohida transkript qilinadi.
   - **Mikrofon yozuvlari:** speakerlar "Speaker 1, 2…" deb nomlanadi.
   - Ovozni ro'yxatdan o'tkazish (voice enrollment) keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).
3. **Dalil bilan xulosa.** LangGraph xulosa, qarorlar va vazifalarni (action items) ajratib oladi. Qaror yoki vazifa "tasdiqlangan" bo'lishi uchun uning iqtibosi transkriptda so'zma-so'z topilishi kerak. Ma'no tekshiruvi hali qilinmagan.
4. **Natija fayllari.** JSON transkript fayli va MP3 xulosa audiosi ([ADR-0008](../adr/0008-meeting-output-files.md)). Audio kompaniya serverining TTS'i bilan yaratiladi.
5. **Yetkazish.** Natijalar faqat platformaning ichida ko'rinadi ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).

## 5. Mahsulotning asosiy ustunlari

- **Uchrashuvni yozib olish va qabul qilish.**
  - Tashqi uchrashuvlarni Attendee bot xizmati orqali yozib olish. Attendee kompaniya infratuzilmasida joylashtirilgan, muqobillari Recall.ai va Vexa.
  - Brauzerda mikrofon bilan yozish (ovoz chastotalari real vaqtda ko'rinadi) va audio yoki video fayl yuklash.
  - Bot meeting'da turganda jonli holat: ishtirokchilar va kim gapirayotgani.
  - LiveKit orqali o'zimizning uchrashuvlar — Phase B.
- **Spikerlarni hisobga olgan holda ko'rib chiqish.**
  - Diarization, bot uchrashuvlarida platformadagi ishtirokchi ismlari va qatnashchilar ro'yxati.
  - Transkriptni JSON sifatida yuklab olish.
  - Ovozni ro'yxatdan o'tkazish, spiker va transkriptni qo'lda tuzatish, transkript bilan sinxron ijro — keyinga qoldirilgan.
- **Dalil bilan tekshirilgan uchrashuv tahlili.** Xulosalar, qarorlar va mas'uli belgilangan vazifalar. Har biri spiker, vaqt belgisi (timestamp) va tasdiqlovchi iqtibosga bog'langan.
- **Uchrashuv natijalari.** Transkript fayli, xulosa audiosi, platformada ko'rish va yuklab olish.
- **Uchrashuvlar va hujjatlar bo'yicha chat.**
  - Transkriptlar va loyiha hujjatlari ustida RAG: vektor qidiruv va reranking.
  - Javoblar manbasi ko'rsatilgan holda, Markdown formatida beriladi va ovoz chiqarib tinglash mumkin.
  - Chat sanalarni tushunadi, suhbatlar alohida saqlanadi.
  - Jonli ovozli Q&A doiradan olib tashlangan. Gibrid qidiruv va filtrlar keyinga qoldirilgan.

## 6. Mahsulot tamoyillari

- **Kuzatuvchanlik (traceability).** Manba dalilini oson tekshirish mumkin bo'lsin. Tekshirilmagan topilmalar tekshirilganlardan ajralib tursin. Dalil to'liq bo'lmasa, noaniqlik ochiq aytilsin.
- **Maxfiylik va kirish nazorati.**
  - Yozuvlar, transkriptlar, hujjatlar va natija fayllari bo'yicha workspace chegaralari qat'iy saqlansin.
  - Media faqat qisqa muddatli imzolangan havola orqali berilsin.
  - Kalitlar faqat muhit sozlamasida saqlansin.
- **Inson nazorati.** Gaplar haqiqiy manbasiga (kim aytganiga) bog'lansin. Foydalanuvchi transkriptni tuzata olishi keyinga qoldirilgan.
- **Ishonchli qayta ishlash.**
  - Qayta ishlashdagi xatolar ko'rsatilsin.
  - Qayta urinishda bajarilgan qadamlar takrorlanmasin (LangGraph checkpoint).
  - Qotib qolgan ish avtomatik qayta navbatga qo'yilsin.

## 7. Muhandislik strategiyasi

- Meeting botlar va AI modellari kabi tayyor imkoniyatlar uchun mavjud xizmat va API'lardan foydalanish: Attendee va kompaniya AI serveri.
- Muhandislik kuchini nutqni qayta ishlash, spikerni aniqlash, vaqt chizig'ini moslashtirish, dalil tekshiruvi va qidiruv sifatiga qaratish.
- AI uchun tayyor poydevor qurish: ishonchli qabul qilish, manba havolalari, ruxsat tekshiruvi va saqlanadigan (durable) workflow holati. AI imkoniyatlarini bosqichma-bosqich qo'shish va har birini haqiqiy namunaviy ma'lumotlar ustida baholash.
- Modulli va qo'llab-quvvatlash oson arxitektura. Alohida servis faqat amaliy ehtiyoj asoslansa qo'shiladi.
- Asl topshiriqdagi majburiy funksiyalar saqlanadi. Har qanday og'ish (deviation) aniq yozib qo'yiladi.

## 8. Kutilayotgan foyda

- Ishtirokchilar kerakli qaror yoki va'daga tegishli joyni to'g'ridan-to'g'ri ochib, qayta ko'ra oladi.
- Har bir qaror va vazifa iqtibos va vaqt bilan ko'rsatiladi, uni tekshirish oson.
- Uchrashuvni o'tkazib yuborganlar transkriptni o'qishi yoki xulosa audiosini tinglashi mumkin.
- Jamoalar uchrashuvlar va loyiha hujjatlari bo'yicha manbasi ko'rsatilgan ma'lumot topa oladi.

## 9. Loyiha doirasi chegaralari

### Asl topshiriqdagi majburiy qism

- Brauzerdan WebSocket orqali jonli yozish: transkript bo'lak-bo'lak chiqadi, sahifa yangilansa yoki aloqa uzilsa tiklanadi, to'liq yozuv saqlanadi. MP3, WAV, M4A, OGG, MP4 va WEBM fayllarini asinxron qabul qilish: ish holati va xatolar ko'rinib turadi, ko'p soatlik yozuvlar ishonchli qayta ishlanadi, umumiy vaqt belgilari aniq bo'ladi.
  - **Og'ish (2026-12-01):** mikrofon yozuvi to'liq yozilgandan keyin yuklanadi. WebSocket oqimi, qisman transkript va uzilishdan tiklanish keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).
- Spikerlarni ajratish (diarization), sifati tekshiriladigan ixtiyoriy ovoz ro'yxatdan o'tkazish va moslashtirish, noma'lum spikerlar uchun tahrirlanadigan nomlar, spikerlarni birlashtirish va qayta nomlash, transkriptni tuzatish, sinxron waveform va media pleyer. Spikerga oid o'zgarishlar qidiruv metama'lumotlarini ham yangilashi kerak.
  - **Og'ish (2026-12-01):** diarization ishlaydi. Ovoz ro'yxatdan o'tkazish, spikerni birlashtirish va qayta nomlash, transkriptni tuzatish va sinxron ijro keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).
- Tuzilgan uchrashuv tahlili: qarorlar va vazifalar "tasdiqlangan" bo'lishidan oldin transkript bo'yicha tekshiriladi; tashqi yoki side-effect amallar uchun saqlanadigan inson tasdig'i; idempotent qayta ishlash (qayta ishlaganda natija ikki marta paydo bo'lmaydi).
  - **Og'ish (2026-12-01):** tashqi amal (recap email) olib tashlangani uchun tasdiqlanadigan amal ham yo'q ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).
- Transkriptlar hamda PDF, DOCX, TXT va Markdown hujjatlarini indekslash (object storage asosida). Semantik va kalit so'z bo'yicha gibrid qidiruv, reranking va sana, spiker, uchrashuv tegi yoki loyiha hamda manba turi bo'yicha filtrlar. Manbasi ko'rsatilgan matnli Q&A va jonli ovozli Q&A (WebSocket speech-to-text, text-to-speech, ovozli javobni bo'lib qo'yish imkoniyati bilan).
  - **Og'ish:** jonli ovozli Q&A hozirgi doiradan olib tashlangan (DEC-016 yopilgan, 2026-11-28). Javoblarni baribir ovozda tinglash mumkin (`FR-AST-007`).
  - **Og'ish (2026-12-01):** semantik qidiruv va reranking ishlaydi. Kalit so'z qidiruvi va filtrlar keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).
- Foydalanuvchi va jamoa ajratilishi, himoyalangan yozuvlar va ovoz profillari, xavfsiz media yetkazish, qayta tiklanadigan Docker Compose stack. Topshiriq ilova qismida FastAPI backend'ni, arxitektura qismida esa LangGraph dizayn diagrammalarini nomlaydi.
- Kod yozishdan oldin: tahrirlanadigan C4 context, container va component ko'rinishlari, sequence diagrammalar, ma'lumotlar bazasi ER diagrammasi, LangGraph dizayn diagrammalari va yozma asoslash. Yakuniy topshiriladiganlar: mazmunli Git tarixi, konteynerlashtirilgan ilova, pullik AI chaqiruvlarisiz ishlaydigan avtomatik testlar, README va demo, hamda baholash dataseti va hisoboti. Hisobot quyidagilarni qamraydi: nutq va vaqt chizig'i sifati, ajratib olish aniqligi va iqtibos tekshiruvi, reranking bilan va reranking'siz qidiruv Recall@k, ovoz kechikishi (latency).
  - **Og'ish:** ovoz kechikishini baholash keyinga qoldirilgan ovozli Q&A'ga bog'liq.
  - **Holat (2026-12-01):** Git tarixi, Docker Compose, unit testlar va README bor. Baholash dataseti va hisoboti hali yo'q.

### Phase A mahsulot kengaytmalari

- Attendee meeting boti orqali tashqi uchrashuvlarni yozib olish, qatnashchilar ro'yxati va ishtirokchilar ovozini alohida olish.
- JSON transkript fayli va MP3 xulosa audiosi.
- Platforma ichida natijalarni yetkazish.
- Sanani tushunadigan, suhbatlari alohida saqlanadigan chat.

### Phase B (keyinroq, alohida hal qilinadi)

LiveKit orqali o'zimizning audio va video uchrashuvlar hamda shu xonalardagi AI meeting agent. Phase A ularga to'sqinlik qilmasligi kerak.

### Olib tashlangan (2026-11-27, ADR-0007)

- Shaxsiy va jamoaviy vazifalarni boshqarish va task-board'ga yuborish.
- Ruxsatlarni hisobga oluvchi AI vazifa hisobotlari.
- Chrome extension.
- Yo'q jamoa a'zolari o'rniga AI gapirishi.
- Uchrashuv va spiker analitikasi.

### Olib tashlangan (2026-12-01, ADR-0011)

- Tasdiqlangan recap email va inson tasdig'i workflow'i.

### Ochiq qarorlar va ixtiyoriy doira

- Attendee: Google Meet va Teams amalda tasdiqlandi. Zoom uchun Zoom ilova kalitlari kerak, tekshiruv kutilmoqda ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)).
- AI provayderi tanlangan: kompaniya AI serveri ([ADR-0012](../adr/0012-company-ai-server-provider.md)).
- Hali ochiq:
  - TTS ovozi va har bir til bo'yicha sifat;
  - saqlash muddati (retention) va rozilik (consent) qoidalari;
  - miqdoriy qabul chegaralari va AI sifatini baholash.
- Jonli uchrashuv bo'yicha maslahat (coaching), ijroda shovqinni kamaytirish, kalendar yoki webhook simulyatsiyasi va aralash tilni qo'llab-quvvatlash asl topshiriqdagi ixtiyoriy qo'shimcha maqsadlar (stretch goals) bo'lib qoladi.

[Asl topshiriq](original-task.md).
