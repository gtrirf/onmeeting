# OnMeeting maqsadli foydalanuvchilari va rollari

02-vazifa · Talablar va arxitektura

> **Yangilangan 2026-11-28 ([ADR-0010](../adr/0010-simplified-workspaces-and-roles.md)).**
> - Endi workspace'larni foydalanuvchilar o'zlari yaratadi; avtomatik shaxsiy workspace yo'q.
> - Ikki rol qoldi: Owner va Member. Admin va Project Manager olib tashlandi, Guest esa Phase B'ga qoldirildi.
> - Loyihalar (project) — bu yorliq (label), ruxsat doirasi emas.
>
> Avvalgi vazifa, hisobot va yo'q a'zolarga oid bandlar 2026-11-27 da olib tashlangan ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Oldingi besh rolli model Git tarixida saqlanib qolgan.

## 1. Maqsadli foydalanuvchilar

| Foydalanuvchi guruhi | Asosiy ehtiyojlari |
| --- | --- |
| Alohida foydalanuvchilar | O'z workspace'ida uchrashuvni yozib olish, yuklash yoki unga bot yuborish, keyin transkript, xulosa va xulosa audiosini olish. |
| Jamoalar | Umumiy workspace'da uchrashuvlar, transkriptlar va hujjatlarni bo'lishish, hamkasblarga tasdiqlangan recap jo'natish. |
| Uchrashuvni o'tkazib yuborganlar | Transkript, xulosa audiosi va manbasi ko'rsatilgan javoblar orqali tezda xabardor bo'lish. |

## 2. Workspace'lar

- Ro'yxatdan o'tgan foydalanuvchining bitta akkaunti bo'ladi. **Hech qanday workspace avtomatik yaratilmaydi.**
- Foydalanuvchi **istalgancha workspace yaratishi** mumkin va har birining **Owner**'iga aylanadi.
- Boshqa hech kim qo'shilmagan workspace **o'z-o'zidan shaxsiy** hisoblanadi.
- Owner workspace'ni umumiy qilish uchun unga **odamlarni taklif qilishi** mumkin.
- Bitta foydalanuvchi bir nechta workspace'ga a'zo bo'lishi va har birida turli rolga ega bo'lishi mumkin.
- Har bir uchrashuv, yozuv, transkript, hujjat, natija fayli va recap aynan bitta workspace'ga tegishli. Kirish huquqi shu workspace'ga a'zolik bilan belgilanadi.
- Uchrashuv va hujjatlarga filtrlash va qidirish uchun **loyiha yoki teg yorlig'i** qo'yish mumkin. Yorliq hech qanday kirish huquqini bermaydi.

```mermaid
flowchart TB
    User["Ro'yxatdan o'tgan foydalanuvchi"] -->|"Yaratadi yoki taklif qilinadi"| Workspace["Workspace"]
    Workspace -->|"Rol bilan a'zolik"| Role["Owner yoki Member"]
    Workspace -->|"Ichida"| Content["Uchrashuvlar, transkriptlar, hujjatlar, natijalar"]
    Content -.->|"Ixtiyoriy yorliq"| Tag["Loyiha yoki teg"]
```

## 3. Rollar

| Rol | Nima qila oladi | Nima qila olmaydi |
| --- | --- | --- |
| **Owner** | Member qila oladigan hamma narsa. Qo'shimcha: workspace nomini o'zgartirish va o'chirish, a'zolarni taklif qilish va chiqarish, rollarni o'zgartirish, recap emaillarni tasdiqlash. | — |
| **Member** | Meeting bot yuborish, mikrofondan yozish, fayl va hujjat yuklash, transkript va spikerlarni ko'rib chiqish va tuzatish, natijalarni yuklab olish, manbali savollar berish, recap email taklif qilish. | A'zolarni yoki workspace'ni boshqarish. Recap emailni tasdiqlash: faqat Owner tasdiqlaydi (DEC-008). |

Boshqaruv qoidalari:
- Har bir workspace'da kamida bitta Owner bo'lishi shart.
- Oxirgi Owner chiqib ketishidan oldin egalikni boshqaga o'tkazishi yoki workspace'ni o'chirishi kerak.

Ovoz profillari shaxsiy: ularni faqat egasi boshqaradi. Hech qaysi rol boshqa odamning ovoz namunalari yoki ulardan olingan ma'lumotlarga kirish huquqini bermaydi.

## 4. Ruxsat (avtorizatsiya) modeli

Har bir so'rovda backend quyidagilarni tekshiradi:
- tizimga kirgan foydalanuvchi;
- resurs tegishli bo'lgan workspace'dagi faol a'zolik;
- rol;
- so'ralgan amal;
- kerak bo'lsa, tasdiq.

Aniq ruxsat berilmagan hamma narsa rad etiladi. Kirish hech qachon workspace chegarasidan o'tmaydi.

| Resurs yoki amal | Owner | Member |
| --- | --- | --- |
| Workspace sozlamalari va o'chirish | Ha | — |
| A'zolar va rollar | Ha | — |
| Uchrashuvlar, yozuvlar, bot orqali yozib olish, yuklash | Ha | Ha |
| Transkriptlar va spiker nomlari | Ko'rish va tuzatish | Ko'rish va tuzatish |
| Hujjatlar | Yuklash va boshqarish | Yuklash va boshqarish |
| Natija fayllari (JSON transkript, MP3 xulosa) | Ko'rish va yuklab olish | Ko'rish va yuklab olish |
| Recap email | Taklif qilish va tasdiqlash | Taklif qilish |
| Manbali matnli Q&A | Ha | Ha |
| O'z ovoz profili | Faqat o'zinikini | Faqat o'zinikini |

## 5. AI yordamchining ruxsatlari

Yordamchi (assistant) — o'z imtiyozlari bo'lmagan, doirasi cheklangan xizmat identifikatori.
- U faqat so'rov bergan foydalanuvchining joriy ruxsatlari doirasida ishlaydi. Har bir qidiruv va tool chaqiruvini backend tekshiradi.
- Har qanday kontent modelga yuborilishidan oldin manbaga kirish huquqi tekshiriladi.
- Yordamchi hech qachon boshqa odam nomidan gapirmaydi.
- Meeting platformasidagi ishtirokchi ismlari tekshirilmagan yorliqlar, shaxsni tasdiqlovchi ma'lumot emas.

## 6. Integratsiyalarga kirish chegaralari

| Integratsiya | Chegara |
| --- | --- |
| Tashqi meeting bot (Attendee) | Bot yuborishdan oldin so'rov beruvchining manzil workspace'dagi a'zoligi va yozib olishga rozilik tekshiriladi. Kiruvchi hodisalar tekshiriladi va asl yozib olish so'roviga bog'lanadi. Attendee API kaliti, webhook siri va Zoom ma'lumotlari faqat serverda saqlanadi. |
| Email yetkazish | Faqat tasdiqlangan recap'lar faqat tasdiqlangan qabul qiluvchilarga yuboriladi. Fayl biriktirishdan ko'ra tizimga kirishni talab qiladigan havolalar afzal ([ADR-0009](../adr/0009-output-delivery.md)). |
| Object storage | Har bir ijro, yuklash yoki yuklab olish uchun ruxsat tekshiriladi. Qisqa muddatli kirish ishlatiladi, kalitlar va fayl yo'llari sir saqlanadi. |
| RAG qidiruv | Biror narsa qidirishdan oldin workspace bo'yicha filtrlanadi. Parchalar modelga yuborilishidan yoki manba (citation) ochilishidan oldin ruxsat qayta tekshiriladi. |
| LiveKit orqali o'zimizning uchrashuvlar (Phase B) | Phase B'da belgilanadi, jumladan taklif qilingan ishtirokchilar (Guest) qanday kiritilishi ham. |

## 7. Xavfsizlik va chekka holatlar

| Holat | Qanday hal qilinadi |
| --- | --- |
| Boshqa workspace'ga kirish urinishi | Har bir havola, so'rov (query), job, kesh yozuvi va yetkazishda workspace tekshiriladi. |
| Chiqarilgan a'zo | Yangi amallar darhol rad etiladi. A'zolikka bog'liq kutilayotgan job va tasdiqlar qayta tekshiriladi. |
| Rol o'zgarishi | Foydalanish paytidagi joriy rol ishlatiladi. Navbatdagi tasdiqlar qayta tekshiriladi. |
| Ovoz profili maxfiyligi | Namunalar va ulardan olingan ma'lumotlar himoyalanadi. Rozilik qaytarib olinsa, keyingi moslashtirish o'chiriladi. |
| Yozib olishga rozilik | Yozishdan oldin rozilik tekshiriladi. Rozilikni qaytarib olish va kech qo'shilganlar tasdiqlangan siyosat bo'yicha hal qilinadi (DEC-005). |
| Prompt injection | Transkript va hujjatlar faqat ma'lumot sifatida qaraladi. Har bir tool chaqiruvini backend tekshiruvlari hal qiladi. |

## 8. Ochiq qarorlar

| Qaror | Savol |
| --- | --- |
| DEC-003 | Akkauntni tasdiqlash va tiklash, sessiya va taklifnomalarning muddati, egalikni o'tkazish va workspace'ni o'chirish. |
| DEC-005 | Barcha yozib olish manbalari va ovoz ro'yxatdan o'tkazish bo'yicha rozilik, saqlash muddati va o'chirish. |
| DEC-008 | 2026-11-28 da hal qilingan: recap emaillarni faqat workspace Owner'i tasdiqlaydi. Boshqa nozik amallar qoidalari ochiq qolmoqda. |

[Asl topshiriq](original-task.md), [mahsulot g'oyasi](01-product-vision.md), [repozitoriy qoidalari](../../AGENTS.md).
