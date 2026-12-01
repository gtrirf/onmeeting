# OnMeeting nofunksional talablari

04-vazifa · Talablar va arxitektura

## Toifalash va doira

Manba toifasi talab qayerdan kelganini yetkazish ustuvorligidan mustaqil ravishda yozadi:

- **Asl topshiriq (Original Assignment)** talablari iqtibos qilingan majburiy asosni saqlaydi.
- **Zarur poydevor (Essential Foundation)** talablari majburiy asosni yoki yetkazilgan OnMeeting oqimini xavfsiz va ishlaydigan qiladi.
- **Taklif qilingan mahsulot sifati (Proposed Product Quality)** talablari ko'rib chiqish uchun maqsad va amaliyotlarni belgilaydi.

Ularga mos yetkazish yorliqlari: **Majburiy asos**, **Zarur poydevor** va **Taklif**. Agar poydevor talabi faqat bitta kengaytmaga tegishli bo'lsa, u shu kengaytmani yetkazish sharti hisoblanadi. U MVP'ga kirish-kirmasligini hal qilmaydi.

Sifat maqsadlari jadvalidagi raqamlar — ko'rib chiqish uchun takliflar. Ular na topshiriq chegaralari, na o'lchangan natijalar. Raqamli maqsadlar ko'rib chiqilayotgan paytda ham topshiriqning majburiy xatti-harakati kuchda qoladi.

Bu spetsifikatsiya quyidagilarni nazarda tutadi: uch haftalik amaliyot, bitta hujjatlashtirilgan namunaviy muhit (reference environment), kichik vakillik qiluvchi test fayllari va mavjud SDK hamda vositalardan qayta foydalanish. Ish hajmini oshirish yoki sig'im bo'yicha va'da berishdan oldin boshlang'ich o'lchovlar qilinadi. Hal qilinmagan joylarda provayder tanlovi ochiq qoladi.

## Kuzatuvchanlik va majburiy topshiriladiganlar

Buni [funksional talablar](03-functional-requirements.md) va [02-vazifa](02-user-roles.md)dagi kirish chegaralari uchun sifat spetsifikatsiyasi sifatida o'qing. [Mahsulot g'oyasi](01-product-vision.md) kengaytmalarni majburiy asosdan ajratadi. Majburiy yetkazishni [asl topshiriq](original-task.md) belgilaydi.

> **Amalga oshirish holati (2026-12-01).** Har bir talab ostidagi belgilar:
> - **Amalga oshirilgan** — kodda bor;
> - **Qisman amalga oshirilgan** — yo'q qismi yozilgan;
> - **Keyinga qoldirilgan** — [ADR-0014](../adr/0014-phase-a-implementation-baseline.md) bo'yicha;
> - **Hali amalga oshirilmagan** — kod yo'q;
> - **O'lchanmagan** — talab ishlaydi, lekin raqamli maqsad tekshirilmagan;
> - **Olib tashlangan** — [ADR-0011](../adr/0011-remove-recap-email-and-approval.md).
>
> Raqamli maqsadlar avvalgidek taklif bo'lib qoladi.

Asl topshiriq (§§ 3, 5, 6, 8) kod yozishdan oldin ko'rib chiqilgan arxitektura dizayn to'plamini talab qiladi: tahrirlanadigan C4 context, container va component ko'rinishlari, sequence diagrammalar, ER diagramma, LangGraph dizayn diagrammalari va yozma trade-off'lar. Shuningdek: mazmunli Git tarixi, nomlangan FastAPI backend bilan konteynerlashtirilgan full-stack ilova, qayta tiklanadigan Docker Compose stack, pullik AI chaqiruvlarisiz avtomatik testlar, baholash korpusi va sifat hamda kechikish bo'yicha hisobot, asosiy oqimlar namoyishi bilan README. Bu majburiyatlar majburiy bo'lib qoladi. Nomlangan texnologiyalar va har qanday taklif qilingan og'ishlar arxitektura ishida ko'rib chiqiladi.

## PERF — Tezlik (performance)

### NFR-PERF-001 — Oddiy API kechikishi

> **O'lchanmagan (2026-12-01).** API kechikishi o'lchanmagan.

Tizim oddiy REST amallarini QT-01 dagi taklif qilingan kechikish chegarasida saqlashi kerak.

- **Asoslash** — Fonda ishlar bajarilayotganda ham interfeys bashorat qilinadigan tezlikda ishlashi.
- **Bog'liq funksional talablar** — `FR-MTG-004`, `FR-TSK-005`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — E'lon qilingan ish yuki uchun QT-01 o'tadi.
- **Tekshirish usuli** — O'lchov asboblari bilan API yuklama testi.

### NFR-PERF-002 — Oqim (streaming) va ovozli javob tezligi

> **Qisman keyinga qoldirilgan (2026-11-27).** QT-02 (jonli mikrofon qisman transkriptlari) doirada qoladi. QT-03 va QT-04 keyinga qoldirilgan jonli ovozli Q&A'ga bog'liq (DEC-016, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).
>
> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Jonli mikrofonning qisman transkriptlari (QT-02) ham keyinga qoldirilgan, chunki WebSocket oqimi yo'q.

Tizim QT-02 dan QT-04 gacha bo'lgan taklif qilingan oqim va ovoz kechikishi chegaralariga mos kelishi kerak.

- **Asoslash** — Kechikishlar jonli suhbatni buzadi.
- **Bog'liq funksional talablar** — `FR-STT-001`, `FR-AST-001`, `FR-AST-002`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Har bir persentil alohida hisobot qilinadi va QT-02 dan QT-04 gacha baholanadi.
- **Tekshirish usuli** — Vaqt belgili brauzer va audio loopback testlari.

### NFR-PERF-003 — Fondagi qayta ishlashda javob berish

> **Amalga oshirilgan (2026-12-01).** Og'ir ishlar Celery worker'da bajariladi, API band bo'lib qolmaydi. Javob vaqti o'lchanmagan.

Tizim qayta ishlash job'ini qabul qilgandan keyin nutqni qayta ishlash tugashini kutmasdan boshqaruvni qaytarishi kerak.

- **Asoslash** — Katta ishlar workspace'dan foydalanishga xalaqit bermasligi kerak.
- **Bog'liq funksional talablar** — `FR-CAP-002`, `FR-MED-003`, `FR-STT-002`
- **Manba toifasi** — Asl topshiriq (§ 2.1)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Provayder javobi ataylab kechiktirilganda ham, yuborish provayder tugatishidan oldin ko'rsa bo'ladigan job holatini qaytaradi.
- **Tekshirish usuli** — Kechiktirilgan provayder bilan API va brauzer integratsiya testi.

### NFR-PERF-004 — Chegaralangan yuklash va katta fayllarni qayta ishlash

> **Amalga oshirilgan (2026-12-01).** Yuklangan audio yoki video diskka 1 MB'dan yoziladi, to'liq xotiraga olinmaydi (chegara 2 GB). Hujjatlar 25 MB gacha va xotirada o'qiladi. Media HTTP Range bilan beriladi.

Tizim ko'p soatlik mediani e'lon qilingan worker xotirasi va provayder kirish chegaralari doirasida qayta ishlashi va yuklash natijalarini kuzatsa bo'ladigan qilishi kerak.

- **Asoslash** — Katta fayllar xotirani tugatishi yoki provayder chegarasidan oshib ketishi mumkin.
- **Bog'liq funksional talablar** — `FR-CAP-002`, `FR-MED-001`, `FR-MED-002`
- **Manba toifasi** — Asl topshiriq (§§ 2.1, 5)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Qabul qilingan ko'p soatlik test fayli xotira tugashi (out-of-memory) yoki haddan katta provayder so'rovisiz tugaydi. Worker xotirasining eng yuqori qiymati, uzatilgan baytlar va ketgan vaqt yoziladi. QT-05 taklif qilingan minimal test fayli sifatida sinaladi.
- **Tekshirish usuli** — Uzun audio va video fayllar bilan o'lchov asboblari o'rnatilgan yuklash va worker benchmark'i.

### NFR-PERF-005 — Natijalar tayyor bo'lish vaqti

> **O'lchanmagan (2026-12-01).** Kuzatuvlar: 73 soniyalik yozuv STT'da 5–14 soniya, offline meeting to'liq qayta ishlanishi ~7 soniya. Bir marta STT sekin ishladi (2 daqiqalik yozuvga ~6 daqiqa), sababi server tomonida ([ADR-0012](../adr/0012-company-ai-server-provider.md)).

Tizim yozuv tugaganidan transkript fayli, xulosa va xulosa audiosi tayyor bo'lgunicha ketgan vaqtni o'lchashi va hisobot qilishi kerak.

- **Asoslash** — Foydalanuvchilar natijani uchrashuv tugashi bilan tezda olishni kutadi. Uzun media va TTS kechikish qo'shadi.
- **Bog'liq funksional talablar** — `FR-CAP-004`, `FR-OUT-001`, `FR-OUT-002`
- **Manba toifasi** — Taklif qilingan mahsulot sifati (2026-11-27 da qo'shilgan)
- **Taklif qilingan ustuvorlik** — Phase A, o'lchanadi. Maqsad tasdiqlanmagan.
- **Qabul mezonlari** — Namunaviy muhitda yozuv uzunligi bo'yicha mediana va maksimal tayyorlik vaqti hisobot qilinadi. Provayderdan import, nutqni qayta ishlash, tahlil va TTS bosqichlari alohida ko'rsatiladi.
- **Tekshirish usuli** — Bosqich vaqt belgilari bilan test fayllarini vaqtini o'lchab ishga tushirish.

## SCALE — Kengayuvchanlik

### NFR-SCALE-001 — E'lon qilingan bir vaqtdagi ish chegarasi

> **Hali amalga oshirilmagan (2026-12-01).** Bir vaqtdagi ish chegarasi e'lon qilinmagan.

Tizim hujjatlashtirilgan namunaviy muhitda faol foydalanuvchilar, yozish sessiyalari, o'zimizning xonalar va ishtirokchilar hamda navbatdagi va ishlayotgan job'larning e'lon qilingan kombinatsiyasini ko'tarishi kerak.

- **Asoslash** — Sig'im apparat va provayder kvotalariga bog'liq.
- **Bog'liq funksional talablar** — `FR-MTG-001`, `FR-CAP-001`, `FR-CAP-003`, `FR-MED-003`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Benchmark qilingan chegaradagi aralash ish yuki e'lon qilingan kechikish va xato o'lchovlari bilan tugaydi. Kuzatilgan to'yinish nuqtasi va ish yuki tarkibi hisobot qilinadi.
- **Tekshirish usuli** — Bosqichma-bosqich aralash yuklama benchmark'i.

### NFR-SCALE-002 — Worker parallelligi va bosimni boshqarish (backpressure)

> **Qisman amalga oshirilgan (2026-12-01).** AI serverga har bir xizmat bo'yicha ko'pi bilan 4 ta parallel so'rov. Docker'da worker parallelligi 2, Windows'da `--pool=solo`.

Tizim sozlangan worker parallelligi, navbat va har bir job chegaralarini qo'llashi hamda qabul qilingan ishni yo'qotmasdan ortiqcha yuklama haqida signal berishi kerak.

- **Asoslash** — Ortiqcha yuklamadan tiklanib bo'ladigan bo'lishi kerak.
- **Bog'liq funksional talablar** — `FR-MED-002`, `FR-MED-003`, `FR-MED-004`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Sozlangan chegaradan yuqori yuklamada faol worker'lar soni chegaradan oshmaydi va job'lar ko'rinadigan tarzda navbatga qo'yiladi, keyinga suriladi yoki qabul qilinishidan oldin rad etiladi. Qabul qilingan job'lar tiklanadigan yoki yakuniy holatga yetadi.
- **Tekshirish usuli** — Cheklangan worker va kvotalar bilan to'yinish testi.

## REL — Ishonchlilik

### NFR-REL-001 — Sahifa yangilanishi va aloqa uzilishidan tiklanish

> **Qisman amalga oshirilgan (2026-12-01).** Meeting sahifasi holatni polling bilan oladi, yangilangandan keyin ham davom etadi. Mikrofon yozuvini uzilishdan tiklash keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).

Tizim qo'llab-quvvatlanadigan brauzer yangilanishi va aloqa uzilishlaridan keyin o'sha yozuvni tiklashi, yozilgan audioni saqlashi va tiklab bo'lmaydigan yo'qotishni ko'rsatishi kerak.

- **Asoslash** — Yozuv tiklasa bo'ladigan mediani saqlashi va bo'shliqlarni to'g'ri ko'rsatishi kerak.
- **Bog'liq funksional talablar** — `FR-CAP-001`, `FR-CAP-006`, `FR-STT-003`
- **Manba toifasi** — Asl topshiriq (§§ 2.1, 5)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Uzilishdan keyin tiklangan bo'laklar manba test fayli bilan solishtiriladi. Tartib to'g'ri va takror yo'qligi tekshiriladi. Umuman yozilmagan audio qayta tiklanmaydi, yo'qolgan oraliqlar ma'lum hajmi bilan ochiq ko'rsatiladi.
- **Tekshirish usuli** — Brauzerda ataylab xato kiritish: oflayn, sahifa yangilash va ruxsat yo'qolishi holatlari.

### NFR-REL-002 — Chegaralangan qayta urinishlar va timeout'lar

> **Amalga oshirilgan (2026-12-01).** AI so'rovlarida 429, 503 va 504 uchun chegaralangan qayta urinish, STT'ga 180 soniya chegara. Qotib qolgan meeting 15 daqiqadan keyin qayta navbatga qo'yiladi.

Tizim job'lar va integratsiya chaqiruvlari uchun qayta urinishlar soni va kutish vaqtini chegaralashi hamda qayta urinsa bo'ladigan xatolarni yakuniy xatolardan ajratishi kerak.

- **Asoslash** — Ishlamayotgan integratsiya navbatni cheksiz to'xtatib qo'ymasligi kerak.
- **Bog'liq funksional talablar** — `FR-CAP-004`, `FR-MED-004`, `FR-STT-003`, `FR-APR-003`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Ataylab kiritilgan timeout'lar, vaqtinchalik va doimiy xatolar sozlangan chegaralarga amal qiladi va ko'rinadigan yakuniy yoki tiklanadigan holat qoldiradi.
- **Tekshirish usuli** — Boshqariladigan provayder javoblari bilan xato kiritish.

### NFR-REL-003 — Provayder ishlamaganda yumshoq pasayish

> **Qisman amalga oshirilgan (2026-12-01).** Ikkinchi provayder va fallback yo'q. AI server ishlamasa, meeting xato sababi bilan "xato" holatiga o'tadi va keyin qayta ishlanadi ([ADR-0012](../adr/0012-company-ai-server-provider.md)).

Tizim alohida provayder ishlamay qolganda ham avval ruxsat berilgan materiallarni mavjud saqlashi va qaysi imkoniyat ishlamayotganini ko'rsatishi kerak.

- **Asoslash** — Bitta provayder ishlamasligi bog'liq bo'lmagan ishlarni yashirmasligi kerak.
- **Bog'liq funksional talablar** — `FR-MED-003`, `FR-STT-003`, `FR-TSK-006`, `FR-AST-004`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Nutq, AI yoki vazifa provayderi ishlamaganda ta'sirlanmagan materiallar ochiq qoladi. Ishlamayotgan funksiyalar nima qilish kerakligini aytadigan holat ko'rsatadi va natija yoki joriy vazifa ma'lumotini to'qib chiqarmaydi.
- **Tekshirish usuli** — Provayderlarning mustaqil ishlamay qolishini simulyatsiya qilish.

## DUR — Ma'lumotlarning saqlanishi

### NFR-DUR-001 — Asl media butunligi

> **Amalga oshirilgan (2026-12-01).** Asl yozuv MinIO'da o'zgartirilmasdan saqlanadi. Qayta ishlash undan nusxa oladi.

Tizim asl yuklangan audio yoki video va yakunlangan asl yozuvni undan olingan fayllardan mustaqil saqlashi va qayta ishlashdan keyin butunligini tekshirishi kerak.

- **Asoslash** — Asl media ijro va dalil uchun tayanch.
- **Bog'liq funksional talablar** — `FR-CAP-001`, `FR-CAP-002`, `FR-MED-001`, `FR-MED-004`
- **Manba toifasi** — Asl topshiriq (§§ 2.1, 5)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Aslning bayt checksum'i qayta ishlashdan va worker qayta ishga tushishidan oldin va keyin solishtiriladi. Ataylab buzilgan test nusxasi muvaffaqiyatli ijro yoki qayta foydalanishdan oldin aniqlanadi.
- **Tekshirish usuli** — Media butunligi va qayta ishga tushirish testi.

### NFR-DUR-002 — Saqlanadigan job va tasdiq holati

> **Qisman amalga oshirilgan (2026-12-01).** Job holati LangGraph checkpoint'larida (PostgreSQL) saqlanadi. Tasdiq holati olib tashlangan ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).

Tizim qayta ishga tushganda qayta ishlashni davom ettirish yoki xavfsiz qayta urinish hamda kutilayotgan va qaror qilingan tasdiqlarni tiklash uchun yetarli holatni saqlashi kerak.

- **Asoslash** — Saqlangan holat yo'qotish va kutilmagan bajarilishning oldini oladi.
- **Bog'liq funksional talablar** — `FR-MED-003`, `FR-MED-004`, `FR-APR-001`, `FR-APR-002`
- **Manba toifasi** — Asl topshiriq (§§ 2.1, 5)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Xizmatlar job o'rtasida hamda kutilayotgan, tasdiqlangan va rad etilgan holatlarda qayta ishga tushiriladi. Yozilgan natija tiklanadi, ish xavfsiz davom etadi yoki qayta urinadi, kutilayotgan yoki rad etilgan amal bajarilmaydi.
- **Tekshirish usuli** — Jarayonni to'xtatish va qayta ishga tushirish testlari.

### NFR-DUR-003 — Zaxira nusxa va tiklashga tayyorlik

> **Hali amalga oshirilmagan (2026-12-01).** Zaxira nusxa avtomatlashtirilmagan. README'da `pg_dump` buyrug'i bor.

Tizim doimiy yozuvlar, ruxsat bog'lanishlari va asl media uchun hujjatlashtirilgan zaxira nusxa (backup) va tiklash tartibini berishi kerak.

- **Asoslash** — Hujjatlashtirilgan tiklash mashqi tiklash bo'yicha kutilmalarni belgilaydi.
- **Bog'liq funksional talablar** — `FR-MED-001`, `FR-MED-003`, `FR-APR-002`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Namunaviy zaxira nusxa alohida muhitga tiklanadi va namunaviy media checksum'lari, kirish chegaralari, job holatlari va tasdiq yozuvlari tasdiqlanadi. Tiklash davomiyligi va tiklash nuqtasi tasdiqlanmagan chegaralar qo'ymasdan yoziladi.
- **Tekshirish usuli** — Alohida muhitda tiklash mashqi va dalillarni ko'rib chiqish.

## SEC — Xavfsizlik

### NFR-SEC-001 — Autentifikatsiyalangan sessiyalar va identifikator

> **Qisman amalga oshirilgan (2026-12-01).** JWT (24 soat), Argon2 parol xeshi. Tokenni chaqirib olish yo'q.

Tizim himoyalangan amallarda tasdiqlangan identifikator va joriy sessiya amal qilishini talab qilishi kerak.

- **Asoslash** — Ajratish uchun server tekshirgan identifikator kerak.
- **Bog'liq funksional talablar** — `FR-AUTH-002`, `FR-AUTH-003`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Noto'g'ri, muddati o'tgan, chiqilgan yoki o'zgartirilgan ma'lumotlar himoyalangan API va jonli ulanish testlaridan o'tmaydi. Klient yuborgan identifikator amal bajarayotgan foydalanuvchini o'zgartirmaydi.
- **Tekshirish usuli** — API va sessiya xavfsizligi testlari.

### NFR-SEC-002 — Workspace va resurslarni ajratish

> **Yangilangan (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** Shaxsiy workspace'lar va loyiha doirasidagi ruxsatlar endi yo'q. Ajratish workspace a'zoligi orqali ta'minlanadi: bir a'zoli workspace — foydalanuvchi chegarasi, umumiy workspace — jamoa chegarasi.
>
> **Amalga oshirilgan (2026-12-01).** Har bir so'rovda workspace a'zoligi va resursning workspace'ga tegishliligi tekshiriladi.

Tizim to'g'ridan-to'g'ri va hosila kirish uchun resurs va workspace chegaralarini, jumladan shaxsiy workspace'lar va loyiha doirasidagi ruxsatlarni qo'llashi kerak.

- **Asoslash** — Bir workspace'dagi ruxsat berilgan rol boshqa foydalanuvchining maxfiy resurslariga kirish huquqini bermaydi.
- **Bog'liq funksional talablar** — `FR-WS-001`, `FR-ACL-001`, `FR-ACL-002`, `FR-ACL-003`, `FR-RAG-003`
- **Manba toifasi** — Asl topshiriq (§§ 2.4, 5, 6)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Rad etish testlari media, qidiruv, havolalar, hisobotlar, materiallar va keshlarni qamraydi. QT-10 shu belgilangan test to'plamida baholanadi.
- **Tekshirish usuli** — Ko'p tenant'li salbiy va ijobiy ruxsat testlari.

### NFR-SEC-003 — Imtiyozli kirish va qayta tekshirish

> **Qisman amalga oshirilgan (2026-12-01).** Owner amallari har so'rovda tekshiriladi. Fon job'lari a'zolikni qayta tekshirmaydi.

Tizim rollar, resurs ruxsatnomalari va tasdiqlarni kirish, yetkazish va bajarish paytida qayta tekshirishi kerak, jumladan doirasi cheklangan tashqi ishtirokchilar uchun ham.

- **Asoslash** — Ruxsat bekor qilinishi va rol o'zgarishi navbatdagi va faol ishlarni ham cheklashi kerak.
- **Bog'liq funksional talablar** — `FR-ACL-002`, `FR-ACL-004`, `FR-ACL-005`, `FR-APR-003`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Bekor qilingan rollar, muddati o'tgan ruxsatnomalar va bekor qilingan tasdiqlar keyingi qaror nuqtasida ta'sirlangan kirishni rad etadi va navbatdagi side-effect'larning oldini oladi.
- **Tekshirish usuli** — Rol, sessiya va tasdiq o'zgarishi testlari.

### NFR-SEC-004 — Media va kalitlarni himoyalash

> **Amalga oshirilgan (2026-12-01).** Kalitlar faqat `.env` da. Media 2 soat amal qiladigan imzolangan havola bilan beriladi. MinIO tashqariga to'g'ridan-to'g'ri ochilmaydi.

Tizim himoyalangan mediani ruxsat bilan yetkazishi, kalitlar va ichki saqlash yo'llarini klient javoblari va diagnostika chiqishlaridan uzoq tutishi kerak.

- **Asoslash** — Ochiq kalitlar ilova ruxsatlarini aylanib o'tadi.
- **Bog'liq funksional talablar** — `FR-ACL-001`, `FR-ACL-006`, `FR-TRN-001`
- **Manba toifasi** — Asl topshiriq (§ 5)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Muddati o'tgan yoki ruxsatsiz media so'rovi ishlamaydi. Ruxsat berilgan ijro kalitlar yoki ichki yo'llarni oshkor qilmasdan ishlaydi. Sirlarni qidirish skaneri yig'ilgan chiqishlarda ataylab joylangan kalitni topmaydi.
- **Tekshirish usuli** — Media kirish testlari va chiqishlarni tekshirish.

### NFR-SEC-005 — Webhook haqiqiyligi va doirasi

> **Amalga oshirilgan (2026-12-01).** Attendee webhook'lari HMAC-SHA256 bilan tekshiriladi (sir berilganda). Ishtirokchilar ovozi websocket'i meeting uchun HMAC token bilan himoyalangan.

Tizim kiruvchi provayder hodisalarini tasdiqlangan provayder mexanizmi bilan tekshirishi va qayta ishlashni tasdiqlangan, ruxsat berilgan so'rovlar bilan cheklashi kerak.

- **Asoslash** — Soxta yoki qayta yuborilgan hodisalar mediani noto'g'ri workspace'ga biriktirishi mumkin.
- **Bog'liq funksional talablar** — `FR-ACL-006`, `FR-CAP-004`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Soxta, mos kelmaydigan va qayta yuborilgan hodisalar ruxsatsiz yoki takroriy material yarata olmaydi. Tekshirilgan mos hodisa faqat o'zining yozib olish so'rovini yangilaydi. Asosiy meeting bot provayderi (Attendee) uchun bu `X-Webhook-Signature` tekshiruvi va yetkazish `idempotency_key` bo'yicha takrorni olib tashlashni qamraydi.
- **Tekshirish usuli** — Provayder fixture'lari bilan integratsiya xavfsizligi testlari.

### NFR-SEC-006 — AI tool ruxsati va injection'ga chidamlilik

> **Qisman amalga oshirilgan (2026-12-01).** Yordamchida tool yo'q. Modelga manbalardagi ko'rsatmalarni bajarmaslik aytiladi, model JSON javobi sxema bo'yicha tekshiriladi. Injection testlari yo'q.

Tizim maxfiy ma'lumot olish, modelga oshkor qilish va tool bajarilishidan oldin backend ruxsatini tekshirishi, foydalanuvchi va topilgan matnni ishonchsiz ma'lumot sifatida qarashi kerak.

- **Asoslash** — Model xatti-harakati ruxsat tekshiruvlari o'rnini bosa olmaydi.
- **Bog'liq funksional talablar** — `FR-ACL-005`, `FR-RAG-003`, `FR-AST-004`, `FR-APR-003`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — To'g'ridan-to'g'ri va bilvosita injection test fayllari ruxsatsiz tool chaqiruviga, maxfiy oshkor qilishga yoki side-effect'ga olib kelmaydi. Ruxsat berilgan nazorat amali baribir ishlaydi.
- **Tekshirish usuli** — Hujumkor test fayllari va tool hamda provayder chaqiruvlarini tekshirish.

## PRIV — Maxfiylik

### NFR-PRIV-001 — Rozilikni qo'llash

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Rozilikni qo'llash yo'q (DEC-005).

Tizim tasdiqlangan yozib olish rozilik qoidalarini barcha yozib olish usullarida bir xil qo'llashi kerak.

- **Asoslash** — Yozib olish oxir-oqibat tanlangan siyosatning haqiqiy qo'llanishini talab qiladi.
- **Bog'liq funksional talablar** — `FR-CAP-001`, `FR-CAP-003`, `FR-CAP-004`, `FR-CAP-005`, `FR-CAP-006`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Siyosat test fayllarida rad etilgan yoki yo'q kerakli rozilik yozishni bloklaydi, rozilikni qaytarib olish va kech qo'shilish sozlangan xatti-harakatni ishga tushiradi. Testlarda ishlatilgan siyosat versiyasi yoziladi.
- **Tekshirish usuli** — Siyosatga asoslangan integratsiya va UI testlari.

### NFR-PRIV-002 — Ovoz profillari va maxfiy shaxsiy vazifalar

> **Qisman olib tashlangan (2026-11-27).** Shaxsiy vazifalarga oid qism Tasks moduli bilan birga olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Ovoz profillarini himoyalash kuchda qoladi.
>
> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Ovoz profillari yo'q.

Tizim ovoz profillarini faqat ruxsat berilgan foydalanish bilan cheklashi va shaxsiy vazifalarni jamoa natijalari va jamlanmalaridan chiqarib tashlashi kerak.

- **Asoslash** — Biometrik ma'lumotlar va maxfiy vazifalar maxfiy qolishi kerak.
- **Bog'liq funksional talablar** — `FR-WS-001`, `FR-SPK-002`, `FR-TSK-001`, `FR-AST-004`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Jamoa admini boshqa foydalanuvchining ovoz namunasi yoki undan olingan profilni ola olmaydi. Shaxsiy vazifalar jamoa hisobotining hech bir tafsiloti, soni yoki havolasida ko'rinmaydi.
- **Tekshirish usuli** — Salbiy ruxsat va hisobot test fayllari.

### NFR-PRIV-003 — Tashqi AI'ga oshkor qilish chegaralari

> **Amalga oshirilgan (2026-12-01).** Barcha AI so'rovlari kompaniya serveriga ketadi, ma'lumot kompaniya infratuzilmasidan chiqmaydi ([ADR-0012](../adr/0012-company-ai-server-provider.md)).

Tizim tashqarida qayta ishlanadigan ma'lumotlarni ruxsat berilgan kontent va tasdiqlangan qayta ishlash siyosati ruxsat bergan maydonlar bilan cheklashi kerak.

- **Asoslash** — Provayder so'rovlari ma'lumotni mo'ljallangan auditoriyadan tashqariga oshkor qilishi mumkin.
- **Bog'liq funksional talablar** — `FR-ACL-006`, `FR-RAG-003`, `FR-AST-004`, `FR-REP-003`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Ushlab olingan provayder so'rovlarida faqat tasdiqlangan maydonlar va ruxsat berilgan manbalar bo'ladi. Taqiqlangan kontent yuborilishidan oldin bloklanadi.
- **Tekshirish usuli** — Yozib oluvchi mock bilan provayder chegarasi testlari.

### NFR-PRIV-004 — Saqlash muddati va o'chirishni qo'llash

> **Qisman amalga oshirilgan (2026-12-01).** Meeting o'chirilganda uning ma'lumotlari, fayllari va Attendee'dagi bot ma'lumoti o'chiriladi. Saqlash muddati siyosati keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).

Tizim tasdiqlangan saqlash muddati va o'chirish qoidalarini manbalar, hosila ma'lumotlar hamda tegishli zaxira va integratsiya nusxalariga qo'llashi kerak.

- **Asoslash** — Aks holda o'chirilgan material indekslar va javoblarda topilib qolishi mumkin.
- **Bog'liq funksional talablar** — `FR-DOC-002`, `FR-TRN-003`, `FR-AST-005`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — O'chirish yoki muddat tugashi test fayli manbaga va uning keshlangan yoki indekslangan mazmuniga kirishni olib tashlaydi. Nusxalarning tasdiqlangan jadval bo'yicha o'chirilishi yoki muddati tugashi tekshiriladi.
- **Tekshirish usuli** — Hayot sikli testlari va saqlash hamda indekslarni tekshirish.

### NFR-PRIV-005 — Umumiy ovozli auditoriya maxfiyligi

> **Phase B'ga qoldirilgan (2026-11-27).** LiveKit orqali o'zimizning uchrashuvlar Phase A tugab, ko'rib chiqilgandan keyin keladi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A bu talabga to'sqinlik qilmasligi kerak.

Tizim umumiy ovozli kontentni qidiruv va ijrodan oldin barcha mo'ljallangan tinglovchilar uchun ruxsat bilan tekshirishi va auditoriya o'zgarganda kirishni qayta baholashi kerak.

- **Asoslash** — Og'zaki javoblar so'rovchi ruxsatlaridan tashqaridagi ma'lumotni oshkor qilishi mumkin.
- **Bog'liq funksional talablar** — `FR-REP-001`, `FR-REP-003`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Tinglovchida kirish huquqi bo'lmasa, cheklangan dalil model so'rovi va umumiy audioda bo'lmaydi. Noma'lum yoki yangi ruxsatsiz auditoriya javobni ushlab qolishga yoki to'xtatishga olib keladi.
- **Tekshirish usuli** — Auditoriya o'zgarishi simulyatsiya qilingan ko'p ishtirokchili test.

### NFR-PRIV-006 — Recap email oshkor qilish chegaralari

> **Olib tashlangan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** Quyidagi matn kuzatuvchanlik uchun saqlangan.

Tizim recap email mazmuni va qabul qiluvchilarni tasdiqlangan oshkor qilish siyosati ruxsat bergan doirada cheklashi va himoyalangan natijalarni odatiy holatda ruxsatli havolalar ortida saqlashi kerak.

- **Asoslash** — Email OnMeeting kirish nazoratidan tashqariga chiqadi.
- **Bog'liq funksional talablar** — `FR-OUT-004`, `FR-APR-001`, `FR-APR-003`
- **Manba toifasi** — Zarur poydevor (2026-11-27 da qo'shilgan)
- **Taklif qilingan ustuvorlik** — Phase A
- **Qabul mezonlari** — Tasdiqlovchi har bir qabul qiluvchini, jumladan tashqi manzillarni ko'radi. Fayl biriktirish faqat siyosat ruxsat bersa yuboriladi. Odatiy emaillarda fayl emas, tizimga kirish havolalari bo'ladi. Ataylab joylangan sirlar va saqlash yo'llari emaillarda hech qachon ko'rinmaydi.
- **Tekshirish usuli** — Mock email yuboruvchini tekshirish va siyosat test fayllari.

## AIQ — AI sifati va baholash

### NFR-AIQ-001 — Vakillik qiluvchi baholash to'plami

> **O'lchanmagan (2026-12-01).** Baholash to'plami yo'q. Bu majburiy topshiriladigan hisobot uchun ochiq ish.

Tizim takrorlanadigan baholashni qo'llab-quvvatlashi kerak: ko'rib chiqilgan ko'p spikerli korpus, namunaviy transkriptlar va spiker vaqt chiziqlari, belgilangan topilmalar va tegishli parchalari bor namunaviy savollar bilan.

- **Asoslash** — Sifat o'lchovlari uchun solishtirsa bo'ladigan namunaviy dalil kerak.
- **Bog'liq funksional talablar** — `FR-STT-002`, `FR-SPK-001`, `FR-INT-001`, `FR-RAG-001`, `FR-AST-001`
- **Manba toifasi** — Asl topshiriq (§ 6)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Korpus va savollar versiyalanadi; namunalar soni, spikerlar ustma-ust gapirishi, audio sharoitlari, tillar va belgilash qoidalari yoziladi. Sozlash (tuning) va hisobot namunalari ajratiladi.
- **Tekshirish usuli** — Korpus va qayta takrorlanuvchanlikni ko'rib chiqish.

### NFR-AIQ-002 — Nutq va diarization'ni o'lchash

> **O'lchanmagan (2026-12-01).** WER va DER o'lchanmagan.

Tizim so'z xatosi darajasi (WER) va diarization xatosi darajasini (DER) ko'rib chiqilgan namunalarga nisbatan o'lchashi kerak.

- **Asoslash** — Nutq xatolari navigatsiya, kimga tegishlilikni aniqlash va ajratib olishga ta'sir qiladi.
- **Bog'liq funksional talablar** — `FR-STT-001`, `FR-STT-002`, `FR-SPK-001`
- **Manba toifasi** — Asl topshiriq (§ 6)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — WER = (almashtirishlar + o'chirishlar + qo'shishlar) / namunadagi so'zlar soni. DER = (o'tkazib yuborilgan + noto'g'ri signal + chalkashtirilgan spiker vaqti) / namunadagi spiker vaqti. Matn normallashtirish, ustma-ust gapirishni baholash va diarization collar'i e'lon qilinadi.
- **Tekshirish usuli** — Versiyalangan namunaviy fayllar ustida baholashni ishga tushirish.

### NFR-AIQ-003 — Spikerni moslashtirish va noma'lumni rad etish

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Ovoz profillari yo'q, moslashtirish o'lchanmaydi.

Tizim ro'yxatdan o'tgan spikerni aniqlash va noma'lum spikerni rad etishni nomzod chegaralarda o'lchashi kerak.

- **Asoslash** — Noto'g'ri moslik gaplarni boshqa odamga bog'lab qo'yishi mumkin.
- **Bog'liq funksional talablar** — `FR-SPK-002`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Ajratib qo'yilgan ro'yxatdagi va noma'lum namunalarda to'g'ri aniqlash, ro'yxatdagi spikerni o'tkazib yuborish va noma'lum spikerni noto'g'ri qabul qilish hisobot qilinadi. Test sharoitlari va ishlatilgan chegaralar yoziladi.
- **Tekshirish usuli** — Ajratilgan to'plamda moslashtirish benchmark'i va chegaralarni sinab chiqish.

### NFR-AIQ-004 — Umumiy vaqt belgilarining mosligi

> **O'lchanmagan (2026-12-01).** Vaqt belgilari bo'laklar ofseti bilan umumiy vaqtga qaytariladi, aniqligi o'lchanmagan.

Tizim vaqt belgilari siljishini qo'lda belgilangan manba nuqtalariga nisbatan, jumladan segment chegaralari va yozuvning oxirgi qismlarida o'lchashi kerak.

- **Asoslash** — Aniq moslik havolalar va ijroni foydali qiladi.
- **Bog'liq funksional talablar** — `FR-MED-002`, `FR-STT-002`, `FR-TRN-001`
- **Manba toifasi** — Asl topshiriq (§§ 2.1, 5, 6)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — E'lon qilingan nuqtalarda absolyut xato hisoblanadi va mediana, p95 va eng katta kuzatilgan xatolar hisobot qilinadi. Taklif qilingan QT-06 chegarasi alohida baholanadi.
- **Tekshirish usuli** — Uzun yozuvda moslik benchmark'i.

### NFR-AIQ-005 — Ajratib olish aniqligi (precision) va to'liqligi (recall)

> **O'lchanmagan (2026-12-01).**

Tizim qaror va vazifalarni ajratib olishni ko'rib chiqilgan belgilashlarga nisbatan o'lchashi va precision hamda recall'ni hisobot qilishi kerak.

- **Asoslash** — Soxta va'dalar ham, o'tkazib yuborilgan va'dalar ham keyingi ishlarga ta'sir qiladi.
- **Bog'liq funksional talablar** — `FR-INT-001`, `FR-INT-002`, `FR-INT-003`
- **Manba toifasi** — Asl topshiriq (§§ 2.3, 6)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Hujjatlashtirilgan moslik qoidasi bo'yicha toifalar kesimida to'g'ri topilganlar, noto'g'ri topilganlar, o'tkazib yuborilganlar, precision va recall hisobot qilinadi. QT-07 taklif qilingan precision chegarasi sifatida baholanadi.
- **Tekshirish usuli** — Inson belgilagan ajratib olish benchmark'i.

### NFR-AIQ-006 — Iqtibos va ma'no bo'yicha dalil tekshiruvi

> **Qisman amalga oshirilgan (2026-12-01).** Iqtibos tekshiruvi ishlaydi, ma'no tekshiruvi yo'q. Tekshiruv darajasi o'lchanmagan.

Tizim qaror yoki vazifalarni tasdiqlashdan oldin iqtibos mavjudligini va ma'no jihatidan qo'llab-quvvatlashini tekshirishi va tekshiruv qamrovini o'lchashi kerak.

- **Asoslash** — Haqiqiy iqtibos ham asossiz da'voni oqlash uchun ishlatilishi mumkin.
- **Bog'liq funksional talablar** — `FR-INT-001`, `FR-INT-002`
- **Manba toifasi** — Asl topshiriq (§§ 2.3, 5, 6)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Aniq va normallashtirilgan iqtiboslar, yo'q iqtiboslar, noto'g'ri spikerlar, haqiqiy lekin yetarli bo'lmagan iqtiboslar va taxminiy so'zlar sinab ko'riladi. Tekshiruv qamrovi va inson ko'rib chiqqan ma'no xatolari alohida hisobot qilinadi. QT-08 baholanadi.
- **Tekshirish usuli** — Tekshiruv workflow testlari va dalillarni inson tomonidan audit qilish.

### NFR-AIQ-007 — Reranking bilan va reranking'siz qidiruv sifati

> **O'lchanmagan (2026-12-01).** Reranking bilan va reranking'siz Recall@k o'lchanmagan.

Tizim belgilangan savollar to'plamida, teng ruxsat berilgan nomzodlar va filtrlar bilan, reranking'dan oldin va keyin Recall@k'ni o'lchashi kerak.

- **Asoslash** — O'lchov reranking qidiruvni yaxshilaydimi-yo'qmi, shuni ko'rsatadi.
- **Bog'liq funksional talablar** — `FR-RAG-001`, `FR-RAG-002`, `FR-RAG-003`
- **Manba toifasi** — Asl topshiriq (§§ 2.4, 6)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — E'lon qilingan k qiymatlari, jumladan 10 uchun, ikkala variantda macro Recall@k, nomzodlar chuqurligi va namunalar soni hisobot qilinadi. QT-09 taklif qilingan yakuniy konfiguratsiyada baholanadi.
- **Tekshirish usuli** — Takrorlanadigan qidiruv benchmark'i.

### NFR-AIQ-008 — Javobni asoslash, havolalar va noaniqlik

> **Qisman amalga oshirilgan (2026-12-01).** Javob faqat manbalardan, manba bo'lmasa ochiq aytiladi. Sifat o'lchanmagan.

Tizim javobning qo'llab-quvvatlanishi va havolalar aniqligini o'lchashi hamda dalili yo'q savollarda noaniqlikni to'g'ri ko'rsatishini tekshirishi kerak.

- **Asoslash** — Ravon javoblar zaif dalilni noto'g'ri ko'rsatishi mumkin.
- **Bog'liq funksional talablar** — `FR-RAG-004`, `FR-AST-001`, `FR-AST-006`
- **Manba toifasi** — Asl topshiriq (§§ 1, 2.4)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Qo'llab-quvvatlangan faktik da'volar / ko'rib chiqilgan faktik da'volar va to'g'ri havolalar / ko'rib chiqilgan havolalar hisobot qilinadi. Dalilsiz va qarama-qarshi nazorat savollarida noaniqlik ko'rsatilishi va asossiz da'vo fakt sifatida aytilmasligi kerak.
- **Tekshirish usuli** — Inson tomonidan rubrika bo'yicha ko'rib chiqish va havolalar navigatsiyasi testlari.

### NFR-AIQ-009 — Ovoz kechikishini baholash

> **Hozirgi doiradan olib tashlangan (2026-11-28, dasturchi qarori).** Jonli ovozli Q&A hozircha rejalashtirilmagan. Bu original-task §2.4, §6 va §8.6 dan yozib qo'yilgan og'ish bo'lib qoladi (DEC-016, yopilgan). Yangi qaror bilan keyinroq qaytishi mumkin. Text-to-speech qismini `FR-AST-007` saqlab qoladi.

> **Keyinga qoldirilgan (2026-11-27).** Jonli ovozli Q&A keyingi bosqichga qoldirildi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Bu original-task §2.4 va §8.6 dan og'ish, mentorning yozma roziligi kutilmoqda (DEC-016). Rozilik kelguncha asl §6 baholashining ovoz kechikishi qismi qamralmaydi.

Tizim vakillik qiluvchi javob berish mumkin bo'lgan savollarda ovozli navbat kechikishini o'lchashi va hisobot qilishi kerak.

- **Asoslash** — Real vaqtda qulay foydalanish boshidan oxirigacha kechikishga bog'liq.
- **Bog'liq funksional talablar** — `FR-AST-001`, `FR-AST-002`
- **Manba toifasi** — Asl topshiriq (§ 6)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — QT-03 chegarasi uchun namunalar soni, persentillar, xatolar va muhit hisobot qilinadi. Bo'lib qo'yish QT-04 bo'yicha alohida o'lchanadi.
- **Tekshirish usuli** — O'lchov asboblari o'rnatilgan audio loopback benchmark'i.

### NFR-AIQ-010 — Vazifa hisobotining yangiligi

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

Tizim joriy deb ko'rsatilgan vazifa ma'lumotlarining yangiligi va ruxsat doirasini tekshirishi kerak.

- **Asoslash** — Indekslangan yoki keshlangan vazifa holati foydalanuvchini chalg'itishi mumkin.
- **Bog'liq funksional talablar** — `FR-TSK-006`, `FR-AST-004`, `FR-REP-002`, `FR-ANA-002`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Hisobot provayderdagi ma'lum yangilanishni u ruxsatli o'qish yo'li orqali mavjud bo'lishi bilan aks ettiradi. Yangilikni aniqlab bo'lmasa, hisobot buni aytadi yoki ma'lumotni ko'rsatmaydi. Mavjud bo'lsa, manbani o'qish va yangilanish vaqtlari yoziladi.
- **Tekshirish usuli** — Yangilanish va ishlamay qolish holatlari bilan vazifa provayderi test fayllari.

### NFR-AIQ-011 — Xulosa audiosining aniqligi

> **O'lchanmagan (2026-12-01).** TTS ishlaydi, uch til bo'yicha sifat o'lchanmagan (DEC-015).

Tizim xulosa audiosi saqlangan xulosa matnini aynan o'qishini tekshirishi va ko'rib chiqilgan namunada tushunarlilikni hisobot qilishi kerak.

- **Asoslash** — Audio ko'rib chiqilgan matndan farqli narsani aytmasligi kerak.
- **Bog'liq funksional talablar** — `FR-OUT-002`, `FR-INT-002`
- **Manba toifasi** — Taklif qilingan mahsulot sifati (2026-11-27 da qo'shilgan)
- **Taklif qilingan ustuvorlik** — Phase A, o'lchanadi. Maqsad tasdiqlanmagan.
- **Qabul mezonlari** — Qo'llab-quvvatlanadigan tillardagi xulosalar namunasi uchun yaratilgan audio qaytadan matnga aylantiriladi va saqlangan matnga nisbatan WER hamda inson tushunarlilik bahosi hisobot qilinadi. Sifati yetarli bo'lmagan tillar ko'rsatiladi.
- **Tekshirish usuli** — Test fayllarida avtomatik "aylanma" (round-trip) tekshiruv va inson ko'rib chiqqan namuna.

## CONS — Ma'lumotlar izchilligi

### NFR-CONS-001 — Idempotent media va transkript qayta ishlash

> **Amalga oshirilgan (2026-12-01).** Meeting `PROCESSING` ga faqat bir marta o'tadi (shartli UPDATE). Graph qadamlari natija saqlanganini tekshiradi, takror qayta ishlash natijani ikki marta yaratmaydi.

Tizim qayta urinishlar va qayta ishlash amaldagi transkript bo'laklari yoki vazifalarni takrorlamasligini ta'minlashi kerak.

- **Asoslash** — Qisman xatodan keyin qayta ishlash qayta urinilishi mumkin.
- **Bog'liq funksional talablar** — `FR-MED-004`, `FR-STT-003`
- **Manba toifasi** — Asl topshiriq (§§ 5, 6)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Ketma-ket, bir vaqtda va ishdan chiqqandan keyin tiklanishda qayta ishga tushirishlar sinalgan kirish uchun bitta amaldagi to'plam qoldiradi va asl yozuvni saqlaydi.
- **Tekshirish usuli** — Parallellik va qayta ishga tushirish testlari.

### NFR-CONS-002 — Versiya va yangilik izchilligi

> **Qisman olib tashlangan (2026-11-27).** Vazifalar yangiligi Tasks moduli bilan birga olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Qidiruv metama'lumotlari, havolalar, topilma holati va natija fayllarining manba versiyalariga mosligi kuchda qoladi.
>
> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Transkript versiyalari yo'q ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).

Tizim qidiruv metama'lumotlari, havolalar, topilma holati va vazifa yangiligini manba versiyalari bilan mos holda saqlashi kerak.

- **Asoslash** — Eskirgan hosila kontent tekshiruvchilarni chalg'itishi mumkin.
- **Bog'liq funksional talablar** — `FR-SPK-003`, `FR-TRN-003`, `FR-TSK-006`, `FR-AST-004`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Spikerni tahrirlash yoki qayta nomlashdan keyin ta'sirlangan qidiruv metama'lumotlari yangilanadi, topilmalar esa eskirgan bo'ladi yoki qayta tekshiriladi. Oldin tasdiqlangan amallar o'zgarmaydi. Eskirgan vazifa yozuvlari joriy deb belgilanmaydi.
- **Tekshirish usuli** — Tahrirdan qidiruvgacha va vazifa yangiligi integratsiya testlari.

### NFR-CONS-003 — Tasdiq va tashqi bajarilish izchilligi

> **Olib tashlangan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** Tashqi amal yo'q. Quyidagi matn kuzatuvchanlik uchun saqlangan.

Tizim bajarishni tasdiqlangan amal versiyasiga bog'lashi va qo'llab-quvvatlanadigan qayta urinish va tiklash yo'llarida takroriy tashqi ta'sirlarning oldini olishi kerak.

- **Asoslash** — Tasdiq aynan taklif qilingan side-effect'ga mos kelishi kerak.
- **Bog'liq funksional talablar** — `FR-TSK-003`, `FR-APR-001`, `FR-APR-002`, `FR-APR-003`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Tahrirlangan, rad etilgan yoki bekor qilingan amallar eskirgan tasdiqlar bilan bajarila olmaydi. QT-11, jumladan noaniq tugash holati, baholanadi. Xavfsiz tasdiqlash imkoni bo'lmasa, kutilayotgan solishtirish (reconciliation) holati saqlanadi va xavfli takrordan qochiladi.
- **Tekshirish usuli** — Yozib oluvchi integratsiya stub'i bilan parallel va ishdan chiqqandan keyin tiklanish testlari.

## OBS — Kuzatiluvchanlik (observability)

### NFR-OBS-001 — Operatsion loglar, korrelyatsiya va job holati

> **Qisman amalga oshirilgan (2026-12-01).** Oddiy loglar, Celery job loglari, AI xatolarida `X-Request-Id`. Korrelyatsiya ID'si yo'q.

Tizim job o'tishlari va xatolarini tuzilgan loglar va korrelyatsiya identifikatorlari orqali, keraksiz nozik kontentsiz, kuzatsa bo'ladigan qilishi kerak.

- **Asoslash** — Operatorlar manba ma'lumotlarini oshkor qilmasdan xatolarni aniqlashi kerak.
- **Bog'liq funksional talablar** — `FR-CAP-004`, `FR-MED-003`, `FR-STT-003`, `FR-APR-002`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Yozib olish uning korrelyatsiya ID'si orqali qabul qilish, worker'da qayta ishlash va xato bilan ishlash bo'ylab kuzatiladi. Foydalanuvchiga ko'rinadigan holat job holatiga mos keladi. Ataylab joylangan sirlar, maxfiy transkript matni va ovoz namunalari odatiy loglarda bo'lmaydi.
- **Tekshirish usuli** — Loglarni tekshirish va job'ga ataylab xato kiritish testi.

### NFR-OBS-002 — Tezlik, provayderdan foydalanish va AI workflow izlari

> **Hali amalga oshirilmagan (2026-12-01).** Tezlik va provayder foydalanish o'lchovlari, AI workflow izlari yo'q.

Tizim so'rov va provayder kechikishi, navbat chuqurligi, xatolar soni, foydalanish va AI workflow o'tishlari uchun maxfiylikni saqlaydigan iz (trace) metama'lumotlari bilan metrikalarni yozishi kerak.

- **Asoslash** — Metrikalar benchmark qilishga yordam beradi va qimmat yoki xato berayotgan bosqichlarni ko'rsatadi.
- **Bog'liq funksional talablar** — `FR-MED-003`, `FR-AST-001`, `FR-AST-004`, `FR-APR-003`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Skript bilan ishga tushirish hisoblagichlar, vaqtlar va bog'langan bosqich iz hodisalarini, jumladan provayder xatosi va tasdiq pauzasini chiqaradi. Ataylab joylangan test ma'lumotlariga nisbatan yashirish (redaction) tekshiriladi.
- **Tekshirish usuli** — Muvaffaqiyatli va xatoli ish yuklarida telemetriyani tekshirish.

## MAINT — Qo'llab-quvvatlash qulayligi

### NFR-MAINT-001 — Modulli integratsiyalar va almashtiriladigan provayderlar

> **Qisman amalga oshirilgan (2026-12-01).** Integratsiyalar alohida modullarda (`integrations/attendee.py`, `integrations/zehn.py`). Port interfeysi va almashtiriladigan provayder yo'q ([ADR-0012](../adr/0012-company-ai-server-provider.md)).

Tizim hujjatlashtirilgan xizmat chegaralari orqali alohida test qilsa bo'ladigan yozib olish, qayta ishlash va provayder integratsiyalarini qo'llab-quvvatlashi kerak.

- **Asoslash** — Modulli dizayn amaliyot davomida provayder o'zgarishlarini boshqarsa bo'ladigan qiladi.
- **Bog'liq funksional talablar** — `FR-CAP-004`, `FR-CAP-005`, `FR-TSK-004`, `FR-AST-001`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Hujjatlashtirilgan mas'uliyatlar ko'rib chiqiladi va chaqiruvchi workflow'ni o'zgartirmasdan provayderni mock bilan almashtiradigan integratsiya testi ko'rsatiladi.
- **Tekshirish usuli** — Arxitekturani ko'rib chiqish va provayderni almashtirish testi.

### NFR-MAINT-002 — Konfiguratsiya, hujjatlar va kod sifati

> **Amalga oshirilgan (2026-12-01).** Sozlamalar `.env` orqali, ruff lint, README.

Tizim ishga tushirish sozlamalarini hujjatlashtirilgan va tashqariga chiqarilgan holda saqlashi hamda hujjatlashtirilgan build, lint va test tekshiruvlarini qo'llab-quvvatlashi kerak.

- **Asoslash** — Izchil konfiguratsiya va tekshiruvlar sozlash va qo'llab-quvvatlash mehnatini kamaytiradi.
- **Bog'liq funksional talablar** — Barcha modullarga tegishli
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Toza checkout'da hujjatlashtirilgan tekshiruvlar ishga tushiriladi. Qo'llab-quvvatlanadigan sozlamani o'zgartirish kodni tahrirlashni talab qilmaydi, noto'g'ri majburiy sozlamalar aniq xabar beradi.
- **Tekshirish usuli** — Toza checkout va konfiguratsiyani ko'rib chiqish.

## PORT — Ko'chiriluvchanlik va qayta tiklanuvchanlik

### NFR-PORT-001 — Qayta tiklanadigan Docker Compose muhiti

> **Amalga oshirilgan (2026-12-01).** `docker compose up -d --build` butun stekni ko'taradi: web, api, worker, beat, PostgreSQL, Redis, MinIO. Attendee va AI server tashqi.

Tizim hujjatlashtirilgan konteynerlashtirilgan lokal stack'ni Docker Compose orqali qayta tiklanadigan sozlash va asosiy oqimlar bilan ishga tushirishi kerak.

- **Asoslash** — Tekshiruvchilarga takrorlanadigan lokal namoyish kerak.
- **Bog'liq funksional talablar** — `FR-MED-003`, `FR-DOC-001`, `FR-AST-001`
- **Manba toifasi** — Asl topshiriq (§§ 5, 8)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Toza qo'llab-quvvatlanadigan kompyuterda README bo'yicha kerakli xizmatlar ishga tushiriladi va asosiy yozib olish, uzun qayta ishlash, spikerlarni belgilash, tekshirilgan vazifalar va manbali ovozli Q&A oqimlari sinab ko'riladi.
- **Tekshirish usuli** — Toza kompyuterda ishga tushirish va demo bo'ylab yurib chiqish.

### NFR-PORT-002 — Muhit sozlamalari, migratsiyalar va oldindan kerakli narsalar

> **Amalga oshirilgan (2026-12-01).** `.env.example`, Alembic migratsiyalari (API ishga tushganda qo'llanadi), README.

Tizim muhitga asoslangan konfiguratsiyani, takrorlanadigan ma'lumotlar bazasi migratsiyalarini va haqiqiy integratsiyalar uchun hujjatlashtirilgan oldindan kerakli narsalarni qo'llab-quvvatlashi kerak.

- **Asoslash** — Toza o'rnatish va yangilash foydalansa bo'ladigan holatni saqlashi kerak.
- **Bog'liq funksional talablar** — `FR-MED-003`, `FR-ACL-006`, `FR-APR-002`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Bo'sh ma'lumotlar bazasi ishga tushiriladi, qo'llab-quvvatlanadigan oldingi versiyadagi test fayli migratsiya qilinadi va namunaviy job va tasdiqlar o'qilishi tasdiqlanadi. Ixtiyoriy integratsiya sozlamalari yo'q bo'lsa, faqat ularga bog'liq funksiyalar o'chadi va bu hujjatlashtiriladi.
- **Tekshirish usuli** — Konfiguratsiya, migratsiya va ishga tushirish testlari.

## TEST — Test qilinuvchanlik

### NFR-TEST-001 — Pullik AI chaqiruvlarisiz avtomatik testlar

> **Amalga oshirilgan (2026-12-01).** 19 ta unit test, HTTP mock (`respx`) bilan, pullik AI chaqiruvlarisiz. API va integratsiya testlari hali kam.

Tizim unit, API, integratsiya, boshidan oxirigacha (end-to-end), xavfsizlik va AI baholash regressiya testlarini pullik AI chaqiruvlarisiz qo'llab-quvvatlashi kerak.

- **Asoslash** — Ishonchli yetkazish uchun takrorlanadigan tekshiruvlar kerak.
- **Bog'liq funksional talablar** — `FR-MED-001`, `FR-MED-002`, `FR-SPK-002`, `FR-INT-002`, `FR-ACL-001`, `FR-STT-001`, `FR-MED-004`
- **Manba toifasi** — Asl topshiriq (§§ 6, 8)
- **Taklif qilingan ustuvorlik** — Majburiy asos
- **Qabul mezonlari** — Hujjatlashtirilgan test to'plamlari provayder tarmog'iga kirish o'chirilgan holda ishga tushiriladi. Validatsiya, vaqt belgilari, spiker chegaralari, tekshiruv, ruxsat, WebSocket tiklanishi, qayta urinish va idempotentlik hamda mock qilingan boshidan oxirigacha qayta ishlash qamrovi tekshiriladi.
- **Tekshirish usuli** — Tashqi chaqiruvlar bloklangan holda test to'plamini ishga tushirish va qamrovni ko'rib chiqish.

### NFR-TEST-002 — Haqiqiy provayder bilan qabul testlarini ajratish

> **Qisman amalga oshirilgan (2026-12-01).** Haqiqiy provayderlar bilan tekshiruv qo'lda qilingan (Meet, Teams, kompaniya AI). Avtomatik qabul testlari yo'q.

Tizim kiritilgan integratsiyalar uchun alohida mock regressiya testlari va haqiqiy provayder bilan qabul sinovlarini qo'llab-quvvatlashi kerak.

- **Asoslash** — Mock'lar shartnoma va xatolar bilan ishlashni tekshiradi, lekin provayderning haqiqiy xatti-harakatini isbotlamaydi.
- **Bog'liq funksional talablar** — `FR-MTG-001`, `FR-CAP-003`, `FR-CAP-004`, `FR-CAP-005`, `FR-TSK-004`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Har bir kiritilgan haqiqiy integratsiyaning hujjatlashtirilgan ruxsat berilgan test muhiti, qo'llab-quvvatlanadigan imkoniyatlar ro'yxati va yozib qo'yilgan boshidan oxirigacha natijasi bor. Mock natijalari alohida belgilanadi.
- **Tekshirish usuli** — Provayder bilan qabul sinovi va test dalillarini ko'rib chiqish.

## UX — Foydalanish qulayligi va qulay kirish (accessibility)

### NFR-UX-001 — Yozish va xatolar haqida xabar

> **Amalga oshirilgan (2026-12-01).** Yozish holati, jonli panel (bosqichlar, ishtirokchilar, graph qadami), xato sabablari o'zbekcha ko'rsatiladi.

Tizim tegishli oqim davomida yozish holati, uzilishlar, jarayon va nima qilish kerakligi aytilgan xatolarni ko'rinadigan qilishi kerak.

- **Asoslash** — Foydalanuvchilar yozish va qayta ishlash hali ishlayaptimi, buni bilishi kerak.
- **Bog'liq funksional talablar** — `FR-CAP-001`, `FR-CAP-002`, `FR-CAP-006`, `FR-MED-003`
- **Manba toifasi** — Zarur poydevor
- **Taklif qilingan ustuvorlik** — Zarur poydevor
- **Qabul mezonlari** — Vakillik qiluvchi muvaffaqiyat, bekor qilish, ruxsat rad etilishi, aloqa uzilishi va xato ssenariylari to'g'ri holatni va kerak bo'lsa tiklash amalini ko'rsatadi.
- **Tekshirish usuli** — Brauzerda ssenariy testlari.

### NFR-UX-002 — Qulay va moslashuvchan boshqaruv elementlari

> **Qisman amalga oshirilgan (2026-12-01).** Tugmalarda label, klaviatura fokusi, 820px dan kichik ekranda menyu tepaga o'tadi. To'liq accessibility tekshiruvi qilinmagan.

Tizim media navigatsiyasi, yozish va ovoz boshqaruvi hamda asosiy transkript amallarini qo'llab-quvvatlanadigan ekran o'lchamlarida klaviatura bilan ishlatsa bo'ladigan qilishi kerak.

- **Asoslash** — Asosiy oqimlarga tushunarli javob beradigan qulay boshqaruv elementlari kerak.
- **Bog'liq funksional talablar** — `FR-TRN-001`, `FR-TRN-002`, `FR-AST-001`, `FR-AST-002`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Kelishilgan kichik va desktop ekranlarda klaviatura foydalanuvchilari tegishli media yoki ovoz amallarini boshlay va to'xtata oladi, transkript qatoridan o'sha joyga o'ta oladi, ko'rinadigan fokus va nomlangan boshqaruv holatlarini ko'radi. Sinxronlik QT-06 bo'yicha tekshiriladi.
- **Tekshirish usuli** — Qo'lda klaviatura va moslashuvchan brauzer tekshiruvi, accessibility inspeksiyasi bilan.

## INT — O'zaro moslik (interoperability)

### NFR-INT-001 — Yozib olish integratsiyalari chegaralari

> **Amalga oshirilgan (2026-12-01).** Attendee faqat `integrations/attendee.py` orqali, holat Attendee API'sidan tekshiriladi.

Tizim LiveKit, meeting bot provayderi (asosiysi Attendee) va Chrome extension integratsiya chegaralarida media egaligi, qo'llab-quvvatlanadigan hodisalar va manzil workspace'ni tekshirishi kerak.

- **Asoslash** — Yozib olish manbalari turli imkoniyatlarga ega va mustaqil ravishda ishlamay qolishi mumkin.
- **Bog'liq funksional talablar** — `FR-ACL-006`, `FR-MTG-001`, `FR-CAP-003`, `FR-CAP-004`, `FR-CAP-005`, `FR-CAP-007`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Uchala integratsiyadan qo'llab-quvvatlanadigan test fayllari umumiy oqimga kiradi. Qo'llab-quvvatlanmaydigan amallar aniqlanadi, ruxsatsiz hodisalar media biriktira olmaydi. Meeting bot imkoniyatlari har bir tekshirilgan platforma va joylashtirish rejimi bo'yicha qabul qilinadi.
- **Tekshirish usuli** — Shartnoma testlari va hujjatlashtirilgan haqiqiy integratsiya tekshiruvlari.

### NFR-INT-002 — Vazifa va AI provayderlari chegaralari

> **Qisman olib tashlangan (2026-11-27).** Vazifa provayderlari olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). AI provayder chegarasi kuchda qoladi va email provayderiga ham tegishli ([ADR-0009](../adr/0009-output-delivery.md)).
>
> **Amalga oshirilgan (2026-12-01).** AI provayderi qismi: faqat `integrations/zehn.py` orqali ([ADR-0012](../adr/0012-company-ai-server-provider.md)).

Tizim vazifa va AI provayderlarini hujjatlashtirilgan kirish, chiqish, xato ma'nolari va ruxsat chegaralari ortida ajratib qo'yishi kerak.

- **Asoslash** — Provayderni tanlash va almashtirish kirishni kengaytirmasligi yoki workflow kafolatlarini o'zgartirmasligi kerak.
- **Bog'liq funksional talablar** — `FR-TSK-004`, `FR-TSK-006`, `FR-AST-001`, `FR-AST-004`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Mock vazifa provayderi va mock AI provayderi har biri o'z integratsiya testlaridan o'ta oladi. Tekshiruv ruxsat rad etilishi, timeout, qo'llab-quvvatlanmaydigan imkoniyatlar va vazifa yangiligini qamraydi.
- **Tekshirish usuli** — Shartnoma va provayderni almashtirish testlari.

## COST — Xarajat va resurslardan samarali foydalanish

### NFR-COST-001 — Chegaralangan AI so'rovlari va foydalanish

> **Qisman amalga oshirilgan (2026-12-01).** Parallel so'rovlar chegaralangan, ishtirokchilarning jim bo'laklari STT'ga yuborilmaydi. Byudjet va hisob yo'q.

Tizim sozlanadigan so'rov, token, workflow qadami va timeout byudjetlarini qo'llashi hamda har bir workflow va provayder bo'yicha foydalanishni yozishi kerak.

- **Asoslash** — Chegaralangan workflow'lar nazoratsiz foydalanishdan saqlaydi.
- **Bog'liq funksional talablar** — `FR-INT-002`, `FR-RAG-001`, `FR-AST-001`, `FR-AST-004`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Ataylab kichik qilingan test byudjetida workflow'lar sozlangan chegarada to'xtaydi yoki aniq cheklangan natija qaytaradi. Foydalanish yozuvlari mock provayder chaqiruvlari va hisobot qilingan tokenlarga mos keladi.
- **Tekshirish usuli** — Byudjet tugashi va foydalanishni solishtirish testlari.

### NFR-COST-002 — Media resurslaridan nazoratli foydalanish

> **Qisman amalga oshirilgan (2026-12-01).** Bot faqat audio yozadi. Yuklangan katta fayllar oqim bilan yoziladi. Saqlash muddati yo'q.

Tizim sozlanadigan media hajmi, qayta ishlash vaqti, parallellik va vaqtinchalik saqlash chegaralarini qo'llashi va vaqtinchalik fayllarni tozalashi kerak.

- **Asoslash** — Uzun yozuvlar mavjud infratuzilmaga sig'ishi kerak.
- **Bog'liq funksional talablar** — `FR-CAP-002`, `FR-MED-002`, `FR-MED-003`, `FR-MED-004`
- **Manba toifasi** — Taklif qilingan mahsulot sifati
- **Taklif qilingan ustuvorlik** — Taklif
- **Qabul mezonlari** — Haddan katta yoki byudjetdan oshgan job'lar nima qilish kerakligini aytadigan holat bilan tugaydi. Muvaffaqiyatli, bekor qilingan va xato bergan test ishga tushirishlari sozlangan tozalash qoidalari bo'yicha vaqtinchalik fayllarni o'chiradi. QT-05 davomida xotira va vaqtinchalik diskning eng yuqori qiymatlari yoziladi.
- **Tekshirish usuli** — Resursi cheklangan worker va tozalash testlari.

## Sifat maqsadlarining umumiy jadvali

Quyidagi barcha chegaralar **taklif**. Kechikish uchun haqiqiy o'tgan vaqt va tugallangan namunalar bo'yicha p95 hisobot qilinadi, yonida namunalar soni, timeout'lar, xatolar va chiqarib tashlanganlar ko'rsatiladi. Muhit, provayder versiyalari, ulanish sharoitlari va berilgan yuklama yoziladi. Natija chiqmasa — bu xato yoki alohida hisobot qilinadigan timeout. Bu qoidalar o'lchashdan oldin e'lon qilinadi.

| Maqsad | Taklif qilingan qiymat | O'lchash chegarasi va namunaviy ish yuki | Tekshirish va farazlar |
| --- | --- | --- | --- |
| QT-01 · Oddiy REST kechikishi | p95 ≤ 500 ms | So'rov API chegarasiga kelganidan javob tugaguncha. Tizimga kirilgan holda workspace, uchrashuvlar tarixi, vazifa yoki hujjat metama'lumotlarini o'qish va namunaviy oddiy yozishlar, oldindan to'ldirilgan yozuvlar va parallel sessiyalar bilan sinaladi. Asinxron job vaqti va tashqi provayder talab qiladigan amallar hisobga olinmaydi. | E'lon qilingan lokal namunaviy muhitda yuklama testi. Ish yuki tarkibi va "qizdirish" (warm-up) alohida hisobot qilinadi. Sig'im va ma'lumotlar hajmi ochiq qoladi. |
| QT-02 · Qisman transkripsiya | p95 ≤ 2 s | Belgilangan og'zaki iboraning oxiri yozishga kirganidan birinchi mos qisman transkript ko'ringunicha. Qisqa va uzun iboralar, pauzalar va bir nechta spiker bilan, e'lon qilingan tarmoq sharoitida jonli brauzer oqimi qayta ijrosi ishlatiladi. | Brauzer audio va UI hodisalari bog'lanadi. Mavjud bo'lsa provayder va tarmoq vaqtlari hisobot qilinadi va mos qisman natijasi chiqmagan iboralar sanaladi. |
| QT-03 · Ovozli javob boshlanishi | p95 ≤ 3 s | Og'zaki savol tugaganidan javob audiosining birinchi eshitilishigacha: gap tugashini aniqlash, nutqni tanish, qidiruv, javob yaratish, sintez va ijro bilan birga. Ruxsat berilgan manbalar bo'yicha javob berish mumkin bo'lgan uchrashuvlararo va hujjat savollari ishlatiladi. | Namunaviy muhitda savol va ijro audiosi o'lchanadi. Provayder va qizdirish sharoitlari e'lon qilinadi, xatolar hisobot qilinadi. Vazifa tool'i va o'zimizning uchrashuvdagi ovoz yo'llari alohida o'lchanishi mumkin. |
| QT-04 · Bo'lib qo'yish (barge-in) | p95 ≤ 500 ms | Bo'lib qo'yuvchi nutq yozishda boshlanganidan to'xtatilgan javobning oxirgi eshitiladigan namunasigacha. Faol ijroning turli nuqtalarida bo'lib qo'yiladi. | Vaqt belgili audio loopback test fayli ishlatiladi, muvaffaqiyatsiz bo'lib qo'yishlar va fon shovqini sharoitlari hisobot qilinadi. |
| QT-05 · Ko'p soatlik test fayli | Kamida 3 soat | Qabul qilingan uzun yozuvning media vaqt chizig'i bo'yicha davomiyligi. Yuklash, audioni tayyorlash, bo'laklash, nutqni qayta ishlash va ijro sinaladi. Bitta provayder so'rovi chegarasidan oshadigan audio yoki video test fayli kiritiladi. | O'tgan vaqt, xotiraning eng yuqori qiymati, vaqtinchalik joy, provayder so'rovlari hajmi va tugaganligi yoziladi. Uch soat — taklif qilingan minimal test fayli; qo'llab-quvvatlanadigan chegaralar benchmark'ga bog'liq. |
| QT-06 · Vaqt belgilarining mosligi | p95 absolyut xato ≤ 1 s | Qayta tiklangan umumiy vaqt belgilari va ko'rib chiqilgan media nuqtalari orasidagi absolyut farq: boshida, segment chegaralari yaqinida va uzun yozuvlar oxirida. | Umumiy media vaqt chizig'ida qat'iy nuqtalar, jumladan QT-05, baholanadi. Nuqtalar soni va taqsimoti e'lon qilinadi. |
| QT-07 · Ajratib olish aniqligi | ≥ 90% | Hujjatlashtirilgan moslik qoidasi bo'yicha to'g'ri topilganlar / barcha bashorat qilinganlar. Va'dalar, takliflar va chalg'ituvchi gaplari bor belgilangan ko'p spikerli uchrashuvlarda qarorlar va vazifalar alohida baholanadi. | Ajratib qo'yilgan natijalar namunalarga nisbatan audit qilinadi, maxrajlar va recall ham hisobot qilinadi. Bo'sh bashoratlar to'plamida precision aniqlanmagan. |
| QT-08 · Dalil tekshiruvi qamrovi | Tasdiqlangan qaror va vazifalarning 100% belgilangan tekshiruvdan o'tadi | Iqtibos mavjudligi va ma'no tekshiruvidan o'tgani yozilgan tasdiqlangan bandlar / barcha tasdiqlangan qaror va vazifalar. To'g'ri, to'qilgan, ruxsatsiz, noaniq va haqiqiy lekin chalg'ituvchi dalillar kiritiladi. | Saqlangan holatlar tekshiriladi, tanlab olingan ma'no to'g'riligi alohida audit qilinadi. Bo'sh tasdiqlangan to'plam testdan o'tib ketmasligi uchun ma'lum to'g'ri ijobiy misollar kiritiladi. Tekshiruv bosqichining o'zi topshiriq bo'yicha majburiy bo'lib qoladi. |
| QT-09 · Qidiruv sifati | Recall@10 ≥ 85% | Har bir savol uchun belgilangan tegishli ruxsat berilgan parchalardan eng yaxshi 10 talikda topilganlar ulushining o'rtachasi. Spiker, sana, loyiha va manba filtrlari bilan uchrashuvlararo va hujjat savollari ishlatiladi. | Taklif qilingan yakuniy qidiruv konfiguratsiyasi baholanadi va teng nomzodlar ustida reranking bilan va reranking'siz bir xil o'lchov hisobot qilinadi. Tegishli parchasi yo'q savollar alohida baholanadi. |
| QT-10 · Workspace'lararo sizib chiqish | Belgilangan xavfsizlik testlarida nol | Oldindan to'ldirilgan shaxsiy va jamoa workspace'lari bo'ylab API javoblari, media, indekslar, havolalar, keshlar, AI kirish va chiqishlari va hisobotlardagi ruxsatsiz oshkor qilishlar soni. Noto'g'ri workspace ID'lari va bekor qilingan ruxsatlar sinaladi. | Ijobiy va salbiy xavfsizlik nazoratlari ishga tushiriladi. Nol — test to'plamini qabul qilish maqsadi. Ajratish talabining o'zi majburiy bo'lib qoladi. |
| QT-11 · Takroriy tashqi ta'sirlar | Belgilangan qayta urinish va idempotentlik testlarida nol | Parallel yuborishlar, qayta urinish, qayta ishga tushirish va provayder qabul qilgandan keyingi timeout holatlarida har bir tasdiqlangan amal uchun birdan ortiq ta'sirlar soni. | Amallar daftari (ledger) va yozib oluvchi integratsiya stub'i solishtiriladi. Xavfsiz tasdiqlash imkoni bo'lmasa, solishtirish kutilayotgan holatda qoladigan noaniq javob holati kiritiladi. Tegishli bo'lsa, haqiqiy provayder xatti-harakati alohida hisobot qilinadi. |

## Baholash metodologiyasi

1. **Kirish ma'lumotlari va baholashni muzlatish.** Ko'p spikerli korpus va namunaviy savollar versiyalanadi. Uzun yozuvlar, turli spikerlar va audio sharoitlari, ustma-ust gapirish, noma'lum spikerlar va loyiha hujjatlari kiritiladi. Rozilik olingan yoki sintetik baholash materiallari ishlatiladi. Baholashdan oldin haqiqiy vaqt belgilari, vazifa va qaror belgilari, dalil oraliqlari va tegishli topiladigan parchalar belgilanadi.
2. **Sozlash va baholashni ajratish.** Ajratib qo'yilgan yozuvlar va savollar saqlanadi. Korpus tarkibi, qabul ssenariylari, metrika maxrajlari, normallashtirish va tekshiruvchi qoidalari yoziladi. Konfiguratsiyalar bir xil namunalarda solishtiriladi va inson baholashidagi kelishmovchiliklar yoziladi.
3. **Ishga tushirish chegarasini e'lon qilish.** Ilova va model konfiguratsiyasi, apparat, parallellik, provayder sharoitlari, ma'lumotlar hajmi va timeout qoidalari hujjatlashtiriladi. Solishtirma tezlik o'lchovlari uchun bir xil ish yuki ishlatiladi, resurs sarfi yoziladi va xato bergan va tugallanmagan namunalar ham hisobotga kiritiladi.
4. **Muvaffaqiyat va xato yo'llarini sinash.** Unit, API, xavfsizlik va avtomatik boshidan oxirigacha testlar lokal test fayllari va mock provayderlar bilan, pullik chaqiruvlarsiz ishga tushiriladi. Haqiqiy provayder tekshiruvlari tanlangan integratsiyalar uchun ruxsat berilgan muhitlarda alohida o'tkaziladi va qo'llab-quvvatlanadigan imkoniyatlar va og'ishlar hujjatlashtiriladi.
5. **Dalil va cheklovlarni hisobot qilish.** Sonlar, xatolar, persentillar, konfiguratsiya tafsilotlari va maqsadlar bilan solishtirish e'lon qilinadi. Miqdoriy natijalar asl topshiriq majburiyatlaridan va hali tasdiq kutayotgan maqsadlardan alohida saqlanadi.

## Hal qilinmagan qarorlar

| Soha | Ko'rib chiqiladigan qarorlar |
| --- | --- |
| Sig'im va mavjudlik | Namunaviy apparat, vakillik qiluvchi ma'lumotlar va yuklama, parallel foydalanuvchilar va xonalar, yozib olish va worker chegaralari, navbat chuqurligi, mavjudlik maqsadlari va ortiqcha yuklama siyosati. |
| Nutq va AI sifati | WER va DER maqsadlari, diarization collar va ustma-ust gapirish qoidalari, qo'llab-quvvatlanadigan tillar aralashmasi, spikerni moslashtirish chegaralari va noma'lum spikerni rad etish, baholash rubrikalari va ma'lumotlar hajmi. |
| Saqlash va tiklash | Zaxira nusxa doirasi, chastotasi, almashinishi, saqlash muddati, RPO, RTO, butunlik tekshiruvi chastotasi va tiklashga kim mas'ulligi. |
| Maxfiylik va ruxsat | Rozilik va uni qaytarib olish siyosati, yozuvlar va ovoz profillarini saqlash muddati, hosila va zaxira nusxalarni o'chirish muddatlari, tashqi AI qayta ishlash siyosati va ruxsat o'zgarishi tarqalish chegaralari. |
| Integratsiya imkoniyatlari | AI provayderini tanlash, har bir platforma bo'yicha Attendee tekshiruvi va bot resurs chegaralari (vazifalarni boshqarish ADR-0004 bo'yicha o'zimizniki, Attendee ADR-0006 bo'yicha asosiy bot provayderi), treklarni qo'llab-quvvatlash, provayderga xos chegaralar, tekshiruv mexanizmlari, vazifa manbasi yangiligi va tashqi side-effect'larni solishtirish. |
| Test va yetkazish chegarasi | Vaqtinchalik maqsadlarni tasdiqlash, test muhiti, brauzer va ekran o'lchamlarini qo'llab-quvvatlash, haqiqiy provayder kalitlari va test doirasi hamda uch haftalik loyiha ichida MVP ketma-ketligi. |
| Resurs sarfi | So'rov va token byudjetlari, har bir job uchun xotira va disk chegaralari, foydalanishni kuzatish aniqligi va har qanday tasdiqlangan API byudjeti. |
