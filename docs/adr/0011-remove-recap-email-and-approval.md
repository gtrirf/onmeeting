# ADR-0011: Recap email va inson tasdig'ini olib tashlash

- **Holat** — Qabul qilingan (dasturchi qarori)
- **Sana** — 2026-12-01
- **Nimaning o'rnini egallaydi** — [ADR-0009](0009-output-delivery.md)ning email qismi. Platforma ichida yetkazish saqlanadi.
- **Nimani o'zgartiradi** — [ADR-0005](0005-core-technology-stack.md): Action Approval graph'i olib tashlanadi. [ADR-0010](0010-simplified-workspaces-and-roles.md): Owner'ning recap tasdiqlash vakolati endi kerak emas.

## Kontekst

[ADR-0009](0009-output-delivery.md) natijalarni ikki yo'l bilan yetkazishni belgilagan edi:
- platforma ichida;
- workspace Owner'i tasdiqlagan recap email orqali (SMTP, DEC-014).

Recap email OnMeeting'dagi yagona tashqi side-effect edi. Inson tasdig'i workflow'i (`FR-APR-*`) va Action Approval graph'i aynan shu email uchun kerak edi.

Implementatsiya paytida dasturchi email tizimini olib tashlashga qaror qildi. Kodda email yuborish ham, tasdiq jadvallari ham hech qachon yozilmagan.

## Qaror

1. **Recap email butunlay olib tashlanadi.** SMTP yuboruvchi, qabul qiluvchilar siyosati va email yuborish yozuvlari kerak emas.
2. **Inson tasdig'i workflow'i ham olib tashlanadi.** Tasdiqlash kerak bo'ladigan tashqi side-effect qolmadi.
3. **Natijalar faqat platforma ichida yetkaziladi.** Meeting sahifasida:
   - transkript, xulosa, qarorlar, vazifalar va qatnashchilar ko'rsatiladi;
   - JSON transkript yuklab olinadi;
   - MP3 xulosa tinglanadi.

   Kirish faqat workspace a'zoligi bilan beriladi.
4. **Action Approval graph'i olib tashlanadi.** Ikki graph qoladi: Meeting Intelligence va Assistant ([ADR-0014](0014-phase-a-implementation-baseline.md)).
5. Bu yechim Tasks moduli olib tashlangani bilan bir xil ([ADR-0007](0007-phase-a-scope-refocus.md)): ID'lar kuzatuvchanlik uchun saqlanadi, kelajakda qaytarish uchun yangi ADR kerak.

## Asl topshiriqdan chetlanish

[original-task.md](../requirements/original-task.md) §1 (4-qadam) va §2.3 tashqi yoki side-effect amallardan oldin inson tasdig'ini talab qiladi. Misollar: eslatmalarni e'lon qilish, vazifalarni task-board'ga yuborish, recap yuborish.

OnMeeting'da hozir bunday amal yo'q, shuning uchun tasdiqlanadigan narsa ham yo'q. Bu **yozib qo'yilgan chetlanish**:
- talab buzilmaydi, chunki tasdiqsiz bajariladigan tashqi amal yo'q;
- lekin topshiriqdagi tasdiq workflow'i va LangGraph interrupt'i ko'rsatilmaydi.

Himoyada shunday tushuntiriladi: tashqi amal qaytarilsa, tasdiq bilan birga qaytariladi.

## Oqibatlar

- **Ijobiy.**
  - Tashqi email provayderi, yuboruvchi domeni va qabul qiluvchi ma'lumotlari kerak emas.
  - Ma'lumotlar modeli va graph'lar soni kamaydi.
  - Shaxsiy ma'lumotlar tizimdan tashqariga chiqmaydi.
- **Salbiy.**
  - Natijani meeting'da bo'lmagan odamga yuborish uchun uni workspace'ga qo'shish kerak.
  - Topshiriqdagi human-in-the-loop va interrupt namoyishi yo'q.
- **O'zgargan talablar va qarorlar.**
  - `FR-OUT-004` (recap email), `FR-APR-001`, `FR-APR-002`, `FR-APR-003` — **olib tashlangan (2026-12-01)**.
  - DEC-008 (tasdiqlovchi vakolati) va DEC-014 (SMTP) yopilgan.
  - `UF` va `EC` ro'yxatidagi tasdiq va email oqimlari olib tashlangan deb belgilanadi.
  - ER diagrammadagi `APPROVAL_REQUEST`, `APPROVAL_DECISION` va `EMAIL_DELIVERY` olib tashlanadi.

## Bog'liq talablar

`FR-OUT-003`, `FR-OUT-004`, `FR-APR-001`–`FR-APR-003`, `NFR-PRIV-006`, `NFR-CONS-003`. DEC-008 va DEC-014'ni yopadi.
