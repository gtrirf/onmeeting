# ADR-0009: Natijalarni yetkazish — platformada va tasdiqlangan email orqali

- **Holat** — **Qisman o'rni egallangan (2026-12-01).** Email qismi [ADR-0011](0011-remove-recap-email-and-approval.md) bilan olib tashlangan. Platforma ichida yetkazish (`FR-OUT-003`) amalda ishlaydi. Quyidagi matn tarixiy yozuv sifatida saqlanadi.
- **Sana** — 2026-11-27
- **Doira** — Foydalanuvchilar transkriptlar, xulosalar va xulosa audiosini qanday oladi (`FR-OUT-003`, `FR-OUT-004`)

## Kontekst

Phase A oqimi ([ADR-0007](0007-phase-a-scope-refocus.md)) natijalarni OnMeeting ichida yoki email orqali yetkazadi. Asl topshiriq tashqi yoki side-effect amallardan oldin inson tasdig'ini talab qiladi va misol sifatida "sending recap summaries" (recap xulosalarini yuborish) va task-board'ga yuborishni keltiradi ([original-task.md](../requirements/original-task.md) §2.3). Tasks moduli olib tashlangani uchun tekshirilgan vazifalarni olib boradigan side-effect amal — **tasdiqlangan recap email**. U `FR-TSK-003` o'rnini egallaydi.

## Qaror

1. **Platforma ichida yetkazish** uchrashuvga allaqachon kirish huquqi bor foydalanuvchilar uchun tasdiq talab qilmaydi:
   - Uchrashuv sahifasida spiker nomlari bilan transkript, xulosa va topilmalar hamda xulosa audiosi uchun pleyer ko'rsatiladi.
   - JSON transkript va MP3 xulosani ruxsatli, qisqa muddatli havolalar orqali yuklab olish mumkin. Saqlash yo'llari hech qachon ko'rsatilmaydi (`NFR-SEC-004`).
2. **Email orqali yetkazish** — Action Approval workflow orqali o'tadigan, tasdiqqa bog'langan amal:
   - saqlanadigan so'rov;
   - versiyaga bog'langan aniq mazmun va qabul qiluvchilar;
   - yuborishdan oldin ruxsatni qayta tekshirish;
   - ikkinchi marta yuborishning oldini oladigan bajarish daftari (execution ledger) ([06-tadqiqot](../research/06-langgraph-and-ai-workflows.md) § 7).
3. **Email mazmuni (taklif).**
   - Xulosa, tekshirilgan qarorlar va aytilgan bo'lsa mas'ullar va muddatlari bilan tekshirilgan vazifalar.
   - Uchrashuv sahifasi va fayllarga qaytish havolalari.
   - Havolalar odatiy holatda tizimga kirishni talab qiladi.
   - Fayllarni to'g'ridan-to'g'ri biriktirish ma'lumotlarni kirish nazoratidan tashqariga chiqaradi, shuning uchun biriktirishga faqat tasdiqlangan siyosat ruxsat bersa yo'l qo'yiladi (DEC-005, DEC-014).
4. **Qabul qiluvchilar (taklif).** Odatiy holatda faqat uchrashuvga kira oladigan workspace a'zolari. Har qanday tashqi qabul qiluvchi tasdiqlovchiga aniq ko'rsatilishi va tasdiqlangan oshkor qilish siyosatiga bo'ysunishi kerak.
5. **Provayder.**
   - Email `EmailSender` port orqali yuboriladi.
   - Provayder — **SMTP** (2026-11-28 da hal qilingan, DEC-014). Server, yuboruvchi va kalitlar faqat muhit konfiguratsiyasida saqlanadi.
   - Avtomatik testlar mock yuboruvchidan foydalanadi (`NFR-TEST-001`).

## Oqibatlar

- **Ijobiy.** Bitta tasdiq yo'li ham majburiy side-effect talabini, ham yangi yetkazish ehtiyojini qamraydi. Task-board integratsiyasi kerak emas.
- **Salbiy.**
  - Email yuboruvchi konfiguratsiyasi, sirlar va yetkazib berish (deliverability) ishlarini qo'shadi.
  - Haqiqiy email yuborilishidan oldin qabul qiluvchilar va biriktirish siyosati hal qilinishi kerak.
- **Ijobiy.** 06-tadqiqotdagi tasdiq graph'i, daftar va qayta tekshiruv dizayni o'zgarmaydi. Faqat bajaruvchi task yaratishdan email yuborishga almashadi.

## Bog'liq talablar

`FR-OUT-003`, `FR-OUT-004`, `FR-APR-001`, `FR-APR-002`, `FR-APR-003`, `FR-TSK-003` (almashtirilgan), `NFR-SEC-004`, `NFR-CONS-003`, `NFR-PRIV-003`, `NFR-PRIV-006`, `NFR-TEST-001`. DEC-014'ni qo'shadi.
