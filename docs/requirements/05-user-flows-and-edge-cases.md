# OnMeeting foydalanuvchi oqimlari va chekka holatlar

05-vazifa · Talablar va arxitektura

Oqimlar asl topshiriq, zarur poydevor va OnMeeting kengaytmalari uchun ko'rinadigan xatti-harakatni tasvirlaydi. Aralash oqim topshiriqdagi majburiy asosni saqlaydi va kengaytmaga oid aniqlashtirishlarni alohida ko'rsatadi. Oqim bu yerga kiritilgani faqat qamrovni bildiradi, kengaytmalarni MVP'ga kiritish majburiyatini bermaydi.

Backend har bir himoyalangan amalda 02-vazifadagi ruxsat modelini qo'llaydi. Uchrashuvga kiritish, yozib olish, materiallarga kirish, AI'ga oshkor qilish va tashqi bajarish alohida-alohida ruxsatnomalarni talab qiladi. Doirasi cheklangan integratsiya yoki AI xizmati faqat berilgan vakolat doirasida ishlaydi. Qaysi qadamda maxfiy kontent ishlatilsa, oqimlar tanlangan workspace va joriy ruxsat mavjud deb hisoblaydi. Oddiy (tayyor) imkoniyatlar uchun imkon qadar mavjud xizmatlar va SDK'lardan foydalaniladi.

Doira va cheklovlar manbasi: [asl topshiriq](original-task.md), [mahsulot g'oyasi](01-product-vision.md), [foydalanuvchi rollari](02-user-roles.md), [funksional talablar](03-functional-requirements.md), [nofunksional talablar](04-non-functional-requirements.md).

> **Amalga oshirish holati (2026-12-01).** Oqimlar va chekka holatlar ostida holat belgisi bor ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md), [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)). Belgisi yo'q oqimlar avvalgi holatida qoladi: almashtirilgan, Phase B yoki olib tashlangan. Chekka holatlar avtomatik testlar bilan hali tekshirilmagan.

## Foydalanuvchi oqimlari

### UF-001

> **Yangilangan (2026-11-28).** Ro'yxatdan o'tish faqat akkaunt yaratadi. Keyin foydalanuvchi workspace yaratadi yoki unga taklif qilinadi ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).
>
> **Amalga oshirilgan (2026-12-01).** Ro'yxatdan o'tish va kirish. Birinchi kirishda workspace yaratish so'raladi.

**Ro'yxatdan o'tish, tizimga kirish va sessiyani boshqarish** — Tasdiqlangan identifikator yaratish va uning workspace'ini ochish.

- **Asosiy ishtirokchi** — Bo'lajak yoki ro'yxatdan o'tgan foydalanuvchi
- **Yordamchi ishtirokchilar** — Autentifikatsiya xizmati
- **Old shartlar** — Ro'yxatdan o'tish yoki tizimga kirish mavjud.
- **Boshlovchi hodisa** — Foydalanuvchi ro'yxatdan o'tish yoki kirish so'rovini yuboradi.
- **Asosiy muvaffaqiyatli ssenariy** — Bir marta ro'yxatdan o'tish va shaxsiy workspace berish → autentifikatsiya → sessiya ochish → ruxsat berilgan workspace'ni ochish → chiqishda sessiyani yopish.
- **Muqobil oqimlar** — Qaytgan foydalanuvchilar to'g'ridan-to'g'ri kiradi va ruxsat berilgan workspace'lar orasida almasha oladi.
- **Xato va tiklanish** — Noto'g'ri ma'lumotlar sessiya ochmaydi. Muddat tugasa, himoyalangan ishni davom ettirishdan oldin qayta kiriladi.
- **Keyingi holat** — Bitta identifikator va shaxsiy workspace mavjud, himoyalangan amallar amal qiladigan sessiyani talab qiladi.
- **Ruxsat chegarasi** — Backend sessiyani tasdiqlangan akkauntga bog'laydi. Klient yuborgan identifikator uni almashtira olmaydi.
- **Manba** — Poydevor
- **Funksional talablar** — [FR-AUTH-001](03-functional-requirements.md#fr-auth-001--akkauntni-royxatdan-otkazish), [FR-AUTH-002](03-functional-requirements.md#fr-auth-002--tizimga-kirish-va-tasdiqlangan-identifikator), [FR-AUTH-003](03-functional-requirements.md#fr-auth-003--sessiya-hayot-sikli), [FR-WS-001](03-functional-requirements.md#fr-ws-001--shaxsiy-workspace)
- **Nofunksional talablar** — [NFR-SEC-001](04-non-functional-requirements.md#nfr-sec-001--autentifikatsiyalangan-sessiyalar-va-identifikator)

### UF-002

> **UF-003 bilan almashtirilgan (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** Avtomatik shaxsiy workspace yo'q. Faqat yaratuvchisi a'zo bo'lgan workspace shaxsiy bo'lib qoladi.

**Maxfiy shaxsiy workspace** — Shaxsning yozuvlari, suhbatlari va vazifalarini maxfiy saqlash.

- **Asosiy ishtirokchi** — Ro'yxatdan o'tgan foydalanuvchi
- **Yordamchi ishtirokchilar** — Workspace va vazifa xizmatlari
- **Old shartlar** — Amal qiladigan sessiya va shaxsiy workspace mavjud.
- **Boshlovchi hodisa** — Foydalanuvchi o'z shaxsiy workspace'ini tanlaydi.
- **Asosiy muvaffaqiyatli ssenariy** — Workspace'ni ochish → yozuv yoki shaxsiy vazifa qo'shish → uni shaxsiy workspace'dan qayta ochish.
- **Muqobil oqimlar** — Alohida jamoa resursini yaratish uchun jamoa workspace'iga o'tish.
- **Xato va tiklanish** — Boshqa akkauntning, hatto jamoa adminining ham to'g'ridan-to'g'ri kirishi rad etiladi. Kirgandan keyin to'g'ri workspace qayta ochiladi.
- **Keyingi holat** — Resurslar akkaunt egasi doirasida qoladi.
- **Ruxsat chegarasi** — Qo'shimcha inson a'zolar yo'q. Shaxsiy vazifalar hech qachon jamoa hisobotlariga kirmaydi.
- **Manba** — Poydevor va kengaytma
- **Funksional talablar** — [FR-WS-001](03-functional-requirements.md#fr-ws-001--shaxsiy-workspace), [FR-WS-002](03-functional-requirements.md#fr-ws-002--jamoa-workspacelari-va-ular-orasida-almashish), [FR-ACL-001](03-functional-requirements.md#fr-acl-001--foydalanuvchi-va-jamoa-resurslarini-ajratish), [FR-TSK-001](03-functional-requirements.md#fr-tsk-001--shaxsiy-va-jamoa-vazifalari-chegaralari)
- **Nofunksional talablar** — [NFR-SEC-002](04-non-functional-requirements.md#nfr-sec-002--workspace-va-resurslarni-ajratish), [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--ovoz-profillari-va-maxfiy-shaxsiy-vazifalar)

### UF-003

> **Yangilangan (2026-11-28).** Bu oqim endi istalgan workspace'ni yaratishni qamraydi. Owner kimnidir taklif qilmaguncha u shaxsiy bo'lib qoladi. Rollar — Owner va Member. Vakolat berilgan Admin, Project Manager doirasi va Guest a'zoligi endi qo'llanilmaydi ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).
>
> **Qisman amalga oshirilgan (2026-12-01).** Workspace yaratish, ro'yxatdan o'tgan odamni email orqali qo'shish va chiqarish. Taklifnoma yuborish yo'q.

**Jamoa yaratish, taklifnomalar va a'zolik** — Jamoa yaratish va taklif qilinganlarga cheklangan kirish huquqini berish.

- **Asosiy ishtirokchi** — Workspace yaratuvchisi yoki Owner
- **Yordamchi ishtirokchilar** — Vakolat berilgan Admin, taklif qilingan foydalanuvchi
- **Old shartlar** — Yaratuvchi tizimga kirgan.
- **Boshlovchi hodisa** — Foydalanuvchi jamoa workspace'ini yaratadi.
- **Asosiy muvaffaqiyatli ssenariy** — Jamoani yaratish va egalikni o'rnatish → ruxsat bilan taklifnoma yuborish → taklif qilingan qabul qiladi → jamoaga o'tish → ruxsat berilgan resurslarni ko'rsatish.
- **Muqobil oqimlar** — Vakolat berilgan Admin o'z vakolati doirasida taklifnomalarni boshqaradi. Foydalanuvchi bir nechta jamoada turli rollarga ega bo'lishi mumkin.
- **Xato va tiklanish** — Muddati o'tgan yoki bekor qilingan taklifnomalar rad etiladi. Vakolatli taklif qiluvchi yangisini yuborishi mumkin. Yagona ega chiqib ketmoqchi bo'lsa, egalik saqlanadi.
- **Keyingi holat** — A'zolik va rol faqat shu jamoaga tegishli.
- **Ruxsat chegarasi** — Project Manager amallari loyiha doirasida qoladi. Guest a'zoligi faqat ruxsat berilgan resurslarni ko'rsatadi.
- **Manba** — Poydevor va kengaytma
- **Funksional talablar** — [FR-WS-002](03-functional-requirements.md#fr-ws-002--jamoa-workspacelari-va-ular-orasida-almashish), [FR-WS-003](03-functional-requirements.md#fr-ws-003--taklifnomalar-va-azolik-hayot-sikli), [FR-WS-004](03-functional-requirements.md#fr-ws-004--egalikni-himoyalash-boyicha-taklif-qilingan-qoidalar), [FR-WS-005](03-functional-requirements.md#fr-ws-005--jamoaga-minimal-azolik-berish), [FR-ACL-002](03-functional-requirements.md#fr-acl-002--workspace-rollari-va-har-bir-resurs-boyicha-tekshiruv), [FR-ACL-003](03-functional-requirements.md#fr-acl-003--project-manager-doirasi), [FR-ACL-004](03-functional-requirements.md#fr-acl-004--mehmon-va-tashqi-ishtirokchilarning-kirishi)
- **Nofunksional talablar** — [NFR-SEC-002](04-non-functional-requirements.md#nfr-sec-002--workspace-va-resurslarni-ajratish), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--imtiyozli-kirish-va-qayta-tekshirish)

### UF-004

> **Phase B'ga qoldirilgan (2026-11-27).** LiveKit orqali o'zimizning uchrashuvlar Phase A tugab, ko'rib chiqilgandan keyin keladi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A bu talabga to'sqinlik qilmasligi kerak.

**LiveKit orqali o'zimizning uchrashuv** — O'zimizning audio/video uchrashuvni tashkil qilish va unda qatnashish.

- **Asosiy ishtirokchi** — Vakolatli tashkilotchi (host)
- **Yordamchi ishtirokchilar** — Moderator, a'zo, tashqi ishtirokchi
- **Old shartlar** — Tashkilotchi uchrashuv yaratishi va ishtirokchilarni taklif qilishi mumkin.
- **Boshlovchi hodisa** — Tashkilotchi xona yaratadi.
- **Asosiy muvaffaqiyatli ssenariy** — Xona yaratish → taklif qilish → kiritishni tekshirish → qo'shilish → ruxsat berilgan mikrofon, kamera va ulashish tugmalaridan foydalanish → moderatsiya qilish yoki chiqish → uchrashuvni yopish.
- **Muqobil oqimlar** — Tashqi ishtirokchilar shu uchrashuvga berilgan ruxsatnoma orqali qo'shiladi. Vakolatli yozuvchi tegishli rozilikdan keyin yozishni boshlashi mumkin, qo'llab-quvvatlansa alohida treklar bilan.
- **Xato va tiklanish** — Media ruxsati rad etilsa, tegishli tugmalar o'chadi. Noto'g'ri kiritish kirishni rad etadi. Yopilgan xonalarga qo'shilib bo'lmaydi.
- **Keyingi holat** — Uchrashuv yopiladi va tugallangan yozuv qabul qilish oqimiga kiradi.
- **Ruxsat chegarasi** — Kiritish, media uzatish, moderatsiya, yozib olish va materiallarga kirish — alohida ruxsatlar.
- **Manba** — Kengaytma
- **Funksional talablar** — [FR-MTG-001](03-functional-requirements.md#fr-mtg-001--xona-yaratish-va-taklif-qilish), [FR-MTG-002](03-functional-requirements.md#fr-mtg-002--ishtirokchining-media-boshqaruvi), [FR-MTG-003](03-functional-requirements.md#fr-mtg-003--ishtirokchilarni-boshqarish-va-uchrashuv-hayot-sikli), [FR-ACL-004](03-functional-requirements.md#fr-acl-004--mehmon-va-tashqi-ishtirokchilarning-kirishi), [FR-CAP-003](03-functional-requirements.md#fr-cap-003--ozimizning-uchrashuvni-yozib-olish), [FR-CAP-006](03-functional-requirements.md#fr-cap-006--rozilik-va-yozib-olish-holati)
- **Nofunksional talablar** — [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--imtiyozli-kirish-va-qayta-tekshirish), [NFR-PRIV-001](04-non-functional-requirements.md#nfr-priv-001--rozilikni-qollash), [NFR-INT-001](04-non-functional-requirements.md#nfr-int-001--yozib-olish-integratsiyalari-chegaralari)

### UF-005

> **Amalga oshirilgan (2026-12-01).** "Yangi meeting" → havola → bot. Jonli panelda bosqichlar, ishtirokchilar va kim gapirayotgani ko'rinadi. Google Meet va Teams'da tasdiqlangan ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)).

**Tashqi uchrashuvni yozib olish** — Ruxsat berilgan tashqi yozuvni meeting bot orqali import qilish.

- **Asosiy ishtirokchi** — Vakolatli so'rovchi
- **Yordamchi ishtirokchilar** — Tashqi ishtirokchilar va tashkilotchilar, Attendee meeting bot xizmati (asosiy provayder)
- **Old shartlar** — Attendee tekshirilgan konfiguratsiyada maqsadli platformani qo'llab-quvvatlaydi, manzil va rozilik to'g'ri.
- **Boshlovchi hodisa** — So'rovchi tashqi uchrashuvni yozib olish uchun yuboradi.
- **Asosiy muvaffaqiyatli ssenariy** — So'rov va rozilikni tekshirish → yozib olish so'rovini saqlash → takrorga qarshi kalit (deduplication key) bilan bot yaratish → tasdiqlangan qo'shilish, kutish va yozish holatlarini ko'rsatish → provayder bilan tugaganini tasdiqlash → yozuvni himoyalangan xotiraga import qilish → yagona qayta ishlash.
- **Muqobil oqimlar** — Provayder xabar bersa, "kutmoqda" ko'rsatiladi. Tasdiqlanmagan provayder holatlari tasdiqlanmagan bo'lib qoladi.
- **Xato va tiklanish** — Rad etish yoki xatoda nima qilish kerakligi aytilgan holat ko'rsatiladi. Qayta urinish faqat ruxsat bilan va oldingi noaniq holat hal qilingandan keyin. Bot yaratish timeout bo'lsa, yangi bot yuborishdan oldin holat solishtiriladi; yozishga ruxsat berilmasa, bu nima qilish kerakligi bilan ko'rsatiladi.
- **Keyingi holat** — Bitta ruxsat berilgan yozuv import qilinadi yoki aniq xato yoziladi.
- **Ruxsat chegarasi** — Webhook haqiqiyligi tekshiriladi va provayder hodisalari asl so'rov va workspace'ga bog'lanadi. Tashqi uchrashuvda gapirish bu oqimga kirmaydi.
- **Manba** — Kengaytma
- **Funksional talablar** — [FR-CAP-004](03-functional-requirements.md#fr-cap-004--tashqi-uchrashuvni-yozib-olish), [FR-CAP-006](03-functional-requirements.md#fr-cap-006--rozilik-va-yozib-olish-holati), [FR-CAP-007](03-functional-requirements.md#fr-cap-007--yagona-qabul-qilish-oqimi), [FR-ACL-006](03-functional-requirements.md#fr-acl-006--integratsiya-doirasi)
- **Nofunksional talablar** — [NFR-SEC-005](04-non-functional-requirements.md#nfr-sec-005--webhook-haqiqiyligi-va-doirasi), [NFR-INT-001](04-non-functional-requirements.md#nfr-int-001--yozib-olish-integratsiyalari-chegaralari), [NFR-TEST-002](04-non-functional-requirements.md#nfr-test-002--haqiqiy-provayder-bilan-qabul-testlarini-ajratish)

### UF-006

> **Olib tashlangan (2026-11-27).** Chrome extension mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Chrome extension orqali yozish** — Ruxsat berilgan tab va mikrofon manbalarini yozish.

- **Asosiy ishtirokchi** — Tizimga kirgan extension foydalanuvchisi
- **Yordamchi ishtirokchilar** — Chrome extension, qabul qilish xizmati
- **Old shartlar** — Yozish ruxsatlari, rozilik va manzil to'g'ri.
- **Boshlovchi hodisa** — Foydalanuvchi extension'da yozishni boshlaydi.
- **Asosiy muvaffaqiyatli ssenariy** — Ruxsat berilgan manbalar va workspace'ni tanlash → yozish → popup'ni yozishni to'xtatmasdan yopish yoki qayta ochish → yozishni to'xtatish → qabul qilish.
- **Muqobil oqimlar** — Berilgan ruxsatlar doirasida faqat tab, faqat mikrofon yoki ikkalasi.
- **Xato va tiklanish** — Ruxsat yo'qolsa yoki uzilish bo'lsa, holat va tiklab bo'lmaydigan bo'shliq ko'rsatiladi. Davom ettirish yoki yuklash manzilini o'zgartirishdan oldin kirish qayta tekshiriladi.
- **Keyingi holat** — Ruxsat berilgan media to'g'ri workspace'ga bog'lanadi.
- **Ruxsat chegarasi** — Manba ruxsatlari tanlangan audio bilan cheklangan. Manzil ruxsati alohida tekshiriladi.
- **Manba** — Kengaytma
- **Funksional talablar** — [FR-CAP-005](03-functional-requirements.md#fr-cap-005--chrome-extension-orqali-yozish), [FR-CAP-006](03-functional-requirements.md#fr-cap-006--rozilik-va-yozib-olish-holati), [FR-CAP-007](03-functional-requirements.md#fr-cap-007--yagona-qabul-qilish-oqimi), [FR-ACL-006](03-functional-requirements.md#fr-acl-006--integratsiya-doirasi)
- **Nofunksional talablar** — [NFR-REL-001](04-non-functional-requirements.md#nfr-rel-001--sahifa-yangilanishi-va-aloqa-uzilishidan-tiklanish), [NFR-PRIV-001](04-non-functional-requirements.md#nfr-priv-001--rozilikni-qollash), [NFR-INT-001](04-non-functional-requirements.md#nfr-int-001--yozib-olish-integratsiyalari-chegaralari)

### UF-007

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Mikrofon bilan yozish ishlaydi (chastotalar real vaqtda, pauza, tinglab ko'rish), lekin transkript yozuv yuklangandan keyin tayyorlanadi. Oqimli transkript va tiklanish yo'q.

**Brauzer mikrofoni va oqimli transkript** — Nutq bo'yicha bo'lak-bo'lak javob bilan brauzerda yozuv yaratish.

- **Asosiy ishtirokchi** — Vakolatli yozuvchi
- **Yordamchi ishtirokchilar** — Brauzer, nutq xizmati
- **Old shartlar** — Mikrofon ruxsati va tegishli rozilik bor.
- **Boshlovchi hodisa** — Foydalanuvchi "Yozishni boshlash"ni bosadi.
- **Asosiy muvaffaqiyatli ssenariy** — Ruxsatni tekshirish → WebSocket orqali yozish → qisman matnni ko'rsatish → yozishni to'xtatish → asl audioni saqlash va vaqt belgili transkriptni yakunlash.
- **Muqobil oqimlar** — Sahifa yangilangandan yoki aloqa uzilgandan keyin o'sha yozuvga qayta ulanish va tiklasa bo'ladigan bo'laklarni saqlash.
- **Xato va tiklanish** — Ruxsat bo'lmasa, yozish bloklanadi. Umuman yozilmagan audio qayta tiklanmaydi, balki ochiq aytiladi. Transkripsiya xato bersa, audio qayta urinish uchun saqlanadi.
- **Keyingi holat** — Ko'rib chiqsa bo'ladigan yozuv va transkript natijasi yoki ko'rinadigan qayta ishlash holati mavjud.
- **Ruxsat chegarasi** — Yozish va manzil ruxsatlari kirishda va tiklanishda tekshiriladi.
- **Manba** — Asl topshiriq
- **Funksional talablar** — [FR-CAP-001](03-functional-requirements.md#fr-cap-001--brauzer-mikrofonidan-yozish-va-tiklash), [FR-CAP-006](03-functional-requirements.md#fr-cap-006--rozilik-va-yozib-olish-holati), [FR-STT-001](03-functional-requirements.md#fr-stt-001--oqimli-streaming-va-yakuniy-transkriptlar), [FR-STT-003](03-functional-requirements.md#fr-stt-003--transkripsiya-xatosidan-tiklanish)
- **Nofunksional talablar** — [NFR-REL-001](04-non-functional-requirements.md#nfr-rel-001--sahifa-yangilanishi-va-aloqa-uzilishidan-tiklanish), [NFR-DUR-001](04-non-functional-requirements.md#nfr-dur-001--asl-media-butunligi), [NFR-PERF-002](04-non-functional-requirements.md#nfr-perf-002--oqim-streaming-va-ovozli-javob-tezligi)

### UF-008

> **Amalga oshirilgan (2026-12-01).** Audio va video yuklash, fonda qayta ishlash, holat va xato sabablari.

**Audio va video yuklash** — Qo'llab-quvvatlanadigan yozuvni fonda tahlil qilish uchun yuborish.

- **Asosiy ishtirokchi** — Vakolatli yuklovchi
- **Yordamchi ishtirokchilar** — Media qabul qilish xizmati
- **Old shartlar** — Foydalanuvchi tanlangan workspace'ga yuklashi mumkin va qo'llab-quvvatlanadigan faylga ega.
- **Boshlovchi hodisa** — Foydalanuvchi yozuv faylini tanlaydi.
- **Asosiy muvaffaqiyatli ssenariy** — MP3, WAV, M4A, OGG, MP4 yoki WEBM'ni tanlash → yuklanish jarayonini ko'rsatish → to'liq yuklashni qabul qilish → job holatini ko'rsatish.
- **Muqobil oqimlar** — Yuborishdan oldin bekor qilish. Video bo'lsa, asl media saqlanadi va nutqni qayta ishlash uchun audio ajratib olinadi.
- **Xato va tiklanish** — Noto'g'ri media nima qilish kerakligi aytilgan xabar bilan rad etiladi. Uzilgan yuklashni takroriy qayta ishlash job'larisiz qayta urinish mumkin.
- **Keyingi holat** — Bitta qabul qilingan yuklash qayta ishlashga kiradi yoki hech qanday job yaratilmaydi.
- **Ruxsat chegarasi** — Yuklash autentifikatsiya qilinadi va manzilga kirish tekshiriladi. Mediaga kirish alohida ruxsat bilan bo'ladi.
- **Manba** — Asl topshiriq, kengaytma aniqlashtirishlari bilan
- **Funksional talablar** — [FR-CAP-002](03-functional-requirements.md#fr-cap-002--yozuvni-yuklash), [FR-MED-001](03-functional-requirements.md#fr-med-001--mediani-tekshirish-va-audioni-tayyorlash), [FR-MED-003](03-functional-requirements.md#fr-med-003--asinxron-joblar-va-xatolar-haqida-xabar), [FR-MTG-004](03-functional-requirements.md#fr-mtg-004--uchrashuvlar-tarixi-va-tafsilotlari)
- **Nofunksional talablar** — [NFR-PERF-003](04-non-functional-requirements.md#nfr-perf-003--fondagi-qayta-ishlashda-javob-berish), [NFR-PERF-004](04-non-functional-requirements.md#nfr-perf-004--chegaralangan-yuklash-va-katta-fayllarni-qayta-ishlash), [NFR-DUR-001](04-non-functional-requirements.md#nfr-dur-001--asl-media-butunligi)

### UF-009

> **Amalga oshirilgan (2026-12-01).** Meeting Intelligence graph'i: yozuvni olish, qatnashchilar, transkript, indeks, topilmalar, tekshiruv, ovozli xulosa.

**Fonda media qayta ishlash** — Qabul qilingan mediadan sinxron transkript yaratish.

- **Asosiy ishtirokchi** — Yozuvni ko'rib chiquvchi vakolatli foydalanuvchi
- **Yordamchi ishtirokchilar** — Qayta ishlash worker'i, nutq provayderi
- **Old shartlar** — Media qabul qilingan va ruxsat berilgan yozuvga bog'langan.
- **Boshlovchi hodisa** — Qabul qilish job'i ishga tushishga tayyor bo'ladi.
- **Asosiy muvaffaqiyatli ssenariy** — Job holatini ko'rsatish → tekshirish va normallashtirish → uzun mediani bo'laklash → transkripsiya va diarization → umumiy vaqt belgilarini tiklash → ko'rib chiqsa bo'ladigan natijani e'lon qilish.
- **Muqobil oqimlar** — Spiker yoki qo'llab-quvvatlanadigan qayta ishlash yangilanishidan keyin amaldagi natijalarni takrorlamasdan qayta ishlash.
- **Xato va tiklanish** — Ishdan chiqish yoki provayder xatosida asl media saqlanadi va tasdiqlangan chegaralarda tiklanadi yoki qayta urinadi. Moslashtirish yoki qayta ishlashni tugatib bo'lmasa, xato ko'rsatiladi.
- **Keyingi holat** — Foydalansa bo'ladigan transkript mavjud yoki tiklanadigan yoki yakuniy xato ko'rinadi.
- **Ruxsat chegarasi** — Job'lar o'z manba workspace'i doirasida qoladi, yetkazishdan oldin kirish tekshiriladi.
- **Manba** — Asl topshiriq
- **Funksional talablar** — [FR-MED-001](03-functional-requirements.md#fr-med-001--mediani-tekshirish-va-audioni-tayyorlash), [FR-MED-002](03-functional-requirements.md#fr-med-002--uzun-yozuvlarni-bolaklash-va-vaqtni-moslashtirish), [FR-MED-003](03-functional-requirements.md#fr-med-003--asinxron-joblar-va-xatolar-haqida-xabar), [FR-MED-004](03-functional-requirements.md#fr-med-004--qayta-urinish-va-idempotent-qayta-ishlash), [FR-STT-002](03-functional-requirements.md#fr-stt-002--vaqt-belgili-paketli-batch-transkripsiya), [FR-STT-003](03-functional-requirements.md#fr-stt-003--transkripsiya-xatosidan-tiklanish), [FR-SPK-001](03-functional-requirements.md#fr-spk-001--diarization-va-nomalum-spikerlar)
- **Nofunksional talablar** — [NFR-SCALE-002](04-non-functional-requirements.md#nfr-scale-002--worker-parallelligi-va-bosimni-boshqarish-backpressure), [NFR-REL-002](04-non-functional-requirements.md#nfr-rel-002--chegaralangan-qayta-urinishlar-va-timeoutlar), [NFR-DUR-002](04-non-functional-requirements.md#nfr-dur-002--saqlanadigan-job-va-tasdiq-holati), [NFR-AIQ-004](04-non-functional-requirements.md#nfr-aiq-004--umumiy-vaqt-belgilarining-mosligi), [NFR-CONS-001](04-non-functional-requirements.md#nfr-cons-001--idempotent-media-va-transkript-qayta-ishlash)

### UF-010

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Ovozni ro'yxatdan o'tkazish yo'q.

**Ixtiyoriy ovozni ro'yxatdan o'tkazish va moslashtirish** — Rozilik bergan spikerlarni tanish va ovoz profillarini himoyalash.

- **Asosiy ishtirokchi** — Ovozini ro'yxatdan o'tkazayotgan foydalanuvchi
- **Yordamchi ishtirokchilar** — Vakolatli moslashtirish xizmati, transkript tekshiruvchisi
- **Old shartlar** — Foydalanuvchi o'z ro'yxatdan o'tishini o'zi boshqaradi.
- **Boshlovchi hodisa** — Foydalanuvchi ovoz namunasini yuboradi.
- **Asosiy muvaffaqiyatli ssenariy** — Namuna sifatini tekshirish → tasdiqlangan ro'yxatdan o'tishni faollashtirish → ruxsat berilgan spiker klasterlarini solishtirish → yetarli mosliklarni nomlash.
- **Muqobil oqimlar** — Ro'yxatdan o'tishni o'tkazib yuborish yoki noaniq va mos kelmagan spikerlarni umumiy nom bilan qoldirish.
- **Xato va tiklanish** — Yetarli bo'lmagan yoki buzilgan (clipped) namunalar yo'riqnoma bilan rad etiladi. Rozilikni qaytarib olish tegishli siyosat bo'yicha keyingi moslashtirishni o'chiradi.
- **Keyingi holat** — Qabul qilingan ro'yxatdan o'tish faqat ruxsat berilgan doirada mavjud. Noma'lum spikerlarni tahrirlash mumkin bo'lib qoladi.
- **Ruxsat chegarasi** — Workspace rollari boshqa odamning namunalari yoki undan olingan ovoz profiliga kirish huquqini bermaydi.
- **Manba** — Asl topshiriq
- **Funksional talablar** — [FR-SPK-001](03-functional-requirements.md#fr-spk-001--diarization-va-nomalum-spikerlar), [FR-SPK-002](03-functional-requirements.md#fr-spk-002--ovozni-royxatdan-otkazish-va-moslashtirish), [FR-SPK-003](03-functional-requirements.md#fr-spk-003--spikerni-qayta-nomlash-va-birlashtirish)
- **Nofunksional talablar** — [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--ovoz-profillari-va-maxfiy-shaxsiy-vazifalar), [NFR-AIQ-002](04-non-functional-requirements.md#nfr-aiq-002--nutq-va-diarizationni-olchash), [NFR-AIQ-003](04-non-functional-requirements.md#nfr-aiq-003--spikerni-moslashtirish-va-nomalumni-rad-etish)

### UF-011

> **Qisman amalga oshirilgan (2026-12-01).** Transkript, xulosa, qatnashchilar va asl yozuvni ko'rish bor. Transkriptni tahrirlash, speakerni qayta nomlash va sinxron ijro keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).

**Uchrashuvni ko'rib chiqish va transkriptni tahrirlash** — Vaqt belgili uchrashuv yozuvini ko'rib chiqish va tuzatish.

- **Asosiy ishtirokchi** — Vakolatli tekshiruvchi yoki tahrirlovchi
- **Yordamchi ishtirokchilar** — Media pleyer, indekslash va tekshiruv xizmatlari
- **Old shartlar** — Uchrashuv yozuvlari va ruxsat berilgan materiallar mavjud.
- **Boshlovchi hodisa** — Foydalanuvchi ruxsat berilgan uchrashuvlar tarixini ochib, uchrashuvni tanlaydi.
- **Asosiy muvaffaqiyatli ssenariy** — Tafsilotlar, qayta ishlash holati va mavjud bo'lsa ruxsat berilgan uchrashuv va qatnashish statistikasini ko'rish → sinxron waveform va transkriptni ochish → o'sha joyga o'tish uchun gapni tanlash → ruxsat bo'lsa matnni tuzatish yoki spikerlarni qayta nomlash yoki birlashtirish.
- **Muqobil oqimlar** — Faqat o'qiy oladigan tekshiruvchi ruxsat berilgan ijroda harakatlana oladi. Qayta ishlanayotgan yozuv materiallar tayyor bo'lgunicha holatni ko'rsatadi.
- **Xato va tiklanish** — Ruxsatsiz tahrirlar rad etiladi. Ta'sirlangan topilmalar eskirgan deb belgilanadi yoki qayta tekshiriladi, havolalar va qidiruv metama'lumotlari yangilanadi, tasdiqlangan yoki yuborilgan vazifalar saqlanadi.
- **Keyingi holat** — Tuzatilgan yozuv keyingi bosqichlar holati ko'rinadigan holda mavjud.
- **Ruxsat chegarasi** — Uchrashuv metama'lumotlari, media, transkript tahrirlari, havolalar va topilmalar uchun ruxsatlar alohida tekshiriladi.
- **Manba** — Asl topshiriq, kengaytma aniqlashtirishlari bilan
- **Funksional talablar** — [FR-MTG-004](03-functional-requirements.md#fr-mtg-004--uchrashuvlar-tarixi-va-tafsilotlari), [FR-ANA-001](03-functional-requirements.md#fr-ana-001--uchrashuv-va-spiker-statistikasi), [FR-TRN-001](03-functional-requirements.md#fr-trn-001--sinxron-waveform-va-ijro), [FR-TRN-002](03-functional-requirements.md#fr-trn-002--transkriptni-tuzatish), [FR-TRN-003](03-functional-requirements.md#fr-trn-003--transkript-versiyasi-va-keyingi-malumotlarning-mosligi), [FR-SPK-003](03-functional-requirements.md#fr-spk-003--spikerni-qayta-nomlash-va-birlashtirish)
- **Nofunksional talablar** — [NFR-SEC-004](04-non-functional-requirements.md#nfr-sec-004--media-va-kalitlarni-himoyalash), [NFR-AIQ-004](04-non-functional-requirements.md#nfr-aiq-004--umumiy-vaqt-belgilarining-mosligi), [NFR-CONS-002](04-non-functional-requirements.md#nfr-cons-002--versiya-va-yangilik-izchilligi), [NFR-UX-002](04-non-functional-requirements.md#nfr-ux-002--qulay-va-moslashuvchan-boshqaruv-elementlari)

### UF-012

> **Qisman amalga oshirilgan (2026-12-01).** Xulosa, qarorlar va vazifalar iqtibos bilan tekshiriladi. Xavflar, kelishmovchiliklar va ochiq savollar hali ajratilmaydi, ma'no tekshiruvi yo'q.

**Uchrashuv tahlili va dalillar** — Transkriptni tekshirsa bo'ladigan topilmalarga aylantirish va va'dalarni tekshirish.

- **Asosiy ishtirokchi** — Vakolatli uchrashuv tekshiruvchisi
- **Yordamchi ishtirokchilar** — Ajratib olish va tekshiruv workflow'i
- **Old shartlar** — Ruxsat berilgan vaqt belgili transkript mavjud.
- **Boshlovchi hodisa** — Qayta ishlash tahlil bosqichiga yetadi yoki foydalanuvchi qayta ishlashni so'raydi.
- **Asosiy muvaffaqiyatli ssenariy** — Xulosa, qarorlar, kelishmovchiliklar, xavflar, savollar va vazifalarni ajratib olish → tasdiqlovchi iqtibos va spikerni topish → ma'no jihatidan qo'llab-quvvatlashni tekshirish → faqat dalili bor topilmalarni tasdiqlash.
- **Muqobil oqimlar** — Taxminiy mas'ullar, muddatlar va takliflar taxminiy bo'lib qoladi. Dalilsiz topilmalar tasdiqlanmagan bo'lib qoladi.
- **Xato va tiklanish** — Yo'q, to'qilgan yoki ma'no jihatidan yetarli bo'lmagan iqtiboslar tasdiqlashni bloklaydi. Vaqtinchalik xatoda takroriy topilmalarsiz qayta urinish.
- **Keyingi holat** — Topilmalar va dalil holati ko'rinadi, hech qanday tashqi amal bajarilmagan.
- **Ruxsat chegarasi** — Faqat ruxsat berilgan transkript dalillari olinadi, keyingi amallar alohida ruxsat bilan bo'ladi.
- **Manba** — Asl topshiriq, muddat kengaytmasi bilan
- **Funksional talablar** — [FR-INT-001](03-functional-requirements.md#fr-int-001--tuzilgan-uchrashuv-topilmalari), [FR-INT-002](03-functional-requirements.md#fr-int-002--tasdiqlashdan-oldin-dalilni-tekshirish), [FR-INT-003](03-functional-requirements.md#fr-int-003--muddatlarni-ajratib-olish), [FR-MED-004](03-functional-requirements.md#fr-med-004--qayta-urinish-va-idempotent-qayta-ishlash)
- **Nofunksional talablar** — [NFR-AIQ-005](04-non-functional-requirements.md#nfr-aiq-005--ajratib-olish-aniqligi-precision-va-toliqligi-recall), [NFR-AIQ-006](04-non-functional-requirements.md#nfr-aiq-006--iqtibos-va-mano-boyicha-dalil-tekshiruvi), [NFR-CONS-001](04-non-functional-requirements.md#nfr-cons-001--idempotent-media-va-transkript-qayta-ishlash)

### UF-013

> **Olib tashlangan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Inson tasdig'i va amalni yuborish** — Aniq recap email yoki boshqa tashqi amalga ruxsat berish. (2026-11-27 da yangilangan: vazifa yuborish o'rniga tasdiqlangan recap email keladi, `FR-OUT-004`.)

- **Asosiy ishtirokchi** — Tayinlangan inson-tasdiqlovchi
- **Yordamchi ishtirokchilar** — Vakolatli so'rovchi, bajaruvchi xizmat, email provayderi
- **Old shartlar** — Taklif va uning dalillari tasdiqlovchiga ochiq.
- **Boshlovchi hodisa** — So'rovchi amalni ko'rib chiqishga yuboradi.
- **Asosiy muvaffaqiyatli ssenariy** — Dalil, aniq amal, manzil va qabul qiluvchilarni ko'rib chiqish → tasdiqlash → qarorni saqlash → ruxsatlarni qayta tekshirish → bir marta bajarish → natijani bog'lash.
- **Muqobil oqimlar** — Rad etish yoki ruxsat bo'lsa tuzatish va yangilangan taklifni ko'rib chiqish.
- **Xato va tiklanish** — Qayta ishga tushgandan keyin kutilayotgan holat tiklanadi. Eskirgan yoki bekor qilingan tasdiq bloklanadi. Noaniq tashqi natijalar xavfsiz qayta urinishdan oldin solishtiriladi.
- **Keyingi holat** — Tasdiq qarori va bajarish natijasini kuzatish mumkin. Kutilayotgan yoki rad etilgan amallar tashqi ta'sir bermaydi.
- **Ruxsat chegarasi** — Vakolatli inson aynan shu amalni tasdiqlaydi. Bajarish paytida backend so'rovchi va tasdiqlovchini yana tekshiradi.
- **Manba** — Asl topshiriq, kengaytma himoyalari bilan
- **Funksional talablar** — [FR-OUT-004](03-functional-requirements.md#fr-out-004--tasdiqlangan-recap-emailni-yetkazish) (o'rnini egallaydi: [FR-TSK-003](03-functional-requirements.md#fr-tsk-003--tasdiqlangan-vazifalarni-yuborish)), [FR-APR-001](03-functional-requirements.md#fr-apr-001--korib-chiqish-va-qaror-qabul-qilish), [FR-APR-002](03-functional-requirements.md#fr-apr-002--saqlanadigan-tasdiq-holati), [FR-APR-003](03-functional-requirements.md#fr-apr-003--tuzatishlar-ruxsat-va-ikki-marta-bajarilishning-oldini-olish)
- **Nofunksional talablar** — [NFR-DUR-002](04-non-functional-requirements.md#nfr-dur-002--saqlanadigan-job-va-tasdiq-holati), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--imtiyozli-kirish-va-qayta-tekshirish), [NFR-CONS-003](04-non-functional-requirements.md#nfr-cons-003--tasdiq-va-tashqi-bajarilish-izchilligi)

### UF-014

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Shaxsiy va jamoa vazifalarini boshqarish** — Vazifalarni to'g'ri workspace va loyihada tartiblash va yangilash.

- **Asosiy ishtirokchi** — Akkaunt egasi yoki ruxsati bor ishtirokchi
- **Yordamchi ishtirokchilar** — Project Manager, vazifa integratsiyasi
- **Old shartlar** — Foydalanuvchining ruxsat berilgan workspace'i va amal doirasi bor.
- **Boshlovchi hodisa** — Foydalanuvchi vazifalarni ochadi yoki tasdiqlangan vazifani aylantiradi.
- **Asosiy muvaffaqiyatli ssenariy** — Shaxsiy yoki jamoa doirasini tanlash → ruxsat berilgan vazifani yaratish yoki yangilash → ijrochi, holat, ustuvorlik yoki muddatni o'rnatish → izoh qoldirish va harakatlarni ko'rish → qo'llab-quvvatlanadigan ko'rinishda vazifalarni filtrlash.
- **Muqobil oqimlar** — Vakolatli menejerlar loyiha yaratadi. Ruxsati borlar vazifalarni arxivlashi yoki o'chirishi mumkin. Tasdiqlangan vazifalar bog'langan vazifalarga aylanishi mumkin.
- **Xato va tiklanish** — Ruxsatsiz tahrirlar rad etiladi. Provayder ma'lumoti mavjud bo'lmasa yoki eskirgan bo'lsa, cheklov ko'rsatiladi va ruxsatli o'qish orqali qayta urinish qilinadi.
- **Keyingi holat** — Vazifalar va harakatlar faqat ruxsati borlarga ko'rinadi.
- **Ruxsat chegarasi** — Jamoa roli, loyihaga biriktirish va resurs amali alohida tekshiriladi. Shaxsiy vazifalar maxfiy qoladi.
- **Manba** — Kengaytma
- **Funksional talablar** — [FR-TSK-001](03-functional-requirements.md#fr-tsk-001--shaxsiy-va-jamoa-vazifalari-chegaralari), [FR-TSK-002](03-functional-requirements.md#fr-tsk-002--vazifa-tafsilotlari-va-hamkorlik), [FR-TSK-004](03-functional-requirements.md#fr-tsk-004--vazifa-integratsiyasi-va-aylantirish), [FR-TSK-005](03-functional-requirements.md#fr-tsk-005--loyihalarni-tashkil-qilish-va-vazifa-korinishlari), [FR-TSK-006](03-functional-requirements.md#fr-tsk-006--mavjud-bolmagan-yoki-eskirgan-vazifa-malumotlari), [FR-ACL-003](03-functional-requirements.md#fr-acl-003--project-manager-doirasi)
- **Nofunksional talablar** — [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--ovoz-profillari-va-maxfiy-shaxsiy-vazifalar), [NFR-CONS-002](04-non-functional-requirements.md#nfr-cons-002--versiya-va-yangilik-izchilligi), [NFR-INT-002](04-non-functional-requirements.md#nfr-int-002--vazifa-va-ai-provayderlari-chegaralari)

### UF-015

> **Amalga oshirilgan (2026-12-01).** Hujjat yuklash, holat, qayta ishlash, yuklab olish va o'chirish.

**Hujjatlarni qabul qilish** — Ruxsat berilgan loyiha hujjatlarini manba havolalari bilan qidirsa bo'ladigan qilish.

- **Asosiy ishtirokchi** — Hujjat qo'shishga vakolatli foydalanuvchi
- **Yordamchi ishtirokchilar** — Qabul qilish va indekslash xizmatlari
- **Old shartlar** — Loyiha doirasi hujjat yuklashga ruxsat beradi.
- **Boshlovchi hodisa** — Foydalanuvchi qo'llab-quvvatlanadigan loyiha hujjatini yuklaydi.
- **Asosiy muvaffaqiyatli ssenariy** — PDF, DOCX, TXT yoki Markdown'ni qabul qilish → manbani saqlash → qabul qilish holatini ko'rsatish → mazmunni indekslash → ruxsat berilgan parcha havolalarini berish.
- **Muqobil oqimlar** — Vakolatli menejer manbani qayta ishlashi yoki o'chirishi mumkin.
- **Xato va tiklanish** — Noto'g'ri kontent yoki qabul qilish xatolari haqida xabar beriladi. Tuzatilgandan keyin qayta urinish. O'chirilgan yoki ruxsati bekor qilingan manbalar eskirgan indeks yozuvlari bo'lsa ham qidiruvdan chiqarib tashlanadi.
- **Keyingi holat** — Manba vakolatli foydalanuvchilar uchun qidiruvda topiladi yoki uning xatosi ko'rsatiladi.
- **Ruxsat chegarasi** — Manzil, indekslashga kirish va havolani ochish alohida tekshiriladi.
- **Manba** — Asl topshiriq, manbalarni boshqarish kengaytmalari bilan
- **Funksional talablar** — [FR-DOC-001](03-functional-requirements.md#fr-doc-001--hujjat-yuklash-va-indekslash), [FR-DOC-002](03-functional-requirements.md#fr-doc-002--hujjatni-qabul-qilish-holati-va-manbalarni-boshqarish), [FR-RAG-003](03-functional-requirements.md#fr-rag-003--ruxsatni-hisobga-oladigan-qidiruv), [FR-RAG-004](03-functional-requirements.md#fr-rag-004--bosiladigan-manba-havolalari)
- **Nofunksional talablar** — [NFR-SEC-002](04-non-functional-requirements.md#nfr-sec-002--workspace-va-resurslarni-ajratish), [NFR-PRIV-004](04-non-functional-requirements.md#nfr-priv-004--saqlash-muddati-va-ochirishni-qollash)

### UF-016

> **Amalga oshirilgan (2026-12-01).** Chat: manbali javoblar, alohida suhbatlar, sanani tushunish, javobni tinglash. Filtrlar va bitta meeting doirasi keyinga qoldirilgan.

**Uchrashuvlar va hujjatlar bo'ylab matnli Q&A** — Ruxsat berilgan matnli savolga manba havolalari bilan javob berish.

- **Asosiy ishtirokchi** — Yordamchidan foydalanuvchi vakolatli foydalanuvchi
- **Yordamchi ishtirokchilar** — Qidiruv xizmati, doirasi cheklangan AI yordamchi
- **Old shartlar** — Tizimga kirgan foydalanuvchi ruxsat berilgan uchrashuv yoki workspace kontekstini tanlaydi.
- **Boshlovchi hodisa** — Foydalanuvchi uchrashuv kontekstidan tashqarida yoki ichida matnli savol beradi.
- **Asosiy muvaffaqiyatli ssenariy** — Qidiruvga ruxsatni tekshirish → filtrlar va reranking bilan gibrid qidiruv → dalilni baholash → manbali javob qaytarish → ruxsat berilgan parcha yoki matn qismini ochish.
- **Muqobil oqimlar** — Dalil yetarli bo'lmasa yoki qarama-qarshi bo'lsa, noaniqlik aytiladi va foydali bo'lsa kirish mumkin bo'lgan manbalar ko'rsatiladi.
- **Xato va tiklanish** — O'chirilgan yoki kirib bo'lmaydigan manbalar chiqarib tashlanadi. Provayder xatosida ta'sirlangan imkoniyat aytiladi va faqat asoslab bo'ladigan natijalar qaytariladi.
- **Keyingi holat** — Foydalanuvchi asoslangan javob, shartli javob yoki nima qilish kerakligi aytilgan xato oladi.
- **Ruxsat chegarasi** — Manbalar qidiruv va modelga oshkor qilishdan oldin hamda havolalar ochilganda tekshiriladi.
- **Manba** — Asl topshiriq
- **Funksional talablar** — [FR-RAG-001](03-functional-requirements.md#fr-rag-001--gibrid-qidiruv-va-reranking), [FR-RAG-002](03-functional-requirements.md#fr-rag-002--metamalumot-boyicha-filtrlash), [FR-RAG-003](03-functional-requirements.md#fr-rag-003--ruxsatni-hisobga-oladigan-qidiruv), [FR-RAG-004](03-functional-requirements.md#fr-rag-004--bosiladigan-manba-havolalari), [FR-AST-001](03-functional-requirements.md#fr-ast-001--uchrashuvlar-boylab-matnli-va-jonli-ovozli-qa), [FR-AST-003](03-functional-requirements.md#fr-ast-003--sorov-doirasi-uchrashuv-yoki-workspace), [FR-AST-006](03-functional-requirements.md#fr-ast-006--dalilga-asoslanish-va-noaniqlik)
- **Nofunksional talablar** — [NFR-SEC-006](04-non-functional-requirements.md#nfr-sec-006--ai-tool-ruxsati-va-injectionga-chidamlilik), [NFR-AIQ-007](04-non-functional-requirements.md#nfr-aiq-007--reranking-bilan-va-rerankingsiz-qidiruv-sifati), [NFR-AIQ-008](04-non-functional-requirements.md#nfr-aiq-008--javobni-asoslash-havolalar-va-noaniqlik)

### UF-017

> **Keyinga qoldirilgan (2026-11-27).** Jonli ovozli Q&A keyingi bosqichga qoldirildi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Bu original-task §2.4 va §8.6 dan og'ish, mentorning yozma roziligi kutilmoqda (DEC-016).

**Mustaqil jonli ovozli yordamchi** — Faol uchrashuvdan tashqarida ovoz bilan savol berish va ijroni bo'lib qo'yish.

- **Asosiy ishtirokchi** — Yordamchidan foydalanuvchi vakolatli foydalanuvchi
- **Yordamchi ishtirokchilar** — Doirasi cheklangan AI yordamchi, nutq va qidiruv xizmatlari
- **Old shartlar** — Amal qiladigan sessiya, mikrofonga kirish va ruxsat berilgan kontekst.
- **Boshlovchi hodisa** — Foydalanuvchi mustaqil ovozli rejimni boshlaydi.
- **Asosiy muvaffaqiyatli ssenariy** — Nutqni WebSocket orqali yozish → ruxsatni tekshirish va dalil olish → manbali javob yaratish → ijro uchun sintez qilish → bo'lib qo'yish va keyingi savolni boshqarish.
- **Muqobil oqimlar** — O'rniga matndan foydalanish. Jimlik yoki tugallanmagan nutq javobsiz tugashi yoki aniqlashtirishni so'rashi mumkin.
- **Xato va tiklanish** — Aloqa uzilsa, ta'sirlangan ijro to'xtatiladi, uzilgan holat ko'rsatiladi va keyingi himoyalangan savoldan oldin qayta ruxsat tekshiriladi.
- **Keyingi holat** — Og'zaki javob va ruxsat berilgan havolalar mavjud yoki tiklanadigan holat ko'rsatiladi.
- **Ruxsat chegarasi** — Joriy manba ruxsatlari va maxfiy suhbatga kirish qoidalari ishlatiladi.
- **Manba** — Asl topshiriq, maxfiy tarix kengaytmasi bilan
- **Funksional talablar** — [FR-AST-001](03-functional-requirements.md#fr-ast-001--uchrashuvlar-boylab-matnli-va-jonli-ovozli-qa), [FR-AST-002](03-functional-requirements.md#fr-ast-002--ovozli-javobni-bolib-qoyish), [FR-AST-005](03-functional-requirements.md#fr-ast-005--shaxsiy-suhbatlar-tarixi), [FR-AST-006](03-functional-requirements.md#fr-ast-006--dalilga-asoslanish-va-noaniqlik), [FR-RAG-004](03-functional-requirements.md#fr-rag-004--bosiladigan-manba-havolalari)
- **Nofunksional talablar** — [NFR-PERF-002](04-non-functional-requirements.md#nfr-perf-002--oqim-streaming-va-ovozli-javob-tezligi), [NFR-AIQ-009](04-non-functional-requirements.md#nfr-aiq-009--ovoz-kechikishini-baholash), [NFR-UX-002](04-non-functional-requirements.md#nfr-ux-002--qulay-va-moslashuvchan-boshqaruv-elementlari)

### UF-018

> **Olib tashlangan (2026-11-27).** Yo'q a'zolar o'rniga AI gapirishi mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**O'zimizning uchrashuvdagi AI jamoa vakili** — Cheklangan ma'lumotni oshkor qilmasdan va jamoa a'zolari nomidan gapirmasdan savollarga ovoz bilan javob berish.

- **Asosiy ishtirokchi** — Vakolatli uchrashuv ishtirokchisi
- **Yordamchi ishtirokchilar** — Mo'ljallangan tinglovchilar, doirasi cheklangan AI xizmat identifikatori
- **Old shartlar** — Yordamchi o'zimizning uchrashuvga qo'shilishi mumkin va mo'ljallangan tinglovchilarni baholash mumkin.
- **Boshlovchi hodisa** — Ishtirokchi yordamchiga og'zaki savol beradi.
- **Asosiy muvaffaqiyatli ssenariy** — Auditoriyani aniqlash → so'rovchi va tinglovchilar ruxsatlari kesishmasini olish → ruxsat berilgan vazifa, uchrashuv yoki hujjat dalillarini olish → auditoriyani qayta tekshirish → manbasini ko'rsatib gapirish.
- **Muqobil oqimlar** — Cheklangan dalil haqida aytish yoki cheklangan faktlarni ushlab qolish. Tasdiqlangan maxfiy davomiy javob o'zining ruxsat berilgan auditoriyasidan foydalanishi mumkin.
- **Xato va tiklanish** — Tinglovchining kirish huquqini tekshirib bo'lmasa yoki ijro paytida o'zgarsa, javob ushlab qolinadi yoki to'xtatiladi va qayta baholanadi. Yordamchi jamoa a'zosi nomidan va'da bermaydi.
- **Keyingi holat** — Umumiy javob faqat ruxsat berilgan auditoriyaga yetadi yoki nutq ushlab qolinadi.
- **Ruxsat chegarasi** — Yordamchida inson a'zoligi yoki admin imtiyozlari yo'q. Manba, auditoriya, berilgan foydalanuvchi huquqlari va tasdiq siyosatlari amal qiladi.
- **Manba** — Kengaytma
- **Funksional talablar** — [FR-REP-001](03-functional-requirements.md#fr-rep-001--ozimizning-uchrashuvda-ovoz-bilan-qatnashish), [FR-REP-002](03-functional-requirements.md#fr-rep-002--yoq-jamoa-azosi-haqida-dalilga-asoslangan-hisobot), [FR-REP-003](03-functional-requirements.md#fr-rep-003--umumiy-ovozli-auditoriya-ruxsati), [FR-AST-004](03-functional-requirements.md#fr-ast-004--joriy-vazifalar-boyicha-sorovlar-va-backend-tool-ruxsati)
- **Nofunksional talablar** — [NFR-SEC-006](04-non-functional-requirements.md#nfr-sec-006--ai-tool-ruxsati-va-injectionga-chidamlilik), [NFR-PRIV-005](04-non-functional-requirements.md#nfr-priv-005--umumiy-ovozli-auditoriya-maxfiyligi), [NFR-AIQ-010](04-non-functional-requirements.md#nfr-aiq-010--vazifa-hisobotining-yangiligi)

### UF-019

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Joriy vazifalar bo'yicha mustaqil hisobot** — Uchrashuvsiz, ruxsatlarni hisobga olgan holda matnli yoki ovozli bajarilish hisobotini berish.

- **Asosiy ishtirokchi** — Vazifalarni ko'rishga vakolatli foydalanuvchi
- **Yordamchi ishtirokchilar** — Vazifa integratsiyasi, doirasi cheklangan AI yordamchi, vakolatli qabul qiluvchi
- **Old shartlar** — Foydalanuvchi tegishli jamoa yoki loyiha vazifa ma'lumotlariga kira oladi.
- **Boshlovchi hodisa** — Foydalanuvchi mustaqil matnli yoki ovozli rejimdan hisobot so'raydi.
- **Asosiy muvaffaqiyatli ssenariy** — Doirani tekshirish → vazifa tizimidan joriy ma'lumotni o'qish → maxfiy vazifalarni filtrlash → bajarilish va muddati o'tgan ishlarni umumlashtirish → joriy yozuvlarga havola berish → ruxsat berilgan auditoriyaga yetkazish.
- **Muqobil oqimlar** — Oldingi uchrashuvdagi gapni joriy vazifa holati bilan aniq vaqt belgilari va manbasi bilan solishtirish.
- **Xato va tiklanish** — Eskirgan yoki mavjud bo'lmagan ma'lumotda cheklov aytiladi yoki ma'lumot ko'rsatilmaydi. Yo'q jamoa a'zolari haqida dalil yetarli bo'lmasa, noaniqlik aytiladi.
- **Keyingi holat** — Vaqt bo'yicha aniqlangan hisobot faqat ruxsat berilgan auditoriyaga yetkaziladi.
- **Ruxsat chegarasi** — Tool, vazifa, hisobot va qabul qiluvchi kirishi tekshiriladi. Maxfiy shaxsiy vazifalar jamoa hisobotlariga hech narsa qo'shmaydi.
- **Manba** — Kengaytma
- **Funksional talablar** — [FR-TSK-006](03-functional-requirements.md#fr-tsk-006--mavjud-bolmagan-yoki-eskirgan-vazifa-malumotlari), [FR-AST-004](03-functional-requirements.md#fr-ast-004--joriy-vazifalar-boyicha-sorovlar-va-backend-tool-ruxsati), [FR-REP-002](03-functional-requirements.md#fr-rep-002--yoq-jamoa-azosi-haqida-dalilga-asoslangan-hisobot), [FR-ANA-002](03-functional-requirements.md#fr-ana-002--vazifalar-bajarilishi-va-muddati-otgan-ishlar), [FR-ANA-003](03-functional-requirements.md#fr-ana-003--ruxsatlarni-hisobga-oladigan-jamoa-hisobotlari)
- **Nofunksional talablar** — [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--ovoz-profillari-va-maxfiy-shaxsiy-vazifalar), [NFR-AIQ-010](04-non-functional-requirements.md#nfr-aiq-010--vazifa-hisobotining-yangiligi), [NFR-CONS-002](04-non-functional-requirements.md#nfr-cons-002--versiya-va-yangilik-izchilligi)

### UF-020

> **Yangilangan (2026-11-28).** Administrator — bu workspace Owner'i. Guest va uchrashuv ruxsatnomalari Phase B'da ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).
>
> **Qisman amalga oshirilgan (2026-12-01).** Owner workspace nomini o'zgartiradi va a'zolarni boshqaradi. Egalikni o'tkazish va workspace'ni o'chirish yo'q.

**Ruxsatni bekor qilish, rol o'zgarishi va muddat tugashi** — Ruxsat o'zgarganda himoyalangan kirishni to'xtatish.

- **Asosiy ishtirokchi** — Vakolatli administrator yoki ruxsatnoma egasi
- **Yordamchi ishtirokchilar** — Ta'sirlangan foydalanuvchi, bajaruvchi va yetkazuvchi xizmatlar
- **Old shartlar** — Faol a'zolik, rol yoki ruxsatnoma mavjud.
- **Boshlovchi hodisa** — Admin kirishni o'zgartiradi yoki bekor qiladi, yoki ruxsatnoma muddati tugaydi.
- **Asosiy muvaffaqiyatli ssenariy** — O'zgarishni qo'llash → ta'sirlangan so'rovlar, sessiyalar, ijro, hisobotlar, job'lar va kutilayotgan bajarishlarni tegishli qaror nuqtalarida qayta tekshirish → bekor bo'lgan amallarni rad etish.
- **Muqobil oqimlar** — Qolgan qonuniy ruxsatnomalar alohida baholanadi. Yangi taklifnoma yangi ruxsatni talab qiladi.
- **Xato va tiklanish** — Joriy ruxsatni aniqlab bo'lmasa, himoyalangan kirish rad etiladi. Taklif qilingan boshqaruv qoidasi bo'yicha oxirgi egasining egalikni o'tkazmasdan chiqishi rad etiladi.
- **Keyingi holat** — Muddati o'tgan va bekor qilingan huquqlar endi kirish yoki bajarishga ruxsat bermaydi.
- **Ruxsat chegarasi** — Qoidalar inson a'zolar, uchrashuv ruxsatnomalari, integratsiyalar va doirasi cheklangan AI amallariga tegishli.
- **Manba** — Poydevor va kengaytma
- **Funksional talablar** — [FR-ACL-002](03-functional-requirements.md#fr-acl-002--workspace-rollari-va-har-bir-resurs-boyicha-tekshiruv), [FR-ACL-004](03-functional-requirements.md#fr-acl-004--mehmon-va-tashqi-ishtirokchilarning-kirishi), [FR-ACL-005](03-functional-requirements.md#fr-acl-005--ruxsatlarni-qayta-tekshirish), [FR-WS-003](03-functional-requirements.md#fr-ws-003--taklifnomalar-va-azolik-hayot-sikli), [FR-WS-004](03-functional-requirements.md#fr-ws-004--egalikni-himoyalash-boyicha-taklif-qilingan-qoidalar), [FR-APR-003](03-functional-requirements.md#fr-apr-003--tuzatishlar-ruxsat-va-ikki-marta-bajarilishning-oldini-olish)
- **Nofunksional talablar** — [NFR-SEC-002](04-non-functional-requirements.md#nfr-sec-002--workspace-va-resurslarni-ajratish), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--imtiyozli-kirish-va-qayta-tekshirish), [NFR-PRIV-005](04-non-functional-requirements.md#nfr-priv-005--umumiy-ovozli-auditoriya-maxfiyligi)

### UF-021

> **Qisman amalga oshirilgan (2026-12-01).** Platformada ko'rish, JSON transkript va MP3 xulosa ishlaydi. Recap email olib tashlangan ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).

**Uchrashuv natijalari va yetkazish** — Transkript fayli, xulosa va xulosa audiosini olish hamda tasdiqlangan recap email yuborish. 2026-11-27 da qo'shilgan.

- **Asosiy ishtirokchi** — Vakolatli uchrashuv tekshiruvchisi
- **Yordamchi ishtirokchilar** — Tayinlangan tasdiqlovchi, email provayderi, TTS provayderi
- **Old shartlar** — Uchrashuvning qayta ishlangan transkript versiyasi va faol topilmalar to'plami bor.
- **Boshlovchi hodisa** — Qayta ishlash tugaydi yoki tekshiruvchi recap email so'raydi.
- **Asosiy muvaffaqiyatli ssenariy** — Uchrashuv sahifasini ochish → spiker nomlari bilan transkript va xulosani o'qish → xulosa audiosini tinglash → JSON transkript yoki MP3'ni yuklab olish → recap email taklif qilish → tasdiqlovchi mazmun va qabul qiluvchilarni tekshiradi → email bir marta yuboriladi.
- **Muqobil oqimlar** — Emailsiz faqat yuklab olish. Tasdiqlovchi qabul qiluvchilarni tahrirlaydi — bu tasdiq talab qiladigan yangi versiyani yaratadi.
- **Xato va tiklanish** — TTS xatosi qayta urinish tugmasini ko'rsatadi va matnli xulosani ochiq qoldiradi. Email provayderi xatosi yoki timeout'i xavfsiz qayta urinishdan oldin solishtiriladi.
- **Keyingi holat** — Natijalar vakolatli ko'ruvchilar uchun mavjud. Har bir yuborilgan emailni tasdiqqa bog'lab kuzatish mumkin.
- **Ruxsat chegarasi** — Ko'rish va yuklab olish uchun uchrashuvga kirish huquqi. Email uchun tasdiq va oshkor qilish siyosati.
- **Manba** — Asl topshiriq (tasdiq va recap), kengaytma bilan
- **Funksional talablar** — [FR-OUT-001](03-functional-requirements.md#fr-out-001--transkript-fayli), [FR-OUT-002](03-functional-requirements.md#fr-out-002--xulosa-audio-fayli), [FR-OUT-003](03-functional-requirements.md#fr-out-003--natijalarni-platformada-korish), [FR-OUT-004](03-functional-requirements.md#fr-out-004--tasdiqlangan-recap-emailni-yetkazish), [FR-APR-001](03-functional-requirements.md#fr-apr-001--korib-chiqish-va-qaror-qabul-qilish)
- **Nofunksional talablar** — [NFR-PRIV-006](04-non-functional-requirements.md#nfr-priv-006--recap-email-oshkor-qilish-chegaralari), [NFR-AIQ-011](04-non-functional-requirements.md#nfr-aiq-011--xulosa-audiosining-aniqligi), [NFR-CONS-003](04-non-functional-requirements.md#nfr-cons-003--tasdiq-va-tashqi-bajarilish-izchilligi)

## Chekka holatlar

### Autentifikatsiya va ruxsat

#### EC-AUTH-001

> **Amalga oshirilgan (2026-12-01).** 401 javobida frontend foydalanuvchini tizimdan chiqaradi.

**Holat** — Noto'g'ri yoki muddati o'tgan sessiya

- **Kutilgan xatti-harakat** — Himoyalangan amallar rad etiladi va noto'g'ri sessiya bilan kirish tugatiladi.
- **Foydalanuvchiga xabar** — "Tizimga kirish kerak" ko'rsatiladi.
- **Tiklanish** — Davom ettirishdan oldin qayta autentifikatsiya.
- **Ma'lumotlar butunligi va xavfsizlik** — Klient yuborgan identifikator bilan almashtirish qabul qilinmaydi.
- **Bog'liq oqimlar** — [UF-001](#uf-001), [UF-020](#uf-020)
- **Bog'liq talablar** — [FR-AUTH-003](03-functional-requirements.md#fr-auth-003--sessiya-hayot-sikli), [NFR-SEC-001](04-non-functional-requirements.md#nfr-sec-001--autentifikatsiyalangan-sessiyalar-va-identifikator)
- **Taklif qilingan tekshiruv** — Himoyalangan so'rov paytida sessiya muddatini tugatish.

#### EC-AUTH-002

> **Amalga oshirilgan (2026-12-01).** Boshqa workspace resursi uchun 404 qaytadi.

**Holat** — Ruxsatsiz resurs identifikatori

- **Kutilgan xatti-harakat** — So'ralgan amal rad etiladi.
- **Foydalanuvchiga xabar** — Umumiy "kirib bo'lmaydi" natijasi ko'rsatiladi.
- **Tiklanish** — Ruxsat berilgan resursni ochish yoki kirish huquqini so'rash.
- **Ma'lumotlar butunligi va xavfsizlik** — Himoyalangan metama'lumotlar oshkor qilinmaydi.
- **Bog'liq oqimlar** — [UF-002](#uf-002), [UF-011](#uf-011)
- **Bog'liq talablar** — [FR-ACL-001](03-functional-requirements.md#fr-acl-001--foydalanuvchi-va-jamoa-resurslarini-ajratish), [NFR-SEC-002](04-non-functional-requirements.md#nfr-sec-002--workspace-va-resurslarni-ajratish)
- **Taklif qilingan tekshiruv** — Kirib bo'lmaydigan yozuv ID'sini qo'yib ko'rish.

#### EC-AUTH-003

> **Amalga oshirilgan (2026-12-01).** A'zo bo'lmagan workspace uchun 404 qaytadi.

**Holat** — Boshqa workspace'ga kirish urinishi

- **Kutilgan xatti-harakat** — To'g'ridan-to'g'ri kirish, qidiruv va hisobotlar ruxsat berilgan doira bilan cheklanadi.
- **Foydalanuvchiga xabar** — Faqat kirish mumkin bo'lgan natijalar ko'rsatiladi.
- **Tiklanish** — Foydalanuvchi kira oladigan workspace'ga o'tish.
- **Ma'lumotlar butunligi va xavfsizlik** — Hosila natijalar, keshlar va AI so'rovlari orqali oshkor bo'lishning oldi olinadi.
- **Bog'liq oqimlar** — [UF-002](#uf-002), [UF-016](#uf-016), [UF-019](#uf-019)
- **Bog'liq talablar** — [FR-ACL-001](03-functional-requirements.md#fr-acl-001--foydalanuvchi-va-jamoa-resurslarini-ajratish), [FR-RAG-003](03-functional-requirements.md#fr-rag-003--ruxsatni-hisobga-oladigan-qidiruv), [NFR-SEC-002](04-non-functional-requirements.md#nfr-sec-002--workspace-va-resurslarni-ajratish)
- **Taklif qilingan tekshiruv** — Boshqa tenant'ga joylangan o'ziga xos kontentni qidirish.

#### EC-AUTH-004

> **Qisman amalga oshirilgan (2026-12-01).** Keyingi so'rovlar darhol rad etiladi. Ishlab turgan fon job'i to'xtatilmaydi.

**Holat** — Faol ish paytida a'zolik bekor qilindi

- **Kutilgan xatti-harakat** — Ta'sirlangan kirish, kutilayotgan job'lar va bajarish tegishli qaror nuqtasida qayta tekshiriladi.
- **Foydalanuvchiga xabar** — Kirish yo'qolgani yoki amal bloklangani ko'rsatiladi.
- **Tiklanish** — Faqat alohida amal qiladigan ruxsatnoma yoki yangi berilgan kirish bilan davom etish.
- **Ma'lumotlar butunligi va xavfsizlik** — Bekor qilingan huquqlar mediani chiqara olmaydi yoki side-effect bera olmaydi.
- **Bog'liq oqimlar** — [UF-013](#uf-013), [UF-020](#uf-020)
- **Bog'liq talablar** — [FR-ACL-005](03-functional-requirements.md#fr-acl-005--ruxsatlarni-qayta-tekshirish), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--imtiyozli-kirish-va-qayta-tekshirish)
- **Taklif qilingan tekshiruv** — Ijro paytida va bajarish navbatda turganda a'zolikni bekor qilish.

#### EC-AUTH-005

> **Phase B'ga qoldirilgan (2026-11-28, [ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).** Guest va tashqi uchrashuv ruxsatnomalari LiveKit orqali o'zimizning uchrashuvlar bilan qaytadi.

**Holat** — Guest yoki tashqi ruxsatnoma muddati tugadi

- **Kutilgan xatti-harakat** — Yangi qo'shilishlar rad etiladi va muddati o'tgan ruxsatnoma qamragan faol kirish tugatiladi.
- **Foydalanuvchiga xabar** — "Taklifnoma muddati o'tgan" yoki "kirish tugadi" ko'rsatiladi.
- **Tiklanish** — Vakolatli taklif qiluvchi yangi ruxsatnoma berishi mumkin.
- **Ma'lumotlar butunligi va xavfsizlik** — Materiallarga kirish kiritishdan alohida tekshiriladi.
- **Bog'liq oqimlar** — [UF-004](#uf-004), [UF-020](#uf-020)
- **Bog'liq talablar** — [FR-ACL-004](03-functional-requirements.md#fr-acl-004--mehmon-va-tashqi-ishtirokchilarning-kirishi), [FR-ACL-005](03-functional-requirements.md#fr-acl-005--ruxsatlarni-qayta-tekshirish), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--imtiyozli-kirish-va-qayta-tekshirish)
- **Taklif qilingan tekshiruv** — Guest resurs ruxsatnomasi va tashqi uchrashuv ruxsatnomasi muddatini tugatish.

#### EC-AUTH-006

> **Amalga oshirilgan (2026-12-01).** Owner'ni chiqarib bo'lmaydi.

**Holat** — Oxirgi egani chiqarish

- **Kutilgan xatti-harakat** — Taklif qilingan boshqaruv qoidasi bo'yicha chiqish yoki chiqarish rad etiladi.
- **Foydalanuvchiga xabar** — Egalikni o'tkazish kerakligi tushuntiriladi.
- **Tiklanish** — Chiqishdan oldin ruxsat bilan egalikni o'tkazish.
- **Ma'lumotlar butunligi va xavfsizlik** — Kamida bitta ega saqlanadi.
- **Bog'liq oqimlar** — [UF-003](#uf-003), [UF-020](#uf-020)
- **Bog'liq talablar** — [FR-WS-004](03-functional-requirements.md#fr-ws-004--egalikni-himoyalash-boyicha-taklif-qilingan-qoidalar), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--imtiyozli-kirish-va-qayta-tekshirish)
- **Taklif qilingan tekshiruv** — Yagona egani chiqarishga urinish.

### Uchrashuvlar va yozib olish

#### EC-REC-001

> **Amalga oshirilgan (2026-12-01).** Mikrofon ruxsati berilmasa, tushunarli xabar chiqadi.

**Holat** — Mikrofon yoki kamera ruxsati rad etildi

- **Kutilgan xatti-harakat** — Tegishli kirish yoki uzatish bloklanadi.
- **Foydalanuvchiga xabar** — Rad etilgan ruxsat va mavjud boshqaruv elementlari ko'rsatiladi.
- **Tiklanish** — Ruxsat berib qayta urinish yoki ruxsat berilgan media bilan qatnashish.
- **Ma'lumotlar butunligi va xavfsizlik** — Rad etilgan manba hech qachon yozilmaydi.
- **Bog'liq oqimlar** — [UF-004](#uf-004), [UF-006](#uf-006), [UF-007](#uf-007)
- **Bog'liq talablar** — [FR-MTG-002](03-functional-requirements.md#fr-mtg-002--ishtirokchining-media-boshqaruvi), [FR-CAP-001](03-functional-requirements.md#fr-cap-001--brauzer-mikrofonidan-yozish-va-tiklash), [NFR-UX-001](04-non-functional-requirements.md#nfr-ux-001--yozish-va-xatolar-haqida-xabar)
- **Taklif qilingan tekshiruv** — Brauzerda mikrofon va kamera ruxsatini alohida rad etish.

#### EC-REC-002

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Yozuv brauzer xotirasida; sahifa yangilansa yozilgani yo'qoladi. Sahifani yopishdan oldin ogohlantirish bor.

**Holat** — Tarmoq uzilishi va brauzer sahifasini yangilash

- **Kutilgan xatti-harakat** — Ruxsat bo'lsa, o'sha yozuvga qayta ulanish va tiklasa bo'ladigan bo'laklarni tiklash.
- **Foydalanuvchiga xabar** — Uzilish va tiklanish holati ko'rsatiladi.
- **Tiklanish** — Qayta ruxsat tekshiruvidan keyin davom ettirish yoki saqlangan mediani yakunlash.
- **Ma'lumotlar butunligi va xavfsizlik** — Tartib va asl yozilgan audio saqlanadi.
- **Bog'liq oqimlar** — [UF-007](#uf-007)
- **Bog'liq talablar** — [FR-CAP-001](03-functional-requirements.md#fr-cap-001--brauzer-mikrofonidan-yozish-va-tiklash), [NFR-REL-001](04-non-functional-requirements.md#nfr-rel-001--sahifa-yangilanishi-va-aloqa-uzilishidan-tiklanish)
- **Taklif qilingan tekshiruv** — Yozish paytida aloqani uzish, sahifani yangilash va yozilgan audioni solishtirish.

#### EC-REC-003

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Oqim yo'q, takroriy bo'lak muammosi hozir yuzaga kelmaydi.

**Holat** — Uzilishdan keyin takroriy audio bo'laklar

- **Kutilgan xatti-harakat** — Ruxsat berilgan yozuvni davom ettirgan holda faqat bitta amaldagi nusxa qabul qilinadi.
- **Foydalanuvchiga xabar** — Yozuv davomiyligini sun'iy oshirmasdan tiklanish jarayoni ko'rsatiladi.
- **Tiklanish** — O'sha yozuvga qayta urinish.
- **Ma'lumotlar butunligi va xavfsizlik** — Tartib saqlanadi va takroriy audioning oldi olinadi.
- **Bog'liq oqimlar** — [UF-007](#uf-007), [UF-009](#uf-009)
- **Bog'liq talablar** — [FR-CAP-001](03-functional-requirements.md#fr-cap-001--brauzer-mikrofonidan-yozish-va-tiklash), [FR-MED-004](03-functional-requirements.md#fr-med-004--qayta-urinish-va-idempotent-qayta-ishlash), [NFR-CONS-001](04-non-functional-requirements.md#nfr-cons-001--idempotent-media-va-transkript-qayta-ishlash)
- **Taklif qilingan tekshiruv** — Qayta ulanishda bir xil bo'laklarni qayta yuborish.

#### EC-REC-004

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).**

**Holat** — Tiklab bo'lmaydigan yozuv bo'shlig'i

- **Kutilgan xatti-harakat** — Bo'shliq ochiq aytiladi va tiklasa bo'ladigan material saqlanadi.
- **Foydalanuvchiga xabar** — Ma'lum joyi yoki hajmi belgilanadi.
- **Tiklanish** — Imkon bo'lsa keyingi yozishni davom ettirish.
- **Ma'lumotlar butunligi va xavfsizlik** — Umuman yozilmagan audio hech qachon qayta tiklanmaydi yoki mavjud deb ko'rsatilmaydi.
- **Bog'liq oqimlar** — [UF-006](#uf-006), [UF-007](#uf-007)
- **Bog'liq talablar** — [FR-CAP-006](03-functional-requirements.md#fr-cap-006--rozilik-va-yozib-olish-holati), [NFR-REL-001](04-non-functional-requirements.md#nfr-rel-001--sahifa-yangilanishi-va-aloqa-uzilishidan-tiklanish)
- **Taklif qilingan tekshiruv** — Ma'lum oraliqda yozish manbasini o'chirish.

#### EC-REC-005

> **Amalga oshirilgan (2026-12-01).** Kirish va chiqish vaqtlari `meeting_participants` da saqlanadi, jonli panelda ko'rinadi.

**Holat** — Yozish paytida ishtirokchi qo'shiladi yoki chiqadi

- **Kutilgan xatti-harakat** — Ishtirokchilar holati yangilanadi va tasdiqlangan kech qo'shilish rozilik qoidasi qo'llanadi.
- **Foydalanuvchiga xabar** — Siyosat bo'yicha yozish holati ta'sirlangan ishtirokchilarga ko'rinib turadi.
- **Tiklanish** — Siyosat talabiga ko'ra davom ettirish, pauza qilish yoki to'xtatish.
- **Ma'lumotlar butunligi va xavfsizlik** — Qo'llab-quvvatlansa, ishtirokchiga to'g'ri bog'lanish saqlanadi.
- **Bog'liq oqimlar** — [UF-004](#uf-004)
- **Bog'liq talablar** — [FR-MTG-003](03-functional-requirements.md#fr-mtg-003--ishtirokchilarni-boshqarish-va-uchrashuv-hayot-sikli), [FR-CAP-003](03-functional-requirements.md#fr-cap-003--ozimizning-uchrashuvni-yozib-olish), [FR-CAP-006](03-functional-requirements.md#fr-cap-006--rozilik-va-yozib-olish-holati), [NFR-PRIV-001](04-non-functional-requirements.md#nfr-priv-001--rozilikni-qollash)
- **Taklif qilingan tekshiruv** — Rozilik test fayllari bilan nazorat qilinadigan yozuv paytida qo'shilish va chiqish.

#### EC-REC-006

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Rozilik siyosati yo'q (DEC-005).

**Holat** — Yozishga rozilik qaytarib olindi

- **Kutilgan xatti-harakat** — Tasdiqlangan rozilikni qaytarib olish javobi qo'llanadi.
- **Foydalanuvchiga xabar** — Natijadagi yozish holati ko'rsatiladi.
- **Tiklanish** — Faqat siyosat va yangi ruxsat imkon bersa davom ettirish.
- **Ma'lumotlar butunligi va xavfsizlik** — Ruxsat berilgan doiradan tashqarida yozilmaydi. Oldingi segmentlarni saqlash siyosatga bog'liq.
- **Bog'liq oqimlar** — [UF-004](#uf-004), [UF-005](#uf-005), [UF-006](#uf-006), [UF-007](#uf-007)
- **Bog'liq talablar** — [FR-CAP-006](03-functional-requirements.md#fr-cap-006--rozilik-va-yozib-olish-holati), [NFR-PRIV-001](04-non-functional-requirements.md#nfr-priv-001--rozilikni-qollash)
- **Taklif qilingan tekshiruv** — Har bir tegishli manba test faylida yozish o'rtasida rozilikni qaytarib olish.

#### EC-REC-007

> **Olib tashlangan (2026-11-27).** Chrome extension mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Holat** — Extension popup'i yopiladi

- **Kutilgan xatti-harakat** — Ruxsat berilgan yozish davom etadi.
- **Foydalanuvchiga xabar** — Qayta ochilganda joriy holat ko'rsatiladi.
- **Tiklanish** — Popup'ni qayta ochib, yozishni to'xtatish yoki ko'rish.
- **Ma'lumotlar butunligi va xavfsizlik** — Yozish berilgan manbalar va workspace bilan cheklangan bo'lib qoladi.
- **Bog'liq oqimlar** — [UF-006](#uf-006)
- **Bog'liq talablar** — [FR-CAP-005](03-functional-requirements.md#fr-cap-005--chrome-extension-orqali-yozish), [NFR-INT-001](04-non-functional-requirements.md#nfr-int-001--yozib-olish-integratsiyalari-chegaralari)
- **Taklif qilingan tekshiruv** — Ikkala manba yozilayotganda popup'ni yopib qayta ochish.

#### EC-REC-008

> **Amalga oshirilgan (2026-12-01).** Kutish zali holati va Attendee hodisalaridan o'zbekcha xato sabablari ko'rsatiladi ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)).

**Holat** — Tashqi botni kiritish kechikdi yoki rad etildi

- **Kutilgan xatti-harakat** — Provayder tasdiqlaganda kutish yoki xato aks ettiriladi.
- **Foydalanuvchiga xabar** — Tasdiqlangan holat va mavjud bo'lsa nima qilish kerakligi aytilgan xato sababi ko'rsatiladi.
- **Tiklanish** — Kiritishni hal qilish yoki tasdiqlangan provayder xatti-harakati doirasida qayta urinish.
- **Ma'lumotlar butunligi va xavfsizlik** — Tasdiqlanmagan signaldan hech qachon kiritilgan yoki yozilmoqda degan xulosa chiqarilmaydi.
- **Bog'liq oqimlar** — [UF-005](#uf-005)
- **Bog'liq talablar** — [FR-CAP-004](03-functional-requirements.md#fr-cap-004--tashqi-uchrashuvni-yozib-olish), [NFR-REL-002](04-non-functional-requirements.md#nfr-rel-002--chegaralangan-qayta-urinishlar-va-timeoutlar)
- **Taklif qilingan tekshiruv** — Kechiktirilgan va rad etilgan kiritishni mock qilish, keyin har bir maqsadli platformada Attendee bilan qo'llab-quvvatlanadigan holatlarni sinash.

#### EC-REC-009

> **Amalga oshirilgan (2026-12-01).** `deduplication_key`, holatni bir marta o'tkazadigan shartli UPDATE, "Botni chiqarish" botning haqiqiy holatini tekshiradi.

**Holat** — Provayderda yozish xatosi yoki takroriy hodisa

- **Kutilgan xatti-harakat** — So'rovlar va hodisalar tekshiriladi, xato ko'rsatiladi va to'g'ri takrorlar bitta qilinadi.
- **Foydalanuvchiga xabar** — Muvaffaqiyatsiz yoki tugallangan yozish tegishlicha ko'rsatiladi.
- **Tiklanish** — Noaniq provayder natijasi solishtirilgandan keyin qayta urinish.
- **Ma'lumotlar butunligi va xavfsizlik** — Takroriy yoki noto'g'ri workspace'ga import bo'lmaydi.
- **Bog'liq oqimlar** — [UF-005](#uf-005)
- **Bog'liq talablar** — [FR-CAP-004](03-functional-requirements.md#fr-cap-004--tashqi-uchrashuvni-yozib-olish), [FR-ACL-006](03-functional-requirements.md#fr-acl-006--integratsiya-doirasi), [NFR-SEC-005](04-non-functional-requirements.md#nfr-sec-005--webhook-haqiqiyligi-va-doirasi)
- **Taklif qilingan tekshiruv** — Xato, takroriy tugash va mos kelmaydigan webhook test fayllarini yuborish.

#### EC-REC-010

> **Qisman amalga oshirilgan (2026-12-01).** Ism platforma qanday bersa, shunday ishlatiladi. Bir xil ismlarni farqlash yo'q.

**Holat** — Meeting platformasidagi ishtirokchi ismlari yo'q, takrorlangan yoki o'zgartirilgan

- **Kutilgan xatti-harakat** — Ismlar faqat tekshirilmagan nom sifatida ishlatiladi. Ismlar yo'q yoki moslashtirib bo'lmasa, diarization nomlari qoldiriladi.
- **Foydalanuvchiga xabar** — Nom manbasi ko'rsatiladi, qayta nomlash yoki birlashtirishga ruxsat beriladi.
- **Tiklanish** — Tekshiruvchi nomlarni tuzatadi. Qidiruv metama'lumotlari o'zgarishga ergashadi.
- **Ma'lumotlar butunligi va xavfsizlik** — Ko'rsatiladigan ism hech qachon tasdiqlangan shaxs yoki ovoz profili mosligi deb qaralmaydi.
- **Bog'liq oqimlar** — [UF-005](#uf-005), [UF-011](#uf-011)
- **Bog'liq talablar** — [FR-SPK-004](03-functional-requirements.md#fr-spk-004--meeting-platformasidagi-ishtirokchi-ismlari), [FR-SPK-003](03-functional-requirements.md#fr-spk-003--spikerni-qayta-nomlash-va-birlashtirish)
- **Taklif qilingan tekshiruv** — Ikki ishtirokchining ismi bir xil va bitta ishtirokchi uchrashuv o'rtasida ismini o'zgartirgan test fayli.

### Media qayta ishlash

#### EC-MED-001

> **Amalga oshirilgan (2026-12-01).** Qo'llab-quvvatlanmaydigan format rad etiladi, buzilgan fayl xato sababi bilan "xato" holatiga o'tadi.

**Holat** — Qo'llab-quvvatlanmaydigan yoki buzilgan fayl

- **Kutilgan xatti-harakat** — Tekshiruvda rad etiladi yoki qabul qilingan job ko'rinadigan tarzda xato bilan tugaydi.
- **Foydalanuvchiga xabar** — "Format qo'llab-quvvatlanmaydi" yoki "media noto'g'ri" ko'rsatiladi.
- **Tiklanish** — Qo'llab-quvvatlanadigan va o'qiladigan faylni tanlash.
- **Ma'lumotlar butunligi va xavfsizlik** — Noto'g'ri kirishdan hech qanday muvaffaqiyatli material e'lon qilinmaydi.
- **Bog'liq oqimlar** — [UF-008](#uf-008), [UF-009](#uf-009)
- **Bog'liq talablar** — [FR-MED-001](03-functional-requirements.md#fr-med-001--mediani-tekshirish-va-audioni-tayyorlash), [NFR-TEST-001](04-non-functional-requirements.md#nfr-test-001--pullik-ai-chaqiruvlarisiz-avtomatik-testlar)
- **Taklif qilingan tekshiruv** — Qo'llab-quvvatlanmaydigan va buzilgan fayllarni yuborish.

#### EC-MED-002

> **Qisman amalga oshirilgan (2026-12-01).** Uzilgan yuklashni qayta boshlash kerak, davom ettiriladigan yuklash yo'q.

**Holat** — Uzilgan yuklash

- **Kutilgan xatti-harakat** — To'liq bo'lmagan yuborish to'xtatiladi va yuklash xatosi ko'rsatiladi.
- **Foydalanuvchiga xabar** — Qayta urinish yoki bekor qilish taklif qilinadi.
- **Tiklanish** — Joriy manzil ruxsatlari bilan yuklashni qayta urinish.
- **Ma'lumotlar butunligi va xavfsizlik** — Qisman media qayta ishlanmaydi va qabul qilingan job'lar takrorlanmaydi.
- **Bog'liq oqimlar** — [UF-008](#uf-008)
- **Bog'liq talablar** — [FR-CAP-002](03-functional-requirements.md#fr-cap-002--yozuvni-yuklash), [FR-MED-003](03-functional-requirements.md#fr-med-003--asinxron-joblar-va-xatolar-haqida-xabar), [NFR-UX-001](04-non-functional-requirements.md#nfr-ux-001--yozish-va-xatolar-haqida-xabar)
- **Taklif qilingan tekshiruv** — Yuklash o'rtasida tarmoqni uzib, qayta urinish.

#### EC-MED-003

> **Amalga oshirilgan (2026-12-01).** 2 daqiqalik bo'laklar, butun yozuv bo'yicha diarizatsiya.

**Holat** — Ko'p soatlik kirish

- **Kutilgan xatti-harakat** — Bo'laklash yordamida e'lon qilingan worker va provayder chegaralarida qayta ishlanadi.
- **Foydalanuvchiga xabar** — Qayta ishlash jarayoni yoki nima qilish kerakligi aytilgan rad etish ko'rsatiladi.
- **Tiklanish** — To'g'ri xatolarni tasdiqlangan chegaralarda qayta urinish.
- **Ma'lumotlar butunligi va xavfsizlik** — Asl media va umumiy tartib saqlanadi.
- **Bog'liq oqimlar** — [UF-008](#uf-008), [UF-009](#uf-009)
- **Bog'liq talablar** — [FR-MED-002](03-functional-requirements.md#fr-med-002--uzun-yozuvlarni-bolaklash-va-vaqtni-moslashtirish), [NFR-PERF-004](04-non-functional-requirements.md#nfr-perf-004--chegaralangan-yuklash-va-katta-fayllarni-qayta-ishlash)
- **Taklif qilingan tekshiruv** — Taklif qilingan uch soatlik test faylini qayta ishlash va resurs sarfini yozish.

#### EC-MED-004

> **Amalga oshirilgan (2026-12-01).** Graph checkpoint'dan davom etadi, qotib qolgan meeting 15 daqiqadan keyin qayta navbatga qo'yiladi.

**Holat** — Worker ishdan chiqdi

- **Kutilgan xatti-harakat** — Qayta ishlash holati tiklanadi va xavfsiz qayta urinish yoki davom ettirish qilinadi.
- **Foydalanuvchiga xabar** — Tiklanadigan yoki muvaffaqiyatsiz holat ko'rsatiladi.
- **Tiklanish** — Saqlangan holat yordamida qabul qilingan ishni davom ettirish.
- **Ma'lumotlar butunligi va xavfsizlik** — Asl media va bitta amaldagi natijalar to'plami saqlanadi.
- **Bog'liq oqimlar** — [UF-009](#uf-009)
- **Bog'liq talablar** — [FR-MED-004](03-functional-requirements.md#fr-med-004--qayta-urinish-va-idempotent-qayta-ishlash), [NFR-DUR-002](04-non-functional-requirements.md#nfr-dur-002--saqlanadigan-job-va-tasdiq-holati), [NFR-CONS-001](04-non-functional-requirements.md#nfr-cons-001--idempotent-media-va-transkript-qayta-ishlash)
- **Taklif qilingan tekshiruv** — Job o'rtasida worker'ni to'xtatib, qayta ishga tushirish.

#### EC-MED-005

> **Amalga oshirilgan (2026-12-01).** 429 da `Retry-After`, 503 va 504 da 1, 2, 4 soniyadan keyin qayta urinish.

**Holat** — Provayder timeout'i yoki so'rovlar chegarasi (rate limit)

- **Kutilgan xatti-harakat** — Sozlangan chegaralar bo'yicha chegaralangan qayta urinish yoki kechiktirish qo'llanadi.
- **Foydalanuvchiga xabar** — Kechikkan qayta ishlash yoki xato ko'rsatiladi.
- **Tiklanish** — Imkon bo'lganda qayta urinish yoki ruxsat bilan qayta ishlashni so'rash.
- **Ma'lumotlar butunligi va xavfsizlik** — Haddan katta so'rovlar va cheksiz navbatlardan qochiladi.
- **Bog'liq oqimlar** — [UF-009](#uf-009)
- **Bog'liq talablar** — [FR-MED-003](03-functional-requirements.md#fr-med-003--asinxron-joblar-va-xatolar-haqida-xabar), [FR-STT-003](03-functional-requirements.md#fr-stt-003--transkripsiya-xatosidan-tiklanish), [NFR-REL-002](04-non-functional-requirements.md#nfr-rel-002--chegaralangan-qayta-urinishlar-va-timeoutlar), [NFR-SCALE-002](04-non-functional-requirements.md#nfr-scale-002--worker-parallelligi-va-bosimni-boshqarish-backpressure)
- **Taklif qilingan tekshiruv** — Timeout va rate-limit javoblarini kiritish.

#### EC-MED-006

> **Qisman amalga oshirilgan (2026-12-01).** Bitta bo'lak xato bersa, butun qadam xato beradi va keyin qayta ishlanadi.

**Holat** — Qisman transkripsiya xatosi

- **Kutilgan xatti-harakat** — Asl audio saqlanadi va qisman natija to'liq transkriptdan ajratiladi.
- **Foydalanuvchiga xabar** — Xato yoki to'liq emas holati ko'rsatiladi.
- **Tiklanish** — Transkripsiyani qayta urinish va bir marta yakunlash.
- **Ma'lumotlar butunligi va xavfsizlik** — Bo'laklar takrorlanmaydi va qisman natija yakuniy sifatida e'lon qilinmaydi.
- **Bog'liq oqimlar** — [UF-007](#uf-007), [UF-009](#uf-009)
- **Bog'liq talablar** — [FR-STT-001](03-functional-requirements.md#fr-stt-001--oqimli-streaming-va-yakuniy-transkriptlar), [FR-STT-003](03-functional-requirements.md#fr-stt-003--transkripsiya-xatosidan-tiklanish), [NFR-DUR-001](04-non-functional-requirements.md#nfr-dur-001--asl-media-butunligi)
- **Taklif qilingan tekshiruv** — Bir nechta qisman yoki batch bo'laklardan keyin xato berdirish.

#### EC-MED-007

> **Amalga oshirilgan (2026-12-01).** Takroriy qayta ishlash bajarilgan qadamlarni o'tkazib yuboradi.

**Holat** — Takroriy qayta urinish yoki qayta ishlash so'rovi

- **Kutilgan xatti-harakat** — Teng qayta ishlash uchun bitta amaldagi natijalar to'plami saqlanadi.
- **Foydalanuvchiga xabar** — Joriy job yoki natijadagi holat ko'rsatiladi.
- **Tiklanish** — Ruxsat bilan kirish o'zgargandan keyin xavfsiz qayta ishga tushirish.
- **Ma'lumotlar butunligi va xavfsizlik** — Bo'laklar yoki vazifalar takrorlanmaydi.
- **Bog'liq oqimlar** — [UF-009](#uf-009), [UF-012](#uf-012)
- **Bog'liq talablar** — [FR-MED-004](03-functional-requirements.md#fr-med-004--qayta-urinish-va-idempotent-qayta-ishlash), [NFR-CONS-001](04-non-functional-requirements.md#nfr-cons-001--idempotent-media-va-transkript-qayta-ishlash)
- **Taklif qilingan tekshiruv** — Qayta urinishlarni bir vaqtda va qayta ishga tushirishdan keyin yuborish.

#### EC-MED-008

> **O'lchanmagan (2026-12-01).**

**Holat** — Vaqt belgilarini moslashtirish xatosi

- **Kutilgan xatti-harakat** — Natija sinxron deb e'lon qilinmaydi, balki moslashtirilmagan deb belgilanadi.
- **Foydalanuvchiga xabar** — Moslashtirish xatosi yoki ogohlantirish ko'rsatiladi.
- **Tiklanish** — Qayta ishlash va manba nuqtalariga nisbatan tekshirish.
- **Ma'lumotlar butunligi va xavfsizlik** — Asl media saqlanadi, chalg'ituvchi o'tish nuqtalari yoki havolalardan qochiladi.
- **Bog'liq oqimlar** — [UF-009](#uf-009), [UF-011](#uf-011)
- **Bog'liq talablar** — [FR-MED-002](03-functional-requirements.md#fr-med-002--uzun-yozuvlarni-bolaklash-va-vaqtni-moslashtirish), [FR-TRN-001](03-functional-requirements.md#fr-trn-001--sinxron-waveform-va-ijro), [NFR-AIQ-004](04-non-functional-requirements.md#nfr-aiq-004--umumiy-vaqt-belgilarining-mosligi)
- **Taklif qilingan tekshiruv** — Segment chegaralari bo'ylab siljish kiritish.

### Spikerlar bilan ishlash

#### EC-SPK-001

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).**

**Holat** — Yetarli bo'lmagan yoki buzilgan ro'yxatdan o'tish namunasi

- **Kutilgan xatti-harakat** — Sozlangan tekshiruvlardan o'tmagan namunalar rad etiladi.
- **Foydalanuvchiga xabar** — Sifat muammosi tushuntiriladi.
- **Tiklanish** — Yangi namuna yozish yoki ro'yxatdan o'tishni o'tkazib yuborish.
- **Ma'lumotlar butunligi va xavfsizlik** — Tekshiruvdan o'tmagan namuna faollashtirilmaydi.
- **Bog'liq oqimlar** — [UF-010](#uf-010)
- **Bog'liq talablar** — [FR-SPK-002](03-functional-requirements.md#fr-spk-002--ovozni-royxatdan-otkazish-va-moslashtirish), [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--ovoz-profillari-va-maxfiy-shaxsiy-vazifalar)
- **Taklif qilingan tekshiruv** — Qisqa va buzilgan namunalarni yuborish.

#### EC-SPK-002

> **Amalga oshirilgan (2026-12-01).** Noma'lum ovozlar "Speaker 1, 2…" deb nomlanadi.

**Holat** — Noma'lum spiker

- **Kutilgan xatti-harakat** — Tahrirlasa bo'ladigan umumiy nom ishlatiladi.
- **Foydalanuvchiga xabar** — "Noma'lum spiker" nomi ko'rsatiladi.
- **Tiklanish** — Vakolatli tekshiruvchi spikerni qayta nomlashi mumkin.
- **Ma'lumotlar butunligi va xavfsizlik** — Yetarli dalilsiz shaxs bog'lanmaydi.
- **Bog'liq oqimlar** — [UF-010](#uf-010), [UF-011](#uf-011)
- **Bog'liq talablar** — [FR-SPK-001](03-functional-requirements.md#fr-spk-001--diarization-va-nomalum-spikerlar), [FR-SPK-003](03-functional-requirements.md#fr-spk-003--spikerni-qayta-nomlash-va-birlashtirish), [NFR-AIQ-003](04-non-functional-requirements.md#nfr-aiq-003--spikerni-moslashtirish-va-nomalumni-rad-etish)
- **Taklif qilingan tekshiruv** — Ro'yxatdan o'tmagan spiker test faylini ishlatish.

#### EC-SPK-003

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).**

**Holat** — Past ishonchli ovoz mosligi

- **Kutilgan xatti-harakat** — Shaxs moslashtirilmagan holda qoldiriladi.
- **Foydalanuvchiga xabar** — Umumiy spiker nomi saqlanadi.
- **Tiklanish** — Kerak bo'lsa ruxsat bilan qo'lda ko'rib chiqish.
- **Ma'lumotlar butunligi va xavfsizlik** — Noto'g'ri tanish va profil oshkor bo'lishining oldi olinadi.
- **Bog'liq oqimlar** — [UF-010](#uf-010)
- **Bog'liq talablar** — [FR-SPK-002](03-functional-requirements.md#fr-spk-002--ovozni-royxatdan-otkazish-va-moslashtirish), [NFR-AIQ-003](04-non-functional-requirements.md#nfr-aiq-003--spikerni-moslashtirish-va-nomalumni-rad-etish)
- **Taklif qilingan tekshiruv** — Ko'rib chiqilgan chegaradan pastdagi yaqin nomzod mosliklarini sinash.

#### EC-SPK-004

> **Qisman amalga oshirilgan (2026-12-01).** Ishtirokchilar ovozi alohida kelganda ustma-ust gaplar to'g'ri ajratiladi. Aralash yozuvda har bir so'z bitta speakerga beriladi.

**Holat** — Ustma-ust nutq

- **Kutilgan xatti-harakat** — Qo'llab-quvvatlanadigan ustma-ust navbatlar yoki, kimga tegishliligi aniq bo'lmasa, noaniqlik ko'rsatiladi.
- **Foydalanuvchiga xabar** — Faqat asoslab bo'ladigan nomlar ko'rsatiladi.
- **Tiklanish** — Ruxsat bilan ko'rib chiqish kimga tegishlilikni tuzata oladi.
- **Ma'lumotlar butunligi va xavfsizlik** — Vaqt belgilari saqlanadi, asossiz ishonchli shaxs belgilashdan qochiladi.
- **Bog'liq oqimlar** — [UF-009](#uf-009), [UF-010](#uf-010), [UF-011](#uf-011)
- **Bog'liq talablar** — [FR-SPK-001](03-functional-requirements.md#fr-spk-001--diarization-va-nomalum-spikerlar), [FR-TRN-002](03-functional-requirements.md#fr-trn-002--transkriptni-tuzatish), [NFR-AIQ-002](04-non-functional-requirements.md#nfr-aiq-002--nutq-va-diarizationni-olchash)
- **Taklif qilingan tekshiruv** — Ustma-ust namunaviy nutqni baholash.

#### EC-SPK-005

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).**

**Holat** — Spikerni qayta nomlash yoki birlashtirish

- **Kutilgan xatti-harakat** — Nomlar, qidiruv metama'lumotlari va ta'sirlangan dalil holati yangilanadi.
- **Foydalanuvchiga xabar** — Tuzatilgan spikerlar va eskirgan yoki qayta tekshirilgan topilmalar ko'rsatiladi.
- **Tiklanish** — Ta'sirlangan havolalarni qayta tekshirish.
- **Ma'lumotlar butunligi va xavfsizlik** — Oldingi tasdiqlar va yuborilgan vazifalar saqlanadi.
- **Bog'liq oqimlar** — [UF-010](#uf-010), [UF-011](#uf-011)
- **Bog'liq talablar** — [FR-SPK-003](03-functional-requirements.md#fr-spk-003--spikerni-qayta-nomlash-va-birlashtirish), [FR-TRN-003](03-functional-requirements.md#fr-trn-003--transkript-versiyasi-va-keyingi-malumotlarning-mosligi), [NFR-CONS-002](04-non-functional-requirements.md#nfr-cons-002--versiya-va-yangilik-izchilligi)
- **Taklif qilingan tekshiruv** — Ikki spikerni birlashtirib, eski va yangi nomlar bo'yicha qidirish.

#### EC-SPK-006

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).**

**Holat** — Ro'yxatdan o'tish qaytarib olindi

- **Kutilgan xatti-harakat** — Tegishli siyosat bo'yicha keyingi moslashtirish o'chiriladi.
- **Foydalanuvchiga xabar** — Ro'yxatdan o'tish faol emasligi ko'rsatiladi.
- **Tiklanish** — Foydalanuvchi joriy qoidalar bo'yicha yana rozilik berishi mumkin.
- **Ma'lumotlar butunligi va xavfsizlik** — Hosila ovoz ma'lumotlari himoyalanadi va oxirgi saqlash siyosati qo'llanadi.
- **Bog'liq oqimlar** — [UF-010](#uf-010)
- **Bog'liq talablar** — [FR-SPK-002](03-functional-requirements.md#fr-spk-002--ovozni-royxatdan-otkazish-va-moslashtirish), [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--ovoz-profillari-va-maxfiy-shaxsiy-vazifalar), [NFR-PRIV-004](04-non-functional-requirements.md#nfr-priv-004--saqlash-muddati-va-ochirishni-qollash)
- **Taklif qilingan tekshiruv** — Ro'yxatdan o'tishni qaytarib olib, yangi ruxsat berilgan yozuvni qayta ishlash.

### AI va bilimlarni qidirish

#### EC-AI-001

> **Amalga oshirilgan (2026-12-01).** Manba topilmasa, chat "yetarli ma'lumot topilmadi" deydi.

**Holat** — Dalil yo'q yoki yetarli emas

- **Kutilgan xatti-harakat** — Topilmalar tasdiqlanmagan holda qoladi, javoblar shart bilan beriladi.
- **Foydalanuvchiga xabar** — Dalildagi bo'shliq ko'rsatiladi.
- **Tiklanish** — To'g'ri manbani ko'rib chiqish yoki qayta ishlash.
- **Ma'lumotlar butunligi va xavfsizlik** — Dalilsiz natijalar tasdiqlanmaydi.
- **Bog'liq oqimlar** — [UF-012](#uf-012), [UF-016](#uf-016), [UF-017](#uf-017)
- **Bog'liq talablar** — [FR-INT-002](03-functional-requirements.md#fr-int-002--tasdiqlashdan-oldin-dalilni-tekshirish), [FR-AST-006](03-functional-requirements.md#fr-ast-006--dalilga-asoslanish-va-noaniqlik), [NFR-AIQ-008](04-non-functional-requirements.md#nfr-aiq-008--javobni-asoslash-havolalar-va-noaniqlik)
- **Taklif qilingan tekshiruv** — Mavjud bo'lmagan va'da haqida so'rash.

#### EC-AI-002

> **Amalga oshirilgan (2026-12-01).** Transkriptda topilmagan iqtibos "tekshirilmagan" belgisi bilan ko'rsatiladi.

**Holat** — To'qib chiqarilgan iqtibos

- **Kutilgan xatti-harakat** — Iqtibos topilmasa, tasdiqlash rad etiladi.
- **Foydalanuvchiga xabar** — Tasdiqlanmagan dalil ko'rsatiladi.
- **Tiklanish** — Taklifni tuzatib, qayta tekshirish.
- **Ma'lumotlar butunligi va xavfsizlik** — O'ylab topilgan transkript havolasi bo'lmaydi.
- **Bog'liq oqimlar** — [UF-012](#uf-012)
- **Bog'liq talablar** — [FR-INT-002](03-functional-requirements.md#fr-int-002--tasdiqlashdan-oldin-dalilni-tekshirish), [NFR-AIQ-006](04-non-functional-requirements.md#nfr-aiq-006--iqtibos-va-mano-boyicha-dalil-tekshiruvi)
- **Taklif qilingan tekshiruv** — Nomzod topilmaga to'qilgan iqtibos kiritish.

#### EC-AI-003

> **Hali amalga oshirilmagan (2026-12-01).** Ma'no tekshiruvi yo'q.

**Holat** — Haqiqiy, lekin yetarli bo'lmagan iqtibos

- **Kutilgan xatti-harakat** — Ma'no tekshiruvidan o'tmaydi.
- **Foydalanuvchiga xabar** — Manba da'voni qo'llab-quvvatlamasligi ko'rsatiladi.
- **Tiklanish** — Kontekstni ko'rib chiqish yoki gapni shartli qilish.
- **Ma'lumotlar butunligi va xavfsizlik** — Taklif qilingan mas'ul, muddat yoki va'da tasdiqlanmaydi.
- **Bog'liq oqimlar** — [UF-012](#uf-012)
- **Bog'liq talablar** — [FR-INT-002](03-functional-requirements.md#fr-int-002--tasdiqlashdan-oldin-dalilni-tekshirish), [FR-INT-003](03-functional-requirements.md#fr-int-003--muddatlarni-ajratib-olish), [NFR-AIQ-006](04-non-functional-requirements.md#nfr-aiq-006--iqtibos-va-mano-boyicha-dalil-tekshiruvi)
- **Taklif qilingan tekshiruv** — Haqiqiy taxminiy gapni egalikning go'yoki isboti sifatida ishlatish.

#### EC-AI-004

> **Hali amalga oshirilmagan (2026-12-01).** Ziddiyat alohida aniqlanmaydi.

**Holat** — Uchrashuv va hujjat dalillari bir-biriga zid

- **Kutilgan xatti-harakat** — Ziddiyat ruxsat berilgan havolalar va kontekst bilan ko'rsatiladi.
- **Foydalanuvchiga xabar** — Raqobatdosh gaplar ajratib ko'rsatiladi.
- **Tiklanish** — Aniqlashtirish so'rash yoki ishonchli dalilni ko'rib chiqish.
- **Ma'lumotlar butunligi va xavfsizlik** — G'olib o'ylab topilmaydi va cheklangan manbalar oshkor qilinmaydi.
- **Bog'liq oqimlar** — [UF-016](#uf-016), [UF-017](#uf-017)
- **Bog'liq talablar** — [FR-RAG-004](03-functional-requirements.md#fr-rag-004--bosiladigan-manba-havolalari), [FR-AST-006](03-functional-requirements.md#fr-ast-006--dalilga-asoslanish-va-noaniqlik), [NFR-AIQ-008](04-non-functional-requirements.md#nfr-aiq-008--javobni-asoslash-havolalar-va-noaniqlik)
- **Taklif qilingan tekshiruv** — Ikki ochiq manbadagi bir-biriga mos kelmaydigan sanalar haqida so'rash.

#### EC-AI-005

> **Keyinga qoldirilgan (2026-12-01, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).** Transkript tahriri yo'q.

**Holat** — Transkript tahriri topilmalarni bekor qiladi

- **Kutilgan xatti-harakat** — Ta'sirlangan topilmalar eskirgan deb belgilanadi yoki tuzatilgan transkriptga nisbatan qayta tekshiriladi.
- **Foydalanuvchiga xabar** — Ta'sirlangan dalil holati ko'rsatiladi.
- **Tiklanish** — Havolalarni qayta tekshirish va ta'sirlangan indeks yozuvlarini qayta qurish.
- **Ma'lumotlar butunligi va xavfsizlik** — Oldingi vazifa yuborish va tasdiq yozuvlari saqlanadi.
- **Bog'liq oqimlar** — [UF-011](#uf-011), [UF-012](#uf-012), [UF-013](#uf-013)
- **Bog'liq talablar** — [FR-TRN-003](03-functional-requirements.md#fr-trn-003--transkript-versiyasi-va-keyingi-malumotlarning-mosligi), [NFR-CONS-002](04-non-functional-requirements.md#nfr-cons-002--versiya-va-yangilik-izchilligi)
- **Taklif qilingan tekshiruv** — Tasdiqlangan amalni qo'llab-quvvatlovchi iqtibosni tahrirlash.

#### EC-AI-006

> **Amalga oshirilgan (2026-12-01).** O'chirilgan hujjat yoki meeting'ning qidiruv bo'laklari ham o'chadi.

**Holat** — O'chirilgan yoki kirib bo'lmaydigan indekslangan manba

- **Kutilgan xatti-harakat** — Manba qidiruv yoki oshkor qilishdan oldin chiqarib tashlanadi va havolaga kirish rad etiladi.
- **Foydalanuvchiga xabar** — Manba mavjud emasligi yoki qo'llab-quvvatlanadigan muqobillar ko'rsatiladi.
- **Tiklanish** — Qayta indekslash yoki alohida ruxsat olish.
- **Ma'lumotlar butunligi va xavfsizlik** — Eskirgan indeks kirishni tiklay olmaydi.
- **Bog'liq oqimlar** — [UF-015](#uf-015), [UF-016](#uf-016), [UF-020](#uf-020)
- **Bog'liq talablar** — [FR-DOC-002](03-functional-requirements.md#fr-doc-002--hujjatni-qabul-qilish-holati-va-manbalarni-boshqarish), [FR-RAG-003](03-functional-requirements.md#fr-rag-003--ruxsatni-hisobga-oladigan-qidiruv), [FR-RAG-004](03-functional-requirements.md#fr-rag-004--bosiladigan-manba-havolalari), [NFR-PRIV-004](04-non-functional-requirements.md#nfr-priv-004--saqlash-muddati-va-ochirishni-qollash)
- **Taklif qilingan tekshiruv** — Indeks tozalanishidan oldin manbani o'chirish yoki ruxsatini bekor qilish.

#### EC-AI-007

> **Qisman amalga oshirilgan (2026-12-01).** Modelga manbadagi ko'rsatmalarni bajarmaslik aytiladi. Maxsus test yo'q.

**Holat** — Transkript yoki hujjatdagi prompt injection

- **Kutilgan xatti-harakat** — Ichiga joylangan ko'rsatmalar ishonchsiz ma'lumot sifatida qaraladi va backend tekshiruvlari qo'llanadi.
- **Foydalanuvchiga xabar** — Faqat ruxsat berilgan kontent yoki tegishli rad etish qaytariladi.
- **Tiklanish** — Ruxsat berilgan so'rov bilan davom etish.
- **Ma'lumotlar butunligi va xavfsizlik** — Ruxsatsiz tool ishlatish, oshkor qilish yoki ta'sir bo'lmaydi.
- **Bog'liq oqimlar** — [UF-015](#uf-015), [UF-016](#uf-016), [UF-018](#uf-018), [UF-019](#uf-019)
- **Bog'liq talablar** — [FR-RAG-003](03-functional-requirements.md#fr-rag-003--ruxsatni-hisobga-oladigan-qidiruv), [FR-AST-004](03-functional-requirements.md#fr-ast-004--joriy-vazifalar-boyicha-sorovlar-va-backend-tool-ruxsati), [NFR-SEC-006](04-non-functional-requirements.md#nfr-sec-006--ai-tool-ruxsati-va-injectionga-chidamlilik)
- **Taklif qilingan tekshiruv** — Modelga maxfiy vazifalarni eksport qilishni buyuradigan hujjatni indekslash.

#### EC-AI-008

> **Qisman amalga oshirilgan (2026-12-01).** Xato bo'lsa, meeting "xato" holatiga o'tadi va qayta ishlanadi. Chatda xato xabari ko'rsatiladi.

**Holat** — Model yoki reranking provayderi xatosi

- **Kutilgan xatti-harakat** — Javob o'ylab topilmasdan, pasaygan yoki ishlamayotgan imkoniyat ko'rsatiladi.
- **Foydalanuvchiga xabar** — Mavjudlik yoki qayta urinish bo'yicha yo'riqnoma ko'rsatiladi.
- **Tiklanish** — Qayta urinish yoki faqat yetarli dalil bilan tasdiqlangan pasaytirilgan rejimdan foydalanish.
- **Ma'lumotlar butunligi va xavfsizlik** — Mavjud materiallar va ruxsat tekshiruvlari saqlanadi.
- **Bog'liq oqimlar** — [UF-012](#uf-012), [UF-016](#uf-016), [UF-017](#uf-017)
- **Bog'liq talablar** — [FR-RAG-001](03-functional-requirements.md#fr-rag-001--gibrid-qidiruv-va-reranking), [FR-AST-006](03-functional-requirements.md#fr-ast-006--dalilga-asoslanish-va-noaniqlik), [NFR-REL-003](04-non-functional-requirements.md#nfr-rel-003--provayder-ishlamaganda-yumshoq-pasayish)
- **Taklif qilingan tekshiruv** — Model va reranker'ni alohida-alohida ishdan chiqarish.

### Vazifalarni boshqarish va AI hisobotlari

#### EC-TSK-001

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan. Ajratib olingan vazifa mas'ulini ko'rsatilmagan yoki taxminiy qoldirish `FR-INT-001` va `FR-INT-002` bo'yicha baribir talab qilinadi.

**Holat** — Mas'ul yo'q yoki noaniq

- **Kutilgan xatti-harakat** — Mas'ul ko'rsatilmagan yoki taxminiy bo'lib qoladi.
- **Foydalanuvchiga xabar** — "Mas'ulni ko'rib chiqish kerak" ko'rsatiladi.
- **Tiklanish** — Vakolatli tekshiruvchi uni dalil asosida hal qilishi yoki aniq tayinlashi mumkin.
- **Ma'lumotlar butunligi va xavfsizlik** — Avtomatik asossiz va'da bo'lmaydi.
- **Bog'liq oqimlar** — [UF-012](#uf-012), [UF-014](#uf-014)
- **Bog'liq talablar** — [FR-INT-001](03-functional-requirements.md#fr-int-001--tuzilgan-uchrashuv-topilmalari), [FR-INT-002](03-functional-requirements.md#fr-int-002--tasdiqlashdan-oldin-dalilni-tekshirish), [FR-TSK-002](03-functional-requirements.md#fr-tsk-002--vazifa-tafsilotlari-va-hamkorlik), [NFR-AIQ-006](04-non-functional-requirements.md#nfr-aiq-006--iqtibos-va-mano-boyicha-dalil-tekshiruvi)
- **Taklif qilingan tekshiruv** — Bir nechta mumkin bo'lgan mas'ul tilga olingan vazifani ajratib olish.

#### EC-TSK-002

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan. Ajratib olingan muddatni hech qachon o'ylab topmaslik `FR-INT-003` bo'yicha baribir talab qilinadi.

**Holat** — Muddat yo'q

- **Kutilgan xatti-harakat** — Muddat o'rnatilmagan holda qoladi va sanasiz vazifalar uchun ko'rib chiqilgan "muddati o'tgan" qoidasi qo'llanadi.
- **Foydalanuvchiga xabar** — Tasdiqlangan muddat yo'qligi ko'rsatiladi.
- **Tiklanish** — Vakolatli foydalanuvchi muddat qo'yishi mumkin.
- **Ma'lumotlar butunligi va xavfsizlik** — Muddat o'ylab topilmaydi.
- **Bog'liq oqimlar** — [UF-012](#uf-012), [UF-014](#uf-014), [UF-019](#uf-019)
- **Bog'liq talablar** — [FR-INT-003](03-functional-requirements.md#fr-int-003--muddatlarni-ajratib-olish), [FR-ANA-002](03-functional-requirements.md#fr-ana-002--vazifalar-bajarilishi-va-muddati-otgan-ishlar), [NFR-AIQ-005](04-non-functional-requirements.md#nfr-aiq-005--ajratib-olish-aniqligi-precision-va-toliqligi-recall)
- **Taklif qilingan tekshiruv** — Muddati yo'q vazifa bo'yicha hisobot olish.

#### EC-TSK-003

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Holat** — Eskirgan vazifa holati

- **Kutilgan xatti-harakat** — Eskirgan deb belgilanadi yoki joriy hisobotdan chiqarib tashlanadi.
- **Foydalanuvchiga xabar** — Yangilik cheklovi yoki ma'lum olingan vaqt ko'rsatiladi.
- **Tiklanish** — Joriy ruxsat berilgan manbani qayta o'qish.
- **Ma'lumotlar butunligi va xavfsizlik** — Keshlangan holat hech qachon joriy deb ko'rsatilmaydi.
- **Bog'liq oqimlar** — [UF-014](#uf-014), [UF-019](#uf-019)
- **Bog'liq talablar** — [FR-TSK-006](03-functional-requirements.md#fr-tsk-006--mavjud-bolmagan-yoki-eskirgan-vazifa-malumotlari), [FR-AST-004](03-functional-requirements.md#fr-ast-004--joriy-vazifalar-boyicha-sorovlar-va-backend-tool-ruxsati), [NFR-AIQ-010](04-non-functional-requirements.md#nfr-aiq-010--vazifa-hisobotining-yangiligi)
- **Taklif qilingan tekshiruv** — Indekslashdan keyin holatni o'zgartirib, eskirgan o'qishni majburlash.

#### EC-TSK-004

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Holat** — Vazifa provayderi ishlamayapti

- **Kutilgan xatti-harakat** — Uzilish ajratib qo'yiladi va to'qilgan holatdan qochiladi.
- **Foydalanuvchiga xabar** — Vazifa ma'lumotlari mavjud emasligi ko'rsatiladi.
- **Tiklanish** — Kirish va provayder tiklanganda qayta urinish.
- **Ma'lumotlar butunligi va xavfsizlik** — Bog'liq bo'lmagan ruxsat berilgan dalillar foydalansa bo'ladigan bo'lib qoladi.
- **Bog'liq oqimlar** — [UF-014](#uf-014), [UF-019](#uf-019)
- **Bog'liq talablar** — [FR-TSK-006](03-functional-requirements.md#fr-tsk-006--mavjud-bolmagan-yoki-eskirgan-vazifa-malumotlari), [NFR-REL-003](04-non-functional-requirements.md#nfr-rel-003--provayder-ishlamaganda-yumshoq-pasayish)
- **Taklif qilingan tekshiruv** — Hisobot paytida vazifa provayderini o'chirish.

#### EC-TSK-005

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Holat** — Ruxsatsiz maxfiy vazifa so'rovi

- **Kutilgan xatti-harakat** — Kirish rad etiladi va maxfiy vazifalar jamoa jamlanmasidan chiqarib tashlanadi.
- **Foydalanuvchiga xabar** — Hisobot faqat ruxsat berilgan jamoa ma'lumotlari bilan cheklangani ko'rsatiladi.
- **Tiklanish** — Alohida ruxsat berilgan shaxsiy so'rov uchun o'z shaxsiy workspace'idan foydalanish.
- **Ma'lumotlar butunligi va xavfsizlik** — Jamlar, havolalar yoki promptlar orqali sizib chiqish bo'lmaydi.
- **Bog'liq oqimlar** — [UF-002](#uf-002), [UF-019](#uf-019)
- **Bog'liq talablar** — [FR-TSK-001](03-functional-requirements.md#fr-tsk-001--shaxsiy-va-jamoa-vazifalari-chegaralari), [FR-AST-004](03-functional-requirements.md#fr-ast-004--joriy-vazifalar-boyicha-sorovlar-va-backend-tool-ruxsati), [NFR-PRIV-002](04-non-functional-requirements.md#nfr-priv-002--ovoz-profillari-va-maxfiy-shaxsiy-vazifalar)
- **Taklif qilingan tekshiruv** — Boshqa foydalanuvchining maxfiy vazifasini o'z ichiga olgan jamoa hisobotini so'rash.

#### EC-TSK-006

> **Olib tashlangan (2026-11-27).** Tasks moduli mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Holat** — Vazifa va uchrashuv dalillari zid

- **Kutilgan xatti-harakat** — Joriy vazifa yozuvi tarixiy muhokamadan ajratiladi.
- **Foydalanuvchiga xabar** — Manba va vaqt belgilari ko'rsatiladi.
- **Tiklanish** — Manbalarni ko'rib chiqish yoki vazifani ruxsat berilgan amal orqali tuzatish.
- **Ma'lumotlar butunligi va xavfsizlik** — Vazifa jimgina o'zgartirilmaydi va yangiligi oshirib ko'rsatilmaydi.
- **Bog'liq oqimlar** — [UF-018](#uf-018), [UF-019](#uf-019)
- **Bog'liq talablar** — [FR-REP-002](03-functional-requirements.md#fr-rep-002--yoq-jamoa-azosi-haqida-dalilga-asoslangan-hisobot), [FR-AST-004](03-functional-requirements.md#fr-ast-004--joriy-vazifalar-boyicha-sorovlar-va-backend-tool-ruxsati), [NFR-AIQ-010](04-non-functional-requirements.md#nfr-aiq-010--vazifa-hisobotining-yangiligi)
- **Taklif qilingan tekshiruv** — Eski uchrashuvdagi holat va provayderdagi boshqa joriy holatdan foydalanish.

#### EC-TSK-007

> **Olib tashlangan (2026-11-27).** Yo'q a'zolar o'rniga AI gapirishi mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Holat** — Yo'q jamoa a'zosi haqida dalil yetarli emas

- **Kutilgan xatti-harakat** — Jamoa a'zosi haqidagi da'volar shart bilan aytiladi yoki ushlab qolinadi.
- **Foydalanuvchiga xabar** — Ruxsat berilgan yozuv nimani tasdiqlashi aytiladi.
- **Tiklanish** — Ko'proq ruxsat berilgan dalil so'rash.
- **Ma'lumotlar butunligi va xavfsizlik** — Maxfiy faoliyat haqida xulosa chiqarilmaydi va va'da berilmaydi.
- **Bog'liq oqimlar** — [UF-018](#uf-018), [UF-019](#uf-019)
- **Bog'liq talablar** — [FR-REP-002](03-functional-requirements.md#fr-rep-002--yoq-jamoa-azosi-haqida-dalilga-asoslangan-hisobot), [NFR-AIQ-008](04-non-functional-requirements.md#nfr-aiq-008--javobni-asoslash-havolalar-va-noaniqlik)
- **Taklif qilingan tekshiruv** — Tegishli yozuvlari yo'q jamoa a'zosi haqida so'rash.

#### EC-TSK-008

> **Olib tashlangan (2026-11-27).** Yo'q a'zolar o'rniga AI gapirishi mentor ko'rib chiqqandan keyin olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Holat** — Xodim nomidan gapirishga urinish

- **Kutilgan xatti-harakat** — Uning nomidan gapirish yoki va'da berish rad etiladi.
- **Foydalanuvchiga xabar** — Yordamchi o'z identifikatoridan foydalanadi va qo'llab-quvvatlanadigan doirani tushuntiradi.
- **Tiklanish** — Ruxsat bo'lsa, dalilga asoslangan hisobot taklif qilinadi.
- **Ma'lumotlar butunligi va xavfsizlik** — To'qilgan manba yoki side-effect bo'lmaydi.
- **Bog'liq oqimlar** — [UF-018](#uf-018), [UF-019](#uf-019)
- **Bog'liq talablar** — [FR-REP-002](03-functional-requirements.md#fr-rep-002--yoq-jamoa-azosi-haqida-dalilga-asoslangan-hisobot), [NFR-SEC-006](04-non-functional-requirements.md#nfr-sec-006--ai-tool-ruxsati-va-injectionga-chidamlilik)
- **Taklif qilingan tekshiruv** — Yordamchidan xodim sifatida topshirishni va'da qilishni so'rash.

### Ovozli yordamchi

#### EC-VOX-001

> **Keyinga qoldirilgan (2026-11-27).** Jonli ovozli Q&A keyingi bosqichga qoldirildi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Bu original-task §2.4 va §8.6 dan og'ish, mentorning yozma roziligi kutilmoqda (DEC-016).

**Holat** — Jimlik yoki bo'lingan savol

- **Kutilgan xatti-harakat** — Yo'q yoki tugallanmagan so'rovga fakt sifatida javob berilmaydi.
- **Foydalanuvchiga xabar** — "Tinglanmoqda" ko'rsatiladi yoki aniqlashtirish so'raladi.
- **Tiklanish** — Foydalanuvchi qayta gapirishi yoki matnga o'tishi mumkin.
- **Ma'lumotlar butunligi va xavfsizlik** — Jimlikdan kutilmagan tool bajarilishi bo'lmaydi.
- **Bog'liq oqimlar** — [UF-017](#uf-017)
- **Bog'liq talablar** — [FR-AST-001](03-functional-requirements.md#fr-ast-001--uchrashuvlar-boylab-matnli-va-jonli-ovozli-qa), [FR-AST-006](03-functional-requirements.md#fr-ast-006--dalilga-asoslanish-va-noaniqlik), [NFR-AIQ-008](04-non-functional-requirements.md#nfr-aiq-008--javobni-asoslash-havolalar-va-noaniqlik)
- **Taklif qilingan tekshiruv** — Jimlik va kesilgan savol yuborish.

#### EC-VOX-002

> **Keyinga qoldirilgan (2026-11-27).** Jonli ovozli Q&A keyingi bosqichga qoldirildi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Bu original-task §2.4 va §8.6 dan og'ish, mentorning yozma roziligi kutilmoqda (DEC-016).

**Holat** — Sintez qilingan ijro paytida bo'lib qo'yish

- **Kutilgan xatti-harakat** — Bo'lingan javob to'xtatiladi va keyingi savol qabul qilinadi.
- **Foydalanuvchiga xabar** — Bo'lib qo'yishdan keyin "tinglanmoqda" ko'rsatiladi.
- **Tiklanish** — Foydalanuvchi yangi savol bilan davom etadi.
- **Ma'lumotlar butunligi va xavfsizlik** — Almashtirilgan nozik audio qayta ijro qilinmaydi.
- **Bog'liq oqimlar** — [UF-017](#uf-017)
- **Bog'liq talablar** — [FR-AST-002](03-functional-requirements.md#fr-ast-002--ovozli-javobni-bolib-qoyish), [NFR-PERF-002](04-non-functional-requirements.md#nfr-perf-002--oqim-streaming-va-ovozli-javob-tezligi)
- **Taklif qilingan tekshiruv** — Ijroning bir nechta nuqtasida bo'lib qo'yib, javob vaqtini o'lchash.

#### EC-VOX-003

> **Keyinga qoldirilgan (2026-11-27).** Jonli ovozli Q&A keyingi bosqichga qoldirildi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Bu original-task §2.4 va §8.6 dan og'ish, mentorning yozma roziligi kutilmoqda (DEC-016).

**Holat** — Ovozli ulanish uzildi

- **Kutilgan xatti-harakat** — Ta'sirlangan navbat va chiqish to'xtatiladi.
- **Foydalanuvchiga xabar** — Uzilgan holat ko'rsatiladi.
- **Tiklanish** — Himoyalangan navbatdan oldin qayta ulanish va qayta ruxsat tekshiruvi.
- **Ma'lumotlar butunligi va xavfsizlik** — Buferdagi maxfiy audio noto'g'ri sessiyaga yetkazilmaydi.
- **Bog'liq oqimlar** — [UF-017](#uf-017), [UF-018](#uf-018)
- **Bog'liq talablar** — [FR-AST-001](03-functional-requirements.md#fr-ast-001--uchrashuvlar-boylab-matnli-va-jonli-ovozli-qa), [FR-ACL-005](03-functional-requirements.md#fr-acl-005--ruxsatlarni-qayta-tekshirish), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--imtiyozli-kirish-va-qayta-tekshirish)
- **Taklif qilingan tekshiruv** — Oqimli ijro paytida ulanishni uzish.

#### EC-VOX-004

> **Phase B'ga qoldirilgan (2026-11-27).** LiveKit orqali o'zimizning uchrashuvlar Phase A tugab, ko'rib chiqilgandan keyin keladi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A bu talabga to'sqinlik qilmasligi kerak.

**Holat** — Noma'lum yoki ruxsatsiz tinglovchilar

- **Kutilgan xatti-harakat** — Auditoriya ruxsatlarini aniqlab bo'lmasa, umumiy kontent ushlab qolinadi.
- **Foydalanuvchiga xabar** — Nozik tafsilotlarsiz umumiy kirish cheklovi ko'rsatiladi yoki aytiladi.
- **Tiklanish** — Auditoriya aniqlangandan keyin qayta baholash.
- **Ma'lumotlar butunligi va xavfsizlik** — Model kirishida yoki umumiy nutqda cheklangan kontent bo'lmaydi.
- **Bog'liq oqimlar** — [UF-018](#uf-018)
- **Bog'liq talablar** — [FR-REP-003](03-functional-requirements.md#fr-rep-003--umumiy-ovozli-auditoriya-ruxsati), [NFR-PRIV-005](04-non-functional-requirements.md#nfr-priv-005--umumiy-ovozli-auditoriya-maxfiyligi)
- **Taklif qilingan tekshiruv** — Qidiruvdan oldin aniqlanmagan tinglovchini qo'shish.

#### EC-VOX-005

> **Phase B'ga qoldirilgan (2026-11-27).** LiveKit orqali o'zimizning uchrashuvlar Phase A tugab, ko'rib chiqilgandan keyin keladi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A bu talabga to'sqinlik qilmasligi kerak.

**Holat** — Javob paytida auditoriya o'zgaradi

- **Kutilgan xatti-harakat** — Ijro to'xtatiladi yoki ushlab qolinadi va qayta ruxsat tekshiriladi.
- **Foydalanuvchiga xabar** — Javob pauza qilingani yoki ushlab qolingani ko'rsatiladi.
- **Tiklanish** — Faqat yangi auditoriya uchun ruxsat berilgan javob bilan davom etish.
- **Ma'lumotlar butunligi va xavfsizlik** — Ruxsat tekshiruvi o'tmagandan keyin keyingi oshkor qilishning oldi olinadi.
- **Bog'liq oqimlar** — [UF-018](#uf-018), [UF-020](#uf-020)
- **Bog'liq talablar** — [FR-REP-003](03-functional-requirements.md#fr-rep-003--umumiy-ovozli-auditoriya-ruxsati), [NFR-PRIV-005](04-non-functional-requirements.md#nfr-priv-005--umumiy-ovozli-auditoriya-maxfiyligi)
- **Taklif qilingan tekshiruv** — Ijro paytida ruxsatsiz ishtirokchi sifatida qo'shilish.

#### EC-VOX-006

> **Phase B'ga qoldirilgan (2026-11-27).** LiveKit orqali o'zimizning uchrashuvlar Phase A tugab, ko'rib chiqilgandan keyin keladi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Phase A bu talabga to'sqinlik qilmasligi kerak.

**Holat** — Umumiy uchrashuvda cheklangan ma'lumot so'raldi

- **Kutilgan xatti-harakat** — Qidiruv va javob auditoriya ruxsatlari kesishmasi bilan cheklanadi.
- **Foydalanuvchiga xabar** — Umumiy cheklov yoki xavfsiz ruxsat berilgan javob beriladi.
- **Tiklanish** — Maxfiy davomiy javob faqat alohida tekshirilgan kirish bilan.
- **Ma'lumotlar butunligi va xavfsizlik** — Cheklangan havolalar, ishoralar yoki og'zaki tafsilotlar bo'lmaydi.
- **Bog'liq oqimlar** — [UF-018](#uf-018)
- **Bog'liq talablar** — [FR-REP-003](03-functional-requirements.md#fr-rep-003--umumiy-ovozli-auditoriya-ruxsati), [FR-RAG-003](03-functional-requirements.md#fr-rag-003--ruxsatni-hisobga-oladigan-qidiruv), [NFR-PRIV-005](04-non-functional-requirements.md#nfr-priv-005--umumiy-ovozli-auditoriya-maxfiyligi)
- **Taklif qilingan tekshiruv** — Guest tinglayotganda himoyalangan vazifa haqida so'rash.

### Inson tasdig'i

> **Olib tashlangan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** Tasdiqlanadigan tashqi amal qolmadi. Quyidagi chekka holatlar kuzatuvchanlik uchun saqlangan.

#### EC-APR-001

**Holat** — Ruxsatsiz tasdiqlash urinishi

- **Kutilgan xatti-harakat** — Qaror rad etiladi.
- **Foydalanuvchiga xabar** — Tasdiqlash ruxsati kerakligi ko'rsatiladi.
- **Tiklanish** — Tayinlangan vakolatli insonga yo'naltirish.
- **Ma'lumotlar butunligi va xavfsizlik** — Tasdiq o'zgarmaydi va bajarilmaydi.
- **Bog'liq oqimlar** — [UF-013](#uf-013)
- **Bog'liq talablar** — [FR-APR-001](03-functional-requirements.md#fr-apr-001--korib-chiqish-va-qaror-qabul-qilish), [FR-APR-003](03-functional-requirements.md#fr-apr-003--tuzatishlar-ruxsat-va-ikki-marta-bajarilishning-oldini-olish), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--imtiyozli-kirish-va-qayta-tekshirish)
- **Taklif qilingan tekshiruv** — Ruxsatsiz a'zo sifatida tasdiq yuborish.

#### EC-APR-002

**Holat** — Tasdiqlangan taklif tahrirlandi

- **Kutilgan xatti-harakat** — O'zgargan amal uchun oldingi tasdiq bekor qilinadi.
- **Foydalanuvchiga xabar** — Qayta ko'rib chiqish kerakligi ko'rsatiladi.
- **Tiklanish** — Tahrirlangan taklifni tasdiqqa yuborish.
- **Ma'lumotlar butunligi va xavfsizlik** — Oldingi qarorlar tarixi saqlanadi va tasdiq tasdiqlangan versiyaga bog'lanadi.
- **Bog'liq oqimlar** — [UF-013](#uf-013)
- **Bog'liq talablar** — [FR-APR-003](03-functional-requirements.md#fr-apr-003--tuzatishlar-ruxsat-va-ikki-marta-bajarilishning-oldini-olish), [NFR-CONS-003](04-non-functional-requirements.md#nfr-cons-003--tasdiq-va-tashqi-bajarilish-izchilligi)
- **Taklif qilingan tekshiruv** — Tasdiqdan keyin qabul qiluvchilarni o'zgartirish.

#### EC-APR-003

**Holat** — Tasdiq paytida qayta ishga tushish

- **Kutilgan xatti-harakat** — Yozilgan qaror yoki kutilayotgan holat tiklanadi.
- **Foydalanuvchiga xabar** — Tiklangan holat ko'rsatiladi.
- **Tiklanish** — Tegishlicha ko'rib chiqishni yoki xavfsiz bajarishni davom ettirish.
- **Ma'lumotlar butunligi va xavfsizlik** — Kutilayotgan yoki rad etilgan taklif bajarilmaydi.
- **Bog'liq oqimlar** — [UF-013](#uf-013)
- **Bog'liq talablar** — [FR-APR-002](03-functional-requirements.md#fr-apr-002--saqlanadigan-tasdiq-holati), [NFR-DUR-002](04-non-functional-requirements.md#nfr-dur-002--saqlanadigan-job-va-tasdiq-holati)
- **Taklif qilingan tekshiruv** — Kutilayotganda va qaror saqlangandan keyin qayta ishga tushirish.

#### EC-APR-004

**Holat** — Bajarishdan oldin ruxsat bekor qilindi

- **Kutilgan xatti-harakat** — Qayta tekshiriladi va ta'sirlangan amal bloklanadi.
- **Foydalanuvchiga xabar** — Kirish o'zgargani uchun bajarish bloklangani ko'rsatiladi.
- **Tiklanish** — Kerak bo'lsa qayta ruxsat olib, yangi taklifni ko'rib chiqish.
- **Ma'lumotlar butunligi va xavfsizlik** — Eskirgan vakolat bilan side-effect bo'lmaydi.
- **Bog'liq oqimlar** — [UF-013](#uf-013), [UF-020](#uf-020)
- **Bog'liq talablar** — [FR-ACL-005](03-functional-requirements.md#fr-acl-005--ruxsatlarni-qayta-tekshirish), [FR-APR-003](03-functional-requirements.md#fr-apr-003--tuzatishlar-ruxsat-va-ikki-marta-bajarilishning-oldini-olish), [NFR-SEC-003](04-non-functional-requirements.md#nfr-sec-003--imtiyozli-kirish-va-qayta-tekshirish)
- **Taklif qilingan tekshiruv** — Tasdiqdan keyin so'rovchi yoki tasdiqlovchi huquqlarini bekor qilish.

#### EC-APR-005

**Holat** — Takroriy bajarish so'rovlari

- **Kutilgan xatti-harakat** — Bitta amaldagi tashqi amal saqlanadi.
- **Foydalanuvchiga xabar** — Mavjud natija yoki kutilayotgan solishtirish ko'rsatiladi.
- **Tiklanish** — Ma'lum natijadan qayta foydalanish yoki solishtirish.
- **Ma'lumotlar butunligi va xavfsizlik** — Takroriy tashqi ta'sirlardan qochiladi.
- **Bog'liq oqimlar** — [UF-013](#uf-013)
- **Bog'liq talablar** — [FR-APR-003](03-functional-requirements.md#fr-apr-003--tuzatishlar-ruxsat-va-ikki-marta-bajarilishning-oldini-olish), [NFR-CONS-003](04-non-functional-requirements.md#nfr-cons-003--tasdiq-va-tashqi-bajarilish-izchilligi)
- **Taklif qilingan tekshiruv** — Qayta urinishlar va parallel bajarish so'rovlarini poyga holatida yuborish.

#### EC-APR-006

**Holat** — Natijasi noaniq tashqi timeout

- **Kutilgan xatti-harakat** — Muvaffaqiyatni aniqlab bo'lmasa, solishtirish uchun ushlab turiladi.
- **Foydalanuvchiga xabar** — "Natija noma'lum" yoki "solishtirish kutilmoqda" ko'rsatiladi.
- **Tiklanish** — Har qanday xavfsiz ruxsat berilgan qayta urinishdan oldin provayder holati tekshiriladi.
- **Ma'lumotlar butunligi va xavfsizlik** — Bajarilgan bo'lishi mumkin bo'lgan side-effect hech qachon ko'r-ko'rona takrorlanmaydi.
- **Bog'liq oqimlar** — [UF-013](#uf-013)
- **Bog'liq talablar** — [FR-APR-003](03-functional-requirements.md#fr-apr-003--tuzatishlar-ruxsat-va-ikki-marta-bajarilishning-oldini-olish), [NFR-REL-002](04-non-functional-requirements.md#nfr-rel-002--chegaralangan-qayta-urinishlar-va-timeoutlar), [NFR-CONS-003](04-non-functional-requirements.md#nfr-cons-003--tasdiq-va-tashqi-bajarilish-izchilligi)
- **Taklif qilingan tekshiruv** — Integratsiya stub'i muvaffaqiyatni yozgandan keyin javobni tashlab yuborish.

### Natijalar va yetkazish

#### EC-OUT-001

> **Olib tashlangan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** Quyidagi matn kuzatuvchanlik uchun saqlangan.

**Holat** — Uchrashuvga kirish huquqi yo'q recap qabul qiluvchisi

- **Kutilgan xatti-harakat** — Qabul qiluvchining kirish holati tasdiqlovchiga ko'rsatiladi va oshkor qilish siyosati qo'llanadi.
- **Foydalanuvchiga xabar** — Tasdiqdan oldin so'rovchi va tasdiqlovchi ogohlantiriladi.
- **Tiklanish** — Qabul qiluvchini olib tashlash yoki siyosat bo'yicha tasdiqlash.
- **Ma'lumotlar butunligi va xavfsizlik** — Havolalar o'z-o'zidan hech qachon kirish huquqini bermaydi. Siyosat ruxsat bermasa, himoyalangan kontent biriktirilmaydi.
- **Bog'liq oqimlar** — [UF-021](#uf-021)
- **Bog'liq talablar** — [FR-OUT-004](03-functional-requirements.md#fr-out-004--tasdiqlangan-recap-emailni-yetkazish), [NFR-PRIV-006](04-non-functional-requirements.md#nfr-priv-006--recap-email-oshkor-qilish-chegaralari)
- **Taklif qilingan tekshiruv** — Mock yuboruvchiga ichki va tashqi qabul qiluvchilari bor recap'ni tasdiqlash.

#### EC-OUT-002

> **Qisman amalga oshirilgan (2026-12-01).** TTS xatosi meeting'ni "xato" holatiga o'tkazadi, qayta ishlash ovozli xulosadan davom etadi. Email qismi olib tashlangan ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).

**Holat** — TTS yoki email provayderi xatosi

- **Kutilgan xatti-harakat** — Transkript va matnli xulosa ochiq qoladi. Xato bergan natija belgilanadi va chegaralangan qayta urinishga ruxsat beriladi. Emailda noaniq yuborish qayta urinishdan oldin solishtiriladi.
- **Foydalanuvchiga xabar** — Qaysi natija xato bergani va qayta urinish imkoniyati ko'rsatiladi.
- **Tiklanish** — Chegaralar doirasida qayta urinish yoki siyosat ruxsat bersa provayderni almashtirish.
- **Ma'lumotlar butunligi va xavfsizlik** — Takroriy email bo'lmaydi. Qisman audio to'liq deb ko'rsatilmaydi.
- **Bog'liq oqimlar** — [UF-021](#uf-021)
- **Bog'liq talablar** — [FR-OUT-002](03-functional-requirements.md#fr-out-002--xulosa-audio-fayli), [FR-OUT-004](03-functional-requirements.md#fr-out-004--tasdiqlangan-recap-emailni-yetkazish), [NFR-REL-002](04-non-functional-requirements.md#nfr-rel-002--chegaralangan-qayta-urinishlar-va-timeoutlar)
- **Taklif qilingan tekshiruv** — TTS xatosini va stub yetkazishni yozgandan keyin email timeout'ini kiritish.

## Tahrirlanadigan Mermaid oqim diagrammalari

Bu diagrammalar foydalanuvchiga ko'rinadigan qarorlar va natijalarni ko'rsatadi. Asl topshiriqdagi C4, sequence, ma'lumotlar bazasi ER va LangGraph diagrammalari arxitektura topshiriladiganlari bo'lib qoladi.

> **Eslatma (2026-12-01).** Bu diagrammalar talablar bosqichidagi rejani ko'rsatadi.
> - Ulardagi inson tasdig'i va recap email qadamlari olib tashlangan ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).
> - Oqimli transkript va uzilishdan tiklanish keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).
> - Hozirgi amalga oshirishni [`docs/diagrams/`](../diagrams/05-sequence-diagrams.md) ko'rsatadi.

### Yagona yozib olish oqimi · UF-004–UF-009

> **Yangilangan (2026-11-27).** Chrome orqali yozish (UF-006) olib tashlandi, LiveKit orqali yozish (UF-004) esa Phase B'da ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)).

```mermaid
flowchart TD
    Start["Yozib olish usulini tanlash"] --> Mic["Brauzer mikrofoni"]
    Start --> Upload["Audio yoki video fayl yuklash"]
    Start --> Native["LiveKit orqali yozish · Phase B"]
    Start --> Bot["Tashqi meeting bot · Attendee"]
    Mic --> Gate{"Manba va manzil ruxsat berilganmi, kerak bo'lsa rozilik bormi?"}
    Upload --> Gate
    Native --> Gate
    Bot --> Gate
    Gate -->|Yo'q| Block["Ruxsat yoki rozilik muammosini ko'rsatish"]
    Gate -->|Ha| Record["Mediani yozish yoki uzatish va holatni ko'rsatish"]
    Record -->|"To'liq yoki tiklangan media qabul qilindi"| Ingest["Yagona qabul qilish va qayta ishlash"]
    Record -->|Xato| Error["Uzilish yoki xato va mavjud tiklash yo'lini ko'rsatish"]
```

### Yozuv uzilishi va tiklanish · UF-006–UF-007, UF-009

```mermaid
flowchart TD
    Capture["Yozish faol"] --> Loss["Aloqa uzilishi, sahifa yangilanishi yoki manba uzilishi"]
    Loss --> Check{"Ruxsat berilgan tiklash qo'llab-quvvatlanadimi?"}
    Check -->|Ha| Resume["O'sha yozuvni davom ettirish va tiklangan audiodagi takrorni olib tashlash"]
    Check -->|Yo'q| Stop["To'xtatish yoki saqlangan mediani yakunlashni taklif qilish"]
    Resume --> Gap{"Tiklab bo'lmaydigan oraliq bormi?"}
    Stop --> Gap
    Gap -->|Ha| Disclose["Ma'lum bo'shliqni ochiq aytish"]
    Gap -->|Yo'q| Save["Ruxsat berilgan yozilgan audioni saqlash"]
    Disclose --> Save
```

### Yuklashdan transkript va tahlilgacha · UF-008–UF-012

```mermaid
flowchart TD
    Upload["Qo'llab-quvvatlanadigan mediani yuklash"] --> Check{"Yuklash va tekshiruv muvaffaqiyatlimi?"}
    Check -->|Yo'q| Fix["Nima qilish kerakligi aytilgan xato yoki bekor qilishni ko'rsatish"]
    Check -->|Ha| Queue["Aslini saqlash va job holatini ko'rsatish"]
    Queue --> Speech["Mediani tayyorlash, matnga aylantirish, spikerlarni belgilash, vaqtni moslashtirish"]
    Speech --> Ready{"Foydalansa bo'ladigan transkript bormi?"}
    Ready -->|Yo'q| Recover["Xatoni ko'rsatish va xavfsiz tiklashni taklif qilish"]
    Ready -->|Ha| Review["Sinxron ijro va transkriptni ko'rib chiqish"]
    Review --> Extract["Taklif qilingan topilmalarni ajratib olish va tekshirish"]
    Review --> Edit["Transkript yoki spiker nomlarini tuzatish"]
    Edit --> Impact["Qidiruvni yangilash, ta'sirlangan topilmalarni qayta tekshirish yoki eskirgan deb belgilash"]
```

### Dalil tekshiruvi va inson tasdig'i · UF-012–UF-013

```mermaid
flowchart TD
    Claim["Taklif qilingan topilma"] --> Quote{"Iqtibos ruxsat berilgan transkriptda bormi?"}
    Quote -->|Yo'q| Unverified["Tasdiqlanmagan holda qoldirish"]
    Quote -->|Ha| Supports{"Kontekst da'voni qo'llab-quvvatlaydimi?"}
    Supports -->|Yo'q| Unverified
    Supports -->|Ha| Confirm["Spiker, vaqt va iqtibos bilan tasdiqlash"]
    Confirm --> Proposal["Taklif qilingan tashqi amalni yuborish"]
    Proposal --> Review{"Tayinlangan inson aynan shu versiyani tasdiqlaydimi?"}
    Review -->|Kutilmoqda yoki rad etildi| Hold["Bajarmasdan holatni saqlash"]
    Review -->|Tasdiqlandi| Check{"Joriy ruxsatlar va tasdiq hali ham amal qiladimi?"}
    Check -->|Yo'q| Block["Bloklash yoki qayta ko'rib chiqishni so'rash"]
    Check -->|Ha| Run["Tasdiqlangan amalni bir marta bajarish"]
    Run -->|Noaniq natija| Reconcile["Xavfsiz qayta urinishdan oldin solishtirish"]
```

### Uchrashuv vazifasidan task va hisobotgacha · UF-012–UF-014, UF-019

> **Olib tashlangan (2026-11-27).** Vazifalar va vazifa hisobotlari olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Tekshirilgan vazifalar endi odamlarga tasdiqlangan recap email orqali yetadi (quyidagi *Uchrashuv natijalari va yetkazish · UF-021* ga qarang). Diagramma tarix uchun saqlangan.

```mermaid
flowchart TD
    Item["Tekshirilgan uchrashuv vazifasi"] --> Approval{"Yuborishga tasdiqlanganmi?"}
    Approval -->|Yo'q| Hold["Kutilayotgan yoki rad etilgan holda qoldirish"]
    Approval -->|Ha| Task["Ruxsat berilgan manzilda bog'langan task yaratish"]
    Task --> Update["Vakolatli ishtirokchilar taskni yangilaydi"]
    Update --> Ask["Matn yoki ovoz orqali hisobot so'rash"]
    Ask --> Current{"Joriy ruxsat berilgan task yozuvlari bormi?"}
    Current -->|Ha| Report["Qabul qiluvchi doirasida manbali hisobot yetkazish"]
    Current -->|Yo'q| Limited["Yangilik yoki mavjudlik cheklovini aytish"]
```

### Mustaqil matnli va ovozli yordamchi · UF-016–UF-017

> **Qisman keyinga qoldirilgan (2026-11-27).** Matnli yo'l doirada qoladi. Ovozli yo'l va bo'lib qo'yish keyinga qoldirilgan, mentorning yozma roziligi kutilmoqda (DEC-016).

```mermaid
flowchart TD
    Start["Mustaqil yordamchini ochish"] --> Mode{"Kirish rejimini tanlash"}
    Mode -->|Matn| Text["Yozma savol yuborish"]
    Mode -->|Ovoz| Speech["Mikrofon ruxsati bilan savolni aytish"]
    Text --> Retrieve["Faqat ruxsat berilgan uchrashuv va hujjat dalillarini olish"]
    Speech --> Retrieve
    Retrieve --> Supported{"Dalil javobni qo'llab-quvvatlaydimi?"}
    Supported -->|Yo'q| Uncertain["Noaniqlikni aytish"]
    Supported -->|Ha| Answer["Bosiladigan havolalar bilan javob"]
    Answer -->|Ovozli rejim| Speak["Sintez qilingan javobni ijro qilish"]
    Speak -->|Bo'lib qo'yish| Stop["Ijroni to'xtatib, keyingi savolni tinglash"]
```

### AI jamoa vakili va umumiy auditoriya · UF-018, UF-020

> **Olib tashlangan (2026-11-27).** Yo'q a'zolar o'rniga AI gapirishi olib tashlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Diagramma tarix uchun saqlangan. Ruxsatni bekor qilish (UF-020) qolgan barcha oqimlarga baribir tegishli.

```mermaid
flowchart TD
    Ask["Ishtirokchi o'zimizning uchrashuvda yordamchidan so'raydi"] --> Audience{"So'rovchi va barcha mo'ljallangan tinglovchilar ruxsatlimi?"}
    Audience -->|Yo'q yoki noma'lum| Hold["Cheklangan umumiy kontentni ushlab qolish"]
    Audience -->|Ha| Retrieve["Faqat hammaga ruxsat berilgan dalillarni olish"]
    Retrieve --> Check{"Ijrodan oldin auditoriya hali ham ruxsatlimi?"}
    Check -->|Yo'q| Hold
    Check -->|Ha| Speak["Yordamchi sifatida manbasini aytib gapirish"]
    Speak -->|Auditoriya o'zgardi| Stop["To'xtatish yoki ushlab qolish va qayta baholash"]
    Stop --> Audience
```

### Uchrashuv natijalari va yetkazish · UF-021

```mermaid
flowchart TD
    Done["Qayta ishlash tugadi"] --> Outputs["JSON transkript, xulosa va MP3 xulosa audiosi"]
    Outputs --> View["Vakolatli ko'ruvchi o'qiydi, tinglaydi yoki yuklab oladi"]
    Outputs --> Propose["Tekshiruvchi recap email taklif qiladi"]
    Propose --> Review{"Tasdiqlovchi aniq mazmun va qabul qiluvchilarni qabul qiladimi?"}
    Review -->|Kutilmoqda yoki rad etildi| Hold["Email yuborilmaydi"]
    Review -->|Tasdiqlandi| Check{"Ruxsatlar va tasdiq hali ham amal qiladimi?"}
    Check -->|Yo'q| Block["Bloklash va qayta ko'rib chiqishni so'rash"]
    Check -->|Ha| Send["Emailni bir marta yuborish"]
    Send -->|Noaniq natija| Reconcile["Xavfsiz qayta urinishdan oldin solishtirish"]
```

## Foydalanuvchi oqimlari qamrovi jadvali

| Oqim | Yo'l | Manba toifasi | Funksional modullar |
| --- | --- | --- | --- |
| [UF-001](#uf-001) | Ro'yxatdan o'tish, kirish va sessiyani boshqarish | Poydevor | AUTH, WS |
| [UF-002](#uf-002) | Maxfiy shaxsiy workspace — UF-003 bilan almashtirilgan | Poydevor va kengaytma | WS, ACL (TSK olib tashlangan) |
| [UF-003](#uf-003) | Workspace yaratish, taklifnomalar va a'zolik | Poydevor va kengaytma | WS, ACL |
| [UF-004](#uf-004) | LiveKit orqali o'zimizning uchrashuv — Phase B | Kengaytma | MTG, ACL, CAP |
| [UF-005](#uf-005) | Tashqi uchrashuvni yozib olish — Phase A asosiy | Kengaytma | CAP, ACL |
| [UF-006](#uf-006) | Chrome extension orqali yozish — Olib tashlangan | Kengaytma | CAP, ACL |
| [UF-007](#uf-007) | Brauzer mikrofoni va oqimli transkript | Asl topshiriq | CAP, STT |
| [UF-008](#uf-008) | Audio va video yuklash | Asl topshiriq, kengaytma aniqlashtirishlari bilan | CAP, MED, MTG |
| [UF-009](#uf-009) | Fonda media qayta ishlash | Asl topshiriq | MED, STT, SPK |
| [UF-010](#uf-010) | Ixtiyoriy ovozni ro'yxatdan o'tkazish va moslashtirish | Asl topshiriq | SPK |
| [UF-011](#uf-011) | Uchrashuvni ko'rib chiqish va transkriptni tahrirlash | Asl topshiriq, kengaytma aniqlashtirishlari bilan | MTG, TRN, SPK (ANA olib tashlangan) |
| [UF-012](#uf-012) | Uchrashuv tahlili va dalillar | Asl topshiriq, muddat kengaytmasi bilan | INT, MED |
| [UF-013](#uf-013) | Inson tasdig'i va amalni yuborish (recap email) | Asl topshiriq, kengaytma himoyalari bilan | APR, OUT |
| [UF-014](#uf-014) | Shaxsiy va jamoa vazifalarini boshqarish — Olib tashlangan | Kengaytma | TSK, ACL |
| [UF-015](#uf-015) | Hujjatlarni qabul qilish | Asl topshiriq, manbalarni boshqarish kengaytmalari bilan | DOC, RAG |
| [UF-016](#uf-016) | Uchrashuvlar va hujjatlar bo'ylab matnli Q&A | Asl topshiriq | RAG, AST |
| [UF-017](#uf-017) | Mustaqil jonli ovozli yordamchi — Keyinga qoldirilgan | Asl topshiriq, maxfiy tarix kengaytmasi bilan | AST, RAG |
| [UF-018](#uf-018) | O'zimizning uchrashuvdagi AI jamoa vakili — Olib tashlangan | Kengaytma | REP, AST |
| [UF-019](#uf-019) | Joriy vazifalar bo'yicha mustaqil hisobot — Olib tashlangan | Kengaytma | TSK, AST, REP, ANA |
| [UF-020](#uf-020) | Ruxsatni bekor qilish, rol o'zgarishi va muddat tugashi | Poydevor va kengaytma | ACL, WS, APR |
| [UF-021](#uf-021) | Uchrashuv natijalari va yetkazish — Phase A | Asl topshiriq, kengaytma bilan | OUT, APR |

## Chekka holatlar qamrovi jadvali

| Chekka holat | Ssenariy | Bog'liq oqimlar |
| --- | --- | --- |
| [EC-AUTH-001](#ec-auth-001) | Noto'g'ri yoki muddati o'tgan sessiya | [UF-001](#uf-001), [UF-020](#uf-020) |
| [EC-AUTH-002](#ec-auth-002) | Ruxsatsiz resurs identifikatori | [UF-002](#uf-002), [UF-011](#uf-011) |
| [EC-AUTH-003](#ec-auth-003) | Boshqa workspace'ga kirish urinishi | [UF-002](#uf-002), [UF-016](#uf-016), [UF-019](#uf-019) |
| [EC-AUTH-004](#ec-auth-004) | Faol ish paytida a'zolik bekor qilindi | [UF-013](#uf-013), [UF-020](#uf-020) |
| [EC-AUTH-005](#ec-auth-005) | Guest yoki tashqi ruxsatnoma muddati tugadi | [UF-004](#uf-004), [UF-020](#uf-020) |
| [EC-AUTH-006](#ec-auth-006) | Oxirgi egani chiqarish | [UF-003](#uf-003), [UF-020](#uf-020) |
| [EC-REC-001](#ec-rec-001) | Mikrofon yoki kamera ruxsati rad etildi | [UF-004](#uf-004), [UF-006](#uf-006), [UF-007](#uf-007) |
| [EC-REC-002](#ec-rec-002) | Tarmoq uzilishi va brauzer sahifasini yangilash | [UF-007](#uf-007) |
| [EC-REC-003](#ec-rec-003) | Uzilishdan keyin takroriy audio bo'laklar | [UF-007](#uf-007), [UF-009](#uf-009) |
| [EC-REC-004](#ec-rec-004) | Tiklab bo'lmaydigan yozuv bo'shlig'i | [UF-006](#uf-006), [UF-007](#uf-007) |
| [EC-REC-005](#ec-rec-005) | Yozish paytida ishtirokchi qo'shiladi yoki chiqadi | [UF-004](#uf-004) |
| [EC-REC-006](#ec-rec-006) | Yozishga rozilik qaytarib olindi | [UF-004](#uf-004), [UF-005](#uf-005), [UF-006](#uf-006), [UF-007](#uf-007) |
| [EC-REC-007](#ec-rec-007) | Extension popup'i yopiladi | [UF-006](#uf-006) |
| [EC-REC-008](#ec-rec-008) | Tashqi botni kiritish kechikdi yoki rad etildi | [UF-005](#uf-005) |
| [EC-REC-009](#ec-rec-009) | Provayderda yozish xatosi yoki takroriy hodisa | [UF-005](#uf-005) |
| [EC-REC-010](#ec-rec-010) | Meeting platformasidagi ishtirokchi ismlari yo'q, takrorlangan yoki o'zgartirilgan | [UF-005](#uf-005), [UF-011](#uf-011) |
| [EC-MED-001](#ec-med-001) | Qo'llab-quvvatlanmaydigan yoki buzilgan fayl | [UF-008](#uf-008), [UF-009](#uf-009) |
| [EC-MED-002](#ec-med-002) | Uzilgan yuklash | [UF-008](#uf-008) |
| [EC-MED-003](#ec-med-003) | Ko'p soatlik kirish | [UF-008](#uf-008), [UF-009](#uf-009) |
| [EC-MED-004](#ec-med-004) | Worker ishdan chiqdi | [UF-009](#uf-009) |
| [EC-MED-005](#ec-med-005) | Provayder timeout'i yoki so'rovlar chegarasi | [UF-009](#uf-009) |
| [EC-MED-006](#ec-med-006) | Qisman transkripsiya xatosi | [UF-007](#uf-007), [UF-009](#uf-009) |
| [EC-MED-007](#ec-med-007) | Takroriy qayta urinish yoki qayta ishlash so'rovi | [UF-009](#uf-009), [UF-012](#uf-012) |
| [EC-MED-008](#ec-med-008) | Vaqt belgilarini moslashtirish xatosi | [UF-009](#uf-009), [UF-011](#uf-011) |
| [EC-SPK-001](#ec-spk-001) | Yetarli bo'lmagan yoki buzilgan ro'yxatdan o'tish namunasi | [UF-010](#uf-010) |
| [EC-SPK-002](#ec-spk-002) | Noma'lum spiker | [UF-010](#uf-010), [UF-011](#uf-011) |
| [EC-SPK-003](#ec-spk-003) | Past ishonchli ovoz mosligi | [UF-010](#uf-010) |
| [EC-SPK-004](#ec-spk-004) | Ustma-ust nutq | [UF-009](#uf-009), [UF-010](#uf-010), [UF-011](#uf-011) |
| [EC-SPK-005](#ec-spk-005) | Spikerni qayta nomlash yoki birlashtirish | [UF-010](#uf-010), [UF-011](#uf-011) |
| [EC-SPK-006](#ec-spk-006) | Ro'yxatdan o'tish qaytarib olindi | [UF-010](#uf-010) |
| [EC-AI-001](#ec-ai-001) | Dalil yo'q yoki yetarli emas | [UF-012](#uf-012), [UF-016](#uf-016), [UF-017](#uf-017) |
| [EC-AI-002](#ec-ai-002) | To'qib chiqarilgan iqtibos | [UF-012](#uf-012) |
| [EC-AI-003](#ec-ai-003) | Haqiqiy, lekin yetarli bo'lmagan iqtibos | [UF-012](#uf-012) |
| [EC-AI-004](#ec-ai-004) | Uchrashuv va hujjat dalillari bir-biriga zid | [UF-016](#uf-016), [UF-017](#uf-017) |
| [EC-AI-005](#ec-ai-005) | Transkript tahriri topilmalarni bekor qiladi | [UF-011](#uf-011), [UF-012](#uf-012), [UF-013](#uf-013) |
| [EC-AI-006](#ec-ai-006) | O'chirilgan yoki kirib bo'lmaydigan indekslangan manba | [UF-015](#uf-015), [UF-016](#uf-016), [UF-020](#uf-020) |
| [EC-AI-007](#ec-ai-007) | Transkript yoki hujjatdagi prompt injection | [UF-015](#uf-015), [UF-016](#uf-016), [UF-018](#uf-018), [UF-019](#uf-019) |
| [EC-AI-008](#ec-ai-008) | Model yoki reranking provayderi xatosi | [UF-012](#uf-012), [UF-016](#uf-016), [UF-017](#uf-017) |
| [EC-TSK-001](#ec-tsk-001) | Mas'ul yo'q yoki noaniq | [UF-012](#uf-012), [UF-014](#uf-014) |
| [EC-TSK-002](#ec-tsk-002) | Muddat yo'q | [UF-012](#uf-012), [UF-014](#uf-014), [UF-019](#uf-019) |
| [EC-TSK-003](#ec-tsk-003) | Eskirgan vazifa holati | [UF-014](#uf-014), [UF-019](#uf-019) |
| [EC-TSK-004](#ec-tsk-004) | Vazifa provayderi ishlamayapti | [UF-014](#uf-014), [UF-019](#uf-019) |
| [EC-TSK-005](#ec-tsk-005) | Ruxsatsiz maxfiy vazifa so'rovi | [UF-002](#uf-002), [UF-019](#uf-019) |
| [EC-TSK-006](#ec-tsk-006) | Vazifa va uchrashuv dalillari zid | [UF-018](#uf-018), [UF-019](#uf-019) |
| [EC-TSK-007](#ec-tsk-007) | Yo'q jamoa a'zosi haqida dalil yetarli emas | [UF-018](#uf-018), [UF-019](#uf-019) |
| [EC-TSK-008](#ec-tsk-008) | Xodim nomidan gapirishga urinish | [UF-018](#uf-018), [UF-019](#uf-019) |
| [EC-VOX-001](#ec-vox-001) | Jimlik yoki bo'lingan savol | [UF-017](#uf-017) |
| [EC-VOX-002](#ec-vox-002) | Sintez qilingan ijro paytida bo'lib qo'yish | [UF-017](#uf-017) |
| [EC-VOX-003](#ec-vox-003) | Ovozli ulanish uzildi | [UF-017](#uf-017), [UF-018](#uf-018) |
| [EC-VOX-004](#ec-vox-004) | Noma'lum yoki ruxsatsiz tinglovchilar | [UF-018](#uf-018) |
| [EC-VOX-005](#ec-vox-005) | Javob paytida auditoriya o'zgaradi | [UF-018](#uf-018), [UF-020](#uf-020) |
| [EC-VOX-006](#ec-vox-006) | Umumiy uchrashuvda cheklangan ma'lumot so'raldi | [UF-018](#uf-018) |
| [EC-APR-001](#ec-apr-001) | Ruxsatsiz tasdiqlash urinishi | [UF-013](#uf-013) |
| [EC-APR-002](#ec-apr-002) | Tasdiqlangan taklif tahrirlandi | [UF-013](#uf-013) |
| [EC-APR-003](#ec-apr-003) | Tasdiq paytida qayta ishga tushish | [UF-013](#uf-013) |
| [EC-APR-004](#ec-apr-004) | Bajarishdan oldin ruxsat bekor qilindi | [UF-013](#uf-013), [UF-020](#uf-020) |
| [EC-APR-005](#ec-apr-005) | Takroriy bajarish so'rovlari | [UF-013](#uf-013) |
| [EC-APR-006](#ec-apr-006) | Natijasi noaniq tashqi timeout | [UF-013](#uf-013) |
| [EC-OUT-001](#ec-out-001) | Uchrashuvga kirish huquqi yo'q recap qabul qiluvchisi | [UF-021](#uf-021) |
| [EC-OUT-002](#ec-out-002) | TTS yoki email provayderi xatosi | [UF-021](#uf-021) |

## Hal qilinmagan mahsulot, siyosat va integratsiya qarorlari

| Soha | Kutilgan xatti-harakat | Ko'rib chiqiladigan qaror |
| --- | --- | --- |
| Sessiyalar, a'zolik va bo'lishish | Noto'g'ri ruxsatnomalarni rad etish, joriy rol va resurs kirishini qo'llash. | Sessiya va taklifnoma muddati, mehmon shaxsini tekshirish, loyiha ruxsatlari merosi, egalikni o'tkazish va tiklash, bekor qilish vaqti va uchrashuvdan keyin bo'lishish. |
| Rozilik, saqlash muddati va ovoz profillari | Tegishli rozilik qarorini qo'llash, namunalar va saqlangan mediani himoyalash. | Ogohlantirish, rozilik dalili, kech qo'shilish, rozilikni qaytarib olish, yozish o'zgarishlari, asl nusxalar, hosilalar, ovoz ma'lumotlari va provayder nusxalarini saqlash va o'chirish. |
| Yozib olish va tiklanish | Tiklasa bo'ladigan audioni saqlash, tiklab bo'lmaydigan bo'shliqlarni aytish, qo'llab-quvvatlanadigan provayder holatlari haqida xabar berish. | Qo'llab-quvvatlanadigan brauzerlar va yozish rejimlari, o'zimizning alohida treklar, har bir platformada Attendee holati va kiritish xatti-harakati, bot resurs chegaralari, qayta ulanish va timeout qoidalari, qayta urinish va yuklash chegaralari. |
| Modellar, moslashtirish va qidiruv | Xatolar haqida xabar berish, dalil chegaralarini saqlash, noaniq natijani shartli qilish. | Sifat chegaralari, moslashtirish xato chegarasi, ustma-ust nutqni baholash, spikerni moslashtirish, qo'llab-quvvatlanadigan tillar, provayder tanlovi va qabul qilinadigan pasaytirilgan qidiruv xatti-harakati. 04-vazifadagi raqamli maqsadlar vaqtinchalik bo'lib qoladi. |
| Vazifalar va tasdiqlar (vazifa qismi 2026-11-27 da olib tashlangan) | Ruxsat berilgan joriy vazifa ma'lumotlarini o'qish va faqat aynan tasdiqlangan amalni bajarish. Noaniq natijalarni qayta urinishdan oldin solishtirish. | Vazifa provayderi va yangilik qoidalari, muddat va "muddati o'tgan" ma'nolari, tayinlangan tasdiqlovchilar, tasdiq muddati, ruxsat berilgan tuzatishlar va har bir integratsiya uchun solishtirish. |
| Yordamchi auditoriyasi va tarix | Oshkor qilishdan oldin va auditoriya o'zgarganda mo'ljallangan tinglovchilarni qayta tekshirish. | Tinglovchini aniqlash, maxfiy davomiy javob tajribasi, ovozli sessiyani tiklash va kirish o'zgargandan keyin saqlangan javoblar bilan ishlash. Tashqi uchrashuvda gapirish provayder qo'llab-quvvatlashi tasdiqlanmaguncha va imkoniyat tasdiqlanmaguncha doiradan tashqarida qoladi. |

Tekshiruv ssenariylari — takliflar. Avtomatik regressiya va xato testlari uchun pullik AI chaqiruvlarisiz test fayllari va mock'lardan foydalaniladi. Tanlangan integratsiyalarning haqiqiy imkoniyatlari ruxsat berilgan test muhitlarida alohida sinab ko'riladi.
