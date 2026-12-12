# ADR-0001: Alohida worker'lar va inference komponentlari bilan modulli monolit

- **Holat** — Qabul qilingan (dasturchi bergan arxitektura yo'nalishi)
- **Sana** — 2026-11-27
- **Doira** — Tizimni bo'laklarga ajratish, jarayonlar modeli, repozitoriy va dastlabki joylashtirish
- **O'zgartirilgan (2026-12-01)** — [ADR-0014](0014-phase-a-implementation-baseline.md): amalda bitta API jarayoni (REST, websocket va media oqimi), bitta Celery worker va beat ishlaydi. Realtime Gateway va reverse proxy yo'q. Modulli monolit tamoyili saqlanadi.

Quyida **taklif** deb belgilangan tafsilotlar 2-bosqichda ko'rib chiqish uchun kengaytirishlar, qabul qilingan yo'nalishning bir qismi emas.

## Kontekst

OnMeeting kechikishga sezgir muloqotni (jonli yozish, ovozli Q&A, o'zimizning uchrashuvlar) uzoq davom etadigan batch ishlar (ko'p soatlik media qayta ishlash, ajratib olish, indekslash) bilan birlashtiradi. Topshiriq FastAPI backend, worker'lar, Docker Compose va qayta tiklanadigan lokal stack'ni nomlaydi. U uch haftalik yetkazish muddatini ham belgilaydi ([asl topshiriq](../requirements/original-task.md) §§ 5, 8 va [MVP rejasi](../requirements/06-mvp-and-stretch-goals.md) § 5). To'liq mikroservis arxitekturasi tarmoq shartnomalari, joylashtirish birliklari va taqsimlangan xato holatlarini qo'shadi — jadval va jamoa hajmi buni oqlamaydi. Boshqa tomondan, bitta jarayon batch inference'ning real vaqtdagi ovozni "och qoldirishi"ga yo'l qo'yadi.

## Qaror

1. OnMeeting'ni asosiy backend sifatida **FastAPI** bilan **modulli monolit** qilib qurish. Aniq ichki modul chegaralari bilan bitta Python kod bazasi ishlatiladi.
2. **Fondagi worker'larni** xuddi shu kod bazasidan **alohida jarayonlar** sifatida, turli ish yuki turlari uchun alohida navbatlar bilan ishga tushirish.
3. Lokal inference ishlatilganda **resurs talab qiladigan AI inference komponentlarini alohida** konteynerlar sifatida joylashtirish. Qarang: [ADR-0002](0002-hybrid-ai-provider-architecture.md).
4. Aniq operatsion talab asoslamasa, to'liq mikroservislarni **kiritmaslik**. Asoslash yangi ADR'da yozilishi kerak.
5. Dastlabki uch haftalik yetkazish uchun **bitta repozitoriy** va **Docker Compose** ishlatish.
6. Xizmat chegaralari va **kelajakda ajratib olish yo'llarini** hujjatlashtirish, lekin xizmatlarni muddatidan oldin ajratmaslik.

## Oqibatlar

- **Ijobiy.**
  - Oddiy lokal ishlab chiqish va bitta PostgreSQL ma'lumotlar bazasi ichida tranzaksion izchillik.
  - API, worker'lar va AI tool'lari uchun umumiy bitta ruxsat implementatsiyasi.
  - Test qilinadigan joylashtirish birliklari kamroq.
- **Ijobiy.** Alohida jarayonlar va inference konteynerlari batch qayta ishlash va real vaqtdagi ovoz orasida kerakli resurs ajratilishini beradi (`NFR-PERF-002`, `NFR-SCALE-002`).
- **Salbiy.** Modul chegaralari tarmoq emas, kelishuv, ko'rib chiqish va testlar bilan saqlanadi. Intizom bo'lmasa, ular yemiriladi.
- **Salbiy.** Kengaytirish modul bo'yicha emas, jarayon turi bo'yicha bo'ladi. E'lon qilingan lokal ish chegarasi uchun bu qabul qilinadi; u DEC-011 ostida ochiq qoladi.
- **Keyingi ish.** Modul egaligi qoidalari, jarayonlar ro'yxati va ajratib olish sabablari [tizim arxitekturasi yo'nalishi](../architecture/01-system-architecture-direction.md)da hujjatlashtirilgan.

## Ko'rib chiqilgan muqobillar

| Muqobil | Nega tanlanmadi |
| --- | --- |
| Bitta jarayonli monolit | Batch nutq va LLM ishlari WebSocket ovozli sessiyalar va API so'rovlari bilan resurs talashadi. |
| To'liq mikroservislar | Taqsimlangan tranzaksiyalar, xizmatlarni topish va har bir xizmatni alohida joylashtirish uch haftalik, Compose'ga asoslangan yetkazish uchun asossiz. |
| Serverless funksiyalar | Uzun media job'lari, doimiy WebSocket'lar, GPU inference va qayta tiklanadigan lokal stack talabiga yomon mos keladi. |

## Bog'liq talablar

`NFR-MAINT-001`, `NFR-MAINT-002`, `NFR-PORT-001`, `NFR-PORT-002`, `NFR-PERF-003`, `NFR-SCALE-001`, `NFR-SCALE-002`, `NFR-DUR-002`. Bu qaror DEC-002'ni qisman hal qiladi: modul va integratsiya chegaralari hamda jarayonlar modelini qamraydi. Saqlash, ma'lumotlar modeli va API tanlovlari ochiq qoladi.
