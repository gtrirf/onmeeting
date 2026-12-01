# ADR-0013: Attendee integratsiyasi amalda: tekshiruv natijalari, polling, ishtirokchilar ovozi

- **Holat** — Qabul qilingan (dasturchi qarori)
- **Sana** — 2026-12-01
- **Nimani o'zgartiradi** — [ADR-0006](0006-attendee-meeting-bot-provider.md): amaliy tekshiruv natijalari qo'shiladi, adapter va holat kuzatuvi aniqlanadi. [Attendee integratsiyasi](../architecture/03-attendee-meeting-bot-integration.md) shunga qarab yangilanadi.
- **Hal qiladi** — DEC-006 ning amaliy tekshiruv qismi (Zoom bundan mustasno).

## Kontekst

[ADR-0006](0006-attendee-meeting-bot-provider.md) Attendee'ni asosiy meeting bot provayderi sifatida tanlagan va amaliy tekshiruvni (DEC-006) ochiq qoldirgan edi.

2026-11-30 va 2026-12-01 da dasturchi Attendee'ni avval lokal ishga tushirdi, keyin kompaniya joylashtirgan nusxa (`https://attendee.i37.uz`) bilan OnMeeting'ni ulab, haqiqiy meeting'larda sinadi.

## Tekshiruv natijalari

| Tekshiruv | Natija |
| --- | --- |
| Google Meet | ✅ Bot kirdi, yozdi. Ishtirokchilar ismi, kirish/chiqish va gapirish hodisalari keldi (4 ishtirokchili meeting'da ham). |
| Microsoft Teams | ✅ Bot kirdi, yozdi, natija tayyor bo'ldi. Ism platformadan keldi (kichik harflar bilan). |
| Zoom | ⏳ Tekshirilmagan. Attendee loyihasiga Zoom ilova kalitlari (Client ID va Secret, Meeting SDK) qo'shilmagan, shuning uchun bot yaratish rad etildi. |
| Ishtirokchilar ovozi alohida (websocket) | ✅ Google Meet'da ikki akkaunt bilan: har birining ovozi alohida keldi va transkriptda to'g'ri ism bilan chiqdi. |
| Attendee'ning o'z transkripsiyasi | Ishlatilmaydi: `transcription_settings.enabled = false` |
| Ma'lumot almashish usullari | Uchta usul bor: webhook, websocket va meeting'dan keyin API orqali olish. |
| Litsenziya | ELv2 shu loyiha doirasi uchun ko'rib chiqilgan (DEC-013). |

## Qaror

1. **Attendee kompaniya joylashtirgan nusxada ishlaydi** (`ATTENDEE_BASE_URL`). U o'zining PostgreSQL, Redis va S3 omboriga ega, OnMeeting bilan hech narsani bo'lishmaydi. Yozuv meeting tugagach Attendee'ning S3 havolasidan OnMeeting'ning MinIO'siga ko'chiriladi.
2. **Klient:** `backend/src/onmeeting/integrations/attendee.py`. HTTPX bilan faqat kerakli API'lar o'ralgan: `create_bot`, `get_bot`, `leave`, `get_recording`, `list_participants`, `list_participant_events`, `delete_data`, `download`, hamda webhook imzosini tekshirish. Alohida `MeetingBotProvider` port interfeysi hozir yo'q: provayder bitta.
3. **Bot faqat audio yozadi:** `recording_settings.format = "mp3"` va `record_participant_speech_start_stop_events = true`. Video yozish ko'rib chiqildi va 2026-12-01 da **rad etildi**: meeting videosi mahsulot uchun kerak emas.
4. **Bot holatini kuzatish:**
   - **Polling — asosiy usul.** Celery beat har 20 soniyada faol botlarni `GET /bots/{id}` bilan tekshiradi.
   - **Meeting sahifasi ochiq bo'lsa,** holat har 3 soniyada tekshiriladi.
   - **Webhook** (`bot.state_change`) faqat `PUBLIC_BASE_URL` va `ATTENDEE_WEBHOOK_SECRET` ikkalasi berilganda ro'yxatdan o'tkaziladi. Webhook kelganda ham haqiqat manbai `GET /bots/{id}` bo'ladi.
   - Bot `ended` holatiga o'tganda meeting `PROCESSING` ga faqat bir marta o'tkaziladi (shartli UPDATE) va qayta ishlash navbatga qo'yiladi.
   - "Botni chiqarish" tugmasi avval botning haqiqiy holatini so'raydi. Bot allaqachon chiqib ketgan bo'lsa, xato bermaydi.
5. **Ishtirokchilar ovozi alohida.** `PUBLIC_BASE_URL` `https://` bo'lsa, botga `websocket_settings.per_participant_audio` beriladi:
   - Manzil: `wss://.../ws/attendee/audio/{meeting_id}?token=...`. Token — meeting uchun HMAC.
   - OnMeeting har bir ishtirokchi ovozini pauzalarda yoki har 20 soniyada WAV bo'lakka aylantiradi va `meetings/{id}/participants/{uuid}/{epoch_ms}.wav` ga saqlaydi. Platformaning ID'si fayl nomiga kodlangan holda yoziladi, chunki Google Meet ID'sida `/` bor. Jim bo'laklar saqlanmaydi.
   - Bo'laklar bo'lsa, har biri alohida STT qilinadi va ism `participant_uuid` orqali topiladi. Bo'laklar bo'lmasa, umumiy MP3 ishlatiladi va speakerlar platformaning gapirish hodisalaridan so'zma-so'z beriladi.
   - Lokal ishlashda ochiq manzil ngrok bilan olinadi. Bepul ngrok har ishga tushganda manzilni o'zgartiradi.
6. **Qatnashchilar** (`meeting_participants`): ism, host belgisi, kirish va chiqish vaqti, gapirish davomiyligi. `list_participants` va `list_participant_events` dan qayta ishlash paytida saqlanadi.
7. **Ma'lumotni o'chirish.** Meeting o'chirilganda Attendee'dagi bot ma'lumoti `delete_data` bilan o'chiriladi.
8. **Muvaffaqiyatsizlik sabablari** Attendee hodisa kodlaridan o'zbekcha matnga aylantiriladi. Masalan: `meeting_not_found`, `request_to_join_denied`, `unpublished_zoom_app`.

## Oqibatlar

- **Ijobiy.**
  - Ngrok yoqilganda kim nima degani aniq ajratiladi, ustma-ust gaplar ham to'g'ri bo'linadi.
  - Ngrok'siz ham ismlar platforma hodisalaridan keladi.
  - Webhook'siz ham tizim ishlaydi, lokal ishlash uchun ochiq manzil shart emas.
- **Salbiy.**
  - Polling Attendee'ga doimiy so'rovlar yuboradi va holatni 20 soniyagacha kechiktiradi.
  - Ngrok'siz aralash yozuvda speaker chegaralari ~1 soniyaga siljishi mumkin, chunki platformaning gapirish hodisalari kechikadi.
  - Ishtirokchilar ovozi faqat meeting paytida real vaqtda keladi. O'sha paytda API ochiq bo'lmasa, u qayta olinmaydi.
  - Ismlar platformaning ko'rinadigan nomlari, tekshirilmagan yorliqlar (`FR-SPK-004`).
- **Ochiq qoladi.**
  - Zoom tekshiruvi (Zoom ilova kalitlari, ilovani Zoom'da tasdiqlatish).
  - Har bir bot uchun resurs o'lchovi (DEC-011).
  - Rozilik va oshkor qilish ([ADR-0014](0014-phase-a-implementation-baseline.md), keyinga qoldirilgan).

## Bog'liq talablar

`FR-CAP-004`, `FR-CAP-007`, `FR-CAP-008`, `FR-SPK-001`, `FR-SPK-004`, `FR-MED-003`, `FR-MED-004`, `FR-MTG-004`, `NFR-SEC-005`, `NFR-INT-001`, `NFR-CONS-001`, `NFR-REL-001`. DEC-006 ning amaliy tekshiruv qismini (Zoom'dan tashqari) hal qiladi.
