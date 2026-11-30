# OnMeeting mahsulot g'oyasi (Product Vision)

> **Doiradagi o'zgarish (2026-11-27).** Mentor ko'rib chiqqandan keyin loyiha doirasi bitta platforma va bitta asosiy oqimga (Phase A) jamlandi. LiveKit orqali o'zimizning uchrashuvlar keyinroq, Phase B'da bo'ladi. Tasks moduli, Chrome extension, yo'q a'zolar o'rniga AI gapirishi va analitika olib tashlandi. Jonli ovozli Q&A mentorning yozma roziligi kelguncha keyinga qoldirildi. Qarang: [ADR-0007](../adr/0007-phase-a-scope-refocus.md). Majburiy asos (mandatory baseline) uchun asl topshiriq asosiy manba bo'lib qoladi.

## 1. Mahsulot haqida

- **Mahsulot** — OnMeeting
- **Loyiha ID** — AI-APP-02
- **Mahsulot turi** — Uchrashuvlarni tahlil qiladigan to'liq (full-stack) AI web ilova
- **Asosiy foydalanuvchilar** — Uchrashuvda nima deyilgani va nima qaror qilinganini ishonchli yozuv sifatida ko'rishi kerak bo'lgan ishtirokchilar va tekshiruvchilar. Ular tasdiqlangan qisqa xulosani (recap) boshqalarga ham jo'natishi kerak.
- **Ishlab chiqish bosqichi** — Arxitektura va dizayn (asl topshiriqdagi 2-bosqich)

## 2. Mahsulot g'oyasi

OnMeeting uchrashuvlarni tekshirilgan yozuvga aylantiradi. U tashqi uchrashuvlarga yozib oluvchi bot orqali kiradi, yoki brauzerdan jonli yozuvni yoxud yuklangan faylni qabul qiladi. Keyin quyidagilarni tayyorlaydi:

- kim gapirgani belgilangan transkript;
- dalil bilan tekshirilgan xulosa (qarorlar va vazifalar bilan);
- xulosaning ovozli varianti.

Foydalanuvchilar natijani platformaning o'zida ko'rib chiqadi va tasdiqlangan recap'ni email orqali jo'natishi mumkin. Shuningdek, barcha uchrashuvlar va loyiha hujjatlari bo'yicha savol berib, manbasi ko'rsatilgan javob olishi mumkin.

## 3. Muammo

Qarorlar, xavflar va va'dalar ko'pincha uzun yozuvlar yoki tarqoq qaydlar ichida ko'milib qoladi. Va'dani kim va qaysi daqiqada aytganini topish vaqt oladi. Uchrashuvni o'tkazib yuborgan odamga esa tez va ishonchli qisqacha ma'lumot kerak. AI yozgan recap boshqalarga jo'natilishidan oldin jamoa mas'ul shaxslar, muddatlar va boshqa tafsilotlarni tekshirib olishi kerak.

## 4. Taklif qilinayotgan yechim — Phase A asosiy oqimi

1. **Kirish va yozib olish.** Ruxsati bor foydalanuvchi OnMeeting botini Zoom, Google Meet yoki Microsoft Teams uchrashuviga yuboradi. Botni Attendee taqdim etadi. Attendee — dasturchi tasdiqlagan asosiy provayder, u provider adapter orqali ulanadi ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)). Brauzerdan jonli yozish va fayl yuklash ham xuddi shu oqimdan o'tadi.
2. **Matnga aylantirish va spikerlarni ajratish.** Nutqni matnga aylantirish (speech-to-text), diarization (kim qachon gapirganini ajratish) va spiker nomlari. Bot uchrashuvlarida platformadagi ishtirokchi ismlari tekshirilmagan (unverified) nom sifatida ishlatilishi mumkin. Ixtiyoriy ovoz ro'yxatdan o'tkazish (voice enrollment) orqali jamoa a'zolarini tanish mumkin.
3. **Dalil bilan xulosa.** LangGraph xulosa, qarorlar, vazifalar (action items), xavflar va ochiq savollarni ajratib oladi. Qarorlar va vazifalar faqat iqtibos va ma'no tekshiruvidan o'tgandan keyin "tasdiqlangan" bo'ladi.
4. **Natija fayllarini tayyorlash.** JSON transkript fayli va text-to-speech yordamida yaratilgan MP3 xulosa audiosi ([ADR-0008](../adr/0008-meeting-output-files.md)).
5. **Yetkazish.** Natijalar platformaning ichida ko'rinadi. Recap email faqat ruxsati bor inson tasdiqlagandan keyin jo'natiladi ([ADR-0009](../adr/0009-output-delivery.md)).

## 5. Mahsulotning asosiy ustunlari

- **Uchrashuvni yozib olish va qabul qilish.**
  - Tashqi uchrashuvlarni o'zimiz joylashtirgan (self-hosted) bot xizmati orqali yozib olish: asosiysi Attendee, muqobillari Recall.ai va Vexa.
  - Brauzer mikrofonidan to'g'ridan-to'g'ri yozish va audio yoki video fayl yuklash.
  - LiveKit orqali o'zimizning uchrashuvlar — Phase B.
- **Spikerlarni hisobga olgan holda ko'rib chiqish.** Diarization, ixtiyoriy ovoz ro'yxatdan o'tkazish, bot uchrashuvlarida platformadagi ishtirokchi ismlari, spiker va transkriptni qo'lda tuzatish, vaqt bilan sinxron ijro (playback).
- **Dalil bilan tekshirilgan uchrashuv tahlili.** Xulosalar, qarorlar, kelishmovchiliklar, xavflar, ochiq savollar va mas'uli belgilangan vazifalar. Har biri spiker, vaqt belgisi (timestamp) va tasdiqlovchi iqtibosga bog'langan.
- **Uchrashuv natijalari va ularni yetkazish.** Transkript fayli, xulosa audiosi, platformada ko'rish va yuklab olish, tasdiqlangan recap email.
- **Uchrashuvlar va hujjatlar bo'yicha qidiruv.** Transkriptlar va loyiha hujjatlari ustida RAG, manbasi ko'rsatilgan matnli javoblar bilan. Jonli ovozli Q&A keyinga qoldirilgan.
- **Inson tasdig'i.** Recap jo'natilishidan yoki boshqa tashqi ta'sirli (side-effect) amal bajarilishidan oldin vakolatli tekshiruvchi dalillar, mazmun va qabul qiluvchilarni ko'rib chiqadi.

## 6. Mahsulot tamoyillari

- **Kuzatuvchanlik (traceability).** Manba dalilini oson tekshirish mumkin bo'lsin. Taklif qilingan topilmalar tekshirilgan natijalardan ajralib tursin. Dalil to'liq bo'lmasa, noaniqlik ochiq aytilsin.
- **Maxfiylik va kirish nazorati.** Yozuvlar, transkriptlar, hujjatlar, natija fayllari, emaillar va ovoz profillari bo'yicha workspace va foydalanuvchi chegaralari qat'iy saqlansin. Har bir AI tool chaqiruvida ruxsat tekshirilsin, saqlash (storage) kalitlari va maxfiy kontent himoyalansin.
- **Inson nazorati.** Foydalanuvchilar yozuvni tuzata olsin, nozik amallar uchun aniq tasdiq talab qilinsin. Gaplar haqiqiy manbasiga (kim aytganiga) bog'lansin.
- **Ishonchli qayta ishlash.** Qo'llab-quvvatlanadigan tiklash oqimlarida yozuvlar saqlanib qolsin, qayta ishlashdagi xatolar ko'rsatilsin, qayta urinish (retry) va qayta ishlashda natijalar takrorlanmasin.

## 7. Muhandislik strategiyasi

- Meeting botlar va media uzatish kabi tayyor imkoniyatlar uchun mavjud SDK, API va open-source yechimlardan foydalanish — agar ular mahsulot va kirish nazorati talablariga mos kelsa.
- Muhandislik kuchini nutqni qayta ishlash, spikerni aniqlash, vaqt chizig'ini moslashtirish, dalil tekshiruvi, qidiruv sifati va ishonchli yetkazishga qaratish.
- AI uchun tayyor poydevor qurish: ishonchli qabul qilish, manba havolalari, ruxsat tekshiruvi va saqlanadigan (durable) workflow holati. AI imkoniyatlarini bosqichma-bosqich qo'shish va har birini haqiqiy namunaviy ma'lumotlar ustida baholash.
- Modulli va qo'llab-quvvatlash oson arxitekturani tanlash. Alohida servis faqat amaliy ehtiyoj asoslansa qo'shiladi.
- Asl topshiriqdagi majburiy funksiyalar va topshiriladigan ishlar saqlanadi. Har qanday tasdiqlangan og'ish (deviation) aniq yozib qo'yiladi.

## 8. Kutilayotgan foyda

- Ishtirokchilar kerakli qaror yoki va'daga tegishli joyni to'g'ridan-to'g'ri ochib, qayta ko'ra oladi.
- Tekshiruvchilar recap email jo'natilishidan oldin mas'ullar, xavflar va ochiq savollarni tekshira oladi.
- Uchrashuvni o'tkazib yuborganlar transkriptni o'qishi yoki xulosa audiosini tinglashi mumkin.
- Jamoalar uchrashuvlar va loyiha hujjatlari bo'yicha manbasi ko'rsatilgan ma'lumot topa oladi.

## 9. Loyiha doirasi chegaralari

### Asl topshiriqdagi majburiy qism

- Brauzerdan WebSocket orqali jonli yozish: transkript bo'lak-bo'lak chiqadi, sahifa yangilansa yoki aloqa uzilsa tiklanadi, to'liq yozuv saqlanadi. MP3, WAV, M4A, OGG, MP4 va WEBM fayllarini asinxron qabul qilish: ish holati va xatolar ko'rinib turadi, ko'p soatlik yozuvlar ishonchli qayta ishlanadi, umumiy vaqt belgilari aniq bo'ladi.
- Spikerlarni ajratish (diarization), sifati tekshiriladigan ixtiyoriy ovoz ro'yxatdan o'tkazish va moslashtirish, noma'lum spikerlar uchun tahrirlanadigan nomlar, spikerlarni birlashtirish va qayta nomlash, transkriptni tuzatish, sinxron waveform va media pleyer. Spikerga oid o'zgarishlar qidiruv metama'lumotlarini ham yangilashi kerak.
- Tuzilgan uchrashuv tahlili: qarorlar va vazifalar "tasdiqlangan" bo'lishidan oldin transkript bo'yicha tekshiriladi; tashqi yoki side-effect amallar uchun saqlanadigan inson tasdig'i; idempotent qayta ishlash (qayta ishlaganda natija ikki marta paydo bo'lmaydi).
- Transkriptlar hamda PDF, DOCX, TXT va Markdown hujjatlarini indekslash (object storage asosida). Semantik va kalit so'z bo'yicha gibrid qidiruv, reranking va sana, spiker, uchrashuv tegi yoki loyiha hamda manba turi bo'yicha filtrlar. Manbasi ko'rsatilgan matnli Q&A va jonli ovozli Q&A (WebSocket speech-to-text, text-to-speech, ovozli javobni bo'lib qo'yish imkoniyati bilan).
  - **Og'ish:** jonli ovozli Q&A hozirgi doiradan olib tashlangan (DEC-016 yopilgan, 2026-11-28). Javoblarni baribir ovozda tinglash mumkin (`FR-AST-007`).
- Foydalanuvchi va jamoa ajratilishi, himoyalangan yozuvlar va ovoz profillari, xavfsiz media yetkazish, qayta tiklanadigan Docker Compose stack. Topshiriq ilova qismida FastAPI backend'ni, arxitektura qismida esa LangGraph dizayn diagrammalarini nomlaydi.
- Kod yozishdan oldin: tahrirlanadigan C4 context, container va component ko'rinishlari, sequence diagrammalar, ma'lumotlar bazasi ER diagrammasi, LangGraph dizayn diagrammalari va yozma asoslash. Yakuniy topshiriladiganlar: mazmunli Git tarixi, konteynerlashtirilgan ilova, pullik AI chaqiruvlarisiz ishlaydigan avtomatik testlar, README va demo, hamda baholash dataseti va hisoboti. Hisobot quyidagilarni qamraydi: nutq va vaqt chizig'i sifati, ajratib olish aniqligi va iqtibos tekshiruvi, reranking bilan va reranking'siz qidiruv Recall@k, ovoz kechikishi (latency).
  - **Og'ish:** ovoz kechikishini baholash keyinga qoldirilgan ovozli Q&A'ga bog'liq.

### Phase A mahsulot kengaytmalari

- Attendee meeting boti orqali tashqi uchrashuvlarni yozib olish.
- JSON transkript fayli va MP3 xulosa audiosi.
- Platforma ichida natijalarni yetkazish va tasdiqlangan recap email.

### Phase B (keyinroq, alohida hal qilinadi)

LiveKit orqali o'zimizning audio va video uchrashuvlar hamda shu xonalardagi AI meeting agent. Phase A ularga to'sqinlik qilmasligi kerak.

### Olib tashlangan (2026-11-27, ADR-0007)

- Shaxsiy va jamoaviy vazifalarni boshqarish va task-board'ga yuborish. Uning o'rniga tasdiqlangan recap email keladi.
- Ruxsatlarni hisobga oluvchi AI vazifa hisobotlari.
- Chrome extension.
- Yo'q jamoa a'zolari o'rniga AI gapirishi.
- Uchrashuv va spiker analitikasi.

### Ochiq qarorlar va ixtiyoriy doira

- Attendee — dasturchi tasdiqlagan asosiy meeting bot provayderi. Amaliy integratsiya tekshiruvi hali qilinmagan ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)).
- Hali ochiq:
  - AI modellari va provayderlari;
  - email provayderi;
  - TTS ovozi va tillari;
  - saqlash muddati (retention) va rozilik (consent) qoidalari;
  - miqdoriy qabul chegaralari.
- Jonli uchrashuv bo'yicha maslahat (coaching), ijroda shovqinni kamaytirish, kalendar yoki webhook simulyatsiyasi va aralash tilni qo'llab-quvvatlash asl topshiriqdagi ixtiyoriy qo'shimcha maqsadlar (stretch goals) bo'lib qoladi.

[Asl topshiriq](original-task.md) va [repozitoriy qoidalari](../../AGENTS.md).
