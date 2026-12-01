# OnMeeting maqsadli foydalanuvchilari va rollari

02-vazifa · Talablar va arxitektura

> **Yangilangan 2026-11-28 ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).**
> - Endi workspace'larni foydalanuvchilar o'zlari yaratadi; avtomatik shaxsiy workspace yo'q.
> - Ikki rol qoldi: Owner va Member. Admin va Project Manager olib tashlandi, Guest esa Phase B'ga qoldirildi.
> - Loyihalar (project) — bu yorliq (label), ruxsat doirasi emas.
>
> Avvalgi vazifa, hisobot va yo'q a'zolarga oid bandlar 2026-11-27 da olib tashlangan ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Oldingi besh rolli model Git tarixida saqlanib qolgan.
>
> **Yangilangan 2026-12-01.**
> - Recap email va uni tasdiqlash olib tashlandi ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).
> - Quyidagi jadvallar amalda ishlayotgan ruxsatlarni ko'rsatadi. Hali qilinmagan qismlar alohida belgilangan.

## 1. Maqsadli foydalanuvchilar

| Foydalanuvchi guruhi | Asosiy ehtiyojlari |
| --- | --- |
| Alohida foydalanuvchilar | O'z workspace'ida uchrashuvni mikrofon bilan yozib olish, fayl yuklash yoki unga bot yuborish, keyin transkript, xulosa va xulosa audiosini olish. |
| Jamoalar | Umumiy workspace'da uchrashuvlar, transkriptlar va hujjatlarni bo'lishish. |
| Uchrashuvni o'tkazib yuborganlar | Transkript, xulosa audiosi va manbasi ko'rsatilgan chat javoblari orqali tezda xabardor bo'lish. |

## 2. Workspace'lar

- Ro'yxatdan o'tgan foydalanuvchining bitta akkaunti bo'ladi. **Hech qanday workspace avtomatik yaratilmaydi.** Birinchi kirishda foydalanuvchidan workspace yaratish so'raladi.
- Foydalanuvchi **istalgancha workspace yaratishi** mumkin va har birining **Owner**'iga aylanadi.
- Boshqa hech kim qo'shilmagan workspace **o'z-o'zidan shaxsiy** hisoblanadi.
- Owner workspace'ni umumiy qilish uchun unga **odam qo'shadi**. Hozir faqat OnMeeting'da ro'yxatdan o'tgan foydalanuvchini email orqali qo'shish mumkin, emailga taklifnoma yuborilmaydi.
- Bitta foydalanuvchi bir nechta workspace'ga a'zo bo'lishi va har birida turli rolga ega bo'lishi mumkin.
- Har bir uchrashuv, yozuv, transkript, hujjat va natija fayli aynan bitta workspace'ga tegishli. Kirish huquqi shu workspace'ga a'zolik bilan belgilanadi.
- Uchrashuv va hujjatlarga **loyiha yoki teg yorlig'i** qo'yish rejalashtirilgan, hali qilinmagan (qidiruv filtrlari bilan birga keyinga qoldirilgan, [ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).

```mermaid
flowchart TB
    User["Ro'yxatdan o'tgan foydalanuvchi"] -->|"Yaratadi yoki qo'shiladi"| Workspace["Workspace"]
    Workspace -->|"Rol bilan a'zolik"| Role["Owner yoki Member"]
    Workspace -->|"Ichida"| Content["Uchrashuvlar, transkriptlar, hujjatlar, natijalar"]
```

## 3. Rollar

| Rol | Nima qila oladi | Nima qila olmaydi |
| --- | --- | --- |
| **Owner** | Member qila oladigan hamma narsa. Qo'shimcha: workspace nomini o'zgartirish, a'zolarni qo'shish va chiqarish, istalgan meeting yoki hujjatni o'chirish. | Workspace'dan o'zini chiqarish. |
| **Member** | Meeting bot yuborish va chiqarish, mikrofon bilan yozish, audio, video va hujjat yuklash, transkript va xulosani ko'rish, natijalarni yuklab olish, chatda savol berish. O'zi yaratgan meeting'ni va o'zi yuklagan hujjatni o'chirish. | A'zolarni yoki workspace'ni boshqarish, boshqalarning meeting va hujjatlarini o'chirish. |

Boshqaruv qoidalari:
- Har bir workspace'da bitta Owner bor: uni yaratgan odam. Owner'ni workspace'dan chiqarib bo'lmaydi.
- Egalikni boshqaga o'tkazish, Member'ni Owner qilish va workspace'ni o'chirish hali qilinmagan (DEC-003).

Ovoz profillari (voice enrollment) keyinga qoldirilgan. Qo'shilganda ham ular shaxsiy bo'ladi: ularni faqat egasi boshqaradi.

## 4. Ruxsat (avtorizatsiya) modeli

Har bir so'rovda backend quyidagilarni tekshiradi:
- tizimga kirgan foydalanuvchi (JWT);
- resurs tegishli bo'lgan workspace'dagi a'zolik;
- kerak bo'lsa, rol yoki resurs muallifligi.

Aniq ruxsat berilmagan hamma narsa rad etiladi. Foydalanuvchi a'zo bo'lmagan workspace uchun "topilmadi" javobi qaytariladi, shunda workspace mavjudligi ham oshkor bo'lmaydi. Kirish hech qachon workspace chegarasidan o'tmaydi.

| Resurs yoki amal | Owner | Member |
| --- | --- | --- |
| Workspace nomini o'zgartirish | Ha | — |
| A'zolarni qo'shish va chiqarish | Ha | — |
| Uchrashuvlar: bot yuborish, mikrofon yozuvi, yuklash, ko'rish | Ha | Ha |
| Uchrashuvni o'chirish | Istalganini | O'zi yaratganini |
| Transkriptlar va spiker nomlari | Ko'rish (tuzatish keyinga qoldirilgan) | Ko'rish (tuzatish keyinga qoldirilgan) |
| Hujjatlar: yuklash, ko'rish, qayta ishlash | Ha | Ha |
| Hujjatni o'chirish | Istalganini | O'zi yuklaganini |
| Natija fayllari (JSON transkript, MP3 xulosa) | Ko'rish va yuklab olish | Ko'rish va yuklab olish |
| Chat | O'z chatlari | O'z chatlari |

Chatlar har bir foydalanuvchiga shaxsiy: boshqa a'zolar, jumladan Owner ham ularni ko'rmaydi.

## 5. AI yordamchining ruxsatlari

Yordamchi (assistant) — o'z imtiyozlari bo'lmagan, doirasi cheklangan xizmat identifikatori.
- U faqat so'rov bergan foydalanuvchining joriy workspace'i doirasida qidiradi.
- Yordamchi hech qanday tool chaqirmaydi va tashqi amal bajarmaydi, faqat javob yozadi.
- Yordamchi hech qachon boshqa odam nomidan gapirmaydi.
- Meeting platformasidagi ishtirokchi ismlari tekshirilmagan yorliqlar, shaxsni tasdiqlovchi ma'lumot emas.

## 6. Integratsiyalarga kirish chegaralari

| Integratsiya | Chegara |
| --- | --- |
| Tashqi meeting bot (Attendee) | Bot yuborishdan oldin so'rov beruvchining workspace'dagi a'zoligi tekshiriladi. Holat Attendee API'sidan olinadi va meeting'ga `bot_id` orqali bog'lanadi. Webhook ishlatilsa, imzosi tekshiriladi. Ishtirokchilar ovozi oqimi meeting uchun maxsus token bilan himoyalanadi. Attendee API kaliti va webhook siri faqat serverda saqlanadi. Yozishga rozilik tekshiruvi keyinga qoldirilgan (DEC-005). |
| Email yetkazish | **Olib tashlangan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** |
| Object storage | Har bir ijro yoki yuklab olish uchun ruxsat tekshiriladi. Media 2 soat amal qiladigan imzolangan havola orqali beriladi. Kalitlar va fayl yo'llari sir saqlanadi. |
| RAG qidiruv | Qidiruv faqat foydalanuvchining workspace'i ichida bajariladi. |
| Kompaniya AI serveri | Kalit faqat serverda. Ma'lumotlar kompaniya infratuzilmasidan chiqmaydi ([ADR-0012](../adr/0012-company-ai-server-provider.md)). |
| LiveKit orqali o'zimizning uchrashuvlar (Phase B) | Phase B'da belgilanadi, jumladan taklif qilingan ishtirokchilar (Guest) qanday kiritilishi ham. |

## 7. Xavfsizlik va chekka holatlar

| Holat | Qanday hal qilinadi |
| --- | --- |
| Boshqa workspace'ga kirish urinishi | Har bir so'rovda workspace a'zoligi tekshiriladi, resurs shu workspace'ga tegishli ekani ham tekshiriladi. |
| Chiqarilgan a'zo | Yangi so'rovlar darhol rad etiladi. Uning eski chatlari unga ko'rinmaydi. |
| Meeting o'chirildi | Uning transkripti, xulosasi, qidiruv bo'laklari, fayllari va Attendee'dagi ma'lumoti o'chiriladi. |
| Ovoz profili maxfiyligi | Ovoz profillari keyinga qoldirilgan. Qo'shilganda namunalar himoyalanadi va rozilik qaytarib olinsa, moslashtirish to'xtatiladi. |
| Yozib olishga rozilik | Keyinga qoldirilgan (DEC-005). Hozir bot meeting'ga "OnMeeting yozuvchi" nomi bilan kiradi. |
| Prompt injection | Transkript va hujjatlar faqat ma'lumot sifatida qaraladi. Modelga ulardagi ko'rsatmalarni bajarmaslik aytiladi. |

## 8. Ochiq qarorlar

| Qaror | Savol |
| --- | --- |
| DEC-003 | Akkauntni tasdiqlash va tiklash, sessiya muddati va chaqirib olish, taklifnomalar, egalikni o'tkazish va workspace'ni o'chirish. |
| DEC-005 | Barcha yozib olish manbalari va ovoz ro'yxatdan o'tkazish bo'yicha rozilik, saqlash muddati va o'chirish. |
| DEC-008 | **Yopilgan (2026-12-01):** recap email olib tashlangani uchun tasdiqlovchi vakolati kerak emas. |

[Asl topshiriq](original-task.md), [mahsulot g'oyasi](01-product-vision.md).
