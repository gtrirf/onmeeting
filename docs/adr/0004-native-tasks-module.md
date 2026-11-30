# ADR-0004: Plane o'rniga o'zimizning Tasks moduli

- **Holat** — **[ADR-0007](0007-phase-a-scope-refocus.md) bilan almashtirilgan (2026-11-27).** Tasks moduli olib tashlandi. Task-board'ga yuborish o'rniga tasdiqlangan recap email keladi ([ADR-0009](0009-output-delivery.md)). Bu yozuv tarix uchun saqlangan.
- **Sana** — 2026-11-27
- **Nimaning o'rnini egallaydi** — [ADR-0003](0003-livekit-plane-and-recall-integrations.md)dagi Plane qarori, 2-band. ADR-0003'dagi LiveKit qarori kuchda qoladi. Recall.ai qarori keyinroq [ADR-0006](0006-attendee-meeting-bot-provider.md) bilan almashtirildi.
- **Doira** — Shaxsiy va jamoa vazifalarini boshqarish, loyihalarni tashkil qilish va tasdiqlangan vazifalarni yuborish

Quyidagi uchinchi tomon faktlari 2026-11-27 da ochilgan rasmiy repozitoriylardan olingan. **Taklif** deb belgilangan modul dizayni tafsilotlari 2-bosqichda ko'rib chiqilishi kerak.

## Kontekst

ADR-0003 Plane'ni API orqali ulanadigan, mustaqil joylashtirilgan vazifalarni boshqarish tizimi sifatida tanlagan edi. Keyin dasturchi vazifalarni boshqarish **OnMeeting repozitoriysi va ilovasining ichida** ishlashini talab qildi. Bu talabni ko'rib chiqish quyidagi cheklovlarni ko'rsatdi:

- Plane AGPL-3.0 litsenziyasida. Uning kodini OnMeeting ichiga ko'chirish yoki o'zgartirish OnMeeting'ni AGPL majburiyatlari ostiga olib kirish xavfini tug'diradi. Uni o'zgartirmasdan alohida stack sifatida ishga tushirish esa uni repozitoriy kodidan tashqarida saqlaydi.
- Plane o'z ma'lumotlar bazasi, Redis, object storage, worker'lar va web konteynerlarini olib keladi, hujjatlashtirilgan minimum 2 CPU yadro va 4 GB RAM.
- Integratsiya qo'shimcha mexanizmlarni talab qiladi:
  - Plane API kaliti va OnMeeting foydalanuvchilari orasida ruxsatlarni moslashtirish;
  - har bir kalit uchun daqiqasiga 60 so'rov chegarasi;
  - webhook tekshiruvi va webhook'lar o'chirilgandan keyin solishtirish;
  - yangilikni belgilash;
  - hujjatlashtirilgan idempotency key'siz noaniq yozishlarni solishtirish.
- OnMeeting jamoa natijalarida hech qachon ko'rinmaydigan maxfiy shaxsiy vazifalarni talab qiladi (`FR-TSK-001`, `NFR-PRIV-002`). U AI hisobotlari uchun joriy vazifa ma'lumotlarini ham talab qiladi (`FR-AST-004`, `NFR-AIQ-010`). Ikkalasi ham vazifalar OnMeeting'ning o'z ma'lumotlar bazasi va ruxsat modelida yashasa, soddaroq.

Talablar bu tanlovga allaqachon ruxsat beradi:

- `FR-TSK-003` "a task board or mock integration" (task-board yoki mock integratsiya)ga yuborishga ruxsat beradi.
- `FR-TSK-004` "the task-management provider remains open" (vazifalarni boshqarish provayderi ochiq qoladi) deydi.
- Asl topshiriq mock task-board'ga ruxsat beradi ([asl topshiriq](../requirements/original-task.md) § 2.3).

### Ko'rib chiqilgan muqobillar

| Variant | Topilma | Natija |
| --- | --- | --- |
| Plane, alohida stack | AGPL-3.0, alohida joylashtirish va ma'lumotlar omborlari. [Repository](https://github.com/makeplane/plane) | Rad etildi. U OnMeeting kod bazasi ichida ishlamaydi. |
| Vikunja | "Most of this repository is licensed under AGPL‑3.0‑or‑later" (repozitoriyning katta qismi AGPL-3.0-or-later). Go va Vue stack. [Repository](https://github.com/go-vikunja/vikunja) | Xuddi shu litsenziya va stack sabablari bilan rad etildi |
| Planka | "fair-code distributed under the Fair Use License" va tijoriy litsenziya. [Repository](https://github.com/plankanban/planka) | Rad etildi. Bu ruxsat beruvchi (permissive) litsenziya emas. |
| Focalboard | "This repository is currently not maintained." (Repozitoriy hozir qo'llab-quvvatlanmaydi.) [Repository](https://github.com/mattermost-community/focalboard) | Rad etildi. Qo'llab-quvvatlanmaydi. |
| Kanboard | MIT, lekin "This application is in maintenance mode" (faqat texnik xizmat rejimida). PHP stack. [Repository](https://github.com/kanboard/kanboard) | Rad etildi. Texnik xizmat rejimidagi alohida PHP ilova. |
| O'zimizning modul | Vazifalar uchun CRUD — oddiy funksionallik. Interfeysning qiyin qismlari uchun ruxsat beruvchi litsenziyali UI kutubxonalari bor. | **Tanlandi** |

Ko'rib chiqilgan variantlarning hech biri Python va FastAPI backend uchun ichiga joylashtirsa bo'ladigan vazifalarni boshqarish *SDK*'si emas edi. Mavjud loyihalar to'liq ilovalar.

## Qaror

1. **Tasks**'ni OnMeeting modulli monolitining ([ADR-0001](0001-modular-monolith-architecture.md)) o'z moduli sifatida, OnMeeting PostgreSQL bazasida saqlanadigan va umumiy ruxsat moduli bilan himoyalangan holda implementatsiya qilish.
2. **Doira talablar bilan cheklanadi:**
   - shaxsiy va jamoa vazifalari (`FR-TSK-001`);
   - ijrochi tayinlash, holat, ustuvorlik, muddatlar, izohlar va harakatlar tarixi (`FR-TSK-002`);
   - ro'yxat va Kanban ko'rinishlari hamda filtrlar bilan loyihalar (`FR-TSK-005`);
   - tasdiqlangan vazifalarni manba havolasi bilan task'larga aylantirish (`FR-TSK-003`, `FR-TSK-004`).
   Plane uslubidagi sikllar, modullar va kengaytirilgan ko'rinishlar alohida tasdiqlanmasa doiradan tashqarida.
3. **Mahsulot emas, kutubxona darajasida qayta foydalanish.** Nomzod frontend kutubxonalari: drag-and-drop doskalar uchun `dnd-kit` (MIT, tekshirilgan), hamda topshiriqdagi stack variantlarida allaqachon sanalgan TanStack Table va shadcn/ui. Ularning litsenziyalari bog'liqlik tanlanganda tasdiqlanishi kerak.
4. Uchrashuv vazifasidan task yaratish **baribir inson tasdig'i workflow'idan o'tadi**. Bajarish tasdiq va bajarish daftari (ledger) orqali, manzil sifatida ichki Tasks moduli bilan ([LangGraph va AI workflow'lar tadqiqoti](../research/06-langgraph-and-ai-workflows.md) § 7).
5. **Taklif:** Plane yoki Jira kabi tashqi vazifa vositalari keyinroq integratsiyalar moduli ortida ixtiyoriy *eksport adapterlari* sifatida qo'shilishi mumkin. Haqiqat manbai o'zimizning modul bo'lib qoladi.

## Oqibatlar

- **Ijobiy.**
  - Alohida vazifa stack'i ham, AGPL ilovasini ichiga joylashtirishdan kelib chiqadigan litsenziya xavfi ham yo'q.
  - Rate limit'lar yoki webhook sinxronlash yo'q.
  - Vazifalar, qidiruv va AI tool'lari uchun bitta ruxsat modeli.
- **Ijobiy.** Vazifa hisobotlari joriy yozuvlarni xuddi shu bazadan o'qiydi (`NFR-AIQ-010`). Tasdiqlangan yuborish task, tasdiq va daftar yozuvlarini bitta lokal tranzaksiyada bog'lay oladi, bu takrorlarning oldini olishni soddalashtiradi (`NFR-CONS-003`, QT-11).
- **Ijobiy.** Shaxsiy vazifalar maxfiyligi hamma joyda ishlatiladigan bir xil ruxsat so'rovlari bilan ta'minlanadi (`NFR-PRIV-002`).
- **Salbiy.** Vazifa UI, ma'lumotlar modeli va migratsiyalari OnMeeting zimmasida bo'ladi, bu uch haftalik rejaga ishlab chiqish vaqtini qo'shadi. Yetuk vazifa mahsulotlarining boy funksiyalari ham bo'lmaydi.
- **Salbiy.** Mahsulot g'oyasidagi mavjud vazifalarni boshqarish yechimidan qayta foydalanish afzalligi ([mahsulot g'oyasi](../requirements/01-product-vision.md) § 7) faqat kutubxona darajasida bajariladi. Bu ADR shu og'ishning sababini yozib qo'yadi.
- **Talabni tushunishdagi o'zgarish.** `FR-TSK-006` (eskirgan yoki mavjud bo'lmagan tashqi vazifa ma'lumotlari) asosan kelajakdagi eksport adapterlariga tegishli. O'zimizning modul uchun u ma'lumotlar bazasi yoki xizmat ishlamay qolishini qamraydi.

## Keyingi ishlar

- Vazifa ma'lumotlar modeli, holatlar to'plami, muddat va "muddati o'tgan" qoidalari hamda vaqt zonalari ER dizayni va DEC-007'ga tegishli.
- Talab hujjatlari keyingi safar qayta ko'rib chiqilganda MVP rejasi va mahsulot g'oyasidagi vazifa provayderi haqidagi so'zlarni yangilash.
- 2-bosqichdagi C4 container ko'rinishida tashqi vazifa tizimi ko'rsatilmaydi.

## Bog'liq talablar

`FR-TSK-001`, `FR-TSK-002`, `FR-TSK-003`, `FR-TSK-004`, `FR-TSK-005`, `FR-TSK-006`, `FR-AST-004`, `FR-ANA-002`, `NFR-PRIV-002`, `NFR-AIQ-010`, `NFR-CONS-003`, `NFR-INT-002`. Bu ADR DEC-007'ning provayder tanlash qismini hal qiladi. Holat, muddat, vaqt zonasi va analitika ma'nolari ochiq qoladi.
