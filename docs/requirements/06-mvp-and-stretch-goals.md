# OnMeeting MVP va qo'shimcha (stretch) maqsadlar

06-vazifa · Talablar va muammoni o'rganish

## 1. Mahsulot doirasi

> **Doiradagi o'zgarish (2026-11-27).** Mentor ko'rib chiqqandan keyin qayta jamlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Bu hujjat endi Phase A va Phase B'ni aks ettiradi. Olib tashlangan va keyinga qoldirilgan bandlar o'z ID'larini holat izohi bilan saqlaydi.
>
> **Amalga oshirish holati (2026-12-01).** Birinchi ishlaydigan versiya tayyor.
> - Recap email va inson tasdig'i olib tashlandi ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).
> - Bir nechta P0 bandi keyinga qoldirildi ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).
> - AI provayderi tanlandi ([ADR-0012](../adr/0012-company-ai-server-provider.md)).
> - Attendee amalda tekshirildi ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)).
>
> Quyidagi jadvallar shunga moslab yangilangan.

OnMeeting — dalil bilan tekshirilgan uchrashuv tahlili uchun bitta platforma. **Phase A asosiy oqimi**:

1. Vakolatli foydalanuvchi meeting botni (Attendee) Zoom, Google Meet yoki Microsoft Teams uchrashuviga yuboradi.
2. Yozuv matnga aylantiriladi va spikerlar ajratiladi.
3. LangGraph xulosa, qarorlar va vazifalarni ajratib oladi va tekshiradi.
4. OnMeeting JSON transkript fayli va MP3 xulosa audio faylini yaratadi.
5. Natijalar platformaning ichida yetkaziladi. Email orqali yetkazish 2026-12-01 da olib tashlangan ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).

Brauzer mikrofonidan yozish, audio va video yuklash va uchrashuvlar hamda hujjatlar bo'ylab manbali matnli Q&A doirada qoladi, chunki asl topshiriq ularni talab qiladi. Jonli oqim (qisman transkript, tiklanish) va ovozni ro'yxatdan o'tkazish keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)). **Phase B** keyinroq LiveKit orqali o'zimizning uchrashuvlarni qo'shadi. Phase A unga to'sqinlik qilmasligi kerak.

Yordamchi doirasi cheklangan xizmat identifikatori sifatida ishlaydi. U hech kim nomidan gapira olmaydi va tool chaqirmaydi: faqat manbali javob yozadi.

Manbalar: [asl topshiriq](original-task.md), [mahsulot g'oyasi](01-product-vision.md), [foydalanuvchi rollari](02-user-roles.md), [funksional talablar](03-functional-requirements.md), [nofunksional talablar](04-non-functional-requirements.md), [foydalanuvchi oqimlari va chekka holatlar](05-user-flows-and-edge-cases.md).

## 2. Yetkazish ustuvorliklari

| Ustuvorlik | Yetkazish qoidasi | Kiritilgan imkoniyatlar |
| --- | --- | --- |
| **P0 — Phase A asosi va majburiy asos** | Birinchi yetkaziladi. Yozib qo'yilgan, tasdiqlangan og'ishlardan tashqari asl topshiriq saqlanadi. | Autentifikatsiya va workspace ajratilishi. Hayot sikli va import bilan **Attendee meeting bot orqali yozib olish** (imzolangan webhook ixtiyoriy, polling asosiy). Brauzer mikrofonidan yozish. Barcha talab qilingan audio va video formatlarini yuklash. Asl mediani saqlash, ko'p soatlik qayta ishlash va moslashtirish. Diarization va platformadagi ishtirokchi nomlari. Iqtibos tekshiruvi bilan LangGraph uchrashuv tahlili va idempotent qayta ishlash. **JSON transkript fayli, MP3 xulosa audiosi va platforma ichida yetkazish.** Hujjatlarni qabul qilish, reranking bilan qidiruv, havolalar va manbali **matnli** Q&A. Xavfsizlik va maxfiylik. Dizayn to'plami, avtomatik testlar, baholash, README va demo hamda qayta tiklanadigan konteynerlashtirilgan joylashtirish. (2026-12-01 da yangilangan: tasdiq va recap email olib tashlangan, oqim, ro'yxatdan o'tkazish, tahrirlash, sinxron ijro, kalit so'z qidiruvi, filtrlar va rozilik keyinga qoldirilgan.) |
| **P1 — Phase A yordamchi kengaytmalari** | Birinchi P0 vertikal bo'lagidan keyin. | Taklifnomalar va egalikni himoyalash, muddatlarni ajratib olish, hujjat manbalarini boshqarish, so'rov doirasi va maxfiy suhbatlar tarixi. (2026-11-28 da workspace yaratish P0 bo'ldi, loyiha doirasi olib tashlandi, mehmonlar Phase B'ga o'tkazildi, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md).) |
| **P2 — Phase B** | Phase A tugab, ko'rib chiqilgandan keyin hal qilinadi. | LiveKit orqali o'zimizning audio va video uchrashuvlar va ularni yozib olish, o'zimizning xonalardagi AI meeting agent. |
| **Hozirgi doiradan olib tashlangan (2026-11-28)** | Hozircha rejalashtirilmagan (DEC-016 yopilgan). | Jonli ovozli Q&A (WebSocket STT va TTS, bo'lib qo'yish bilan) va uning ovoz kechikishini baholash. original-task §2.4, §6 va §8.6 dan yozib qo'yilgan og'ish. Javoblarni ovozda o'qib berish (`FR-AST-007`) TTS qismini saqlaydi. |
| **Olib tashlangan (2026-11-27)** | Yetkazilmaydi. ID'lar kuzatuvchanlik uchun saqlanadi. | Tasks moduli va task-board'ga yuborish (o'rniga tasdiqlangan recap email kelgan edi, u ham 2026-12-01 da olib tashlangan), vazifa hisobotlari, Chrome extension, yo'q a'zolar o'rniga AI gapirishi, analitika. |
| **Olib tashlangan (2026-12-01)** | Yetkazilmaydi. ID'lar kuzatuvchanlik uchun saqlanadi. | Tasdiqlangan recap email va inson tasdig'i workflow'i: `FR-OUT-004`, `FR-APR-001`–`FR-APR-003`, `NFR-PRIV-006`, `NFR-CONS-003` ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)). |
| **Keyinga qoldirilgan (2026-12-01)** | P0 dan chiqarilgan, keyingi bosqichda qaytariladi. Asl topshiriqdan yozib qo'yilgan og'ish. | Jonli mikrofon oqimi, qisman transkript va tiklanish (`FR-CAP-001` qismi, `FR-STT-001`, `NFR-PERF-002`). Ovozni ro'yxatdan o'tkazish (`FR-SPK-002`, `NFR-PRIV-002`, `NFR-AIQ-003`). Spikerni qayta nomlash va birlashtirish, transkriptni tuzatish, versiyalar, sinxron ijro (`FR-SPK-003`, `FR-TRN-001`–`FR-TRN-003`, `NFR-CONS-002`). Kalit so'z qidiruvi va filtrlar (`FR-RAG-001` qismi, `FR-RAG-002`), so'rov doirasi (`FR-AST-003`). Rozilik, oshkor qilish va saqlash muddati (`FR-CAP-006`, `FR-CAP-008`, `NFR-PRIV-001`, `NFR-PRIV-004` qismi). Batafsil: [ADR-0014](../adr/0014-phase-a-implementation-baseline.md). |
| **P3 — Ixtiyoriy qo'shimcha maqsadlar** | Faqat majburiy yetkazish ta'minlangandan va dalil bilan asoslangandan keyin ko'rib chiqiladi. | Quyidagi manba bo'yicha bo'linishga qarang. |

| P3 bandi | Manba | Chegara |
| --- | --- | --- |
| Aralash tilda transkripsiyani optimallashtirish | Asl topshiriq stretch maqsadi | Misol: ingliz/rus/o'zbek tillarini aralashtirib gapirish. Asosiy tillarni qo'llab-quvvatlash hali tadqiqot qarori. |
| Jonli uchrashuv bo'yicha maslahat (coaching) | Asl topshiriq stretch maqsadi | Uchrashuv paytida javobsiz savollar, spikerlar nomutanosibligi yoki spetsifikatsiyaga zid gaplar haqida ishoralar. |
| Tasdiqlangan recap'lar uchun kalendar yoki webhook simulyatsiyasi | Asl topshiriq stretch maqsadi | Tarqatishdan oldin tasdiq saqlanadi. |
| Haqiqiy kalendar integratsiyasi | Yangi taklif qilingan kengaytma | Provayder, rozilik va tarqatishni ko'rib chiqish talab qilinadi. |
| Ijroda shovqinni kamaytirish | Asl topshiriq stretch maqsadi | Ijroni yaxshilash nutqni qayta ishlash va dalil uchun ishlatiladigan manbani saqlashi kerak. |
| Video OCR va multimodal tahlil | Yangi taklif qilingan kengaytma | Manba ruxsati va baholashga bog'liq. |
| Uchrashuvlararo ziddiyatlarni aniqlash | Yangi taklif qilingan kengaytma | Oldindan aniqlash mavjud manbali Q&A'ni qarama-qarshi dalillar bo'yicha kengaytiradi. |
| Kengaytirilgan loyiha analitikasi | Yangi taklif qilingan kengaytma | Analitika bilan birga **olib tashlangan (2026-11-27)**. |
| Tashqi uchrashuvlarda interaktiv AI nutqi | Yangi taklif qilingan kengaytma | Bot provayderi qo'llab-quvvatlashi tasdiqlanishi va aniq ruxsat talab qilinadi, o'zimizning nutqdagidek auditoriya himoyalari bilan. |

Manba va ustuvorlik bir-biridan mustaqil. Zarur xavfsizlik va izchillik nazoratlari har bir kiritilgan oqimga ergashadi. Topshiriq bilan umumiy nazoratlar, iz P1 yoki P2 ga ham tegishli bo'lsa ham, majburiy asos uchun P0 bo'lib qoladi. Hujjat ba'zi mavjud OnMeeting talablarini, ularning yozilgan kelib chiqishini saqlagan holda, implementatsiya uchun old shart sifatida P0 ga qo'yadi. NFR raqamli maqsadlari har qanday ustuvorlikda taklif bo'lib qoladi. Majburiy o'lchash taklif qilingan chegarani qabul qilishga bog'liq emas.

## 3. Qurish yoki tayyorini ulash strategiyasi

| Imkoniyat | Mavjud SDK, API yoki yechim | O'zimizning adapter | OnMeeting'ning o'z muhandisligi |
| --- | --- | --- | --- |
| O'zimizning audio/video (Phase B) | Xonalar va media uzatish uchun LiveKit | Kiritish, xonaga cheklangan kirish va yozib olish integratsiyasi | Workspace, ishtirokchi, yozib olish va auditoriya ruxsatlari |
| Tashqi meeting bot orqali yozib olish (Phase A asosi) | Kompaniya joylashtirgan Attendee nusxasi (muqobillar Recall.ai va Vexa) | HTTPX klient (`integrations/attendee.py`), polling va ixtiyoriy imzolangan webhook, holatlarni moslashtirish, ishtirokchilar ovozi websocket'i ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)) | Workspace'ga bog'lash, qatnashchilar, so'zma-so'z speaker biriktirish, umumiy qabul qilish. Rozilik keyinga qoldirilgan. |
| Vazifalarni boshqarish | **Olib tashlangan (2026-11-27, ADR-0007)** | — | — |
| Natijalarni yetkazish | Kompaniya serverining TTS'i ([ADR-0012](../adr/0012-company-ai-server-provider.md)) | `ZehnClient.speak` (4096 belgidan bo'lib yuboradi) | JSON transkript eksporti, xulosa audiosi, platformada ko'rish, Range bilan media oqimi. Email olib tashlangan ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)). |
| Media va nutq | ffmpeg (`imageio-ffmpeg`), kompaniya serverining STT va diarizatsiyasi ([ADR-0012](../adr/0012-company-ai-server-provider.md)) | `ZehnClient`: qayta urinish, timeout, parallellik chegarasi | Uzun audioni pauzalardan bo'lish, vaqt chizig'ini moslashtirish, so'zma-so'z spiker biriktirish |
| Dalil | LangGraph va `AsyncPostgresSaver` | Meeting Intelligence graph'i | Ajratib olish, iqtibos tekshiruvi va qayta so'rash, checkpoint'dan davom etish, idempotentlik. Ma'no tekshiruvi qilinmagan, inson tasdig'i olib tashlangan. |
| Qidiruv va yordamchi | pgvector, `zehn-embed`, `zehn-rerank`, LLM | Assistant graph'i | Workspace bo'yicha qidiruv, manbali javob, noaniqlik, sanani tushunish, alohida chatlar. Kalit so'z qidiruvi va filtrlar keyinga qoldirilgan. |
| Workspace va lokal joylashtirish | Mos identifikatsiya, saqlash, migratsiya va konteyner imkoniyatlaridan qayta foydalanish | Kirish interfeyslari, konfiguratsiya va saqlash chegaralari | A'zolik va resurs siyosati, xavfsiz media yetkazish va boshidan oxirigacha xavfsizlik tekshiruvi |

Provayderlarni solishtirish texnik tadqiqot (Technical Research) ishiga tegishli. LiveKit hamda topshiriqda nomlangan FastAPI va LangGraph arxitekturani ko'rib chiqish uchun olib o'tiladi. Keyingi qarorlar: Attendee asosiy meeting bot provayderi sifatida tanlandi, tekshiruv kutilmoqda ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)); vazifalarni boshqarish olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md), ADR-0004 o'rnini egallaydi); natija fayllari va yetkazish belgilandi ([ADR-0008](../adr/0008-meeting-output-files.md), [ADR-0009](../adr/0009-output-delivery.md)). Nutq va AI provayderi keyin tanlandi: kompaniya AI serveri ([ADR-0012](../adr/0012-company-ai-server-provider.md)). Recap email [ADR-0011](../adr/0011-remove-recap-email-and-approval.md) bilan olib tashlandi.

## 4. Talablar kuzatuvchanligi

Har bir qator yuqoridagi manba toifasidan foydalanadi. FR bog'liqliklari belgilangan xatti-harakat uchun old shartlarni ko'rsatadi. NFR bog'liqliklari sifat talabini tekshirish uchun ishlatiladigan funksional ish yuklarini, jumladan aniq belgilangan kengaytma ish yuklarini ko'rsatadi. Bog'langan kengaytma keyinga qoldirilgan bo'lsa ham, P0 qismi asosiy ish yukida baholanadi. Chiziqcha (—) boshqa katalogdagi talabsiz boshlash mumkin bo'lgan ishni bildiradi. Tekshirish usullari rejalashtirilgan va 03 hamda 04-vazifalardagi o'lchanadigan mezonlarni meros qilib oladi.

To'rtta qo'shimcha P0 FR asosiy provayderlar uchun integratsiya ruxsatini, yozib olish roziligi va holatini, tahrirlangan dalillar izchilligini va xavfsiz tasdiq bajarilishini qamraydi (2026-12-01: tasdiq qismi olib tashlangan, tahrirlash keyinga qoldirilgan). Ovoz profili va shaxsiy vazifa maxfiyligi kabi birlashtirilgan NFR'lar avval asosiy qismga qo'llanadi. Bot webhook tekshiruvi Phase A yozib olish oqimining P0 sharti. O'zimizning umumiy ovozli auditoriya nazoratlari, agar og'zaki javoblar u yerda qaytsa, Phase B sharti bo'ladi. Haqiqiy provayder bilan qabul P0 haqiqiy provayderlardan foydalanadigan joyda P0 reliz qoidasi, va har qanday kiritilgan P1 yoki P2 provayderiga yana qo'llanadi. Taklif qilingan P0 o'lchovlari va sifat maqsadlari vaqtinchalik chegaralarini saqlaydi.

| Katalog | P0 | P1 | P2 (Phase B) | Keyinga qoldirilgan (2026-12-01) | Olib tashlangan yoki almashtirilgan | Jami |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FR | 32 | 5 | 6 | 11 | 21 | 75 |
| NFR | 35 | 8 | 1 | 5 | 4 | 53 |
| **Jami** | **67** | **13** | **7** | **16** | **25** | **128** |

2026-12-01 gacha: FR — P0 46, P1 6, P2 6, olib tashlangan 17; NFR — P0 42, P1 8, P2 1, olib tashlangan 2. Har bir talabning amalga oshirish holati [funksional](03-functional-requirements.md) va [nofunksional](04-non-functional-requirements.md) talablar ichida.

P3 bandlari mavjud katalog ID'lari bo'lmagan takliflar. `FR-AST-001` P0 deb hisoblanadi, chunki uning matnli qismi doirada.

### Funksional talablar

| Talab ID | Manba toifasi | Yetkazish ustuvorligi | Imkoniyat yoki modul | Bog'liqliklar yoki tekshiruv ish yuki | Rejalashtirilgan tekshiruv |
| --- | --- | --- | --- | --- | --- |
| `FR-AUTH-001` | OnMeeting kengaytmasi | P0 | AUTH — Akkauntni ro'yxatdan o'tkazish | — | Ro'yxatdan o'tish va takroriy akkaunt API testi |
| `FR-AUTH-002` | OnMeeting kengaytmasi | P0 | AUTH — Tizimga kirish va tasdiqlangan identifikator | `FR-AUTH-001` | To'g'ri va noto'g'ri kirish hamda identifikatorni soxtalashtirish testi |
| `FR-AUTH-003` | OnMeeting kengaytmasi | P0 | AUTH — Sessiya hayot sikli | `FR-AUTH-002` | Chiqish, muddat tugashi va qayta ulanish testi |
| `FR-WS-001` | OnMeeting kengaytmasi | `FR-WS-002` bilan almashtirilgan | WS — Shaxsiy workspace | `FR-AUTH-001` | Shaxsiy workspace berish va boshqa foydalanuvchini rad etish testi |
| `FR-WS-002` | OnMeeting kengaytmasi | P0 | WS — Jamoa workspace'lari va ular orasida almashish | `FR-AUTH-002` | Bir nechta workspace orasida almashish testi |
| `FR-WS-003` | OnMeeting kengaytmasi | P1 | WS — Taklifnomalar va a'zolik hayot sikli | `FR-WS-005`, `FR-ACL-002` | Taklifnomani qabul qilish, muddati tugashi va bekor qilish testi |
| `FR-WS-004` | OnMeeting kengaytmasi | P1 | WS — Egalikni himoyalash bo'yicha taklif qilingan qoidalar | `FR-WS-005` | Yagona egasining chiqishi va o'zini o'zi ko'tarishni rad etish testi |
| `FR-WS-005` | OnMeeting kengaytmasi | P0 | WS — Jamoaga minimal a'zolik berish | `FR-AUTH-002` | API testida cheklangan jamoa a'zoligini berish va bekor qilish |
| `FR-ACL-001` | Asl topshiriq | P0 | ACL — Foydalanuvchi va jamoa resurslarini ajratish | `FR-AUTH-002`, `FR-WS-001`, `FR-WS-005`, `FR-ACL-002` | Workspace'lararo salbiy API, media va havola testlari |
| `FR-ACL-002` | OnMeeting kengaytmasi | P0 | ACL — Workspace rollari va har bir resurs bo'yicha tekshiruv | `FR-AUTH-002` | Rol va resurs ruxsatlari matritsasi testlari |
| `FR-ACL-003` | OnMeeting kengaytmasi | Olib tashlangan | ACL — Project Manager doirasi | `FR-ACL-002` | Biriktirilgan va biriktirilmagan loyiha testlari |
| `FR-ACL-004` | OnMeeting kengaytmasi | P2 (Phase B) | ACL — Mehmon va tashqi ishtirokchilarning kirishi | `FR-ACL-002` | Guest bilan bo'lishish va faqat uchrashuvga taklif testlari |
| `FR-ACL-005` | OnMeeting kengaytmasi | P0 | ACL — Ruxsatlarni qayta tekshirish | `FR-AUTH-003`, `FR-ACL-002` | Yetkazish va bajarish paytida ruxsatni bekor qilish testlari |
| `FR-ACL-006` | OnMeeting kengaytmasi | P0 | ACL — Integratsiya doirasi | `FR-ACL-002`, `FR-ACL-005` | Mos kelmaydigan integratsiya hodisasi va manzil testlari |
| `FR-MTG-001` | OnMeeting kengaytmasi | P2 (Phase B) | MTG — Xona yaratish va taklif qilish | `FR-ACL-002`, `FR-ACL-004` | Ruxsat bilan xona yaratish va kiritishni ko'rsatish |
| `FR-MTG-002` | OnMeeting kengaytmasi | P2 (Phase B) | MTG — Ishtirokchining media boshqaruvi | `FR-MTG-001` | Jonli media va ekran ulashish boshqaruvini ko'rsatish |
| `FR-MTG-003` | OnMeeting kengaytmasi | P2 (Phase B) | MTG — Ishtirokchilarni boshqarish va uchrashuv hayot sikli | `FR-MTG-001`, `FR-ACL-005` | Moderatsiya va xonani yopishni ko'rsatish |
| `FR-MTG-004` | OnMeeting kengaytmasi | P2 (Phase B) | MTG — Uchrashuvlar tarixi va tafsilotlari | `FR-ACL-001`, `FR-MED-003` | Tarix va himoyalangan materiallar navigatsiyasi testi |
| `FR-CAP-001` | Asl topshiriq | Keyinga qoldirilgan (2026-12-01) | CAP — Brauzer mikrofonidan yozish va tiklash | `FR-ACL-001`, `FR-CAP-006` | Brauzer ruxsati va qayta ulanishga xato kiritish |
| `FR-CAP-002` | Asl topshiriq | P0 | CAP — Yozuvni yuklash | `FR-ACL-001` | Qo'llab-quvvatlanadigan yuklash formatlari, bekor qilish va xato testlari |
| `FR-CAP-003` | OnMeeting kengaytmasi | P2 (Phase B) | CAP — O'zimizning uchrashuvni yozib olish | `FR-MTG-001`, `FR-MTG-003`, `FR-CAP-006` | Qo'llab-quvvatlanadigan trek rejimlari bilan ruxsat berilgan LiveKit yozuvi |
| `FR-CAP-004` | OnMeeting kengaytmasi | P0 | CAP — Tashqi uchrashuvni yozib olish | `FR-ACL-006`, `FR-CAP-006` | Imzolangan Attendee webhook test fayllari va har bir platformada haqiqiy Attendee hayot siklini ko'rsatish |
| `FR-CAP-005` | OnMeeting kengaytmasi | Olib tashlangan | CAP — Chrome extension orqali yozish | `FR-ACL-006`, `FR-CAP-006` | Chrome ruxsati, ikki manba va popup yopilishi testi |
| `FR-CAP-006` | OnMeeting kengaytmasi | Keyinga qoldirilgan (2026-12-01) | CAP — Rozilik va yozib olish holati | `FR-ACL-002` | Sozlangan rozilik va uzilish ssenariylari testlari |
| `FR-CAP-007` | OnMeeting kengaytmasi | P0 | CAP — Yagona qabul qilish oqimi | `FR-CAP-001`, `FR-CAP-002`, `FR-CAP-003`, `FR-CAP-004`, `FR-MED-003` | Manbalararo qabul qilish shartnomasi va integratsiya testlari |
| `FR-CAP-008` | OnMeeting kengaytmasi | Keyinga qoldirilgan (2026-12-01) | CAP — Yozib oluvchi botni oshkor qilish | `FR-CAP-004`, `FR-CAP-006` | Har bir tekshirilgan platformada bot nomi va xabarni tekshirish |
| `FR-MED-001` | Asl topshiriq | P0 | MED — Mediani tekshirish va audioni tayyorlash | `FR-CAP-001`, `FR-CAP-002` | To'g'ri va buzilgan test fayllari hamda asl media butunligi tekshiruvi |
| `FR-MED-002` | Asl topshiriq | P0 | MED — Uzun yozuvlarni bo'laklash va vaqtni moslashtirish | `FR-MED-001` | Ko'p soatlik benchmark va segment chegaralari tekshiruvi |
| `FR-MED-003` | Asl topshiriq | P0 | MED — Asinxron job'lar va xatolar haqida xabar | `FR-MED-001` | Kechiktirilgan provayder bilan job holati testi |
| `FR-MED-004` | Asl topshiriq | P0 | MED — Qayta urinish va idempotent qayta ishlash | `FR-MED-003` | Parallel qayta urinishlar va ishdan chiqqandan keyin qayta ishlash testi |
| `FR-STT-001` | Asl topshiriq | Keyinga qoldirilgan (2026-12-01) | STT — Oqimli (streaming) va yakuniy transkriptlar | `FR-CAP-001` | Nutq test faylini oqim bilan yuborib, qismandan yakuniygacha hayot siklini tekshirish |
| `FR-STT-002` | Asl topshiriq | P0 | STT — Vaqt belgili paketli (batch) transkripsiya | `FR-MED-002`, `FR-MED-003` | Ma'lum vaqt belgilari bor batch nutq test fayli |
| `FR-STT-003` | Asl topshiriq | P0 | STT — Transkripsiya xatosidan tiklanish | `FR-STT-001`, `FR-STT-002`, `FR-MED-004` | Provayder xatosi va qayta urinish testi |
| `FR-SPK-001` | Asl topshiriq | P0 | SPK — Diarization va noma'lum spikerlar | `FR-STT-002` | Ko'rib chiqilgan ko'p spikerli va noma'lum spikerli test fayli |
| `FR-SPK-002` | Asl topshiriq | Keyinga qoldirilgan (2026-12-01) | SPK — Ovozni ro'yxatdan o'tkazish va moslashtirish | `FR-SPK-001`, `FR-ACL-001` | Ro'yxatdan o'tish sifati va ruxsat berilgan moslashtirish test fayli |
| `FR-SPK-003` | Asl topshiriq | Keyinga qoldirilgan (2026-12-01) | SPK — Spikerni qayta nomlash va birlashtirish | `FR-SPK-001`, `FR-ACL-002` | Qayta nomlash va birlashtirishning tarqalishi testi |
| `FR-SPK-004` | OnMeeting kengaytmasi | P0 | SPK — Meeting platformasidagi ishtirokchi ismlari | `FR-CAP-004`, `FR-SPK-001`, `FR-SPK-003` | Ism, takroriy ism va qayta nomlash test fayllari, nom manbasi tekshiruvi bilan |
| `FR-TRN-001` | Asl topshiriq | Keyinga qoldirilgan (2026-12-01) | TRN — Sinxron waveform va ijro | `FR-STT-002`, `FR-SPK-001` | O'tish va ijroda ajratib ko'rsatish mosligi testi |
| `FR-TRN-002` | Asl topshiriq | Keyinga qoldirilgan (2026-12-01) | TRN — Transkriptni tuzatish | `FR-TRN-001`, `FR-ACL-002` | Ruxsat bilan tuzatish va faqat o'qish huquqini rad etish testi |
| `FR-TRN-003` | OnMeeting kengaytmasi | Keyinga qoldirilgan (2026-12-01) | TRN — Transkript versiyasi va keyingi ma'lumotlarning mosligi | `FR-TRN-002`, `FR-SPK-003` | Tahrirning indeks va dalilga tarqalishi testi, tasdiqlangan recap tekshiruvi bilan |
| `FR-INT-001` | Asl topshiriq | P0 | INT — Tuzilgan uchrashuv topilmalari | `FR-STT-002`, `FR-SPK-001` | Belgilangan uchrashuvdan ajratib olishni baholash |
| `FR-INT-002` | Asl topshiriq | P0 | INT — Tasdiqlashdan oldin dalilni tekshirish | `FR-INT-001`, `FR-ACL-001` | To'qilgan iqtibos va haqiqiy-lekin-yetarli-emas dalil testlari |
| `FR-INT-003` | OnMeeting kengaytmasi | P1 | INT — Muddatlarni ajratib olish | `FR-INT-002` | Aniq va taxminiy muddat test fayli |
| `FR-TSK-001` | OnMeeting kengaytmasi | Olib tashlangan | TSK — Shaxsiy va jamoa vazifalari chegaralari | `FR-ACL-001`, `FR-ACL-002` | Ruxsat bilan vazifa yaratish, tahrirlash, arxivlash yoki o'chirish testlari |
| `FR-TSK-002` | OnMeeting kengaytmasi | Olib tashlangan | TSK — Vazifa tafsilotlari va hamkorlik | `FR-TSK-001` | Vazifa maydonlari, izoh va tarix testlari |
| `FR-TSK-003` | Asl topshiriq | `FR-OUT-004` bilan almashtirilgan | TSK — Tasdiqlangan vazifalarni yuborish | `FR-INT-002`, `FR-APR-003` | Kutilayotgan va rad etilganni rad etish hamda tasdiqlangan mock yuborish testi |
| `FR-TSK-004` | OnMeeting kengaytmasi | Olib tashlangan | TSK — Vazifa integratsiyasi va aylantirish | `FR-TSK-001`, `FR-TSK-003` | Tanlangan integratsiyaga nisbatan bog'langan aylantirish va vazifa yangilash testi |
| `FR-TSK-005` | OnMeeting kengaytmasi | Olib tashlangan | TSK — Loyihalarni tashkil qilish va vazifa ko'rinishlari | `FR-TSK-001` | Loyiha yaratish va birlashtirilgan vazifa filtrlari testi |
| `FR-TSK-006` | OnMeeting kengaytmasi | Olib tashlangan | TSK — Mavjud bo'lmagan yoki eskirgan vazifa ma'lumotlari | `FR-TSK-001`, `FR-ACL-006` | Eskirgan va ishlamayotgan vazifa provayderi simulyatsiyasi |
| `FR-DOC-001` | Asl topshiriq | P0 | DOC — Hujjat yuklash va indekslash | `FR-ACL-001` | Qo'llab-quvvatlanadigan hujjat formatlari va indeksdan topish testlari |
| `FR-DOC-002` | OnMeeting kengaytmasi | P1 | DOC — Hujjatni qabul qilish holati va manbalarni boshqarish | `FR-DOC-001` | Asinxron holat, o'chirish va qayta ishlash testlari |
| `FR-RAG-001` | Asl topshiriq | P0 (kalit so'z qismi keyinga qoldirilgan) | RAG — Gibrid qidiruv va reranking | `FR-STT-002`, `FR-DOC-001`, `FR-RAG-003` | Gibrid qidiruv va reranking benchmark'i |
| `FR-RAG-002` | Asl topshiriq | Keyinga qoldirilgan (2026-12-01) | RAG — Metama'lumot bo'yicha filtrlash | `FR-RAG-001`, `FR-SPK-003` | Alohida va birlashtirilgan filtr test fayllari |
| `FR-RAG-003` | Asl topshiriq | P0 | RAG — Ruxsatni hisobga oladigan qidiruv | `FR-ACL-001`, `FR-ACL-005` | Yuqori o'rindagi kirib bo'lmaydigan manba va bekor qilingan ruxsatnoma testlari |
| `FR-RAG-004` | Asl topshiriq | P0 | RAG — Bosiladigan manba havolalari | `FR-RAG-001`, `FR-TRN-001` | Ruxsat berilgan parcha va hujjat havolasi navigatsiyasi testlari |
| `FR-AST-001` | Asl topshiriq | P0 matn / ovoz olib tashlangan | AST — Uchrashuvlar bo'ylab matnli va jonli ovozli Q&A | `FR-RAG-004`, `FR-AST-006` | Mustaqil matnli va ovozli Q&A'ni ko'rsatish |
| `FR-AST-002` | Asl topshiriq | Olib tashlangan (DEC-016 yopilgan) | AST — Ovozli javobni bo'lib qo'yish | `FR-AST-001` | Audio loopback bilan bo'lib qo'yish testi |
| `FR-AST-003` | OnMeeting kengaytmasi | Keyinga qoldirilgan (2026-12-01) | AST — So'rov doirasi: uchrashuv yoki workspace | `FR-AST-001`, `FR-ACL-002` | Uchrashuv va workspace doirasi ajratilishi testlari |
| `FR-AST-004` | OnMeeting kengaytmasi | Olib tashlangan | AST — Joriy vazifalar bo'yicha so'rovlar va backend tool ruxsati | `FR-TSK-006`, `FR-ACL-006` | Joriy vazifa, maxfiy vazifa va tool ruxsati testlari |
| `FR-AST-005` | OnMeeting kengaytmasi | P1 | AST — Shaxsiy suhbatlar tarixi | `FR-AST-001`, `FR-ACL-005` | Maxfiy tarixga kirish va bekor qilish testlari |
| `FR-AST-006` | Asl topshiriq | P0 | AST — Dalilga asoslanish va noaniqlik | `FR-RAG-004` | Dalilsiz va qarama-qarshi savollarni baholash |
| `FR-AST-007` | Asl topshiriq (§ 2.4, TTS qismi) va kengaytma | P0 | AST — Javoblarni ovozda o'qib berish | `FR-AST-001`, `FR-OUT-002` | Har bir javobda tinglash tugmasi, aynan matnni ijro qilish, TTS xatosi testi |
| `FR-REP-001` | OnMeeting kengaytmasi | Olib tashlangan | REP — O'zimizning uchrashuvda ovoz bilan qatnashish | `FR-MTG-001`, `FR-AST-001`, `FR-REP-003` | Ruxsat berilgan o'zimizning xonada ovozni ko'rsatish |
| `FR-REP-002` | OnMeeting kengaytmasi | Olib tashlangan | REP — Yo'q jamoa a'zosi haqida dalilga asoslangan hisobot | `FR-AST-004`, `FR-INT-002` | Yangilik va dalil manbasini baholash |
| `FR-REP-003` | OnMeeting kengaytmasi | Olib tashlangan | REP — Umumiy ovozli auditoriya ruxsati | `FR-ACL-005`, `FR-RAG-003` | Aralash auditoriya va auditoriya o'zgarishida ijro testlari |
| `FR-APR-001` | Asl topshiriq | Olib tashlangan (2026-12-01) | APR — Ko'rib chiqish va qaror qabul qilish | `FR-INT-002`, `FR-ACL-002` | Tashqi amalni tasdiqlash va rad etish test fayli |
| `FR-APR-002` | Asl topshiriq | Olib tashlangan (2026-12-01) | APR — Saqlanadigan tasdiq holati | `FR-APR-001` | Har bir qaror holati uchun qayta ishga tushishdan tiklanish testi |
| `FR-APR-003` | OnMeeting kengaytmasi | Olib tashlangan (2026-12-01) | APR — Tuzatishlar, ruxsat va ikki marta bajarilishning oldini olish | `FR-APR-002`, `FR-ACL-005` | O'zgargan taklif, bekor qilish, qayta urinishlar va noaniq bajarish testlari |
| `FR-OUT-001` | OnMeeting kengaytmasi | P0 | OUT — Transkript fayli | `FR-STT-002`, `FR-SPK-001`, `FR-TRN-003` | Sxema tekshiruvi va versiya kuzatuvchanligi testi |
| `FR-OUT-002` | OnMeeting kengaytmasi | P0 | OUT — Xulosa audio fayli | `FR-INT-002` | Saqlangan matnga moslik, belgilash va TTS xatosi testlari |
| `FR-OUT-003` | OnMeeting kengaytmasi | P0 | OUT — Natijalarni platformada ko'rish | `FR-ACL-001`, `FR-OUT-001`, `FR-OUT-002` | Ruxsat bilan ko'rish, tinglash, yuklab olish va rad etilgan kirish testlari |
| `FR-OUT-004` | Asl topshiriq (§ 2.3) va kengaytma | Olib tashlangan (2026-12-01) | OUT — Tasdiqlangan recap emailni yetkazish | `FR-INT-002`, `FR-APR-003` | Kutilayotgan va rad etilganni rad etish hamda mock email yuboruvchiga bitta tasdiqlangan yuborish |
| `FR-ANA-001` | OnMeeting kengaytmasi | Olib tashlangan | ANA — Uchrashuv va spiker statistikasi | `FR-MTG-004`, `FR-SPK-001` | Ma'lum davomiylik va spiker qatnashishi test fayli |
| `FR-ANA-002` | OnMeeting kengaytmasi | Olib tashlangan | ANA — Vazifalar bajarilishi va muddati o'tgan ishlar | `FR-TSK-006` | Joriy vazifa bajarilishi va muddati o'tgan ma'lumotlar testlari |
| `FR-ANA-003` | OnMeeting kengaytmasi | Olib tashlangan | ANA — Ruxsatlarni hisobga oladigan jamoa hisobotlari | `FR-AST-004`, `FR-TSK-006` | Qabul qiluvchi va loyihalararo hisobot ruxsati testlari |

### Nofunksional talablar

| Talab ID | Manba toifasi | Yetkazish ustuvorligi | Imkoniyat yoki modul | Bog'liqliklar yoki tekshiruv ish yuki | Rejalashtirilgan tekshiruv |
| --- | --- | --- | --- | --- | --- |
| `NFR-PERF-001` | Taklif qilingan mahsulot sifati | P1 | PERF — Oddiy API kechikishi | `FR-MTG-004` | O'lchov asboblari bilan API yuklama testi. |
| `NFR-PERF-002` | Taklif qilingan mahsulot sifati | Keyinga qoldirilgan (2026-12-01) | PERF — Oqim (streaming) va ovozli javob tezligi | `FR-STT-001`, `FR-AST-001`, `FR-AST-002` | Vaqt belgili brauzer va audio loopback testlari. |
| `NFR-PERF-003` | Asl topshiriq | P0 | PERF — Fondagi qayta ishlashda javob berish | `FR-CAP-002`, `FR-MED-003`, `FR-STT-002` | Kechiktirilgan provayder bilan API va brauzer integratsiya testi. |
| `NFR-PERF-004` | Asl topshiriq | P0 | PERF — Chegaralangan yuklash va katta fayllarni qayta ishlash | `FR-CAP-002`, `FR-MED-001`, `FR-MED-002` | Uzun audio va video fayllar bilan o'lchov asboblari o'rnatilgan yuklash va worker benchmark'i. |
| `NFR-PERF-005` | Taklif qilingan mahsulot sifati | P0 (o'lchanadi) | PERF — Natijalar tayyor bo'lish vaqti | `FR-CAP-004`, `FR-OUT-001`, `FR-OUT-002` | Bosqich vaqt belgilari bilan test fayllarini vaqtini o'lchab ishga tushirish. |
| `NFR-SCALE-001` | Taklif qilingan mahsulot sifati | P1 | SCALE — E'lon qilingan bir vaqtdagi ish chegarasi | `FR-MTG-001`, `FR-CAP-001`, `FR-CAP-003`, `FR-MED-003` | Bosqichma-bosqich aralash yuklama benchmark'i. |
| `NFR-SCALE-002` | Zarur poydevor | P0 | SCALE — Worker parallelligi va bosimni boshqarish (backpressure) | `FR-MED-002`, `FR-MED-003`, `FR-MED-004` | Cheklangan worker va kvotalar bilan to'yinish testi. |
| `NFR-REL-001` | Asl topshiriq | P0 | REL — Sahifa yangilanishi va aloqa uzilishidan tiklanish | `FR-CAP-001`, `FR-CAP-006`, `FR-STT-003` | Brauzerda ataylab xato kiritish: oflayn, sahifa yangilash va ruxsat yo'qolishi holatlari. |
| `NFR-REL-002` | Zarur poydevor | P0 | REL — Chegaralangan qayta urinishlar va timeout'lar | `FR-CAP-004` (kengaytma ish yuki), `FR-MED-004`, `FR-STT-003`, `FR-APR-003` | Boshqariladigan provayder javoblari bilan xato kiritish. |
| `NFR-REL-003` | Zarur poydevor | P0 | REL — Provayder ishlamaganda yumshoq pasayish | `FR-MED-003`, `FR-STT-003` | Provayderlarning mustaqil ishlamay qolishini simulyatsiya qilish. |
| `NFR-DUR-001` | Asl topshiriq | P0 | DUR — Asl media butunligi | `FR-CAP-001`, `FR-CAP-002`, `FR-MED-001`, `FR-MED-004` | Media butunligi va qayta ishga tushirish testi. |
| `NFR-DUR-002` | Asl topshiriq | P0 | DUR — Saqlanadigan job va tasdiq holati | `FR-MED-003`, `FR-MED-004`, `FR-APR-001`, `FR-APR-002` | Jarayonni to'xtatish va qayta ishga tushirish testlari. |
| `NFR-DUR-003` | Taklif qilingan mahsulot sifati | P1 | DUR — Zaxira nusxa va tiklashga tayyorlik | `FR-MED-001`, `FR-MED-003`, `FR-APR-002` | Alohida muhitda tiklash mashqi va dalillarni ko'rib chiqish. |
| `NFR-SEC-001` | Zarur poydevor | P0 | SEC — Autentifikatsiyalangan sessiyalar va identifikator | `FR-AUTH-002`, `FR-AUTH-003` | API va sessiya xavfsizligi testlari. |
| `NFR-SEC-002` | Asl topshiriq | P0 | SEC — Workspace va resurslarni ajratish | `FR-WS-001`, `FR-ACL-001`, `FR-ACL-002`, `FR-RAG-003` | Ko'p tenant'li salbiy va ijobiy ruxsat testlari. |
| `NFR-SEC-003` | Zarur poydevor | P0 | SEC — Imtiyozli kirish va qayta tekshirish | `FR-ACL-002`, `FR-ACL-004` (kengaytma ish yuki), `FR-ACL-005`, `FR-APR-003` | Rol, sessiya va tasdiq o'zgarishi testlari. |
| `NFR-SEC-004` | Asl topshiriq | P0 | SEC — Media va kalitlarni himoyalash | `FR-ACL-001`, `FR-ACL-006`, `FR-TRN-001` | Media kirish testlari va chiqishlarni tekshirish. |
| `NFR-SEC-005` | Zarur poydevor | P0 | SEC — Webhook haqiqiyligi va doirasi | `FR-ACL-006`, `FR-CAP-004` | Provayder fixture'lari bilan integratsiya xavfsizligi testlari. |
| `NFR-SEC-006` | Zarur poydevor | P0 | SEC — AI tool ruxsati va injection'ga chidamlilik | `FR-ACL-005`, `FR-RAG-003`, `FR-APR-003` | Hujumkor test fayllari va tool hamda provayder chaqiruvlarini tekshirish. |
| `NFR-PRIV-001` | Zarur poydevor | Keyinga qoldirilgan (2026-12-01) | PRIV — Rozilikni qo'llash | `FR-CAP-001`, `FR-CAP-003` (kengaytma ish yuki), `FR-CAP-004` (kengaytma ish yuki), `FR-CAP-006` | Siyosatga asoslangan integratsiya va UI testlari. |
| `NFR-PRIV-002` | Zarur poydevor | Keyinga qoldirilgan (2026-12-01) | PRIV — Ovoz profillari va maxfiy shaxsiy vazifalar | `FR-WS-001`, `FR-SPK-002` | Salbiy ruxsat va hisobot test fayllari. |
| `NFR-PRIV-003` | Zarur poydevor | P0 | PRIV — Tashqi AI'ga oshkor qilish chegaralari | `FR-ACL-006`, `FR-RAG-003` | Yozib oluvchi mock bilan provayder chegarasi testlari. |
| `NFR-PRIV-004` | Zarur poydevor | P0 | PRIV — Saqlash muddati va o'chirishni qo'llash | `FR-DOC-002` (kengaytma ish yuki), `FR-TRN-003`, `FR-AST-005` (kengaytma ish yuki) | Hayot sikli testlari va saqlash hamda indekslarni tekshirish. |
| `NFR-PRIV-005` | Zarur poydevor | P2 (Phase B) | PRIV — Umumiy ovozli auditoriya maxfiyligi | — | Auditoriya o'zgarishi simulyatsiya qilingan ko'p ishtirokchili test. |
| `NFR-PRIV-006` | Zarur poydevor | Olib tashlangan (2026-12-01) | PRIV — Recap email oshkor qilish chegaralari | `FR-OUT-004`, `FR-APR-001`, `FR-APR-003` | Mock email yuboruvchini tekshirish va siyosat test fayllari. |
| `NFR-AIQ-001` | Asl topshiriq | P0 | AIQ — Vakillik qiluvchi baholash to'plami | `FR-STT-002`, `FR-SPK-001`, `FR-INT-001`, `FR-RAG-001`, `FR-AST-001` | Korpus va qayta takrorlanuvchanlikni ko'rib chiqish. |
| `NFR-AIQ-002` | Asl topshiriq | P0 | AIQ — Nutq va diarization'ni o'lchash | `FR-STT-001`, `FR-STT-002`, `FR-SPK-001` | Versiyalangan namunaviy fayllar ustida baholashni ishga tushirish. |
| `NFR-AIQ-003` | Taklif qilingan mahsulot sifati | Keyinga qoldirilgan (2026-12-01) | AIQ — Spikerni moslashtirish va noma'lumni rad etish | `FR-SPK-002` | Ajratilgan to'plamda moslashtirish benchmark'i va chegaralarni sinab chiqish. |
| `NFR-AIQ-004` | Asl topshiriq | P0 | AIQ — Umumiy vaqt belgilarining mosligi | `FR-MED-002`, `FR-STT-002`, `FR-TRN-001` | Uzun yozuvda moslik benchmark'i. |
| `NFR-AIQ-005` | Asl topshiriq | P0 | AIQ — Ajratib olish aniqligi (precision) va to'liqligi (recall) | `FR-INT-001`, `FR-INT-002`, `FR-INT-003` (kengaytma ish yuki) | Inson belgilagan ajratib olish benchmark'i. |
| `NFR-AIQ-006` | Asl topshiriq | P0 | AIQ — Iqtibos va ma'no bo'yicha dalil tekshiruvi | `FR-INT-001`, `FR-INT-002` | Tekshiruv workflow testlari va dalillarni inson tomonidan audit qilish. |
| `NFR-AIQ-007` | Asl topshiriq | P0 | AIQ — Reranking bilan va reranking'siz qidiruv sifati | `FR-RAG-001`, `FR-RAG-002`, `FR-RAG-003` | Takrorlanadigan qidiruv benchmark'i. |
| `NFR-AIQ-008` | Asl topshiriq | P0 | AIQ — Javobni asoslash, havolalar va noaniqlik | `FR-RAG-004`, `FR-AST-001`, `FR-AST-006` | Inson tomonidan rubrika bo'yicha ko'rib chiqish va havolalar navigatsiyasi testlari. |
| `NFR-AIQ-009` | Asl topshiriq | Olib tashlangan (DEC-016 yopilgan) | AIQ — Ovoz kechikishini baholash | `FR-AST-001`, `FR-AST-002` | O'lchov asboblari o'rnatilgan audio loopback benchmark'i. |
| `NFR-AIQ-010` | Zarur poydevor | Olib tashlangan | AIQ — Vazifa hisobotining yangiligi | `FR-TSK-006`, `FR-AST-004`, `FR-REP-002`, `FR-ANA-002` (kengaytma ish yuki) | Yangilanish va ishlamay qolish holatlari bilan vazifa provayderi test fayllari. |
| `NFR-AIQ-011` | Taklif qilingan mahsulot sifati | P0 (o'lchanadi) | AIQ — Xulosa audiosining aniqligi | `FR-OUT-002`, `FR-INT-002` | Avtomatik aylanma (round-trip) tekshiruv va inson ko'rib chiqqan namuna. |
| `NFR-CONS-001` | Asl topshiriq | P0 | CONS — Idempotent media va transkript qayta ishlash | `FR-MED-004`, `FR-STT-003` | Parallellik va qayta ishga tushirish testlari. |
| `NFR-CONS-002` | Zarur poydevor | Keyinga qoldirilgan (2026-12-01) | CONS — Versiya va yangilik izchilligi | `FR-SPK-003`, `FR-TRN-003` | Tahrirdan qidiruvgacha va natija fayli versiyasi integratsiya testlari. |
| `NFR-CONS-003` | Zarur poydevor | Olib tashlangan (2026-12-01) | CONS — Tasdiq va tashqi bajarilish izchilligi | `FR-OUT-004`, `FR-APR-001`, `FR-APR-002`, `FR-APR-003` | Yozib oluvchi integratsiya stub'i bilan parallel va ishdan chiqqandan keyin tiklanish testlari. |
| `NFR-OBS-001` | Zarur poydevor | P0 | OBS — Operatsion loglar, korrelyatsiya va job holati | `FR-CAP-004` (kengaytma ish yuki), `FR-MED-003`, `FR-STT-003`, `FR-APR-002` | Loglarni tekshirish va job'ga ataylab xato kiritish testi. |
| `NFR-OBS-002` | Taklif qilingan mahsulot sifati | P1 | OBS — Tezlik, provayderdan foydalanish va AI workflow izlari | `FR-MED-003`, `FR-AST-001`, `FR-APR-003` | Muvaffaqiyatli va xatoli ish yuklarida telemetriyani tekshirish. |
| `NFR-MAINT-001` | Taklif qilingan mahsulot sifati | P1 | MAINT — Modulli integratsiyalar va almashtiriladigan provayderlar | `FR-CAP-004` (kengaytma ish yuki), `FR-AST-001` | Arxitekturani ko'rib chiqish va provayderni almashtirish testi. |
| `NFR-MAINT-002` | Taklif qilingan mahsulot sifati | P1 | MAINT — Konfiguratsiya, hujjatlar va kod sifati | — | Toza checkout va konfiguratsiyani ko'rib chiqish. |
| `NFR-PORT-001` | Asl topshiriq | P0 | PORT — Qayta tiklanadigan Docker Compose muhiti | `FR-MED-003`, `FR-DOC-001`, `FR-AST-001` | Toza kompyuterda ishga tushirish va demo bo'ylab yurib chiqish. |
| `NFR-PORT-002` | Zarur poydevor | P0 | PORT — Muhit sozlamalari, migratsiyalar va oldindan kerakli narsalar | `FR-MED-003`, `FR-ACL-006`, `FR-APR-002` | Konfiguratsiya, migratsiya va ishga tushirish testlari. |
| `NFR-TEST-001` | Asl topshiriq | P0 | TEST — Pullik AI chaqiruvlarisiz avtomatik testlar | `FR-MED-001`, `FR-MED-002`, `FR-SPK-002`, `FR-INT-002`, `FR-ACL-001`, `FR-STT-001`, `FR-MED-004` | Tashqi chaqiruvlar bloklangan holda test to'plamini ishga tushirish va qamrovni ko'rib chiqish. |
| `NFR-TEST-002` | Taklif qilingan mahsulot sifati | P0 | TEST — Haqiqiy provayder bilan qabul testlarini ajratish | `FR-MTG-001` (kengaytma ish yuki), `FR-CAP-003` (kengaytma ish yuki), `FR-CAP-004` (kengaytma ish yuki) | Provayder bilan qabul sinovi va test dalillarini ko'rib chiqish. |
| `NFR-UX-001` | Zarur poydevor | P0 | UX — Yozish va xatolar haqida xabar | `FR-CAP-001`, `FR-CAP-002`, `FR-CAP-006`, `FR-MED-003` | Brauzerda ssenariy testlari. |
| `NFR-UX-002` | Taklif qilingan mahsulot sifati | P0 | UX — Qulay va moslashuvchan boshqaruv elementlari | `FR-TRN-001`, `FR-TRN-002`, `FR-AST-001`, `FR-AST-002` | Qo'lda klaviatura va moslashuvchan brauzer tekshiruvi, accessibility inspeksiyasi bilan. |
| `NFR-INT-001` | Taklif qilingan mahsulot sifati | P0 | INT — Yozib olish integratsiyalari chegaralari | `FR-ACL-006`, `FR-MTG-001`, `FR-CAP-003`, `FR-CAP-004`, `FR-CAP-007` | Shartnoma testlari va hujjatlashtirilgan haqiqiy integratsiya tekshiruvlari. |
| `NFR-INT-002` | Taklif qilingan mahsulot sifati | P1 | INT — Vazifa va AI provayderlari chegaralari | `FR-AST-001` | Shartnoma va provayderni almashtirish testlari. |
| `NFR-COST-001` | Taklif qilingan mahsulot sifati | P1 | COST — Chegaralangan AI so'rovlari va foydalanish | `FR-INT-002`, `FR-RAG-001`, `FR-AST-001` | Byudjet tugashi va foydalanishni solishtirish testlari. |
| `NFR-COST-002` | Taklif qilingan mahsulot sifati | P0 | COST — Media resurslaridan nazoratli foydalanish | `FR-CAP-002`, `FR-MED-002`, `FR-MED-003`, `FR-MED-004` | Resursi cheklangan worker va tozalash testlari. |

## 5. Uch haftalik yetkazish strategiyasi

> **Amalda (2026-12-01).** Reja boshqacha tartibda bajarildi:
> - 2026-11-30: dizayn to'plami ko'rib chiqildi, Attendee lokal sinaldi va kod yozishga ruxsat berildi.
> - 2026-12-01: birinchi ishlaydigan versiya `develop` ga push qilindi. Unda bot, mikrofon, yuklash, LangGraph, chat va hujjatlar bor.
> - Recap email olib tashlandi ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)), bir nechta P0 bandi keyinga qoldirildi ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).
> - Hali qilinmagan: baholash korpusi va hisoboti, P0 bo'shliqlari (`FR-INT-001` dagi xavflar va ochiq savollar, ma'no tekshiruvi) va demo mashqi.
>
> Quyidagi jadval dastlabki reja sifatida saqlangan.

Vaqt jadvali vaqtinchalik va quyidagilarni nazarda tutadi: bitta namunaviy muhit, mavjud komponentlardan qayta foydalanish, imkon bo'lsa test kalitlari va tadqiqot hamda arxitekturani tezda ko'rib chiqish. Jadval texnik tadqiqot va arxitektura tasdig'i bilan boshlanadi. Ilova kodini yozish faqat talablar va dizayn tasdiqlangandan keyin boshlanadi. Tasdiq yoki kirish kechiksa, jadval qayta rejalashtiriladi va majburiy yetkazish himoya qilinadi.

| Hafta | Vertikal bo'laklar va bog'liqliklar | Bosqich natijasi va ko'rib chiqish |
| --- | --- | --- |
| **1 · Arxitektura, poydevor va Attendee proof of concept** | Dizayn to'plamini tugatish (sequence, ER, LangGraph). Attendee'ni lokal ishga tushirib, maqsadli platformalarda bot qo'shilishi, kiritish, holatlar, webhook'lar va yozuv importini tekshirish (DEC-006). Kichik rozilik olingan yoki sintetik namunalarda nutq va TTS variantlarini solishtirish. Tasdiqdan keyin tizimga kirilgan yuklashdan asinxron qayta ishlash orqali transkript va manbali topilmagacha bo'lgan bo'lakni yetkazish. | Tasdiqlangan arxitektura to'plami, Attendee tekshiruv hisoboti va qayta takrorlanadigan "yuklashdan dalilgacha" namoyishi. |
| **2 · Phase A asosiy oqimi** | Bot orqali yozishdan importgacha. Moslashtirilgan ko'p soatlik qayta ishlash, diarization, platformadagi ishtirokchi nomlari va ro'yxatdan o'tkazish. Sinxron ijro va tahrirlar. LangGraph tekshiruvi va saqlanadigan tasdiq. JSON transkript, MP3 xulosa audiosi, platforma ichida yetkazish va mock yuboruvchi orqali tasdiqlangan recap email. Brauzer mikrofonidan yozish va tiklanish. Gibrid qidiruv va manbali matnli Q&A bilan hujjatlarni qabul qilish. | Nazorat qilinadigan test fayllari va bitta haqiqiy Attendee uchrashuvi bilan ko'rsatilgan boshidan oxirigacha Phase A oqimi, qayta ishga tushirish va ruxsat ssenariylari bilan. |
| **3 · Yakunlash, baholash va himoya** | Avval P0 bo'shliqlarini yopish. Belgilangan baholashni, xato va ajratish testlarini, Compose ishga tushirish tekshiruvini va hujjatlar bo'ylab yurib chiqishni bajarish. Demo va texnik himoyani mashq qilish. | P0 qabul dalillari, ko'rib chiqilgan baholash hisoboti, qayta takrorlanadigan sozlash va mashq qilingan texnik himoya. |

Cheklov bo'lsa, doirani shu tartibda qisqartirish:
1. P3 tajribalarini keyinga qoldirish.
2. P1 yordamchi kengaytmalarini toraytirish.
3. P0 asosiy oqimi va majburiy asosni saqlab qolish.

Agar Attendee tekshiruvi biror platformada muvaffaqiyatsiz bo'lsa, cheklov yoziladi va o'sha pipeline yuklash va jonli mikrofon bilan ko'rsatiladi, keyin xuddi shu adapter port ortida Recall.ai yoki Vexa baholanadi. Agar P0 bog'liqligini bajarib bo'lmasa, bo'shliq haqida xabar beriladi va dasturchidan qayta ko'rib chiqilgan reja olinadi.

Takrorlanadigan testlar uchun lokal test fayllari va provayder mock'lari ishlatiladi: mock meeting bot provayderi, mock AI provayderlari va mock email yuboruvchi. Haqiqiy provayder bilan qabul sinovlari alohida qoladi (`NFR-TEST-002`).

## 6. Tayyorlik ta'rifi (Definition of Done)

> **Holat (2026-12-01).**
> - **Bajarilgan:** Mermaid dizayn to'plami, Git tarixi, FastAPI backend, Docker Compose stack, 19 ta unit test (pullik chaqiruvsiz), README.
> - **Bajarilmagan:** baholash korpusi va hisoboti, API va integratsiya testlari, haqiqiy provayder bilan avtomatik qabul testlari, demo mashqi.
> - **Og'ishlar:** DEC-016 dan tashqari yangi og'ishlar 2026-12-01 dagi qarorlar bilan yozilgan (ADR-0011, ADR-0014). "Takroriy email" mezoni endi qo'llanmaydi.

| Soha | Tugallanganlik dalili |
| --- | --- |
| Alohida talab | Kuzatuvchanlik qatori va tasdiqlangan qabul mezonlari sinab ko'rilgan, mo'ljallangan muhitdagi natija yozilgan. Tegishli joylarda salbiy va tiklanish yo'llari tekshirilgan. |
| Funksional modul | Doiradagi talablar kamida bitta boshidan oxirigacha oqim tarkibida o'tadi, tegishli ruxsat chegaralari, xato holatlari va NFR'lar tekshirilgan. |
| Majburiy topshiriq | Barcha P0 asosiy xatti-harakat va zarur old shartlar qabul qilingan. Tasdiqlangan og'ishlar (DEC-016) mentorning yozma roziligi bilan yozilgan. Mermaid'dagi tahrirlanadigan C4 context, container, component va code ko'rinishlari, sequence, ER va LangGraph diagrammalari va trade-off asoslash ko'rib chiqilgan. Yetkazish: mazmunli Git tarixi, nomlangan FastAPI backend, Compose stack, avtomatik testlar, baholash korpusi va hisoboti, README va asosiy oqim demosi. |
| Uchinchi tomon integratsiyasi | Mock testlar pullik chaqiruvlarsiz shartnoma, xato va qayta urinish xatti-harakatini sinaydi. Alohida, haqiqiy provayder bilan qabul ruxsat berilgan test muhitida da'vo qilingan imkoniyatlar, ruxsatlar va namunaviy xatolarni tekshiradi. Provayder cheklovlari va keyinga qoldirilgan imkoniyatlar aniq hujjatlashtiriladi. |
| AI baholash | Versiyalangan ko'p spikerli korpus va namunaviy savollar ishga tushiriladi. Hisobot: WER, DER, tegishli bo'lsa spikerni moslashtirish va noma'lumni rad etish, moslashtirish, ajratib olish precision va recall, dalil tekshiruvi va audit o'lchovlari, reranking bilan va reranking'siz qidiruv, asoslash va havolalar hamda noaniqlik. Xulosa audiosi aniqligi va natijalar tayyor bo'lish vaqti hisobot qilinadi. Ovoz kechikishi DEC-016 ga bog'liq. Haqiqiy natijalar va maxrajlar taklif qilingan maqsadlardan alohida e'lon qilinadi. |
| Xavfsizlik va ruxsatlar | Ajratish, cheklangan rollar va resurslarga kirish, xavfsiz media, bekor qilingan kirish, ruxsat bilan qidiruv va tool chaqiruvlari, inson tasdig'i hamda belgilangan test to'plamlarida nol sizib chiqish yoki takroriy email ko'rsatiladi. |
| Joylashtirish | Toza qo'llab-quvvatlanadigan muhit muhitga asoslangan konfiguratsiya va tegishli migratsiyalar bilan Docker Compose orqali hujjatlashtirilgan xizmatlarni ishga tushiradi. Test old shartlari va README'dagi asosiy yo'l tekshiriladi. |
| Hujjatlar va demo | Boshqa tekshiruvchi demoni takrorlay oladi, da'volar manbalarini ko'radi va o'lchangan natijalar, mock'lar, haqiqiy provayder ishga tushirishlari, ma'lum cheklovlar va keyinga qoldirilgan doirani ajrata oladi. Texnik himoya arxitektura to'plamiga qarab mashq qilinadi. |

## 7. Xavflar va ularni kamaytirish

| Xavf | Kamaytirish va zaxira yo'l |
| --- | --- |
| Uch haftalik muddat yoki kechikkan tasdiqlar | Proof of concept'larga vaqt chegarasi qo'yish va erta ko'rib chiqish. Birinchi AI bo'lagi va P0 tekshiruvlariga ustuvorlik berish. P3'ni, keyin P2 va tugallanmagan P1 bo'laklarini aniq xabar berib keyinga qoldirish. |
| Yagona AI provayderi | Kompaniya AI serveri ishlamasa yangi meeting'lar qayta ishlanmaydi, fallback yo'q. Meeting "xato" holatiga o'tadi va keyin qayta ishlanadi. 2026-12-01 da bir marta STT sekin ishlagan ([ADR-0012](../adr/0012-company-ai-server-provider.md)). |
| Ochiq manzil (ngrok) | Ishtirokchilar ovozini alohida olish uchun API internetdan `https://` orqali ochiq bo'lishi kerak. Bepul ngrok manzili o'zgaradi. Manzil bo'lmasa, aralash yozuv va platforma hodisalari ishlatiladi ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)). |
| API narxi yoki provayder mavjudligi | Foydalanishni yozish va mavjud apparat doirasida provayder va lokal variantlarni solishtirish. Regressiya uchun mock'lar, chegaralangan so'rovlar va cheklangan ruxsat berilgan qabul sinovidan foydalanish. Har qanday xarajatni ishlatishdan oldin tasdiqlash. |
| Apparat va uzun yozuv yuklamasi | Namunaviy muhitda benchmark qilish. Worker parallelligini cheklash va chegaralangan segmentlarni qayta ishlash, asl nusxalarni saqlash, taklif qilingan uzun test fayli bilan qayta urinishlar va vaqt belgilarini tiklashni sinash. Yuqoriroq sig'im maqsadlarini dalil bo'lguncha keyinga qoldirish. |
| Nutq va spiker sifati | Turli talaffuz, shovqin va ustma-ust nutqni ko'rib chiqilgan belgilashlar bilan sinash. Noma'lum nomlar, tahrirlanadigan kimga tegishlilik va noaniqlikni saqlash. Vaqtinchalik moslashtirish chegarasini tasdiqlangan deb ko'rsatmaslik. |
| Real vaqtdagi ovoz kechikishi | Jonli ovozli Q&A bilan birga keyinga qoldirilgan (DEC-016). Jonli mikrofon qisman transkriptlari (QT-02) baribir o'lchanadi. |
| Asl topshiriqdan doira bo'yicha og'ish | Jonli ovozli Q&A'ni hozirgi doiradan olib tashlash original-task §2.4, §6 va §8.6 dan og'ish. Himoyada tushuntiriladi: TTS qismi qoladi (`FR-AST-007`), ovozli kirish keyinroq qo'shilishi mumkin. |
| Email yetkazish | **Endi qo'llanmaydi (2026-12-01).** Recap email olib tashlangan ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)). |
| Xulosa audiosi sifati | Qo'llab-quvvatlanadigan tillarda TTS tushunarliligini o'lchash (`NFR-AIQ-011`). O'zbek tili sifati tekshirilmagan (DEC-015). Matnli xulosani asosiy natija sifatida saqlash. |
| Integratsiya murakkabligi | Ruxsatlar, hayot sikli signallari, treklarni qo'llab-quvvatlash va solishtirishni kichik test fayllari va provayder sinovlari bilan tekshirish. Yupqa adapterlardan foydalanish. |
| O'zimiz joylashtirgan meeting botni ishlatish | Attendee'ning development rejimi qayta ishga tushganda botlarni o'chiradi va bitta worker'dagi botlar orasida audioni aralashtirishi mumkin; production uchun Kubernetes kerak; Zoom tashqi uchrashuvlar uchun tasdiqlangan ilova talab qiladi; Elastic License 2.0 huquqiy ko'rib chiqishni talab qiladi. Har worker'da bitta bot ishlatish, har bir platformada tekshirish va xuddi shu adapter port ortida Recall.ai yoki Vexa'ni tayyor saqlash. Attendee endi P0 bog'liqligi, shuning uchun uni 1-haftada tekshirish va yuklash hamda jonli mikrofonni demo uchun zaxira sifatida saqlash. **2026-12-01:** kompaniya joylashtirgan nusxa ishlatiladi, Google Meet va Teams tasdiqlangan, Zoom'ga ilova kalitlari kerak ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)). |
| Xizmatlararo ruxsat | Qidiruv, modelga oshkor qilish, yuborish va media yetkazishdan oldin workspace va resurs doirasini sinash. Ruxsat bekor qilingandan va auditoriya o'zgargandan keyin qayta tekshirish. Oshkor bo'ladigan ma'lumotni chegaralab bo'lmasa, kengaytma keyinga qoldirilgan holda qoladi. |
| Rozilik va maxfiylik | Siyosat ssenariylarini rozilik olingan yoki sintetik ma'lumotlar bilan sinash, ovoz profillari va provayder so'rovlarini cheklash, haqiqiy ishtirokchi ma'lumotlarini qayta ishlashdan oldin yozib olish va saqlash siyosatini tasdiqlash. |
| Texnik himoya | Diagrammalar to'plami, kuzatuvchanlik va o'lchangan natijalar bilan vaqtli namoyishni mashq qilish. Mock va provayderga bog'liq bosqichlar aniq belgilangan, qayta takrorlanadigan nazoratli zaxira variantini tayyorlash. |

## 8. Yakuniy namoyish rejasi

| Ssenariy | Ustuvorlik | Namoyish dalili |
| --- | --- | --- |
| Brauzerda uchrashuvni yozish va yuklangan media | P0 | Mikrofon ruxsati, ovoz chastotalari, yozuvni tinglab yuborish va asinxron audio/video yuklashni ko'rsatish. Uzun yozuv job natijasini ko'rsatish. Qisman transkript va qayta ulanish keyinga qoldirilgan. |
| Transkripsiya, spikerni aniqlash va ijro | P0 | Mikrofon yozuvida "Speaker 1, 2…", bot meeting'ida platforma ismlari. Qatnashchilar ro'yxati, asl yozuv pleyeri, qarordan transkriptdagi joyga o'tish. Tahrirlash va sinxron ijro keyinga qoldirilgan. |
| Attendee orqali tashqi uchrashuv | P0 | Google Meet yoki Teams'ga bot yuborish, jonli panelda kirish, kutish zali, yozish holatlari va kim gapirayotgani. Meeting tugagach avtomatik qayta ishlash. Ngrok bo'lsa, ishtirokchilar ovozi alohida. |
| Tekshirilgan natijalar va fayllar | P0 | Qo'llab-quvvatlaydigan va qo'llab-quvvatlamaydigan haqiqiy iqtiboslarni solishtirish. Dalillari bilan xulosa, qarorlar va vazifalarni ko'rsatish. JSON transkriptni yuklab olish va MP3 xulosa audiosini ijro qilish. |
| Tasdiqlangan recap email | Olib tashlangan (2026-12-01) | Demoga kirmaydi. |
| Mustaqil manbali matnli Q&A | P0 | Uchrashuvlararo va hujjat bo'yicha savol, sanaga oid savol ("bugun meeting bo'ldimi?"), havolani ochish, noaniqlik javobi va javobni tinglash. |
| Ruxsatlarni qo'llash | P0 | Ruxsati bor va rad etilgan foydalanuvchilarni solishtirish, workspace'dan chiqarilgan a'zo va boshqa workspace'ga kirish urinishini ko'rsatish. |
| Jonli ovozli Q&A | Hozirgi doiradan olib tashlangan | Demoga kirmaydi. O'rniga javoblarni ovozda tinglash mumkin (`FR-AST-007`). |
| LiveKit orqali o'zimizning uchrashuv | P2 (Phase B) | Phase A demosiga kirmaydi. |
| Baholash natijalari | P0 | Haqiqiy korpus hajmi, o'lchangan ballar va kechikishlar, xavfsizlik va qayta urinish testlari natijalari va ma'lum cheklovlarni taqdim etish. Tegishli bo'lsa taklif qilingan maqsadlar bilan solishtirish. |

Kengaytmani yetkazish demosiga faqat u implementatsiya qilinib, tekshirilgandan keyin kiritish. Demo paytida jonli bog'liqlik ishlamasa, o'rniga qo'yilgan material yoki yozuvni aniq ko'rsatish va uning oldingi tekshiruv dalillariga havola berish.

## 9. Ochiq qarorlar reyestri

Kelajakdagi vazifa nomlari — taklif qilingan rejalashtirish yorliqlari. Bloklash holati tegishli bo'lak rejalashtirilganda unga qo'llanadi. Kengaytma qarorlari ochiq turganda ham P0 tadqiqoti davom etishi mumkin.

| Qaror ID | Tavsif | Ta'sirlangan talablar | Mas'ul kelajakdagi vazifa | Nimani bloklaydi | Kutilgan hal qilish bosqichi |
| --- | --- | --- | --- | --- | --- |
| DEC-001 | **2026-11-27 da yangilangan (ADR-0007).** Avval Phase A, Phase B (LiveKit) Phase A ko'rib chiqilgandan keyin hal qilinadi. Uch haftalik jadval va P1 yordamchi kengaytmalarini tasdiqlash. | FR-CAP-004, FR-MTG-001, FR-OUT-004 | Doirani ko'rib chiqish | Phase B rejalashtirish | Phase A ko'rib chiqilgandan keyin |
| DEC-002 | **Hal qilingan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Dizayn to'plami ko'rib chiqildi va kod yozishga ruxsat berildi (2026-11-30). Amaldagi soddalashtirishlar ADR-0014 da. Topshiriq muqobillarni ham sanagan joylarda nomlangan FastAPI va LangGraph topshiriladiganlarini qanday tushunishni tasdiqlash. C4 doirasi, modul va integratsiya chegaralari, saqlash, ma'lumotlar modeli va API tanlovlarini ko'rib chiqish. | FR-INT-002, FR-APR-002, NFR-PORT-001, NFR-PORT-002 | Arxitektura variantlari va dizayn to'plami | Ilova implementatsiyasi | Arxitektura tasdig'i |
| DEC-003 | Akkauntni tasdiqlash va tiklash, sessiya va taklifnoma muddati, egalar soni va egalikni o'tkazish yoki tiklash hamda workspace'ni o'chirishni hal qilish. (Admin vakolati 2026-11-28 da olib tashlangan, ADR-0010.) | FR-AUTH-001, FR-AUTH-003, FR-WS-003, FR-WS-004 | Identifikatsiya va workspace dizayni | Tegishli implementatsiya va sessiya testlari | Arxitektura tasdig'i |
| DEC-004 | **2026-11-28 da toraytirilgan (ADR-0010).** Loyiha doirasi olib tashlangan, mehmonlar Phase B'da. Qolgani: a'zolik bekor qilinishining job'lar, tasdiqlar va keshlangan natijalarga tarqalishi. | FR-ACL-003, FR-ACL-004, FR-ACL-005, NFR-SEC-003 | Ruxsat va integratsiya dizayni | Tegishli implementatsiya va xavfsizlik baholash | Himoyalangan bo'laklardan oldin kirish modelini ko'rib chiqish |
| DEC-005 | **Ochiq, bog'liq bandlar keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Yozib olish va ro'yxatdan o'tkazish haqida ogohlantirish, rozilik dalili, rozilikni qaytarib olish va kech qo'shilish, asl nusxalar va hosilalarni saqlash va o'chirish, provayder nusxalari, profilni moslashtirish doirasi va tashqi AI qayta ishlash chegaralarini tasdiqlash. | FR-CAP-006, FR-SPK-002, NFR-PRIV-001, NFR-PRIV-003, NFR-PRIV-004 | Maxfiylik siyosati va ma'lumotlar hayot sikli dizayni | Haqiqiy ishtirokchilarni qayta ishlash va siyosatni baholash | Haqiqiy ishtirokchini yozib olish yoki oshkor qilishdan oldin |
| DEC-006 | **Asosan hal qilingan (2026-12-01, [ADR-0013](../adr/0013-attendee-integration-in-practice.md)).** Google Meet va Teams'da bot, holatlar, yozuvni olish, ishtirokchilar va ularning alohida ovozi tasdiqlandi. Zoom kutilmoqda (Zoom ilova kalitlari). Bot resurslari o'lchanmagan. **2026-11-27 dan P0 to'sig'i. Rejalashtirilgan (2026-11-28): sequence, ER va LangGraph diagrammalari tugagandan keyin Attendee proof of concept'ini o'tkazish.** Brauzer va ekran o'lchamlarini qo'llab-quvvatlash, Attendee bot holatlari, kiritish, webhook tekshiruvi, takrorni olib tashlash, saqlash va har bir platformada har bir bot resurslari (ADR-0006 da Attendee asosiy deb tanlangan), qo'llab-quvvatlanadigan tiklanish, yuklash cheklovlari, provayder imkoniyatlari va test kalitlarini tekshirish. Tashqi uchrashuvda ovoz alohida ruxsat talab qiladi. | FR-CAP-001, FR-CAP-003, FR-CAP-004, FR-CAP-005, NFR-TEST-002 | Yozib olish provayderining amalga oshirilishi | Tegishli implementatsiya va provayder bilan qabul | Integratsiya ishidan oldin 1-haftadagi proof of concept |
| DEC-007 | **2026-11-27 da olib tashlangan (ADR-0007)** Tasks moduli va analitika bilan birga. Asl matn: provayder identifikatorlarini moslashtirish, loyihalarni tashkil qilish, ko'rinishlar, holatlar, vaqt zonalari, muddatlar va "muddati o'tgan" qoidalari, ma'lumot yangiligi va uzilish ma'nolarini ko'rib chiqqandan keyin vazifa integratsiyasini tanlash. Uchrashuv davomiyligi va bir vaqtdagi qatnashish o'lchovlarini belgilash. | FR-TSK-004, FR-TSK-005, FR-TSK-006, FR-ANA-001, FR-ANA-002 | Vazifa integratsiyasi va analitika tadqiqoti | Kengaytma implementatsiyasi va baholash | Vazifa hisoboti va dashboard bo'laklaridan oldin |
| DEC-008 | **Yopilgan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** Recap email olib tashlangani uchun tasdiq workflow'i kerak emas. **Qisman hal qilingan (2026-11-28): recap emaillarni har qanday workspace'da faqat workspace Owner'i tasdiqlaydi.** Qolgani: boshqa nozik amallar, tekshiruvchi vakolati, muddat, tuzatish va vazifalarni ajratish qoidalari hamda noaniq provayder natijalarini solishtirish. | FR-APR-001, FR-APR-003, NFR-CONS-003 | Tasdiq workflow dizayni | Implementatsiya va bajarishni qabul qilish | Tasdiq dizayni tasdig'i |
| DEC-009 | Dalil versiyasi xatti-harakati, indeksni bekor qilish, havolalarning saqlanishi, kirish yo'qolgandan keyin suhbat va hisobotlar bilan ishlash, tinglovchini aniqlash, maxfiy davomiy javob va ovozli tiklanishni belgilash. | FR-TRN-003, FR-DOC-002, FR-RAG-004, FR-AST-005, FR-REP-003 | Bilimlar hayot sikli va auditoriya dizayni | Tegishli implementatsiya va ruxsat baholash | Versiya, tarix va umumiy nutq bo'laklaridan oldin |
| DEC-010 | **Provayder qismi hal qilingan (2026-12-01, [ADR-0012](../adr/0012-company-ai-server-provider.md)): barcha AI qobiliyatlari uchun kompaniya AI serveri.** Benchmark va qabul chegaralari ochiq qoladi. STT, diarization, embedding, reranking, modellar va TTS'ni solishtirish. Qo'llab-quvvatlanadigan tillar, moslashtirish chegaralari, sifat va noaniqlik rubrikalari, WER va DER qoidalari, pasayish qoidalari, korpus hajmi va benchmark qabul chegaralarini belgilash. | FR-STT-002, FR-SPK-002, FR-RAG-001, FR-AST-001, NFR-AIQ-001, NFR-AIQ-003, NFR-PERF-002 | AI va nutq tadqiqoti hamda baholash dizayni | Provayder tanlovi va miqdoriy baholash | Baholashdan oldin namunaviy protokol, benchmark'dan keyin maqsadlar |
| DEC-011 | Apparat va yuklama chegarasi, mavjudlik, navbat va worker chegaralari, timeout va qayta urinish siyosati, yuklash chegaralari, kechikish va moslashtirish maqsadlari, telemetriya aniqligi va har qanday tasdiqlangan xarajat yoki token byudjetini belgilash. | FR-MED-002, FR-MED-004, NFR-SCALE-001, NFR-SCALE-002, NFR-COST-001, NFR-COST-002 | Tezlik, ishonchlilik va xarajat benchmark'i | Sig'im da'volari va baholash; qayta ishlash uchun xavfsiz standart qiymatlar kerak | Pipeline benchmark'laridan oldin namunaviy muhit, yetkazishdan oldin ko'rib chiqish |
| DEC-012 | Zaxira nusxa doirasi va almashinishi, butunlik tekshiruvi chastotasi, tiklashga kim mas'ulligi, RPO, RTO va zaxira nusxalarni o'chirish tartibini belgilash. | NFR-DUR-001, NFR-DUR-003, NFR-PRIV-004 | Saqlash ishonchliligi va tiklash dizayni | Tiklashni baholash va tegishli joylashtirish qarorlari | Zaxira nusxani qabul qilishdan oldin |
| DEC-013 | Haqiqiy provayder bilan qabul muhiti, test ma'lumotlari ruxsatlari, kalitlar, namoyish doirasi va kerakli lokal stack'ni qo'llab-quvvatlashni tasdiqlash. Attendee Elastic License 2.0'ni ko'rib chiqish ham kiradi. **Litsenziya qismi shu loyiha doirasi uchun hal qilingan (2026-11-28):** OnMeeting — tijoriy bo'lmagan o'quv va portfolio loyihasi, Attendee esa o'z ehtiyojimiz uchun o'zgartirilmagan holda o'zimiz joylashtiramiz. ELv2'ning uchta cheklovi (uchinchi tomonlar uchun hosted yoki managed xizmat bo'lmasligi, litsenziya kalitini aylanib o'tmaslik, bildirishnomalarni saqlash) qo'zg'almaydi. Har qanday tijoriy yoki ommaviy hosted taklifdan oldin qayta ko'rib chiqish kerak. Bu huquqiy maslahat emas. | NFR-PORT-001, NFR-TEST-001, NFR-TEST-002 | Integratsiyani tekshirish va joylashtirishni rejalashtirish | Provayder bilan qabul va relizni baholash | Haqiqiy provayder bilan ishga tushirishdan oldin, sozlash reliz paytida ko'rib chiqiladi |
| DEC-014 | **Yopilgan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** Email olib tashlangan. **Provayder hal qilindi (2026-11-28): SMTP.** Server, yuboruvchi manzili va kalitlar muhit konfiguratsiyasida saqlanadi; testlar mock SMTP yuboruvchidan foydalanadi. Qolgani: yuboruvchi domeni, qabul qiluvchilar siyosati (ichki va tashqi) va recap emaillar uchun fayl biriktirish siyosati. | FR-OUT-004, NFR-PRIV-006 | Natijalarni yetkazish dizayni (ADR-0009) | Haqiqiy email yuborish | Birinchi haqiqiy recap yuborilishidan oldin |
| DEC-015 | **Tasdiqlangan (2026-12-01, [ADR-0012](../adr/0012-company-ai-server-provider.md)): TTS modeli `omnivoice`, ovoz `default`.** **Provayder hal qilindi (2026-11-28): kompaniyaning o'zi joylashtirgan AI serveri, ichki endpoint va berilgan API kalit orqali.** Ma'lumotlar kompaniya infratuzilmasi ichida qoladi. Endpoint URL va kalit faqat muhit konfiguratsiyasida saqlanadi va hech qachon commit qilinmaydi. **Talab qilinadigan tillar (2026-11-28): o'zbek, rus va ingliz.** Kompaniya serveri uchalasini ham qo'llab-quvvatlaydi (dasturchi tasdiqlagan, 2026-11-28). Qolgani: ovozni tanlash, har bir til bo'yicha sifatni o'lchash (`NFR-AIQ-011`) va xulosaning maksimal uzunligini belgilash. | FR-OUT-002, NFR-AIQ-011 | Nutq provayderini baholash (ADR-0008) | Xulosa audiosini qabul qilish | TTS benchmark'idan keyin |
| DEC-016 | **Yopilgan (2026-11-28): jonli ovozli Q&A dasturchi tomonidan hozirgi doiradan olib tashlandi.** Oldingi izoh: keyinga qoldirilgan, mentor roziligi keyinroq so'raladi. `FR-AST-007` (javoblarni ovozda o'qib berish) §2.4 ning TTS qismini tiklaydi. Asl matn: jonli ovozli Q&A'ni keyinga qoldirish uchun mentorning yozma roziligini olish (original-task §2.4, §6, §8.6 dan og'ish). Rozilik berilmasa, uni P0 sifatida qayta rejalashtirish. | FR-AST-001, FR-AST-002, NFR-AIQ-009, NFR-PERF-002 | Mentor bilan doirani ko'rib chiqish | Yakuniy topshiriqni qabul qilish | Phase A demo rejasi muzlatilishidan oldin |

## 10. Talablar bosqichidan chiqish mezonlari

> **Holat (2026-12-01).** Talablar va arxitektura bosqichlari yopilgan. Dasturchi 2026-11-30 da kod yozishga ruxsat berdi, hozir implementatsiya bosqichi. Quyidagi mezonlar tarixiy yozuv sifatida saqlangan.

- Dasturchi mahsulot g'oyasi, rollar, funksional va nofunksional spetsifikatsiyalar, oqimlar va chekka holatlar hamda ustuvorliklar xaritasini ko'rib chiqadi. Har qanday o'zgarish implementatsiyadan oldin yoziladi.
- To'liq asl topshiriq va zarur old shartlar, mentor roziligi bilan yozilgan og'ishlardan tashqari (DEC-016), P0 sifatida qabul qilinadi. Phase B Phase A ko'rib chiqilgandan keyin hal qilinadi. P3 ixtiyoriy bo'lib qoladi.
- Ustuvorlikdagi noaniqliklar hal qilinadi yoki nomlangan kelajakdagi vazifaga biriktiriladi. Xususan: topshiriqdagi FastAPI va LangGraph'ni qanday tushunish, majburiy mustaqil matnli va ovozli Q&A va qo'shimcha joriy vazifa hisobotlari o'rtasidagi farq hamda ruxsat berilgan mock yuborish va P1 vazifa tizimi integratsiyasi o'rtasidagi farq tasdiqlanadi.
- ID'larning to'liq qamrovi, bog'liqliklar va qabul uchun mas'ullik tekshiriladi. Vaqtinchalik sifat maqsadlari, siyosat qarorlari va hali kerak bo'lgan provayder dalillari har biri uchun bosqich bilan aniqlanadi.
- Talablar va muammoni o'rganish bosqichini yopib, texnik tadqiqotga o'tish uchun dasturchining aniq roziligi olinadi. Tadqiqot arxitektura tasdig'idan oldin provayder va amalga oshirish savollarini hal qilishi mumkin. Ilova implementatsiyasi ko'rib chiqilgan va tasdiqlangan talablar va arxitektura bilan cheklangan bo'lib qoladi.

Joriy holat — ko'rib chiqish uchun taklif. Bu hujjat yetkazish rejasi va buning uchun kerakli dalillarni yozib boradi.
