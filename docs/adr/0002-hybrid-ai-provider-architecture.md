# ADR-0002: Gibrid, provayderga bog'lanmagan AI arxitekturasi

- **Holat** — Qabul qilingan (dasturchi bergan arxitektura yo'nalishi)
- **Sana** — 2026-11-27
- **Doira** — AI imkoniyatlariga qanday murojaat qilinadi, ular qanday tanlanadi, ajratiladi va test qilinadi
- **O'zgartirilgan (2026-12-01)** — [ADR-0012](0012-company-ai-server-provider.md): hozir barcha AI qobiliyatlari uchun bitta provayder — kompaniya AI serveri. Port interfeyslari, fallback va ma'lumot toifasi siyosati kelajak tamoyili bo'lib qoladi, kodda hozir bitta klient (`integrations/zehn.py`) bor.

Aniq provayderlar, modellar, zaxira (fallback) zanjirlari va raqamli chegaralar bu ADR'da **tanlanmaydi**. Ular DEC-010 va DEC-011 ostida qoladi.

## Kontekst

OnMeeting'ga ko'p AI imkoniyatlari kerak: LLM bilan matn yaratish va tuzilgan ajratib olish, embedding'lar, reranking, batch va oqimli speech-to-text, diarization, spiker embedding'lari, VAD va text-to-speech. Topshiriq har biri uchun ham hosted API'larni, ham lokal variantlarni sanab o'tadi ([asl topshiriq](../requirements/original-task.md) § 4). Maxfiylik qoidalari tizimdan nima chiqishi mumkinligini cheklaydi (`NFR-PRIV-003`). Avtomatik testlar pullik AI xizmatlarini chaqirmasligi kerak (`NFR-TEST-001`). Har bir imkoniyatni, doiradagi har bir tilni va har bir maxfiylik talabini qamraydigan bitta provayder ma'lum emas.

## Qaror

Kompaniya bergan AI API'lari va lokal inference modellaridan foydalana oladigan **gibrid AI arxitekturasi**ni qo'llab-quvvatlash:

1. Har bir AI imkoniyati uchun **provayderga bog'lanmagan interfeyslar** (port'lar). Domen kodi vendor SDK'siga emas, port'ga bog'liq.
2. Muhit konfiguratsiyasi orqali belgilanadigan **har bir imkoniyat bo'yicha sozlanadigan provayder tanlovi**.
3. **Imkoniyatni hisobga oladigan zaxira siyosatlari.** Imkoniyat zaxira provayderga o'ta oladimi va qanday — bu shu imkoniyatning moslik va maxfiylik cheklovlariga bog'liq. "Keyingi provayderni sinab ko'r" degan umumiy qoida yo'q.
4. Kerak bo'lganda **lokal inference'ni alohida joylashtirish**, alohida konteynerlar sifatida.
5. **Batch qayta ishlash va real vaqtdagi ovozli muloqot o'rtasida resurslarni ajratish**: navbatlar, worker jarayonlari va inference nusxalari.
6. Har bir provayder qaysi ma'lumot toifalarini olishi mumkinligini belgilaydigan **aniq maxfiylik va oshkor qilish siyosatlari**.
7. **Har bir provayderga xos timeout va qayta urinish siyosatlari.**
8. **Bitta AI provayderiga qattiq bog'lanmaslik.** Har bir imkoniyatning hujjatlashtirilgan almashtirish yo'li bo'lishi kerak. Imkoniyat baribir bir vaqtda bitta sozlangan provayder bilan ishlashi mumkin.
9. Avtomatik testlar ishlatadigan, har bir port uchun **mock provayderlar**.

## Oqibatlar

- **Ijobiy.**
  - Benchmark'dan keyin provayderlarni domen mantiqini o'zgartirmasdan almashtirish mumkin.
  - Nozik ma'lumotlarni lokal inference'ga bog'lab qo'yish mumkin.
  - Testlar oflayn ishlaydi.
- **Ijobiy.** Alohida inference konteynerlari har bir ish yuki uchun GPU yoki CPU hajmini tanlash imkonini beradi va uzun batch job'larning ovozli javoblarni kechiktirishiga yo'l qo'ymaydi.
- **Salbiy.** Adapter qatlami turli xato ma'nolari, foydalanish hisobotlari, vaqt belgilari va oqim xatti-harakatlarini normallashtirishi kerak. Bu haqiqiy muhandislik ishi va har bir adapter uchun test qilinishi kerak.
- **Salbiy.** Ba'zi imkoniyatlar sezdirmasdan zaxira provayderga o'ta olmaydi. Embedding'lar va spiker embedding'lari modelning vektor fazosiga bog'langan, shuning uchun zaxira o'rinbosar emas, balki pasaytirilgan rejim yoki xato bo'lishi mumkin.
- **Salbiy.** Lokal inference hali noma'lum bo'lgan apparat talablarini qo'shadi (DEC-011).
- **Keyingi ish.** Port'lar, zaxira matritsasi, oshkor qilish toifalari, timeout va qayta urinish profillari hamda faqat-lokal, faqat-bulut va gibrid variantlarni solishtirish [gibrid AI provayder arxitekturasi](../architecture/02-hybrid-ai-provider-architecture.md)da hujjatlashtirilgan.

## Ko'rib chiqilgan muqobillar

| Muqobil | Nega tanlanmadi |
| --- | --- |
| Faqat bulut | Eng oddiy ishlatish, lekin ovoz biometrikasi va maxfiy yozuvlar doim tizimdan chiqib ketadi. Shuningdek, provayderga qattiq bog'liqlik, xarajat xavfi va o'zbek tilini qamrashi noaniqligi paydo bo'ladi. |
| Faqat lokal | Ma'lumotlar ustidan eng kuchli nazorat, lekin uch hafta ichida apparat, sifat va kechikish noaniq, ayniqsa LLM bilan matn yaratish va real vaqtdagi ovoz uchun. |
| Domen kodida to'g'ridan-to'g'ri bitta vendor SDK | Vendorga bog'lanib qolish, mock'larni qiyinlashtirish va provayder xatolarini boshqarishni modullar bo'ylab tarqatib yuborish. |

## Bog'liq talablar

`NFR-INT-002`, `NFR-MAINT-001`, `NFR-PRIV-002`, `NFR-PRIV-003`, `NFR-REL-002`, `NFR-REL-003`, `NFR-COST-001`, `NFR-OBS-002`, `NFR-TEST-001`, `NFR-TEST-002`, `NFR-PERF-002`, `NFR-SCALE-002`. DEC-005, DEC-010, DEC-011 va DEC-013 uchun ma'lumot beradi.
