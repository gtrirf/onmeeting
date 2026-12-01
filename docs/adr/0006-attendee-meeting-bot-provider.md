# ADR-0006: Asosiy tashqi meeting bot provayderi sifatida Attendee

- **Holat** — Qabul qilingan. Attendee — dasturchi tasdiqlagan asosiy provayder. **Amaliy tekshiruv o'tkazildi (2026-12-01, [ADR-0013](0013-attendee-integration-in-practice.md)): Google Meet va Microsoft Teams tasdiqlandi, Zoom kutilmoqda.**
- **Sana** — 2026-11-27
- **Nimaning o'rnini egallaydi** — [ADR-0003](0003-livekit-plane-and-recall-integrations.md)dagi Recall.ai qarori, 3-band. Recall.ai muqobil provayderga aylanadi. ADR-0003'dagi LiveKit qarori o'zgarmaydi.
- **Doira** — Tashqi uchrashuvlarda qatnashish va yozib olish (`FR-CAP-004`). O'zimizning uchrashuvlar LiveKit'da qoladi.
- **O'zgartirilgan (2026-11-27)** — [ADR-0007](0007-phase-a-scope-refocus.md) Attendee orqali yozib olishni **Phase A asosiy oqimi**ga aylantiradi: P2 dan P0 ga ko'tariladi. LiveKit uchrashuvlari Phase B'ga o'tadi. Amaliy tekshiruv (DEC-006) va litsenziyani ko'rib chiqish endi muhim yo'lda (critical path).
- **O'zgartirilgan (2026-12-01)** — [ADR-0013](0013-attendee-integration-in-practice.md): kompaniya joylashtirgan nusxa (`attendee.i37.uz`), faqat MP3 audio, polling asosiy, webhook ixtiyoriy, ochiq manzil bo'lsa ishtirokchilar ovozi alohida. `MeetingBotProvider` port interfeysi hozir yo'q, bitta HTTPX klient bor.

Provayder faktlari 2026-11-27 da ochilgan rasmiy repozitoriylar va hujjatlardan olingan. Hech narsa o'rnatilmagan yoki ishga tushirilmagan. Provayder hujjatlashtirgan imkoniyatlar meeting platformasi, platforma akkaunt sozlamalari va joylashtirish rejimiga qarab farq qilishi mumkin. Har bir imkoniyat faqat [Attendee meeting bot integratsiyasi](../architecture/03-attendee-meeting-bot-integration.md) § 12 dagi tekshiruvlardan keyin tasdiqlangan hisoblanadi.

## Kontekst

OnMeeting tashqi platformalarda (Zoom, Google Meet, Microsoft Teams va boshqalar) o'tkaziladigan uchrashuvlarni meeting bot orqali yozib olishi, keyin yozuvlarni o'z pipeline'ida qayta ishlashi kerak ([mahsulot g'oyasi](../requirements/01-product-vision.md) § 5, `FR-CAP-004`, `FR-CAP-007`). ADR-0003 hosted SaaS bo'lgan Recall.ai'ni tanlagan edi. Dasturchi asosiy provayder sifatida o'zimiz joylashtira oladigan meeting bot API — **Attendee**'ni tanladi. Qaror gibrid lokal va bulut AI yo'nalishini saqlaydi ([ADR-0002](0002-hybrid-ai-provider-architecture.md)): oshkor qilish siyosati boshqacha ruxsat bermasa, uchrashuv mediasi OnMeeting boshqaradigan infratuzilma ichida qoladi.

## Qaror

1. **Attendee** — asosiy tashqi meeting bot provayderi. U o'z ilovasi, PostgreSQL, Redis va bot runtime'i bilan **mustaqil joylashtirilgan, o'zimiz joylashtirgan xizmat** sifatida ishlaydi. U OnMeeting bilan hech qanday ma'lumotlar bazasini bo'lishmaydi.
2. OnMeeting `MeetingBotProvider` port ortidagi **provider adapter** orqali ulanadi. Adapter Attendee'ning **REST API'sidan HTTPX bilan** foydalanadi va Attendee **webhook'larini** OnMeeting API orqali qabul qiladi.
3. **LiveKit** o'zimizning audio va video uchrashuvlar uchun mas'ul bo'lib qoladi. Attendee faqat tashqi uchrashuvda qatnashish va yozib olish bilan shug'ullanadi.
4. Import qilingan yozuvlarni transkripsiya, diarization va tahlil qilishni OnMeeting'ning o'z media pipeline'i, [ADR-0002](0002-hybrid-ai-provider-architecture.md) bo'yicha lokal yoki bulut AI bilan bajaradi. Attendee tomonidagi transkripsiya **odatiy holatda ishlatilmaydi**. Agar yoqilsa, bu o'sha transkripsiya provayderiga oshkor qilish hisoblanadi va siyosat tasdig'ini talab qiladi.
5. **Recall.ai** va **Vexa** xuddi shu port ortidagi hujjatlashtirilgan muqobil provayderlar bo'lib qoladi.
6. Attendee chiqish endpoint'larini hujjatlashtirgan bo'lsa ham, tashqi uchrashuvlarga AI nutqi yoki media chiqarish alohida ruxsatsiz doiradan tashqarida qoladi (`FR-REP-001`, [MVP rejasi](../requirements/06-mvp-and-stretch-goals.md) § 2).

## Provayderlarni solishtirish

| Mezon | Attendee (asosiy) | Recall.ai (muqobil, oldingi tanlov) | Vexa (muqobil) |
| --- | --- | --- | --- |
| Yetkazish modeli | O'zimiz joylashtiradigan Django ilova, hamda app.attendee.dev'dagi hosted nusxa | Regionlarga bo'lingan hosted SaaS | O'zimiz joylashtiradigan Docker Compose stack, hamda hosted xizmat |
| Litsenziya | **Elastic License 2.0** (manbasi ochiq, lekin OSI bo'yicha open source emas). Dasturni uchinchi tomonlarga hosted yoki managed xizmat sifatida taklif qilishni cheklaydi. [LICENSE](https://github.com/attendee-labs/attendee/blob/main/LICENSE) | Yopiq (proprietary) xizmat | README bo'yicha Apache-2.0. [Repository](https://github.com/Vexa-ai/vexa) |
| Platformalar (hujjatlashtirilgan) | README yo'l xaritasida Zoom, Google Meet, Microsoft Teams va Webex "bajarilgan" deb belgilangan. Zoom uchun sozlash hujjatlashtirilgan. [Repository](https://github.com/attendee-labs/attendee), [Docs](https://docs.attendee.dev/) | Zoom, Google Meet, Microsoft Teams, Webex va GoTo Meeting (beta). [Bot overview](https://docs.recall.ai/docs/bot-overview) | Google Meet, Microsoft Teams va Zoom production'ga tayyor deb sanalgan. Jitsi jonli tekshiruvi kutilmoqda. |
| Bot hayot sikli | 16 ta hujjatlashtirilgan holat, jumladan kutish zali, yozilmoqda, yozish pauzada, yozishga ruxsat berilmadi, keyingi qayta ishlash, tugadi, jiddiy xato va ma'lumotlar o'chirildi | Hayot sikli hodisalari provayder ma'lumotnomasida hujjatlashtirilgan | Batafsil ko'rib chiqilmagan |
| Takrorning oldini olish | Bot yaratishda `deduplication_key`. Xuddi shu kalitli bot yakuniy bo'lmagan holatda bo'lsa, yaratish bloklanadi. | Bu qaror uchun ko'rib chiqilmagan | Ko'rib chiqilmagan |
| Webhook haqiqiyligi | `X-Webhook-Signature`, HMAC-SHA256, base64 kodlangan, hamda har bir yetkazish uchun `idempotency_key` | `webhook-*` sarlavhalari orqali HMAC-SHA256, eski akkauntlarda Svix sarlavhalari | Ko'rib chiqilmagan. Transkriptlar so'rab olinadi (polling), WebSocket oqimi rejalashtirilgan. |
| Yozuvni olish | `GET /api/v1/bots/{id}/recording` qisqa muddatli S3 URL va `start_timestamp_ms` qaytaradi. Tashqi bucket'ga ixtiyoriy yuklash. | Media yorliqlari va muddati tugaydigan yuklab olish URL'lari, sozlanadigan saqlash muddati bilan | Ko'rib chiqilmagan |
| Ma'lumotlar joylashuvi | Operatorning infratuzilmasi. Ko'rib chiqilgan README'da saqlash AWS ma'lumotlari bilan sozlanadi. | Har bir akkaunt uchun tanlangan Recall.ai regioni | Operatorning infratuzilmasi |
| Production'da ishlatish | README standart Celery rejimini "not suitable for production" (production uchun mos emas) deydi va Kubernetes'dan "each bot ... in its own isolated pod" (har bir bot o'zining alohida pod'ida) bilan foydalanishni aytadi. Rasmiy Kubernetes yo'riqnomasi pullik rejaning bir qismi. | Vendor boshqaradi | Ubuntu 24.04 production maqsadi. Docker engine v26 yoki undan yangi. |
| Transkripsiya | Provayder tomonidagi variantlar hujjatlashtirilgan. README Zoom transkripsiyasi uchun Deepgram kaliti kerakligini aytadi. | Provayder va platforma subtitr variantlari | Whisper asosidagi transkripsiya ichida bor. Faqat-yozib-olish rejimi mavjud. |

## Nega Recall.ai emas, Attendee

- **Ma'lumotlar ustidan nazorat.** O'zimiz joylashtirgan bot xizmati xom uchrashuv audio va videosini ([ADR-0002](0002-hybrid-ai-provider-architecture.md)dagi C3 ma'lumot toifasi) OnMeeting boshqaradigan infratuzilmada saqlaydi. Bu faqat-lokal qayta ishlash rejimlarini qo'llab-quvvatlaydi.
- **Vendorga kamroq bog'liqlik.** Yozib olish foydalanish bo'yicha to'lanadigan tashqi SaaS akkaunti, region yoki saqlash muddati standartlariga bog'liq emas. ADR-0003'da yozilgan Recall.ai faktlari solishtirish uchun saqlangan.
- **Tekshirsa bo'ladigan implementatsiya.** Manba ochiqligi bot xatti-harakati, holatlar bilan ishlash va saqlash yo'llarini ko'rib chiqishga imkon beradi.
- OnMeeting idempotentlik talablariga tegishli **hujjatlashtirilgan xavfsizlik mexanizmlari**: bot `deduplication_key`, webhook `idempotency_key`, provayder tomonidagi ma'lumotlarni o'chirish uchun `delete_data` va yozishni pauza qilish va davom ettirish endpoint'lari.
- **Stack'ka moslik.** Attendee jamoaga tanish PostgreSQL va Redis bilan alohida Python/Django xizmati sifatida ishlaydi va HTTPX adapter uchun qulay oddiy REST API'dan foydalanadi.

Boshqariladigan kengaytirish va vendor ta'minlaydigan ishonchlilikda Recall.ai kuchliroq bo'lib qoladi. O'zimiz joylashtirish amalda imkonsiz bo'lsa, u afzal zaxira variant.

## Oqibatlar va qabul qilingan trade-off'lar

- **Litsenziyani ko'rib chiqish kerak.** ELv2 dasturni uchinchi tomonlarga uning funksiyalarining katta qismini ochib beradigan managed xizmat sifatida taqdim etishni taqiqlaydi. OnMeeting'ning tashqi uchrashuvlarni yozib olish funksiyasi shu cheklovga tushadimi-yo'qmi, har qanday production yoki tijoriy foydalanishdan oldin huquqiy ko'rib chiqishni talab qiladi. Bu ADR hech qanday xulosa chiqarmaydi.
- **Ishlatish yuki.**
  - Production darajasidagi bot ajratilishi Kubernetes'ni talab qiladi, uch haftalik yetkazish esa Docker Compose'dan foydalanadi.
  - Compose'da (Celery rejimi) botlar "are killed on restart" (qayta ishga tushganda o'chiriladi), bitta worker'dagi botlar esa "share audio devices, so audio from separate meetings can bleed together" (audio qurilmalarini bo'lishadi, shuning uchun turli uchrashuvlar audiosi aralashib ketishi mumkin). Development rejimi har worker'da bitta bot bilan ishlashi kerak.
- **Platforma old shartlari.**
  - Zoom botlari Meeting SDK yoqilgan, dasturchiga tegishli Zoom ilovasini talab qiladi. Tasdiqlanmagan ilovalar faqat egasi bo'lgan akkaunt o'tkazgan uchrashuvlarga qo'shila oladi.
  - Yozish uchun tashkilotchi ruxsati kerak bo'lishi mumkin ("Joined - Recording Permission Denied").
  - Google Meet va Teams'da kiritish xatti-harakati uchrashuv va tashkilot sozlamalariga hamda ixtiyoriy tizimga kirgan bot akkauntlariga bog'liq.
- **Saqlash.** Ko'rib chiqilgan README saqlashni AWS ma'lumotlari bilan sozlaydi. OnMeeting tanlagan S3-mos omborni qo'llab-quvvatlashi tekshirilmagan, object storage mahsulotining o'zi ham hali ochiq ([ADR-0005](0005-core-technology-stack.md)).
- Har bir bot uchun **resurs talablari** ko'rib chiqilgan rasmiy manbalarda hujjatlashtirilmagan va o'lchanishi kerak.
- **Yetuklik.** Loyiha "rapidly adding features" (funksiyalarni tez qo'shmoqda) deydi, shuning uchun API xatti-harakati sinalgan versiyaga qotirilishi kerak.

## Bog'liq talablar

`FR-CAP-004`, `FR-CAP-006`, `FR-CAP-007`, `FR-ACL-006`, `FR-MED-001`, `FR-MED-003`, `FR-MED-004`, `NFR-SEC-004`, `NFR-SEC-005`, `NFR-INT-001`, `NFR-PRIV-001`, `NFR-PRIV-003`, `NFR-PRIV-004`, `NFR-REL-002`, `NFR-CONS-001`, `NFR-DUR-001`, `NFR-SCALE-002`, `NFR-TEST-001`, `NFR-TEST-002`. Bu ADR DEC-006 ostidagi meeting bot provayderini tanlashni hal qiladi. Amalga oshirish tekshiruvi DEC-006, rozilik va saqlash muddati DEC-005, sig'im DEC-011, haqiqiy provayder bilan qabul esa DEC-013 ostida qoladi.
