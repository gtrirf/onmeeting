# ADR-0010: Soddalashtirilgan workspace'lar va rollar — Owner va Member

- **Holat** — Qabul qilingan (dasturchi qarori)
- **Sana** — 2026-11-28
- **Doira** — Workspace modeli, rollar va loyiha doirasi
- **O'zgartirilgan (2026-12-01)** — [ADR-0011](0011-remove-recap-email-and-approval.md): recap email olib tashlangani uchun Owner'ning recap tasdiqlash vakolati endi qo'llanmaydi. Owner a'zolarni boshqaradi va istalgan meeting yoki hujjatni o'chira oladi.

## Kontekst

Phase A'ga jamlangandan keyin ([ADR-0007](0007-phase-a-scope-refocus.md)) uchrashuvlar OnMeeting'ga uchta manbadan keladi: Attendee boti, brauzer mikrofoni va fayl yuklash. Oldingi kirish modeli vazifalarni boshqarish, o'zimizning uchrashuvlar va loyiha doirasidagi ish uchun mo'ljallangan edi. Unda:

- har bir foydalanuvchiga bitta avtomatik shaxsiy workspace va jamoa workspace'lari;
- beshta rol: Owner, Admin, Project Manager, Member, Guest;
- loyiha doirasidagi ruxsatlar bor edi.

Bu murakkablikning ko'p qismi endi kerak emas. Asl topshiriq baribir foydalanuvchi va jamoa kirish chegaralarini ([original-task.md](../requirements/original-task.md) §5) hamda qidiruvda loyiha yoki teg filtrlarini (§2.4) talab qiladi.

## Qaror

1. **Workspace'larni foydalanuvchilar yaratadi.** Ro'yxatdan o'tishda hech qanday workspace avtomatik yaratilmaydi.
   - Foydalanuvchi istalgancha workspace yaratishi mumkin va har birining **Owner**'iga aylanadi.
   - Faqat yaratuvchisi bor workspace o'z-o'zidan shaxsiy.
   - Owner workspace'ni umumiy qilish uchun unga odamlarni taklif qilishi mumkin.
   - Shu bitta mexanizm ham foydalanuvchi chegarasini, ham jamoa chegarasini qamraydi.
2. **Har bir workspace a'zoligi uchun ikki rol:**
   - **Owner** workspace va uning a'zolarini boshqaradi va recap emaillarni tasdiqlay oladi.
   - **Member** yozadi, yuklaydi, bot yuboradi, ko'rib chiqadi, savol beradi va recap taklif qiladi.
   - Foydalanuvchi bir workspace'da Owner, boshqasida Member bo'lishi mumkin.
3. **Loyiha — ruxsat doirasi emas, yorliq.** Uchrashuv va hujjatlarga filtrlash va qidirish uchun loyiha yoki teg yorlig'i qo'yish mumkin. Kirish faqat workspace a'zoligi va rol bilan belgilanadi.
4. **Tasdiq.** Recap emaillarni har qanday workspace'da faqat workspace **Owner**'i tasdiqlaydi (2026-11-28 da hal qilingan, DEC-008). Bir a'zoli workspace'da yaratuvchi — Owner.
5. **Olib tashlangan yoki keyinga qoldirilgan rollar.**
   - **Admin** olib tashlandi: uni Owner qamraydi.
   - **Project Manager** olib tashlandi: loyiha doirasi yo'q.
   - **Guest** Phase B'ga qoldirildi. LiveKit orqali o'zimizning uchrashuvlarga taklif qilingan ishtirokchilar kerak bo'ladi; uni o'shanda yangi qaror belgilaydi.

## Oqibatlar

- **Ijobiy.**
  - Ruxsatlar matritsasi ikki rolga qisqaradi.
  - Ma'lumotlar modeli, API tekshiruvlari va testlar soddaroq.
  - Maxsus "shaxsiy workspace" qoidalari kerak emas.
- **Ijobiy.** Foydalanuvchi va jamoa ajratilishi baribir workspace a'zoligi orqali ta'minlanadi (`FR-ACL-001`, `NFR-SEC-002`).
- **Salbiy.**
  - Owner'dan pastda vakolat berilgan boshqaruv ham, loyiha bo'yicha kirish cheklovlari ham yo'q.
  - Jamoa materiallarining bir qismini cheklash uchun alohida workspace kerak bo'ladi.
- **O'zgargan talablar.**
  - `FR-WS-001` (shaxsiy workspace) o'rniga `FR-WS-002` keldi.
  - `FR-ACL-003` (Project Manager doirasi) olib tashlandi.
  - `FR-ACL-004` (mehmon va tashqi kirish) Phase B'ga qoldirildi.
  - `FR-AUTH-001`, `FR-WS-003`, `FR-WS-004`, `FR-WS-005` va `FR-ACL-002` Owner va Member uchun yangilandi.

## Bog'liq talablar

`FR-AUTH-001`, `FR-WS-001`–`FR-WS-005`, `FR-ACL-001`–`FR-ACL-004`, `FR-OUT-004`, `NFR-SEC-002`, `NFR-SEC-003`, `UF-001`–`UF-003`, `UF-020`, `EC-AUTH-005`. DEC-003, DEC-004 va DEC-008'ni yangilaydi.
