# ADR-0003: LiveKit va Plane mustaqil xizmatlar sifatida, Recall.ai tashqi API orqali

- **Holat** — Qabul qilingan (dasturchi bergan arxitektura yo'nalishi). Qisman almashtirilgan: Plane qarori (2-band) o'rniga [ADR-0004](0004-native-tasks-module.md) keldi, Recall.ai qarori (3-band) o'rniga esa Attendee'ni asosiy meeting bot provayderi qilgan [ADR-0006](0006-attendee-meeting-bot-provider.md) keldi. Quyidagi Recall.ai faktlari tarixiy solishtirish sifatida saqlangan, Recall.ai muqobil provayder bo'lib qoladi. LiveKit qarori kuchda qoladi.
- **Sana** — 2026-11-27
- **Doira** — O'zimizning uchrashuvlar, vazifalarni boshqarish va tashqi uchrashuvlarni yozib olish integratsiyalari
- **O'zgartirilgan (2026-11-27)** — [ADR-0007](0007-phase-a-scope-refocus.md) LiveKit orqali o'zimizning uchrashuvlarni **Phase B**'ga o'tkazadi. LiveKit yo'nalishi Phase B uchun reja bo'lib qoladi, lekin Phase A yetkazishiga kirmaydi.

Quyidagi provayder faktlari 2026-11-27 da ochilgan rasmiy hujjatlardan olingan. Ular mahsulotlarni ishga tushirib tekshirilmagan. **Taklif** deb belgilangan bandlar 2-bosqichda ko'rib chiqilishi kerak.

## Kontekst

Mahsulot g'oyasi va MVP rejasi o'zimizning media, vazifalarni boshqarish va tashqi uchrashuvlarni yozib olish uchun mavjud mahsulotlardan qayta foydalanishni afzal ko'radi. Ular provayderlarni ochiq qoldiradi: vazifa yechimi DEC-007 ostida, yozib olishning amalga oshirilishi DEC-006 ostida ([mahsulot g'oyasi](../requirements/01-product-vision.md) § 7, [MVP rejasi](../requirements/06-mvp-and-stretch-goals.md) § 3). Ishni qaysi provayder bajarishidan qat'i nazar, ruxsat, rozilik va tasdiq uchun OnMeeting mas'ul bo'lib qoladi ([foydalanuvchi rollari](../requirements/02-user-roles.md) § 6).

## Qaror

1. **LiveKit** — o'zimizning audio va video uchrashuv xizmati. U OnMeeting ilovasidan **mustaqil** ravishda, o'z serveri va yozib olish uchun o'z Egress xizmati bilan joylashtiriladi.
2. **Plane** — vazifalarni boshqarish tizimi. U o'z stack'i sifatida **mustaqil** joylashtiriladi. OnMeeting Plane'ning REST API va webhook'lari orqali ulanadi va hech qachon Plane'ning ma'lumotlar bazasini to'g'ridan-to'g'ri o'qimaydi yoki yozmaydi.
3. **Recall.ai** — tashqi meeting bot provayderi. U o'zimiz joylashtirmasdan, **tashqi SaaS API** sifatida ishlatiladi.
4. Har bir integratsiya testlar uchun mock implementatsiyalari bor OnMeeting adapter moduli ortida turadi (`NFR-INT-001`, `NFR-INT-002`, `NFR-TEST-001`).

## Dizaynga oid hujjatlashtirilgan provayder faktlari

| Provayder | Rasmiy hujjatlardagi faktlar | Dizayn uchun xulosa |
| --- | --- | --- |
| LiveKit server | Production konfiguratsiyalari YAML fayldan foydalanadi. Redis "recommended for production deploys" (production uchun tavsiya etiladi). Server ichida TURN server bor. Namunaviy konfiguratsiya 7880 va 7881 portlarini va 50000–60000 RTC oralig'ini ishlatadi. Docker'da "host networking should be used for optimal performance" (eng yaxshi tezlik uchun host tarmog'i ishlatilishi kerak). [Deployment](https://docs.livekit.io/home/self-hosting/deployment/) | O'z konfiguratsiyasi bilan alohida Compose xizmati sifatida ishga tushirish. Tarmoq sozlamalari ilova konteynerlaridan farq qiladi. |
| LiveKit Egress | O'zimiz joylashtirganda "egress must be deployed separately" (egress alohida joylashtirilishi kerak). Natijalar MP4 fayllar va HLS segmentlarni o'z ichiga oladi. S3-mos saqlash, jumladan MinIO, qo'llab-quvvatlanadi va maxsus endpoint "must start with `https://`" (`https://` bilan boshlanishi kerak). [Egress](https://docs.livekit.io/home/egress/overview/), [Outputs](https://docs.livekit.io/home/egress/outputs/) | Yozuvlar object storage'ga yuklanadi. Lokal MinIO'ga TLS endpoint kerak yoki yozuvlar uchun boshqa uzatish yo'li kerak. Bu ochiq masala. |
| LiveKit Agents | Xonalarga dasturlarni "as full realtime participants" (to'liq real vaqtdagi ishtirokchi sifatida) qo'shadigan open-source (Apache 2.0) framework. Plaginlar STT, LLM va TTS'ni qamraydi. O'zimiz joylashtirish qo'llab-quvvatlanadi. [Agents](https://docs.livekit.io/agents/) | P1 AI uchrashuv ishtirokchisi (`FR-REP-001`) uchun nomzod runtime. Uning plaginlari OnMeeting provider port'lari va ruxsatlari orqali o'tishi kerak (ADR-0002). |
| Plane | Repozitoriy AGPL-3.0 litsenziyasida. Docker Compose bilan o'zimiz joylashtirganda o'z ma'lumotlar bazasi, Redis, MinIO, API, worker'lar, web va proxy konteynerlarini ishga tushiradi. Minimum 2 CPU yadro va 4 GB RAM, production uchun 8 GB tavsiya etiladi. Bepul rejali Commercial Edition ham bor. [Repository](https://github.com/makeplane/plane), [Docker Compose](https://developers.plane.so/self-hosting/methods/docker-compose) | Plane'ni o'z ma'lumotlar omborlari bilan alohida stack sifatida saqlash. Uning hajmi lokal apparat talablariga qo'shiladi. Edition va litsenziyani ko'rib chiqish ochiq. |
| Plane API | Autentifikatsiya `X-API-Key` yoki OAuth bearer token orqali. Yo'llar workspace va loyiha doirasida, masalan `/api/v1/workspaces/{workspace_slug}/projects/{project_id}/work-items/`. Chegara har bir API kalit uchun daqiqasiga 60 so'rov, cheklangan so'rovlar 429 qaytaradi. Sahifalash cursor'ga asoslangan. [API introduction](https://developers.plane.so/api-reference/introduction) | Vazifa hisobotlari o'qishlarni guruhlashi, rate-limit sarlavhalariga amal qilishi va yangilikni belgilashi kerak (`FR-TSK-006`, `NFR-AIQ-010`). |
| Plane'da vazifa yaratish | `external_id` va `external_source`'ni "for sync and import correlation" (sinxronlash va importni bog'lash uchun) qabul qiladi. Ko'rib chiqilgan sahifada tashqi ID bo'yicha qidirish topilmadi. [Create work item](https://developers.plane.so/api-reference/issue/add-issue) | Noaniq natijalarni solishtirish uchun OnMeeting tasdiq va amal identifikatorlarini shu maydonlarga yozish. Idempotency-key mexanizmi hujjatlashtirilmagan. Qidirish imkoniyatini tekshirish kerak. |
| Plane webhook'lari | `X-Plane-Signature` — "HMAC-SHA256 hex digest of the raw request body" (so'rov tanasining HMAC-SHA256 hex dayjesti). Qayta urinishlar eksponensial kechikish bilan. 5 ta muvaffaqiyatsiz urinishdan keyin webhook o'chiriladi, 4xx javoblar qayta urinilmaydi. [Webhooks](https://developers.plane.so/dev-tools/intro-webhooks) | Imzolarni tekshirish (`NFR-SEC-005`). Webhook'lar o'chirilishi mumkinligi uchun faqat ularga tayanmasdan, davriy solishtirish o'qishlarini bajarish. |
| Recall.ai | Meeting Bot API Zoom, Google Meet, Microsoft Teams va Webex kabi platformalarni qo'llab-quvvatlaydi. Media va transkriptlar real vaqtda yoki uchrashuvdan keyin olinadi. [Getting started](https://docs.recall.ai/docs/getting-started), [Bot overview](https://docs.recall.ai/docs/bot-overview) | Import qilingan yozuvlar yagona qabul qilish pipeline'iga tushadi (`FR-CAP-004`, `FR-CAP-007`). |
| Recall.ai regionlari | Regionlar o'z kalitlariga ega "completely separate deployments" (butunlay alohida joylashtirishlar), va "all API resources are region-local" (barcha API resurslari region ichida). [Regions](https://docs.recall.ai/docs/regions) | Region tanlovi — maxfiylik va ma'lumotlar joylashuvi qarori. Har bir joylashtirish uchun bitta region sozlanadi. |
| Recall.ai tekshiruvi | Webhook'lar va real vaqt endpoint'lari workspace tekshiruv siri va `webhook-*` sarlavhalari bilan tekshiriladi. Imzolar xabar ID'si, vaqt belgisi va tana ustida HMAC-SHA256. Eski akkauntlar Svix sarlavhalaridan foydalanadi. [Authentication](https://docs.recall.ai/docs/authenticating-requests-from-recallai) | Har bir kiruvchi hodisani tekshirish, qayta yuborilganlar va mos kelmaydigan botlarni rad etish (`NFR-SEC-005`). |
| Recall.ai saqlash muddati | Saqlash muddati har bir yozuv uchun sozlanadi: muddatli, abadiy yoki nol saqlash. Standart xatti-harakat akkaunt yaratilgan sanaga bog'liq. O'chirish endpoint'lari bor, yuklab olish URL'lari muddati tugaydi. [Storage and playback](https://docs.recall.ai/docs/storage-and-playback) | **Taklif:** muddatli saqlashni o'rnatish, mediani tezda OnMeeting object storage'ga ko'chirish, keyin provayder mediasini siyosat bo'yicha o'chirish (`NFR-PRIV-004`, DEC-005). |

## Oqibatlar

- **Ijobiy.**
  - Tayyor imkoniyatlardan qayta foydalaniladi (ADR-0001 muhandislik strategiyasi).
  - Har bir tashqi xizmatni o'z adapteri ortida yangilash yoki almashtirish mumkin.
- **Salbiy.**
  - LiveKit va Plane lokal stack'ka konteynerlar, portlar va apparat yuklamasi qo'shadi.
  - Recall.ai — haqiqiy foydalanishdan oldin kalitlar va rozilik qoidalarini talab qiladigan pullik tashqi bog'liqlik (DEC-005, DEC-013).
- **Salbiy.** Plane'ning ruxsat modeli OnMeeting'nikidan farq qiladi. Xizmat API kaliti so'rov beruvchi foydalanuvchidan ko'proq narsani ko'rishi mumkin, shuning uchun OnMeeting har bir Plane o'qish va yozishdan oldin foydalanuvchi doirasini tekshirishi kerak (`FR-ACL-006`, `FR-AST-004`).
- **Keyingi ish.** Xizmat kaliti orqali Plane identifikatorlarini moslashtirish va har bir foydalanuvchi uchun OAuth o'rtasida tanlash. Plane edition va litsenziyasini ko'rib chiqish, LiveKit Egress'dan MinIO'ga TLS yo'li hamda Recall.ai region va saqlash muddati qiymatlarini hal qilish. Tashqi uchrashuvlarda AI nutqi alohida ruxsatsiz doiradan tashqarida qoladi (`FR-REP-001`).

## Bog'liq talablar

`FR-MTG-001`, `FR-CAP-003`, `FR-CAP-004`, `FR-CAP-006`, `FR-CAP-007`, `FR-TSK-003`, `FR-TSK-004`, `FR-TSK-006`, `FR-REP-001`, `FR-ACL-006`, `NFR-INT-001`, `NFR-INT-002`, `NFR-SEC-005`, `NFR-PRIV-004`, `NFR-TEST-002`. Bu qaror DEC-007'ning provayder tanlash qismini va DEC-006 ostidagi meeting bot provayderi tanlovini hal qiladi. Amalga oshirish sinovlari va haqiqiy provayder bilan qabul DEC-006, DEC-007 va DEC-013 ostida qoladi.
