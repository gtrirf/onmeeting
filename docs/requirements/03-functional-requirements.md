# OnMeeting funksional talablari

03-vazifa · Talablar va arxitektura

Har bir talabda ishtirokchi (actor), manba, taklif qilingan ustuvorlik va tekshirsa bo'ladigan qabul mezonlari ko'rsatilgan. Manba talab qayerdan kelganini bildiradi va yetkazish ustuvorligidan mustaqil. Atamalar:

- **Majburiy asos (Mandatory baseline)** — asl topshiriqda talab qilingan xatti-harakat.
- **Zarur poydevor (Required foundation)** — majburiy foydalanuvchi va jamoa ajratilishini ta'minlash uchun kerak bo'lgan OnMeeting imkoniyatlari. Bunga minimal identifikatsiya, sessiya, workspace chegarasi, a'zolik, resurs ruxsati va qayta tekshirish kiradi. Kengaytirilgan workspace boshqaruvi va bo'lishish oqimlari o'zining taklif qilingan ustuvorligini saqlaydi.
- **Taklif: yuqori (Proposed High)** — kirish chegarasini o'rnatadigan yoki asosiy oqimni ishga tushiradigan kengaytma.
- **Taklif: o'rta (Proposed Medium)** — shu oqimlar ustiga quriladigan kengaytma.

Kengaytmalar ustuvorligi MVP doirasi tasdiqlanguncha vaqtinchalik. Ustuvorlik hech qanday ruxsat talabini yumshatmaydi.

> **Amalga oshirish holati (2026-12-01).** Har bir talab ostida holat belgisi bor:
> - **Amalga oshirilgan** — kodda ishlaydi;
> - **Qisman amalga oshirilgan** — qaysi qismi yo'qligi yozilgan;
> - **Keyinga qoldirilgan** — P0 dan chiqarilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md));
> - **Hali amalga oshirilmagan** — ustuvorlik o'zgarmagan, lekin kod yo'q;
> - **Olib tashlangan** — ID kuzatuvchanlik uchun saqlangan ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md) va oldingi ADR'lar).

Ishtirokchi nomlari 02-vazifadagi workspace, loyiha, resurs, auditoriya va tasdiq tekshiruvlari bajarilgan deb hisoblaydi. Taklif qilingan siyosatlar va kelishilgan chegaralarga havolalar — tegishli qabul testlari yakunlanishidan oldin ko'rib chiqilishi kerak bo'lgan kirish ma'lumotlari. Provayder fixture va mock'lari avtomatik integratsiya xatti-harakati va xato yo'llarini sinaydi. Kiritilgan haqiqiy integratsiyani qabul qilish va namoyish qilish uchun esa tanlangan provayder ruxsat berilgan test muhitida boshidan oxirigacha, u qo'llab-quvvatlaydigan yozib olish rejimlari bilan sinab ko'rilishi kerak. Bu farq asl topshiriqdagi task-board'ga mock yuborishga aniq ruxsatni saqlab qoladi.

## Manba va yetkazish bo'yicha kuzatuvchanlik

- Majburiy funksional talablar [asl topshiriq](original-task.md)ning tegishli bo'limlariga havola qiladi.
- OnMeeting kengaytmalari [mahsulot g'oyasi](01-product-vision.md), [foydalanuvchi rollari va kirish modeli](02-user-roles.md) va 03-vazifa modul doirasidan kelib chiqadi.
- Asl topshiriq kod yozishdan oldin arxitekturani ko'rib chiqishni hamda yozma trade-off'lar bilan tahrirlanadigan C4, sequence, ER va LangGraph dizayn to'plamini ham talab qiladi (§§ 3, 8). Topshiriladiganlar: mazmunli Git tarixi, konteynerlashtirilgan full-stack ilova va qayta tiklanadigan Docker Compose muhiti, nomlangan FastAPI backend, README va asosiy oqimlar demosi (§§ 5, 8). Shu nomlangan topshiriladiganlarga ta'sir qiladigan texnologiya muqobillari ko'rib chiqilishi kerak.
- Majburiy tekshiruv ishlari pullik AI chaqiruvlarisiz avtomatik unit, API va integratsiya testlarini o'z ichiga oladi. Qamrov: validatsiya, segmentlash va vaqt belgilari, spiker chegaralari, tekshiruv va ruxsat, WebSocket hayot sikli, qayta urinishlar va idempotentlik, mock qilingan boshidan oxirigacha pipeline'lar. Ko'rib chiqilgan ko'p spikerli korpus va namunaviy savollar quyidagilarni hisobot qilishga yordam beradi: transkripsiya va diarization sifati, vaqt chizig'i moslashuvi, ajratib olish aniqligi, iqtibos tekshiruvi darajasi, reranking bilan va reranking'siz Recall@k, ovozli javob kechikishi (§§ 6, 8).
- Imkon qadar mavjud SDK, API va open-source yechimlardan qayta foydalaniladi, jumladan vazifalarni boshqarish uchun ham. Provayder tanlovi va implementatsiya shartnomalari ochiq qoladi.

## AUTH — Autentifikatsiya

### FR-AUTH-001 — Akkauntni ro'yxatdan o'tkazish

> **Amalga oshirilgan (2026-12-01).** Email, ism va parol bilan ro'yxatdan o'tish. Emailni tasdiqlash va parolni tiklash yo'q (DEC-003).

**Ishtirokchi** — Bo'lajak foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Zarur poydevor

Tizim foydalanuvchini noyob akkaunt identifikatori bilan ro'yxatdan o'tkazishi kerak.

**Qabul mezonlari** — To'g'ri ro'yxatdan o'tish bitta akkaunt yaratadi. Hech qanday workspace avtomatik yaratilmaydi ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)). Xuddi shu identifikator bilan qayta ro'yxatdan o'tish ikkinchi akkaunt yaratmaydi.

### FR-AUTH-002 — Tizimga kirish va tasdiqlangan identifikator

> **Amalga oshirilgan (2026-12-01).** Email va parol bilan kirish, JWT bearer token. Parol Argon2 bilan saqlanadi.

**Ishtirokchi** — Ro'yxatdan o'tgan foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Zarur poydevor

Tizim muvaffaqiyatli autentifikatsiyadan keyin sessiya ochishi va himoyalangan amallarni shu tasdiqlangan identifikatorga bog'lashi kerak.

**Qabul mezonlari** — To'g'ri autentifikatsiya to'g'ri foydalanuvchi uchun sessiya ochadi. Noto'g'ri autentifikatsiya sessiya ochmaydi. Klient yuborgan foydalanuvchi ID'sini o'zgartirish amal bajarayotgan shaxsni o'zgartirmaydi.

### FR-AUTH-003 — Sessiya hayot sikli

> **Hali amalga oshirilmagan (2026-12-01).** JWT 24 soat amal qiladi. Tokenni yangilash va chaqirib olish (server tomonida chiqish) yo'q (DEC-003).

**Ishtirokchi** — Tizimga kirgan foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Zarur poydevor

Tizim sessiya amal qilishini nazorat qilishi va tizimdan chiqishni (logout) qo'llab-quvvatlashi kerak.

**Qabul mezonlari** — Chiqilgan yoki muddati tugagan sessiya himoyalangan endpoint'larga kira olmaydi va himoyalangan muloqotlarni davom ettira olmaydi. Qayta kirish yangi, amal qiladigan sessiya ochadi.

## WS — Workspace boshqaruvi

### FR-WS-001 — Shaxsiy workspace

> **`FR-WS-002` bilan almashtirilgan (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** Avtomatik shaxsiy workspace yo'q. Faqat yaratuvchisi a'zo bo'lgan workspace o'z-o'zidan shaxsiy hisoblanadi. Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Ro'yxatdan o'tgan foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Zarur poydevor

Tizim har bir akkaunt uchun aynan bitta shaxsiy workspace berishi va unga faqat akkaunt egasini a'zo qilishi kerak.

**Qabul mezonlari** — Yangi ro'yxatdan o'tgan foydalanuvchi o'z shaxsiy workspace'ini ocha oladi. Unga boshqa odam qo'shishga yoki jamoa workspace administratori sifatida kirishga urinish rad etiladi.

### FR-WS-002 — Jamoa workspace'lari va ular orasida almashish

> **Yangilangan (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** Har qanday ro'yxatdan o'tgan foydalanuvchi workspace yarata oladi va uning Owner'iga aylanadi. Workspace bir a'zoli (shaxsiy) bo'lib qolishi yoki taklifnomalar orqali umumiyga aylanishi mumkin. Ustuvorlik: P0.
>
> **Amalga oshirilgan (2026-12-01).** Workspace yaratish, almashtirish va nomini o'zgartirish ishlaydi.

**Ishtirokchi** — Ro'yxatdan o'tgan foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim foydalanuvchilarga bir nechta jamoa workspace'larini yaratish, ularga qo'shilish va kirish huquqi bor workspace'lar orasida almashish imkonini berishi kerak.

**Qabul mezonlari** — Ikki jamoaga a'zo foydalanuvchi ikkala jamoa va o'z shaxsiy workspace'i orasida almasha oladi. Resurslar ro'yxati va yangi resurslar qayerga saqlanishi tanlangan workspace'ga mos bo'ladi. Ruxsat berilmagan workspace'ni tanlash rad etiladi.

### FR-WS-003 — Taklifnomalar va a'zolik hayot sikli

> **Yangilangan (2026-11-28).** Taklifnomalarni faqat Owner yuboradi va a'zoliklarni faqat Owner boshqaradi. Admin roli olib tashlangan ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).
>
> **Qisman amalga oshirilgan (2026-12-01).** Owner ro'yxatdan o'tgan foydalanuvchini email orqali qo'shadi va chiqaradi. Taklifnoma yuborish, qabul qilish va muddat yo'q.

**Ishtirokchi** — Workspace Owner'i yoki vakolat berilgan Admin, taklif qilingan foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim jamoaga taklifnoma yuborish, qabul qilish va bekor qilishni hamda berilgan vakolat doirasida a'zoliklarni boshqarishni qo'llab-quvvatlashi kerak.

**Qabul mezonlari** — To'g'ri taklifnomani qabul qilish faqat ko'zda tutilgan a'zolik va rolni beradi. Muddati o'tgan yoki bekor qilingan taklifnoma ishlamaydi. A'zolik bekor qilinsa, shu a'zolikdan kelgan kirish huquqi ham olib tashlanadi.

### FR-WS-004 — Egalikni himoyalash bo'yicha taklif qilingan qoidalar

> **Yangilangan (2026-11-28).** Admin olib tashlangani uchun qoidalar shunday: har bir workspace'da kamida bitta Owner qoladi, oxirgi Owner chiqib ketishdan oldin egalikni o'tkazishi yoki workspace'ni o'chirishi kerak ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).
>
> **Qisman amalga oshirilgan (2026-12-01).** Owner — workspace'ni yaratgan odam, uni chiqarib bo'lmaydi. Egalikni o'tkazish, ikkinchi Owner va workspace'ni o'chirish yo'q.

**Ishtirokchi** — Workspace Owner'i yoki Admin  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim jamoa egaligi va a'zoligini o'zgartirishda taklif qilingan himoya qoidalarini qo'llashi kerak.

**Qabul mezonlari** — Har bir jamoada kamida bitta egasi qoladi. Yagona egasi egalikni o'tkazmasdan chiqib keta olmaydi. Administrator o'zini o'zi egaga ko'tara olmaydi.

### FR-WS-005 — Jamoaga minimal a'zolik berish

> **Yangilangan (2026-11-28).** Vakolatli administrator — bu workspace Owner'i ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).
>
> **Amalga oshirilgan (2026-12-01).** Qo'shilgan odam Member bo'ladi.

**Ishtirokchi** — Jamoa workspace'ining vakolatli administratori  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Zarur poydevor

Tizim vakolatli administratorga majburiy jamoa ajratilishini ta'minlash uchun kerakli a'zoliklarni berish va bekor qilish imkonini berishi kerak.

**Qabul mezonlari** — Faol a'zolik faqat ruxsat berilgan jamoa amallarini ochadi. Hech qachon qo'shilmagan yoki a'zoligi bekor qilingan foydalanuvchi shu a'zolik orqali jamoaning himoyalangan resurslariga kira olmaydi.

## ACL — Ruxsatlar (avtorizatsiya)

### FR-ACL-001 — Foydalanuvchi va jamoa resurslarini ajratish

> **Amalga oshirilgan (2026-12-01).** Har bir so'rovda workspace a'zoligi tekshiriladi. A'zo bo'lmagan workspace uchun "topilmadi" qaytadi.

**Ishtirokchi** — Tegishli resursga kirish huquqi bor, tizimga kirgan foydalanuvchi  
**Manba** — Asl topshiriq (§§ 2.4, 5)  
**Ustuvorlik** — Majburiy asos

Tizim yozuvlar, transkriptlar, loyiha hujjatlari, ovoz profillari va ulardan olingan maxfiy kontent uchun foydalanuvchi va jamoa chegaralarini qat'iy saqlashi kerak.

**Qabul mezonlari** — Boshqa workspace'dagi foydalanuvchi himoyalangan resursni uning ID'sini berib ro'yxatlay, qidira, stream qila yoki ola olmaydi. Ruxsati borlar berilgan amallarni bajara oladi. Mediaga kirishda na saqlash kalitlari, na serverdagi ichki fayl yo'llari ko'rinadi.

### FR-ACL-002 — Workspace rollari va har bir resurs bo'yicha tekshiruv

> **Yangilangan (2026-11-28).** Rollar — Owner va Member. Misol: bir workspace'da Owner, boshqasida Member bo'lgan foydalanuvchi har birida turli imtiyozlarga ega bo'ladi ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).
>
> **Amalga oshirilgan (2026-12-01).** Owner va Member. A'zolarni faqat Owner boshqaradi. Meeting'ni uni yaratgan odam yoki Owner, hujjatni uni yuklagan odam yoki Owner o'chiradi.

**Ishtirokchi** — Workspace a'zosi yoki doirasi cheklangan xizmat identifikatori  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Zarur poydevor

Tizim amallarga ruxsatni quyidagilar asosida berishi kerak: amal bajarayotgan shaxs, workspace a'zoligi yoki tegishli ruxsatnoma (grant), rol, so'ralgan amal va resurs doirasi.

**Qabul mezonlari** — Bir jamoada Admin, boshqasida Member bo'lgan foydalanuvchi har birida turli imtiyozlarga ega bo'ladi. Resurs darajasidagi cheklovlar Owner va Admin'larga ham amal qiladi, jumladan boshqa foydalanuvchilarning shaxsiy workspace'lariga. Tegishli ruxsatnomasi bo'lmagan amallar rad etiladi.

### FR-ACL-003 — Project Manager doirasi

> **Olib tashlangan (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** Loyihalar — ruxsat doirasi emas, yorliq. Shuning uchun Project Manager roli olib tashlandi. Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Project Manager  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim Project Manager imtiyozlarini unga biriktirilgan loyihalar va aniq berilgan qo'shimcha ruxsatlar bilan cheklashi kerak.

**Qabul mezonlari** — A loyihasiga biriktirilgan menejer u yerda berilgan amallarni bajara oladi. B loyihasida xuddi shu amallar aniq ruxsat berilmaguncha rad etiladi. Bu ruxsat jamoani boshqarish huquqini bermaydi.

### FR-ACL-004 — Mehmon va tashqi ishtirokchilarning kirishi

> **Phase B'ga qoldirilgan (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** Mehmon (Guest) va tashqi ishtirokchilar LiveKit orqali o'zimizning uchrashuvlar uchun muhim, ular Phase B'da. Bot orqali yozilgan uchrashuvlardagi tashqi ishtirokchilar OnMeeting foydalanuvchisi emas.

**Ishtirokchi** — Guest a'zo, tashqi uchrashuv ishtirokchisi, vakolatli taklif qiluvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim Guest'larni ruxsat berilgan uchrashuvlar va ular bilan aniq bo'lishilgan resurslar bilan cheklashi, tashqi ishtirokchilarni esa faqat shu uchrashuvga berilgan ruxsatnoma orqali kiritishi kerak.

**Qabul mezonlari** — To'g'ri tashqi ruxsatnoma ko'rsatilgan uchrashuvga qo'shilishga imkon beradi, lekin workspace a'zoligini ham, uchrashuv materiallariga kirishni ham bermaydi. Guest bog'liq bo'lmagan resurslarni ko'rib chiqa olmaydi. Noto'g'ri, bekor qilingan, muddati o'tgan yoki boshqa uchrashuvga tegishli ruxsatnomalar ishlamaydi.

### FR-ACL-005 — Ruxsatlarni qayta tekshirish

> **Qisman amalga oshirilgan (2026-12-01).** Ruxsat har bir so'rovda qayta tekshiriladi. Fon job'lari (worker) a'zolikni qayta tekshirmaydi.

**Ishtirokchi** — Barcha shaxslar va xizmatlar  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Zarur poydevor

Tizim himoyalangan kirish, yetkazish va bajarish paytida ruxsatlarni qayta tekshirishi kerak, jumladan rol o'zgargandan, ruxsatnoma muddati tugagandan yoki bekor qilingandan keyin.

**Qabul mezonlari** — Bekor qilingandan keyin yangi so'rovlar ishlamaydi. Ta'sirlangan faol kirishlar, navbatdagi amallar va keshlangan hisobot yoki suhbatga kirish qayta baholanadi. Joriy ruxsatni aniqlab bo'lmasa, himoyalangan kirish rad etiladi.

### FR-ACL-006 — Integratsiya doirasi

> **Qisman amalga oshirilgan (2026-12-01).** Attendee va kompaniya AI kalitlari faqat serverda. Bot oqimi meeting uchun maxsus token bilan himoyalangan ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)).

**Ishtirokchi** — Vakolatli foydalanuvchi yoki doirasi cheklangan integratsiya xizmati  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim integratsiyaning kirishini ruxsat berilgan manba, amal va manzil workspace bilan cheklashi kerak.

**Qabul mezonlari** — Integratsiya kaliti yoki provayder hodisasi bog'liq bo'lmagan workspace'ni o'qiy yoki o'zgartira olmaydi. Mos ruxsat berilgan amali bo'lmagan kiruvchi hodisa yozuvni biriktira yoki vazifani o'zgartira olmaydi.

## MTG — O'zimizning (native) uchrashuvlar

### FR-MTG-001 — Xona yaratish va taklif qilish

> **Phase B'ga qoldirilgan (2026-11-27).** LiveKit orqali o'zimizning uchrashuvlar Phase A tugab, ko'rib chiqilgandan keyin keladi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A bu talabga to'sqinlik qilmasligi kerak.

**Ishtirokchi** — Vakolatli uchrashuv tashkilotchisi (host)  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim tashkilotchilarga LiveKit audio/video xonalarini yaratish va tegishli workspace va uchrashuv qoidalari asosida ishtirokchilarni taklif qilish imkonini berishi kerak.

**Qabul mezonlari** — Ruxsati bor tashkilotchi xona yaratadi va taklif qilingan ishtirokchi unga qo'shila oladi. Xonaga to'g'ridan-to'g'ri havola yoki boshqa xona uchun taklifnoma kirishga ruxsat bermaydi.

### FR-MTG-002 — Ishtirokchining media boshqaruvi

> **Phase B'ga qoldirilgan (2026-11-27).** LiveKit orqali o'zimizning uchrashuvlar Phase A tugab, ko'rib chiqilgandan keyin keladi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A bu talabga to'sqinlik qilmasligi kerak.

**Ishtirokchi** — Kiritilgan ishtirokchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim kiritilgan ishtirokchilarga uchrashuvdagi ruxsatlari doirasida mikrofon, kamera va ekran ulashishni boshqarish imkonini berishi kerak.

**Qabul mezonlari** — Ruxsat berilgan tugmalar tegishli uzatishni ko'rinadigan tarzda yoqadi yoki o'chiradi. Ulashish ruxsati yo'q ishtirokchi ekran ulashishni boshlay olmaydi.

### FR-MTG-003 — Ishtirokchilarni boshqarish va uchrashuv hayot sikli

> **Phase B'ga qoldirilgan (2026-11-27).** LiveKit orqali o'zimizning uchrashuvlar Phase A tugab, ko'rib chiqilgandan keyin keladi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A bu talabga to'sqinlik qilmasligi kerak.

**Ishtirokchi** — Vakolatli tashkilotchi yoki moderator, kiritilgan ishtirokchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim ruxsat bilan qo'shilish, chiqish, moderatsiya va uchrashuvni yopishni boshqarishi kerak.

**Qabul mezonlari** — Moderator ruxsat berilgan tarzda ishtirokchini chiqara oladi, oddiy ishtirokchi boshqalarni chiqara olmaydi, yopilgan uchrashuvga boshqa qo'shilib bo'lmaydi. Ishtirokchilar holati qo'shilish va chiqishlarni aks ettiradi.

### FR-MTG-004 — Uchrashuvlar tarixi va tafsilotlari

> **Phase B'ga qoldirilgan (2026-11-27).** LiveKit orqali o'zimizning uchrashuvlar Phase A tugab, ko'rib chiqilgandan keyin keladi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A bu talabga to'sqinlik qilmasligi kerak.
>
> **Phase A qismi amalga oshirilgan (2026-12-01).** Bot va offline uchrashuvlar ro'yxati va tafsilotlari: manba (platforma), holat, xato sababi, yozuv, transkript, xulosa va qatnashchilar. O'zimizning (LiveKit) uchrashuvlar qismi Phase B'da qoladi.

**Ishtirokchi** — Vakolatli workspace foydalanuvchisi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim ruxsat berilgan uchrashuvlar tarixi va tafsilotlarini ko'rsatishi kerak: yozib olish manbasi, qayta ishlash holati, mavjud media va transkriptlar.

**Qabul mezonlari** — Workspace foydalanuvchisi ruxsat berilgan o'zimizning, yozib olingan va yuklangan uchrashuvlarni joriy holati bilan ko'radi. Tugallangan yozuvni ochganda faqat ruxsat berilgan materiallar ko'rinadi. Ruxsatsiz uchrashuv ro'yxatda ko'rinmaydi va unga to'g'ridan-to'g'ri kirish rad etiladi.

## CAP — Yozib olish

### FR-CAP-001 — Brauzer mikrofonidan yozish va tiklash

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Qilingan qismi: brauzerda MediaRecorder bilan yozish (ovoz chastotalari real vaqtda ko'rinadi), keyin faylni yuklash va qayta ishlash. Qoldirilgan qismi: WebSocket oqimi, qisman transkript, sahifa yangilanishi yoki uzilishdan tiklanish.

**Ishtirokchi** — Yozishga ruxsati bor foydalanuvchi  
**Manba** — Asl topshiriq (§§ 1, 2.1)  
**Ustuvorlik** — Majburiy asos

Tizim mikrofon ruxsatini tekshirishi, aniq "boshlash" va "to'xtatish" tugmalarini berishi, WebSocket orqali yozishi va sahifa yangilanganda yoki aloqa uzilganda yozilgan audioni saqlab qolishi kerak.

**Qabul mezonlari** — Ruxsat berilmasa, yozish bloklanadi va uni qanday yoqish tushuntiriladi. Boshlash va to'xtatish yozuv chegarasini aniq ko'rsatadi. Sahifa yangilangandan yoki aloqa uzilgandan keyin tiklash o'sha yozuvni audio takrorlanmasdan davom ettiradi va tiklab bo'lmaydigan bo'shliq bo'lsa, buni ochiq aytadi.

### FR-CAP-002 — Yozuvni yuklash

> **Amalga oshirilgan (2026-12-01).** Audio (MP3, WAV, M4A, OGG, FLAC, WEBM) va video (MP4, MOV, MKV, WEBM) 2 GB gacha. Video bo'lsa, meeting sahifasida video ko'rsatiladi, AI faqat ovoz bilan ishlaydi.

**Ishtirokchi** — Yuklashga ruxsati bor foydalanuvchi  
**Manba** — Asl topshiriq (§§ 1, 2.1)  
**Ustuvorlik** — Majburiy asos

Tizim MP3, WAV, M4A, OGG, MP4 va WEBM yuklashlarni qabul qilishi, yuklanish jarayonini ko'rsatishi, yuborishdan oldin bekor qilishga ruxsat berishi va tugallangan yuklashlarni asinxron qayta ishlashi kerak.

**Qabul mezonlari** — Har bir formatdagi test fayli jarayonni ko'rsatadi va qayta ishlangandan keyin ijro qilsa bo'ladigan media va transkript beradi. Yuklashni bekor qilish qayta ishlash job'ini yaratmaydi. Muvaffaqiyatsiz yuklash sababini yoki tiklash qadamini ko'rsatadi.

### FR-CAP-003 — O'zimizning uchrashuvni yozib olish

> **Phase B'ga qoldirilgan (2026-11-27).** LiveKit orqali o'zimizning uchrashuvlar Phase A tugab, ko'rib chiqilgandan keyin keladi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A bu talabga to'sqinlik qilmasligi kerak.

**Ishtirokchi** — Vakolatli tashkilotchi yoki yozuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim ruxsat berilgan LiveKit uchrashuvlarini yozib olishi va tanlangan integratsiya qo'llab-quvvatlasa, har bir ishtirokchining audio trekini alohida saqlashi kerak.

**Qabul mezonlari** — Ruxsat berilgan yozuv o'z uchrashuvidan ochiladi. Faqat qo'shilish yozuvni boshlay olmaydi. Trek qo'llab-quvvatlansa, ko'p ishtirokchili test alohida, kimga tegishliligi aniq treklarni saqlaydi. Qo'llab-quvvatlanmasa, mavjud yozish rejimi ko'rsatiladi.

### FR-CAP-004 — Tashqi uchrashuvni yozib olish

> **Amalga oshirilgan (2026-12-01).** Attendee orqali. Google Meet va Microsoft Teams amalda tasdiqlangan, Zoom'ga Zoom ilova kalitlari kerak ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)). Bot faqat audio (MP3) yozadi.

**Ishtirokchi** — Yozib olishni so'rashga vakolatli foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim ruxsat berilgan tashqi yozib olishni tasdiqlangan meeting bot provayderi orqali so'rashi kerak. Asosiy provayder — dasturchi tasdiqlagan Attendee: o'zimiz joylashtiramiz (self-hosted) va provider adapter orqali ulaymiz; muqobillar — Recall.ai va Vexa. Tizim tugallangan mediani kerakli workspace'ga import qilishi va provayderning hayot sikli signallari orqali qo'shilish, kutish, yozish, tugash va xato holatlarini kuzatishi kerak.

**Qabul mezonlari** — Kiritilgan bot qo'shilishdan yozishga va tugashga o'tadi, shundan keyin ruxsat berilgan yozuv kerakli workspace'da qayta ishlashga tayyor bo'ladi. Kirishga ruxsat kutayotgan bot, agar provayder buni ko'rsatsa, "kutmoqda" holatini ko'rsatadi. Xato holatida nima qilish kerakligi aytiladi. Tasdiqlanmagan o'tishlar muvaffaqiyatli deb ko'rsatilmaydi. Bog'liq bo'lmagan yoki takroriy hodisalar ruxsatsiz yoki takroriy yozuv yaratmaydi. Bir xil yozib olish uchun takroriy yoki bir vaqtdagi so'rovlar ko'pi bilan bitta faol bot yaratadi. Yozishga ruxsat berilmasa, bu nima qilish kerakligi bilan ko'rsatiladi. Yozuv provayder tomonida o'chirilishidan oldin OnMeeting'ning himoyalangan xotirasiga saqlanadi. Imkoniyatlar faqat provayder bilan tekshirilgan meeting platformalari uchun qabul qilinadi.

### FR-CAP-005 — Chrome extension orqali yozish

> **Olib tashlangan (2026-11-27).** Chrome extension mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Yozishga ruxsati bor, tizimga kirgan foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim Chrome extension orqali ruxsat berilgan tab va mikrofon audiosini yozishi, popup yopilgandan keyin ham yozishni davom ettirishi va uni ruxsat berilgan workspace'ga yuklashi kerak.

**Qabul mezonlari** — Faqat tab, faqat mikrofon va aralash yozuvlarda faqat ruxsat berilgan manbalar bo'ladi. Popup yopilsa, yozish davom etadi, qayta ochilganda joriy holat ko'rinadi. Davom ettirish yoki manzilni o'zgartirish yuklash ruxsatini qayta tekshiradi.

### FR-CAP-006 — Rozilik va yozib olish holati

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Rozilik dalili, rozilikni qaytarib olish va kech qo'shilganlar qoidalari yo'q (DEC-005).

**Ishtirokchi** — Vakolatli yozuvchi va ta'sirlangan ishtirokchilar  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim tasdiqlangan rozilik qoidalarini qo'llashi, yozish holati va uzilishlarni ko'rsatishi, imkon bo'lsa tiklashi va tiklab bo'lmaydigan bo'shliqlarni ochiq aytishi kerak.

**Qabul mezonlari** — Kerakli rozilik bo'lmasa, yozish bloklanadi. Boshlanish, uzilish, davom etish yoki xato va to'xtash tegishlicha ko'rinadi. Tiklash yozilgan audioni takrorlamasdan saqlaydi. Tiklab bo'lmaydigan bo'shliqlar joyi yoki ma'lum hajmi bilan ko'rsatiladi. Rozilikni qaytarib olish va kech qo'shilish tasdiqlangan siyosat bo'yicha hal qilinadi.

### FR-CAP-007 — Yagona qabul qilish oqimi

> **Yangilangan (2026-11-27).** Phase A'dagi yozib olish usullari: brauzer mikrofoni (`FR-CAP-001`), yuklash (`FR-CAP-002`) va tashqi meeting bot (`FR-CAP-004`). LiveKit orqali yozish (`FR-CAP-003`) Phase B'da qo'shiladi. Chrome extension (`FR-CAP-005`) olib tashlangan. Quyidagi "barcha besh usul" endi faol usullarni bildiradi.
>
> **Amalga oshirilgan (2026-12-01).** Bot, mikrofon va fayl yuklash bitta Meeting Intelligence graph'idan o'tadi.

**Ishtirokchi** — Vakolatli yozuvchi, yuklovchi yoki integratsiya xizmati  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim barcha besh yozib olish usulidan kelgan yozuvlarni bir xil media qayta ishlash va workspace'da ko'rib chiqish oqimiga yo'naltirishi kerak.

**Qabul mezonlari** — Har bir usuldan muvaffaqiyatli test yozuvi manbasi, ruxsat berilgan workspace'i, qayta ishlash holati va tayyor bo'lganda qayta ishlangan materiallarga kirish bilan yozuv yaratadi.

### FR-CAP-008 — Yozib oluvchi botni oshkor qilish

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Bot meeting'ga "OnMeeting yozuvchi" nomi bilan kiradi. Chatga ogohlantirish yuborish va boshqa oshkor qilish choralari yo'q.

**Ishtirokchi** — Yozib olishni so'rashga vakolatli foydalanuvchi va uchrashuv ishtirokchilari
**Manba** — OnMeeting kengaytmasi (2026-11-27 da qo'shilgan, ADR-0007)
**Ustuvorlik** — Phase A

Tizim meeting botni yozib oluvchi sifatida aniq tanib bo'ladigan qilishi kerak: tasdiqlangan bot nomi bilan va, platforma va provayder qo'llab-quvvatlasa, tasdiqlangan chat xabari bilan. Shuningdek, so'rov beruvchiga yozib olish holatini ko'rsatishi kerak.

**Qabul mezonlari** — Bot sozlangan, oshkor qilingan nom bilan qo'shiladi. Qo'llab-quvvatlansa, sozlangan yozib olish haqidagi xabar qo'shilgandan keyin bir marta chatga yoziladi. Platformada yozishga ruxsat berilmasa, so'rov beruvchiga nima qilish kerakligi bilan ko'rsatiladi. Xabar yo'qligi yozishni bloklaydimi-yo'qmi, buni rozilik siyosati (DEC-005) hal qiladi.

## MED — Media qayta ishlash

### FR-MED-001 — Mediani tekshirish va audioni tayyorlash

> **Amalga oshirilgan (2026-12-01).** ffmpeg bilan mono 16 kHz MP3'ga normallashtirish, video oqimini aniqlash.

**Ishtirokchi** — Vakolatli yuklovchi yoki yozib olish xizmati  
**Manba** — Asl topshiriq (§§ 2.1, 5, 6)  
**Ustuvorlik** — Majburiy asos

Tizim kiruvchi mediani tekshirishi, videodan audioni ajratib olishi, audioni nutqni qayta ishlash uchun normallashtirishi va asl mediani saqlashi kerak.

**Qabul mezonlari** — To'g'ri video qayta ishlasa bo'ladigan audio beradi va asl video sifatida mavjud bo'lib qoladi. Buzilgan yoki qo'llab-quvvatlanmaydigan kontent "muvaffaqiyatli" holatsiz, nima qilish kerakligini aytadigan xato beradi.

### FR-MED-002 — Uzun yozuvlarni bo'laklash va vaqtni moslashtirish

> **Amalga oshirilgan (2026-12-01).** Yozuv ~2 daqiqalik bo'laklarga pauzalardan bo'linadi, bo'laklar 4 tadan parallel transkript qilinadi, vaqt belgilari umumiy vaqtga qaytariladi.

**Ishtirokchi** — Vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§§ 2.1, 5)  
**Ustuvorlik** — Majburiy asos

Tizim ko'p soatlik yozuvlarni worker resurslari va nutq provayderi so'rov chegaralari doirasida qayta ishlashi kerak: imkon bo'lsa nutqdagi pauzalarda bo'laklashi va umumiy vaqt belgilarini qayta tiklashi kerak.

**Qabul mezonlari** — Bitta nutq so'rovidan katta bo'lgan ko'p soatlik test fayli kelishilgan test resurslari doirasida tugaydi. Bo'lak chegaralaridan oldin va keyingi nazorat belgilari asl ijro bilan kelishilgan xato chegarasida mos keladi.

### FR-MED-003 — Asinxron job'lar va xatolar haqida xabar

> **Amalga oshirilgan (2026-12-01).** Celery job'lari. Meeting holati, xato sababi va graph'ning joriy qadami UI'da ko'rinadi.

**Ishtirokchi** — Vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§§ 2.1, 5)  
**Ustuvorlik** — Majburiy asos

Tizim yozuvlarni asinxron qayta ishlashi va navbatda, qayta ishlanmoqda, tugadi hamda nima qilish kerakligi aytilgan xato holatlarini ko'rsatishi kerak.

**Qabul mezonlari** — Uzun yozuvni yuborish qayta ishlash tugashidan oldin javob qaytaradi. Foydalanuvchi uning jarayon holatini, muvaffaqiyatli natijani yoki ataylab xato kiritilgandan keyin xato holatini ko'ra oladi.

### FR-MED-004 — Qayta urinish va idempotent qayta ishlash

> **Amalga oshirilgan (2026-12-01).** LangGraph checkpoint xato bergan qadamdan davom ettiradi. Bajarilgan qadamlar takrorlanmaydi. Qotib qolgan meeting 15 daqiqadan keyin qayta navbatga qo'yiladi.

**Ishtirokchi** — Vakolatli foydalanuvchi yoki qayta ishlash xizmati  
**Manba** — Asl topshiriq (§§ 5, 6)  
**Ustuvorlik** — Majburiy asos

Tizim xatolardan yoki prompt, model va spiker o'zgarishlaridan keyin qayta urinish va qayta ishlashni qo'llab-quvvatlashi kerak, bunda transkript bo'laklari yoki vazifalar takrorlanmasligi kerak.

**Qabul mezonlari** — To'xtab qolgan ishni qayta urinish yoki bir xil qayta ishlash so'rovini takrorlash bitta amaldagi natijalar to'plamini beradi: takroriy segment yoki vazifa bo'lmaydi, asl yozuv saqlanib qoladi.

## STT — Transkripsiya (nutqni matnga aylantirish)

### FR-STT-001 — Oqimli (streaming) va yakuniy transkriptlar

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Oqimli va qisman transkript yo'q, transkript yozuv tugagach tayyorlanadi.

**Ishtirokchi** — Jonli yozayotgan vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§§ 1, 2.1)  
**Ustuvorlik** — Majburiy asos

Tizim brauzerda yozish davomida bo'lak-bo'lak qisman (partial) transkriptlarni ko'rsatishi va qisman natijani vaqt belgili yakuniy transkript matni bilan almashtirishi kerak.

**Qabul mezonlari** — Jonli audio test yozish to'xtashidan oldin qisman matn beradi. Yakuniy matn qisman matndan ajralib turadi va yakuniy natija vaqtinchalik bo'laklarni takrorlamaydi.

### FR-STT-002 — Vaqt belgili paketli (batch) transkripsiya

> **Amalga oshirilgan (2026-12-01).** Kompaniya serverining `zehn-whisper` modeli, segment va so'z vaqtlari bilan ([ADR-0012](../adr/0012-company-ai-server-provider.md)).

**Ishtirokchi** — Vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§§ 1, 2.1, 2.2)  
**Ustuvorlik** — Majburiy asos

Tizim yozuvlarni fonda transkripsiya qilishi va media vaqt chizig'ida tartiblangan, vaqt belgili segmentlar yaratishi kerak.

**Qabul mezonlari** — Oldindan yozilgan test fayli to'g'ri boshlanish va tugash vaqtiga ega yakuniy segmentlar beradi va ular, bo'lak chegaralaridan keyin ham, tegishli audioga to'g'ri keladi.

### FR-STT-003 — Transkripsiya xatosidan tiklanish

> **Amalga oshirilgan (2026-12-01).** 429, 503 va 504 javoblarida qayta urinish, STT so'roviga 180 soniya chegarasi, xato bo'lsa "Qayta ishlash" tugmasi.

**Ishtirokchi** — Vakolatli foydalanuvchi yoki qayta ishlash xizmati  
**Manba** — Asl topshiriq (§§ 2.1, 5, 6)  
**Ustuvorlik** — Majburiy asos

Tizim transkripsiya xatolarini ko'rsatishi va tiklasa bo'ladigan qayta ishlashni yozuvni yo'qotmasdan davom ettirishi yoki qayta urinishi kerak.

**Qabul mezonlari** — Nutq provayderi ish o'rtasida xato bersa, yozuv saqlanib qoladi, xato ko'rinadi va muvaffaqiyatli qayta urinish bitta to'liq transkript beradi.

## SPK — Spikerlar bilan ishlash

### FR-SPK-001 — Diarization va noma'lum spikerlar

> **Amalga oshirilgan (2026-12-01).** Har bir so'z o'sha paytda gapirgan odamga beriladi: bot meeting'larida platforma hodisalaridan yoki ishtirokchilarning alohida ovozidan, mikrofon yozuvlarida butun yozuv bo'yicha diarizatsiyadan (Speaker 1, 2…).

**Ishtirokchi** — Vakolatli uchrashuv tekshiruvchisi  
**Manba** — Asl topshiriq (§§ 1, 2.2)  
**Ustuvorlik** — Majburiy asos

Tizim spikerlarning navbatlarini ajratishi, transkript segmentlariga nom (label) biriktirishi va mos kelmagan spikerlarni tahrirlasa bo'ladigan umumiy nomlar bilan ko'rsatishi kerak.

**Qabul mezonlari** — Ko'p spikerli test alohida spiker navbatlarini beradi va mos kelmagan spikerni "noma'lum" yoki umumiy nom bilan qoldiradi.

### FR-SPK-002 — Ovozni ro'yxatdan o'tkazish va moslashtirish

> **Yangilangan (2026-11-27).** Ro'yxatdan o'tkazish imkoniyat sifatida majburiy bo'lib qoladi. Bot orqali yozilgan uchrashuvlar uchun u ixtiyoriy, chunki platformadagi ishtirokchi ismlari tekshirilmagan nom sifatida ishlatilishi mumkin (`FR-SPK-004`).
>
> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Ovoz namunasi va moslashtirish yo'q. Kompaniya serveri `speaker_embeddings` va `speaker_profiles` ni qo'llaydi.

**Ishtirokchi** — Ovozini ro'yxatdan o'tkazayotgan foydalanuvchi va vakolatli moslashtirish xizmati  
**Manba** — Asl topshiriq (§§ 1, 2.2, 5)  
**Ustuvorlik** — Majburiy asos

Tizim ixtiyoriy ovoz ro'yxatdan o'tkazishni taklif qilishi, namunaning davomiyligi va buzilishini (clipping) tekshirishi va spiker klasterlarini ruxsat berilgan ro'yxatdan o'tgan profillar bilan moslashtirishi kerak.

**Qabul mezonlari** — Sozlangan sifat chegaralariga mos kelmagan namuna sababi bilan rad etiladi. Ma'lum va mos keladigan namuna ro'yxatdagi nomni oladi, yetarlicha mos kelmasa umumiy nom qoladi. Boshqa foydalanuvchi namunani yoki undan olingan profilni ola olmaydi.

### FR-SPK-003 — Spikerni qayta nomlash va birlashtirish

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Speakerni qayta nomlash va birlashtirish yo'q.

**Ishtirokchi** — Transkriptni tahrirlashga vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§§ 1, 2.2)  
**Ustuvorlik** — Majburiy asos

Tizim spikerlarni qo'lda qayta nomlash va birlashtirishga ruxsat berishi hamda o'zgarishlarni transkript nomlari va qidiruv metama'lumotlariga yetkazishi kerak.

**Qabul mezonlari** — Spikerlar qayta nomlangan yoki birlashtirilgandan keyin tegishli transkript segmentlari yangi nomni ko'rsatadi va qayta ishlash tugagach, spiker bo'yicha qidiruv o'zgarishni aks ettiradi.

### FR-SPK-004 — Meeting platformasidagi ishtirokchi ismlari

> **Amalga oshirilgan (2026-12-01).** Ismlar Attendee'ning ishtirokchilar va hodisalar API'sidan olinadi. Qatnashchilar ro'yxati ham saqlanadi (`meeting_participants`, [ADR-0013](../adr/0013-attendee-integration-in-practice.md)).

**Ishtirokchi** — Vakolatli uchrashuv tekshiruvchisi va qayta ishlash xizmati
**Manba** — OnMeeting kengaytmasi (2026-11-27 da qo'shilgan, ADR-0007)
**Ustuvorlik** — Phase A

Bot orqali yozilgan uchrashuvlar uchun tizim meeting platformasidagi ishtirokchi ismlarini o'zining diarization natijasi bilan birga **tekshirilmagan** spiker nomlari sifatida taklif qilishi kerak. Bunday uchrashuvlarda ovozni ro'yxatdan o'tkazish ixtiyoriy bo'lib qoladi.

**Qabul mezonlari** — Platforma ismlaridan olingan nomlar manbasi bilan belgilanadi. Tekshiruvchi ularni boshqa nomlar kabi qayta nomlashi yoki birlashtirishi mumkin (`FR-SPK-003`). Ismlar yo'q, noaniq yoki diarization navbatlari bilan moslashtirib bo'lmasa, diarization'ning umumiy nomlari qoldiriladi. Yuklangan va jonli mikrofon yozuvlari faqat diarization va ixtiyoriy ro'yxatdan o'tkazishdan foydalanadi.

**Tekshirilgan provayder faktlari (Attendee, 2026-11-27).**
- `GET /api/v1/bots/{id}/participants` har bir ishtirokchi uchun `id`, `name`, `uuid`, `user_uuid` va `is_host` qaytaradi.
- `participant_events` gapirish boshlanishi va to'xtashini o'z ichiga oladi.
- `websocket_settings.per_participant_audio` har bir ishtirokchi uchun alohida real vaqt audiosini `participant_uuid` bilan belgilab uzatadi. Qaysi platformalarda ishlashi hujjatlarda yozilmagan.
- Saqlangan yozuv (`mp4` yoki `mp3`) aralash (mixed) fayl.
- Attendee'ning o'z transkript gaplarida `speaker_name` bo'ladi, lekin faqat Attendee tomonidagi transkripsiya yoqilganda. Bu esa audioni o'sha transkripsiya provayderiga yuboradi.

Ismlarni diarization navbatlari bilan moslashtirish sifati tekshirilmagan va o'lchanishi kerak.

## TRN — Transkript bilan ishlash sahifasi

### FR-TRN-001 — Sinxron waveform va ijro

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Maxsus audio va video pleyer bor, qaror yoki vazifadan transkriptdagi joyga o'tish mumkin. Transkript qatoriga bosib ijroni o'sha joyga o'tkazish va waveform yo'q.

**Ishtirokchi** — Vakolatli uchrashuv tekshiruvchisi  
**Manba** — Asl topshiriq (§ 1)  
**Ustuvorlik** — Majburiy asos

Tizim spiker nomlari bilan transkript yonida waveform va sinxron media pleyerni ko'rsatishi, har bir tanlanadigan gapdan uning vaqtiga o'tish imkonini berishi kerak.

**Qabul mezonlari** — Gapni tanlash mediani kelishilgan xato chegarasida shu joyga o'tkazadi va ijro paytida tegishli segment ajratib ko'rsatiladi. Audio va video test fayllarini ham ko'rib chiqish mumkin.

### FR-TRN-002 — Transkriptni tuzatish

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Transkriptni tahrirlash yo'q.

**Ishtirokchi** — Transkriptni tahrirlashga vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§ 1)  
**Ustuvorlik** — Majburiy asos

Tizim transkript qatorlarini tuzatishga ruxsat berishi va ularning asl mediaga bog'lanishini saqlashi kerak.

**Qabul mezonlari** — Ruxsat bilan qilingan tahrir transkript qayta ochilganda ko'rinadi va baribir asl joyga o'tkazadi. Faqat o'qish huquqi bor foydalanuvchi tahrirlay olmaydi.

### FR-TRN-003 — Transkript versiyasi va keyingi ma'lumotlarning mosligi

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Transkript versiyalari yo'q.

**Ishtirokchi** — Transkriptni tahrirlashga vakolatli foydalanuvchi va qayta ishlash xizmati  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim transkript tuzatishlari va spiker o'zgarishlarini tegishli qidiruv indekslari va manba havolalariga (citation) yetkazishi, ta'sirlangan AI topilmalarini qayta tekshirishi yoki qayta tekshirilguncha "eskirgan" (stale) deb belgilashi kerak. Tizim avval tasdiqlangan yoki yuborilgan vazifalar va ularning tasdiq yozuvlarini, alohida ruxsat bilan o'zgartirilmasa, saqlab qolishi kerak.

**Qabul mezonlari** — Iqtibos qilingan joyni tahrirlash yoki uning spikerini o'zgartirish qidiruv metama'lumotlarini yangilaydi va ta'sirlangan topilma va havolalarni dalil qayta tekshirilguncha belgilaydi. Hali ham to'g'ri bo'lgan havola ruxsat berilgan joyni ochadi. Tasdiq yoki yuborishdan keyin qayta ishlash tasdiqlangan amal va tashqi vazifani o'zgartirmaydi.

## INT — Uchrashuv tahlili (meeting intelligence)

### FR-INT-001 — Tuzilgan uchrashuv topilmalari

> **Qisman amalga oshirilgan (2026-12-01).** Xulosa, qarorlar va mas'uli bilan vazifalar ajratiladi. Kelishmovchiliklar, xavflar va ochiq savollar hali ajratilmaydi. Ustuvorlik o'zgarmagan.

**Ishtirokchi** — Vakolatli uchrashuv tekshiruvchisi  
**Manba** — Asl topshiriq (§§ 1, 2.3)  
**Ustuvorlik** — Majburiy asos

Tizim, dalil yetarli bo'lsa, qisqa umumiy xulosa (executive summary), qarorlar, kelishmovchiliklar, xavflar, ochiq savollar va mas'uli belgilangan vazifalarni ajratib olishi kerak.

**Qabul mezonlari** — Har bir toifani qamraydigan test manba havolalari bilan bir-biridan ajraladigan natijalar beradi. Mas'ul aniq bo'lmasa, "ko'rsatilmagan" bo'lib qoladi. Dalilsiz va'da "tasdiqlangan" bo'lib ko'rinmaydi.

### FR-INT-002 — Tasdiqlashdan oldin dalilni tekshirish

> **Qisman amalga oshirilgan (2026-12-01).** Har bir qaror va vazifaning iqtibosi transkriptda so'zma-so'z qidiriladi. Topilmasa, model qayta so'raladi (ko'pi bilan 2 urinish), keyin topilma "tekshirilmagan" deb saqlanadi. Ma'no tekshiruvi yo'q. Ustuvorlik o'zgarmagan.

**Ishtirokchi** — Vakolatli tekshiruvchi va tekshiruv workflow'i  
**Manba** — Asl topshiriq (§§ 1, 2.3, 5)  
**Ustuvorlik** — Majburiy asos

Tasdiqlashdan oldin tizim ikki narsani tekshirishi kerak: tasdiqlovchi iqtibos ruxsat berilgan transkriptda haqiqatan bor, va uning konteksti yaratilgan da'vo, qaror, mas'ul tayinlash yoki va'dani ma'no jihatidan qo'llab-quvvatlaydi. Tizim taxminiy gaplar, takliflar va noaniq muddatlarni tasdiqlangan va'dalardan ajratishi kerak.

**Qabul mezonlari** — Tasdiqlangan topilmalar spiker, vaqt belgisi va so'zma-so'z yoki normallashtirilgan iqtibosni ko'rsatadi. To'qib chiqarilgan, ruxsatsiz yoki ma'no jihatidan yetarli bo'lmagan dalil topilmani tasdiqlanmagan holda qoldiradi. Haqiqiy “Mayadan so'rashim mumkin” iqtibosi vazifa Mayaga tegishli ekanini tasdiqlay olmaydi, “balki juma” esa juma kuni muddatini tasdiqlay olmaydi.

### FR-INT-003 — Muddatlarni ajratib olish

> **Hali amalga oshirilmagan (2026-12-01).** Muddatlar alohida ajratilmaydi.

**Ishtirokchi** — Vakolatli uchrashuv tekshiruvchisi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim uchrashuv dalillari aniq qo'llab-quvvatlagan muddatlarni ajratib olishi va manbasini ko'rsatishi, yo'q yoki noaniq muddatlarni esa belgilashi kerak.

**Qabul mezonlari** — Aniq muddat manbasi bilan ko'rsatiladi. Noaniq yoki yo'q sana shunday deb belgilanadi va tasdiqlangan muddatga aylanmaydi.

## TSK — Vazifalarni boshqarish

### FR-TSK-001 — Shaxsiy va jamoa vazifalari chegaralari

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Akkaunt egasi yoki vakolatli jamoa a'zosi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim vakolatli foydalanuvchilarga o'z doirasida shaxsiy va jamoa vazifalarini yaratish, tahrirlash va arxivlash yoki o'chirish imkonini berishi kerak.

**Qabul mezonlari** — Vakolatli foydalanuvchi ruxsat doirasida yarata, tahrirlay va arxivlay yoki o'chira oladi. Faqat o'qiy oladigan foydalanuvchi vazifalarni o'zgartira olmaydi. Shaxsiy vazifalar maxfiy qoladi va jamoa hisobotlariga kirmaydi. Jamoa vazifalari ruxsat berilgan workspace va loyihalar bilan cheklanadi.

### FR-TSK-002 — Vazifa tafsilotlari va hamkorlik

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Vakolatli vazifa tahrirlovchisi yoki ijrochisi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim vazifa ruxsatlari doirasida ijrochi tayinlash, holat, ustuvorlik, muddat, izohlar va harakatlar tarixini qo'llab-quvvatlashi kerak.

**Qabul mezonlari** — Vakolatli foydalanuvchi vazifa maydonlarini o'rnatib, izoh qo'sha oladi. Tarixda kim va nimani o'zgartirgani ko'rinadi, faqat o'qiy oladigan foydalanuvchi yangilay olmaydi.

### FR-TSK-003 — Tasdiqlangan vazifalarni yuborish

> **`FR-OUT-004` bilan almashtirilgan (2026-11-27).** Tekshirilgan vazifalar task-board'ga yuborilmaydi, ular tasdiqlangan recap email ichida yetkaziladi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md), [ADR-0009](../adr/0009-output-delivery.md)). Asl topshiriqdagi side-effect amallar uchun tasdiq talabi (§2.3) `FR-OUT-004` va `FR-APR-001`–`FR-APR-003` orqali bajariladi. Vazifalarni ajratib olish va tekshirish `FR-INT-001` va `FR-INT-002` ostida qoladi.

**Ishtirokchi** — Vakolatli uchrashuv tekshiruvchisi va tayinlangan tasdiqlovchi  
**Manba** — Asl topshiriq (§§ 1, 2.3)  
**Ustuvorlik** — Majburiy asos

Tizim tekshirilgan vazifalarni task-board yoki mock integratsiyaga yuborishdan oldin tasdiqqa taqdim etishi kerak.

**Qabul mezonlari** — Kutilayotgan va rad etilgan vazifalar tashqi vazifa yaratmaydi. Tasdiqlangan vazifa tasdiqlangan manzilga yuboriladi va natija asl vazifaga bog'lanadi.

### FR-TSK-004 — Vazifa integratsiyasi va aylantirish

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Vakolatli vazifa ishtirokchisi va tayinlangan tasdiqlovchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim tasdiqlangan uchrashuv vazifalarini ruxsat berilgan shaxsiy yoki jamoa vazifalariga aylantirishni va joriy ruxsat berilgan vazifa ma'lumotlarini hisobotlarga berishni qo'llab-quvvatlashi kerak.

**Qabul mezonlari** — Aylantirish vazifani tasdiqlangan manzilda manba havolasi bilan yaratadi. Vazifa holati yangilangandan keyingi hisobot joriy ruxsat berilgan yozuvdan foydalanadi. Vazifalarni boshqarish provayderi ochiq qoladi.

### FR-TSK-005 — Loyihalarni tashkil qilish va vazifa ko'rinishlari

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan. Uchrashuv va hujjatlar uchun loyiha bo'yicha tartiblash workspace va resurs ruxsatlari ostida qoladi.

**Ishtirokchi** — Vakolatli loyiha menejeri yoki vazifalarni ko'ruvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: o'rta

Tizim ruxsat bilan loyiha yaratish va tashkil qilishni, vazifalarni ro'yxat, Kanban doska yoki ikkalasida ko'rsatishni va ijrochi, holat, ustuvorlik va muddat bo'yicha filtrlashni qo'llab-quvvatlashi kerak.

**Qabul mezonlari** — Loyiha yaratishga ruxsati bor foydalanuvchi loyiha yaratib, unda ruxsat berilgan vazifalarni tartiblay oladi. Vakolatli ko'ruvchi qo'llab-quvvatlanadigan ko'rinishda alohida va birlashtirilgan filtrlarni qo'llay oladi. Natijalarda ko'ruvchi doirasidan tashqaridagi vazifalar bo'lmaydi.

### FR-TSK-006 — Mavjud bo'lmagan yoki eskirgan vazifa ma'lumotlari

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Vakolatli vazifa ko'ruvchisi yoki hisobot so'rovchisi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim mavjud bo'lmagan yoki eskirgan tashqi vazifa ma'lumotlarini aniqlashi va ularni vazifa ko'rinishlari, analitika yoki hisobotlarda joriy ma'lumot sifatida ko'rsatmasligi kerak.

**Qabul mezonlari** — Tashqi manba ishlamasa yoki ma'lumot yangiligini aniqlab bo'lmasa, interfeys yoki javob bu cheklovni aytadi. Oldin olingan ma'lumot ko'rsatilsa, u ma'lum olingan vaqti yoki "yangiligi noma'lum" deb belgilanadi. Muvaffaqiyatli joriy o'qish joriy hisobotni tiklaydi.

## DOC — Bilimlar bazasi

### FR-DOC-001 — Hujjat yuklash va indekslash

> **Amalga oshirilgan (2026-12-01).** PDF, DOCX, TXT va Markdown, 25 MB gacha. MinIO'da saqlanadi va `zehn-embed` bilan indekslanadi.

**Ishtirokchi** — Hujjat qo'shishga vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§§ 1, 2.4)  
**Ustuvorlik** — Majburiy asos

Tizim yuklangan PDF, DOCX, TXT va Markdown hujjatlarini object storage'da saqlashi va ularning mazmunini tugallangan transkriptlar bilan birga indekslashi kerak.

**Qabul mezonlari** — Har bir formatdagi to'g'ri test fayli saqlanadi va qabul qilingandan keyin manba havolasi bilan qidiruvda topiladi. Ruxsatsiz foydalanuvchilar uning mazmunini ola olmaydi.

### FR-DOC-002 — Hujjatni qabul qilish holati va manbalarni boshqarish

> **Amalga oshirilgan (2026-12-01).** Holatlar: navbatda, qayta ishlanmoqda, tayyor, xato (sababi bilan). Qayta ishlash va o'chirish bor, o'chirilgan hujjat qidiruvdan darhol chiqadi.

**Ishtirokchi** — Hujjat qo'shishga yoki boshqarishga vakolatli foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: o'rta

Tizim hujjatlarni asinxron qabul qilishi, manba va qayta ishlash holatini ko'rsatishi va ruxsat bilan qayta ishlash va o'chirishni qo'llab-quvvatlashi kerak.

**Qabul mezonlari** — Foydalanuvchilar yuklash muvaffaqiyatli yoki muvaffaqiyatsiz bo'lganini ko'radi va xato bergan manbani qayta ishlay oladi. O'chirilgan manbani, hatto eski indeks yozuvi qolgan bo'lsa ham, ochib yoki qidiruvda ishlatib bo'lmaydi.

## RAG — Qidiruv

### FR-RAG-001 — Gibrid qidiruv va reranking

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Vektor qidiruv (pgvector, 30 nomzod) va `zehn-rerank` (eng yaxshi 5 tasi) ishlaydi. Kalit so'z (full-text) qidiruvi qoldirilgan.

**Ishtirokchi** — Qidiruv yoki yordamchidan foydalanuvchi vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§ 2.4)  
**Ustuvorlik** — Majburiy asos

Tizim tugallangan uchrashuv transkriptlari va loyiha hujjatlari bo'ylab kalit so'z va semantik moslik bilan qidirishi, keyin natijalarni qayta tartiblashi (reranking) kerak.

**Qabul mezonlari** — Nazorat qilinadigan test ikkala manba turi bo'yicha ham aniq so'z, ham ma'no bo'yicha mos natijalarni beradi va qaytgan natijalar sozlangan reranking'ni aks ettiradi.

### FR-RAG-002 — Metama'lumot bo'yicha filtrlash

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Sana, speaker, teg va manba turi filtrlari yo'q.

**Ishtirokchi** — Qidiruv yoki yordamchidan foydalanuvchi vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§ 2.4)  
**Ustuvorlik** — Majburiy asos

Tizim qidiruvni sana oralig'i, spiker, uchrashuv tegi yoki loyiha va manba turi bo'yicha filtrlashi kerak.

**Qabul mezonlari** — Har bir filtr va birlashtirilgan filtr mos kelmaydigan test fayllarini chiqarib tashlaydi va mos keladiganlarini qoldiradi.

### FR-RAG-003 — Ruxsatni hisobga oladigan qidiruv

> **Amalga oshirilgan (2026-12-01).** Qidiruv faqat foydalanuvchining workspace'i ichida bajariladi.

**Ishtirokchi** — Qidiruv yoki yordamchidan foydalanuvchi vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§§ 2.4, 5)  
**Ustuvorlik** — Majburiy asos

Tizim qidiruv va dalil yetkazishni so'rovchi kirish huquqiga ega manbalar bilan cheklashi kerak.

**Qabul mezonlari** — So'rovga juda mos kelsa ham, cheklangan hujjat na mazmun, na havola, na parcha beradi. Ruxsat berilgan test fayllari qaytishi mumkin, manbaga ruxsat bekor qilinsa, keyingi qidiruvda u chiqmaydi.

### FR-RAG-004 — Bosiladigan manba havolalari

> **Qisman amalga oshirilgan (2026-12-01).** Manba meeting yoki hujjatlar sahifasini ochadi. Transkriptdagi aniq vaqtga yoki audio parchaga o'tish yo'q.

**Ishtirokchi** — Qidiruv yoki yordamchidan foydalanuvchi vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§§ 1, 2.4)  
**Ustuvorlik** — Majburiy asos

Tizim javoblarga havolalar (citation) biriktirishi kerak. Havola joriy ruxsat tekshirilgandan keyin tegishli media parchasini yoki hujjat qismini ochadi.

**Qabul mezonlari** — Uchrashuv havolasini bosish iqtibos qilingan vaqt yoki parchani ijro qiladi. Hujjat havolasini bosish o'sha qismni ochadi. Oldin ishlagan havola ruxsat bekor qilingandan keyin rad etiladi.

## AST — AI yordamchi

### FR-AST-001 — Uchrashuvlar bo'ylab matnli va jonli ovozli Q&A

> **Ovozli qismi hozirgi doiradan olib tashlangan (2026-11-28, DEC-016 yopilgan).** Oldingi izoh, 2026-11-27: manbali **matnli** Q&A doirada qoladi (P0). Jonli **ovozli** qism keyinga qoldirilgan: bu original-task §2.4 va §8.6 dan og'ish, mentorning yozma roziligi kutilmoqda (DEC-016, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).
>
> **Amalga oshirilgan (2026-12-01).** Matnli qismi: chat, manbali javoblar, Markdown, sanani tushunish (bugungi sana va oxirgi meeting'lar kontekstda).

**Ishtirokchi** — Vakolatli workspace foydalanuvchisi  
**Manba** — Asl topshiriq (§§ 1, 2.4)  
**Ustuvorlik** — Majburiy asos

Tizim faol uchrashuvsiz, ruxsat berilgan uchrashuv transkriptlari va loyiha hujjatlari bo'ylab mustaqil matnli va jonli ovozli Q&A berishi kerak. Ovozli rejimda WebSocket speech-to-text va sintez qilingan javoblar ishlatiladi.

**Qabul mezonlari** — Faol uchrashuvdan tashqarida foydalanuvchi matn yoki ovoz bilan so'rab, manbali javob oladi. Ovozli rejim kirishni oqim bilan uzatadi va sintez qilingan javobni ijro qiladi.

### FR-AST-002 — Ovozli javobni bo'lib qo'yish

> **Hozirgi doiradan olib tashlangan (2026-11-28, dasturchi qarori).** Jonli ovozli Q&A hozircha rejalashtirilmagan. Bu original-task §2.4, §6 va §8.6 dan yozib qo'yilgan og'ish bo'lib qoladi (DEC-016, yopilgan). Yangi qaror bilan keyinroq qaytishi mumkin. Text-to-speech qismini `FR-AST-007` saqlab qoladi.

> **Keyinga qoldirilgan (2026-11-27).** Jonli ovozli Q&A keyingi bosqichga qoldirildi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Bu original-task §2.4 va §8.6 dan og'ish, mentorning yozma roziligi kutilmoqda (DEC-016).

**Ishtirokchi** — Ovozli yordamchidan foydalanuvchi vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§ 2.4)  
**Ustuvorlik** — Majburiy asos

Tizim jonli ovozli Q&A paytida javobni bo'lib qo'yishni (barge-in) qo'llab-quvvatlashi kerak.

**Qabul mezonlari** — Javob ijro bo'layotganda gapirish shu javobni to'xtatadi va foydalanuvchiga keyingi savolni berish imkonini beradi.

### FR-AST-003 — So'rov doirasi: uchrashuv yoki workspace

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Chat doim butun workspace bo'yicha qidiradi, bitta meeting doirasi yo'q.

**Ishtirokchi** — Yordamchidan foydalanuvchi vakolatli foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim foydalanuvchilarga yordamchi so'rovlari uchun uchrashuv yoki workspace doirasini tanlash imkonini berishi kerak.

**Qabul mezonlari** — Uchrashuv doirasidagi so'rovlar tanlangan ruxsat berilgan uchrashuvdan foydalanadi. Workspace doirasidagi so'rovlar shu workspace'dagi bir nechta ruxsat berilgan uchrashuv va hujjatlardan foydalana oladi. Hech qaysi doira boshqa workspace'dan qidirishga ruxsat bermaydi.

### FR-AST-004 — Joriy vazifalar bo'yicha so'rovlar va backend tool ruxsati

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan. Yordamchining har bir tool chaqiruvini backend tekshirishi `NFR-SEC-006` bo'yicha majburiy bo'lib qoladi.

**Ishtirokchi** — Vakolatli foydalanuvchi va doirasi cheklangan AI xizmat identifikatori  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim doirasi cheklangan tool'lar orqali joriy ruxsat berilgan vazifa ma'lumotlaridan mustaqil hisobot berishi kerak. Maxfiy ma'lumot olishdan, modelga oshkor qilishdan va har bir tool bajarilishidan oldin backend ruxsatni tekshiradi.

**Qabul mezonlari** — Matnli yoki ovozli hisobot indekslashdan keyin qilingan vazifa yangilanishini aks ettiradi va maxfiy shaxsiy vazifalarni jamoa jamlari va tafsilotlaridan chiqarib tashlaydi. Admin imtiyozini da'vo qiladigan prompt backend tekshiruvlarini aylanib o'ta olmaydi. Mavjud bo'lmagan yoki eskirgan ma'lumotlar FR-TSK-006 bo'yicha hal qilinadi.

### FR-AST-005 — Shaxsiy suhbatlar tarixi

> **Amalga oshirilgan (2026-12-01).** Har bir foydalanuvchining chatlari alohida saqlanadi, "Yangi chat" va o'chirish bor. Chatda oldingi savollar hisobga olinadi.

**Ishtirokchi** — Yordamchidan foydalanuvchi vakolatli foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: o'rta

Tizim foydalanuvchilarga joriy manba ruxsatlari doirasida o'zlarining shaxsiy suhbatlar tarixini qayta ochish imkonini berishi kerak.

**Qabul mezonlari** — Boshqa foydalanuvchi suhbatni ocha olmaydi. Manbaga kirish huquqi yo'qolgandan keyin cheklangan tarix yoki havolalar ko'rsatilmaydi.

### FR-AST-006 — Dalilga asoslanish va noaniqlik

> **Amalga oshirilgan (2026-12-01).** Model faqat raqamlangan manbalardan javob beradi. Manba topilmasa, "yetarli ma'lumot topilmadi" deydi.

**Ishtirokchi** — Matnli yoki ovozli yordamchidan foydalanuvchi vakolatli foydalanuvchi  
**Manba** — Asl topshiriq (§§ 1, 2.4)  
**Ustuvorlik** — Majburiy asos

Tizim faktik javoblarni ruxsat berilgan manba havolalariga asoslashi va mavjud dalil so'ralgan xulosani qo'llab-quvvatlamasa, noaniqlikni aytishi kerak.

**Qabul mezonlari** — Dalili bor savolga bosiladigan dalil bilan javob qaytadi. Dalil yetarli bo'lmasa yoki qarama-qarshi bo'lsa, javob bo'shliqni ko'rsatadi va asossiz xulosani fakt sifatida aytmaydi.

### FR-AST-007 — Javoblarni ovozda o'qib berish

> **Amalga oshirilgan (2026-12-01).** "Eshitish" tugmasi javobni kompaniya serverining TTS'i bilan o'qiydi, Markdown belgilari o'qilmaydi.

**Ishtirokchi** — Yordamchidan foydalanuvchi vakolatli foydalanuvchi
**Manba** — Asl topshiriq (§ 2.4, text-to-speech qismi) va OnMeeting kengaytmasi. 2026-11-28 da qo'shilgan.
**Ustuvorlik** — P0

Tizim foydalanuvchiga xabar oxiridagi "tinglash" (listen) tugmasi orqali yordamchining istalgan javobini sintez qilingan nutq sifatida tinglash imkonini berishi kerak. Bu xulosa audiosi bilan bir xil TTS provayderidan foydalanadi.

**Qabul mezonlari** — Har bir matnli javobda, jumladan "dalil yetarli emas" javobida ham, tinglash tugmasi bo'ladi. Ijro aynan ekrandagi javob matnini o'qiydi va AI yaratgan nutq deb belgilanadi. TTS xato bersa, matnli javob o'zgarmasdan qoladi va qayta urinish tugmasi ko'rsatiladi. Savolni ovoz bilan berish va javobni bo'lib qo'yish keyinga qoldirilgan bo'lib qoladi (DEC-016).

## REP — AI jamoa vakili

### FR-REP-001 — O'zimizning uchrashuvda ovoz bilan qatnashish

> **Olib tashlangan (2026-11-27).** Yo'q a'zolar o'rniga AI gapirishi mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Vakolatli ishtirokchi va doirasi cheklangan AI xizmat identifikatori  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim yordamchiga o'zimizning uchrashuvlarda ovoz bilan interaktiv qatnashish va ruxsat berilgan jamoa vazifalari, oldingi uchrashuvlar va loyiha hujjatlari haqidagi savollarga javob berish imkonini berishi kerak.

**Qabul mezonlari** — O'zimizning uchrashuvda ruxsat berilgan og'zaki savolga yordamchining alohida identifikatoridan og'zaki javob keladi. Tashqi uchrashuvlarda gapirish hozirgi doiradan tashqarida va faqat provayder qo'llab-quvvatlashi tasdiqlansa va aniq ruxsat berilsa ko'rib chiqilishi mumkin.

### FR-REP-002 — Yo'q jamoa a'zosi haqida dalilga asoslangan hisobot

> **Olib tashlangan (2026-11-27).** Yo'q a'zolar o'rniga AI gapirishi mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Hisobot so'rashga vakolatli foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim yo'q jamoa a'zolari haqida joriy ruxsat berilgan vazifa yozuvlari va manbasi ko'rsatilgan uchrashuv yoki hujjat dalillari asosida, kimga tegishliligi va noaniqlik aniq ko'rsatilgan holda hisobot berishi kerak.

**Qabul mezonlari** — Hisobot o'zgargan vazifa holatini aks ettiradi, oldingi gaplarni joriy yozuvlardan ajratadi va bo'shliqlarni ko'rsatadi. Jamoa a'zosi nomidan gapirish yoki uning nomidan va'da berish so'rovlari na o'zini boshqa odam deb ko'rsatishga, na yangi va'daga olib keladi.

### FR-REP-003 — Umumiy ovozli auditoriya ruxsati

> **Olib tashlangan (2026-11-27).** Yo'q a'zolar o'rniga AI gapirishi mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan. Agar umumiy og'zaki javoblar Phase B bilan qaytsa, yangi talab yoziladi.

**Ishtirokchi** — Vakolatli so'rovchi va mo'ljallangan tinglovchilar  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim umumiy og'zaki javoblarga qidiruv va ijrodan oldin so'rovchi va mo'ljallangan tinglovchilar ruxsatlarining kesishmasi bo'yicha ruxsat berishi va auditoriya o'zgarganda kirishni qayta baholashi kerak.

**Qabul mezonlari** — Ruxsatsiz mehmon tinglayotgan bo'lsa, cheklangan vazifa haqidagi savol cheklangan og'zaki kontent bermaydi. Auditoriya noma'lum bo'lsa, oshkor qilish bloklanadi. Yangi qo'shilgan tinglovchi tufayli auditoriya tekshiruvi o'tmasa, ijro to'xtaydi yoki berilmaydi.

## APR — Inson tasdig'i

### FR-APR-001 — Ko'rib chiqish va qaror qabul qilish

> **Olib tashlangan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** Recap email olib tashlangani uchun tasdiqlanadigan tashqi amal qolmadi. Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Vakolatli so'rovchi va tayinlangan inson-tasdiqlovchi  
**Manba** — Asl topshiriq (§§ 1, 2.3, 5)  
**Ustuvorlik** — Majburiy asos

Tizim taklif qilingan tashqi yoki side-effect amallarni dalili va manzili bilan ko'rsatishi hamda bajarishdan oldin aniq tasdiqlash yoki rad etishni qo'llab-quvvatlashi kerak.

**Qabul mezonlari** — Tekshiruvchi taklif qilingan recap, nashr yoki vazifa yuborishni ko'rib chiqib, tasdiqlashi yoki rad etishi mumkin. Kutilayotgan yoki rad etilgan taklif hech qanday tashqi ta'sir bermaydi.

### FR-APR-002 — Saqlanadigan tasdiq holati

> **Olib tashlangan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Tayinlangan inson-tasdiqlovchi va bajaruvchi xizmat  
**Manba** — Asl topshiriq (§ 5)  
**Ustuvorlik** — Majburiy asos

Tizim tasdiq kutish holatlari va qarorlarni server va worker qayta ishga tushganda ham saqlashi kerak.

**Qabul mezonlari** — Taklif kutilayotgan paytda xizmatlarni qayta ishga tushirish uni bajarmasdan tiklaydi. Qarorni yozib, qayta ishga tushirish shu qaror va unga bog'liq amalni saqlab qoladi.

### FR-APR-003 — Tuzatishlar, ruxsat va ikki marta bajarilishning oldini olish

> **Olib tashlangan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Vakolatli so'rovchi, tayinlangan tasdiqlovchi va bajaruvchi xizmat  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: yuqori

Tizim takliflarga ruxsat berilgan tuzatishlarni kiritishga imkon berishi, tasdiqni aniq amal, manzil va qabul qiluvchilarga bog'lashi, ruxsatlarni qayta tekshirishi va ikki marta bajarilishining oldini olishi kerak.

**Qabul mezonlari** — Tasdiqdan keyingi tahrir o'zgargan amal uchun yangi tasdiq talab qiladi. Bajarishdan oldin ruxsat bekor qilinsa, amal bloklanadi. Bir xil tasdiqlangan amalni takroran bajarish so'rovlari yoki qayta urinishlar ko'pi bilan bitta tashqi ta'sir beradi.

## OUT — Uchrashuv natijalari va ularni yetkazish

2026-11-27 da qo'shilgan ([ADR-0007](../adr/0007-phase-a-scope-refocus.md), [ADR-0008](../adr/0008-meeting-output-files.md), [ADR-0009](../adr/0009-output-delivery.md)).

### FR-OUT-001 — Transkript fayli

> **Amalga oshirilgan (2026-12-01).** `GET .../meetings/{id}/transcript.json`: meeting ma'lumoti va segmentlar (speaker, vaqt, matn).

**Ishtirokchi** — Vakolatli uchrashuv tekshiruvchisi
**Manba** — OnMeeting kengaytmasi
**Ustuvorlik** — Phase A

Tizim har bir transkript versiyasi uchun JSON transkript fayli yaratishi kerak. Unda uchrashuv metama'lumotlari, har bir nom manbasi ko'rsatilgan spikerlar ro'yxati va boshlanish vaqti, tugash vaqti, spiker va matnli tartiblangan segmentlar bo'ladi.

**Qabul mezonlari** — Qayta ishlangan test hujjatlashtirilgan sxemaga mos keladigan va ekrandagi transkript bilan bir xil JSON fayl beradi. Transkript tuzatilgandan keyin yangi versiya uchun yangi fayl yaratiladi, eski fayl esa o'z versiyasiga bog'langanicha qoladi.

### FR-OUT-002 — Xulosa audio fayli

> **Amalga oshirilgan (2026-12-01).** Xulosa, qarorlar va vazifalar `omnivoice` TTS bilan MP3 qilinadi va maxsus pleyerda tinglanadi.

**Ishtirokchi** — Vakolatli uchrashuv tekshiruvchisi va qayta ishlash xizmati
**Manba** — OnMeeting kengaytmasi
**Ustuvorlik** — Phase A

Tizim saqlangan xulosa matnidan AI provider gateway orqali text-to-speech yordamida uchrashuv xulosasining MP3 audio variantini sintez qilishi va o'qilgan matnni audio bilan birga saqlashi kerak.

Qo'llab-quvvatlanadigan tillar: o'zbek, rus va ingliz (DEC-015).

**Qabul mezonlari** — Qayta ishlangan test o'zbek, rus va ingliz tilidagi uchrashuvlar uchun manba matni saqlangan va ko'rsatilgan MP3 beradi. Tasdiqlanmagan topilmalar tasdiqlangan deb o'qilmaydi. Audio AI yaratgan deb belgilanadi. Xulosa o'zgarsa, yangi audio fayl yaratiladi. TTS xatosi qayta urinish tugmasi bilan ko'rsatiladi va transkript yoki matnli xulosani bloklamaydi.

### FR-OUT-003 — Natijalarni platformada ko'rish

> **Amalga oshirilgan (2026-12-01).** Meeting sahifasi: xulosa, tekshirilgan topilmalar, transkript, qatnashchilar, asl yozuv (yoki video), yuklab olish.

**Ishtirokchi** — Uchrashuvni ko'rishga vakolatli foydalanuvchi
**Manba** — OnMeeting kengaytmasi
**Ustuvorlik** — Phase A

Tizim uchrashuv sahifasida spiker nomlari bilan transkript, xulosa, topilmalar va xulosa audiosi pleyerini ko'rsatishi hamda transkript fayli va xulosa audiosini ruxsat bilan yuklab olishga imkon berishi kerak.

**Qabul mezonlari** — Vakolatli ko'ruvchi natijalarni o'qiy, tinglay va yuklab ola oladi. Uchrashuvga kirish huquqi yo'q foydalanuvchi na kontent, na fayl, na havola oladi. Yuklab olish havolalari qisqa muddatli va hech qanday saqlash yo'li yoki kalitini ko'rsatmaydi.

### FR-OUT-004 — Tasdiqlangan recap emailni yetkazish

> **Olib tashlangan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** Recap email yuborilmaydi. Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Vakolatli so'rovchi va tasdiqlovchi sifatida workspace Owner'i (DEC-008, 2026-11-28)
**Manba** — Asl topshiriq (§ 2.3, "recap xulosalarini yuborish") va OnMeeting kengaytmasi. `FR-TSK-003` o'rnini egallaydi.
**Ustuvorlik** — Phase A (majburiy tasdiq xatti-harakati)

Tizim xulosa, tekshirilgan qarorlar va tekshirilgan vazifalarni o'z ichiga olgan, uchrashuv natijalariga havolali recap emailni faqat tayinlangan inson aniq mazmun va qabul qiluvchilarni tasdiqlagandan keyin yuborishi kerak.

**Qabul mezonlari**
- Faqat workspace Owner'i tasdiqlay oladi. Member'ning tasdiqlash urinishi rad etiladi.
- Kutilayotgan yoki rad etilgan recap hech narsa yubormaydi.
- Tasdiqlangan recap tasdiqlangan qabul qiluvchilarga, qayta urinish yoki qayta ishga tushishlarda ham, bir marta yuboriladi.
- Tasdiqdan keyin mazmun yoki qabul qiluvchilarni tahrirlash yangi tasdiq talab qiladi.
- Uchrashuvga kirish huquqi yo'q qabul qiluvchilar tasdiqlangan oshkor qilish siyosati ruxsat berganidan ortiq himoyalangan kontent olmaydi.
- Havolalar odatiy holatda tizimga kirishni talab qiladi.

## ANA — Analitika va hisobotlar

### FR-ANA-001 — Uchrashuv va spiker statistikasi

> **Olib tashlangan (2026-11-27).** Analitika mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Vakolatli uchrashuv tekshiruvchisi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: o'rta

Tizim ruxsat berilgan yozuvlar uchun uchrashuv va spikerlarning qatnashish statistikasini ko'rsatishi kerak.

**Qabul mezonlari** — Ma'lum test kelishilgan ta'riflar bo'yicha kutilgan uchrashuv davomiyligi va spikerlar qatnashishini beradi. Spiker nomi o'zgarishi ko'rinishga yetkaziladi, kirish huquqi yo'q uchrashuvlar hisobga olinmaydi.

### FR-ANA-002 — Vazifalar bajarilishi va muddati o'tgan ishlar

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Vazifa yoki loyihani ko'rishga vakolatli foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: o'rta

Tizim joriy ruxsat berilgan vazifalarni boshqarish ma'lumotlaridan bajarilish va muddati o'tgan vazifalarni ko'rsatishi kerak.

**Qabul mezonlari** — Bajarilgan, ochiq va muddati o'tgan vazifalari bor test kelishilgan holat va muddat qoidalariga mos sonlarni beradi. Vazifani yangilash keyingi natijalarni o'zgartiradi, bog'liq bo'lmagan va maxfiy shaxsiy vazifalar jamoa ko'rsatkichlariga kirmaydi.

### FR-ANA-003 — Ruxsatlarni hisobga oladigan jamoa hisobotlari

> **Olib tashlangan (2026-11-27).** Analitika mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Ishtirokchi** — Jamoa hisobotini so'rashga yoki olishga vakolatli foydalanuvchi  
**Manba** — OnMeeting kengaytmasi  
**Ustuvorlik** — Taklif: o'rta

Tizim jamoa hisobotlarini joriy manba, loyiha va qabul qiluvchi ruxsatlari doirasida yaratishi va yetkazishi kerak, jumladan uchrashuvdan tashqaridagi matnli va ovozli so'rovlar uchun.

**Qabul mezonlari** — Turli loyiha doirasidagi foydalanuvchilar o'z doirasi bilan cheklangan natijalar oladi. Manbaga kirish huquqini yo'qotgan qabul qiluvchi ta'sirlangan hisobot mazmunini ola olmaydi, manba havolalari ochilganda tekshiriladi.

## Hal qilinmagan funksional qarorlar

| Soha | Ko'rib chiqiladigan qarorlar |
| --- | --- |
| MVP va integratsiyalar | Kengaytmalar ketma-ketligini belgilash, Attendee meeting bot integratsiyasini har bir maqsadli platformada tekshirish va qo'llab-quvvatlanadigan brauzer muhitlarini tasdiqlash. Vazifalarni boshqarish olib tashlandi, LiveKit uchrashuvlari Phase B'ga o'tkazildi (ADR-0007). Tashqi uchrashuvlarda ovoz bilan qatnashish doiradan tashqarida. |
| Akkauntlar va workspace boshqaruvi | Ro'yxatdan o'tishni tasdiqlash, akkauntni tiklash, sessiya muddati va bekor qilish vaqti, egalar soni va tiklash, taklifnoma muddati va vakolat berish qoidalarini belgilash. |
| Loyiha va tashqi kirish (loyiha doirasi olib tashlangan, mehmonlar Phase B'da, 2026-11-28) | Loyihaga biriktirish va meros olish, bo'lishish qoidalari, tashqi shaxsni tekshirish, mehmon muddati, uchrashuvdan keyingi kirish va provayder tomonidagi kirish bekor qilinishi faol sessiyalarga qanday ta'sir qilishini belgilash. |
| Yozib olish va maxfiylik | Har bir manba uchun ogohlantirish, rozilik dalili, rozilikni qaytarib olish va kech qo'shilish, saqlash muddati va o'chirish, ovoz moslashtirish doirasi va yozishni tiklash kutilmalari, o'zimizning treklar mavjudligi va botning qo'llab-quvvatlanadigan hayot sikli signallarini belgilash. |
| Media va nutq sifati | Qo'llab-quvvatlanadigan tillar, yuklash chegaralari, test fayllari uzunligi, worker resurslari, vaqt belgilari xato chegaralari, ovoz namunasi va moslashtirish chegaralari va qabul qilinadigan tiklash va kechikish maqsadlarini kelishish. |
| Dalil va bilimlar hayot sikli | Transkript va hujjat versiyalari tekshirilgan topilmalar, havolalar, indekslar va oldingi javoblarga qanday ta'sir qilishini va o'chirilgan yoki kirib bo'lmaydigan manbalar qanday ko'rinishini belgilash. |
| Yordamchi auditoriyasi va tarix (umumiy ovozli auditoriya: Phase B) | Mo'ljallangan auditoriyani qanday aniqlash, maxfiy davomiy savollar va auditoriya o'zgarishini qanday hal qilish, manba ruxsati o'zgargandan keyin tarix va hisobotlarni saqlash yoki yashirishni belgilash. |
| Vazifa va analitika ma'nolari — 2026-11-27 da olib tashlangan (ADR-0007) | Vazifa provayderi ma'lumotlari yangiligi mezonlari, loyihalarni tashkil qilish va ko'rinishlar, vazifa holatlarini moslashtirish, muddati yo'q va o'tgan vazifalar qoidalari, vaqt zonalari, uchrashuv davomiyligi va bir vaqtda gapirgan spikerlar qatnashishi va mavjud bo'lmagan vazifa manbasi haqida qanday xabar berishni belgilash. |
| Tasdiqlar | Nozik amal toifalari, tayinlangan tekshiruvchilar, tasdiq muddati, takliflarni kim tuzata olishi va qachon mustaqil tasdiq talab qilinishini belgilash. |
