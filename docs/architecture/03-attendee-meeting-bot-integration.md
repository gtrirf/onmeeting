# Attendee meeting bot integratsiyasi

Arxitektura yo'nalishi · 2-bosqich uchun kirish ma'lumoti, 2026-12-01 da amaldagi holat qo'shilgan

Bu hujjat [ADR-0006](../adr/0006-attendee-meeting-bot-provider.md) uchun integratsiya talablarini belgilaydi. 2026-11-27 dan Attendee orqali yozib olish — **Phase A asosiy oqimi** ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)), botni oshkor qilish esa `FR-CAP-008` bo'yicha majburiy. Attendee — dasturchi tasdiqlagan asosiy tashqi meeting bot provayderi. **Amaliy tekshiruv 2026-11-30 va 2026-12-01 da o'tkazildi ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)).**

Attendee haqidagi faktlar uning [repozitoriysi](https://github.com/attendee-labs/attendee) va [hujjatlari](https://docs.attendee.dev/)dan 2026-11-27 da olingan. OnMeeting holat nomlari, jadval nomlari va oqimlari — **takliflar**. Hujjatlashtirilgan Attendee imkoniyati har bir meeting platformasida yoki har bir joylashtirish rejimida bir xil ishlaydi deb faraz qilinmaydi. 12-bo'lim nimalar tekshirilishi kerakligini sanab o'tadi.

## 0. Amalda (2026-12-01)

Batafsil: [ADR-0013](../adr/0013-attendee-integration-in-practice.md). Qisqacha:

- **Joylashuv.** Kompaniya joylashtirgan nusxa `https://attendee.i37.uz`. Yozuvlar uning o'z S3'ida (`s3.attendee.i37.uz`), OnMeeting ularni meeting tugagach o'z MinIO'siga ko'chiradi.
- **Klient.** `backend/src/onmeeting/integrations/attendee.py` (HTTPX). Alohida `MeetingBotProvider` port interfeysi yo'q.
- **Bot sozlamalari:**
  - `recording_settings.format = "mp3"` va `record_participant_speech_start_stop_events = true`;
  - `transcription_settings.enabled = false`;
  - `deduplication_key = onmeeting-meeting-<id>`;
  - `metadata` da meeting va workspace ID'lari.
- **Holat kuzatuvi:**
  - asosiysi polling: beat har 20 soniyada, meeting sahifasi ochiq bo'lsa har 3 soniyada;
  - webhook faqat `PUBLIC_BASE_URL` va `ATTENDEE_WEBHOOK_SECRET` berilganda; webhook kelganda ham bot holati `GET /bots/{id}` dan qayta o'qiladi.
- **Ishtirokchilar ovozi.** `PUBLIC_BASE_URL` `https://` bo'lsa, `websocket_settings.per_participant_audio` → `wss://.../ws/attendee/audio/{id}?token=...`. Ovoz bo'laklari `meetings/{id}/participants/` ga saqlanadi.
- **Ismlar va qatnashchilar.** `GET /participants` va `GET /participant_events` dan olinadi va `meeting_participants` jadvaliga yoziladi.
- **O'chirish.** Meeting o'chirilganda `POST /delete_data` chaqiriladi.
- **Video yozish** ko'rib chiqildi va rad etildi (2026-12-01): faqat audio.

Quyidagi 1–13-bo'limlar dastlabki integratsiya talablari sifatida saqlangan. 8-bo'limdagi rozilik keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).

## 1. Chegaralar

| Mas'uliyat | Egasi |
| --- | --- |
| Tashqi uchrashuvlarga qo'shilish, platforma bilan muloqot, xom yozuv | Attendee (o'zimiz joylashtirgan, mustaqil joylashtirish) |
| Ruxsat, rozilik, yozib olish so'rovi yozuvlari, holatlarni moslashtirish, import, media qayta ishlash, AI | OnMeeting |
| O'zimizning uchrashuvlar | LiveKit ([ADR-0003](../adr/0003-livekit-plane-and-recall-integrations.md)) |

Taklif qilingan OnMeeting komponentlari:

- HTTPX asosida qurilgan `AttendeeAdapter` bilan `MeetingBotProvider` port'i, hamda testlar uchun `MockMeetingBotProvider` (`NFR-TEST-001`). Keyinroq xuddi shu port ortida Recall.ai va Vexa adapterlari bo'lishi mumkin.
- API integratsiyalar modulida hodisalarni tekshirib, inbox'ga saqlaydigan webhook endpoint.
- `worker-integrations`dagi bot hayot sikli va mediani import qilish job'lari.
- `scheduler`dagi tiklash tekshiruvlari.

Qarang: [tizim arxitekturasi yo'nalishi](01-system-architecture-direction.md).

## 2. Bot yaratish va uchrashuvga kiritish

1. Vakolatli foydalanuvchi uchrashuv URL'i, manzil workspace va ixtiyoriy qo'shilish vaqtini yuboradi (`FR-CAP-004`).
2. OnMeeting manzil workspace uchun yozib olish ruxsatini tekshiradi (`FR-ACL-006`) va tasdiqlangan rozilik siyosatini qo'llaydi (`FR-CAP-006`, DEC-005). Kerakli rozilik bo'lmasa, so'rov bloklanadi.
3. OnMeeting Attendee'ni chaqirishdan **oldin** `requested` holatidagi `capture_request`'ni saqlaydi.
4. `worker-integrations` `POST /api/v1/bots`'ni (`Authorization: Token <key>` sarlavhasi bilan) quyidagilar bilan chaqiradi:
   - `meeting_url`;
   - `bot_name`: oshkor qilingan nom, masalan "OnMeeting Notetaker" (aniq matn — siyosat qarori);
   - yozib olish so'rovi ID'sidan olingan `deduplication_key` (9-bo'lim);
   - faqat yozib olish so'rovi ID'sini o'z ichiga olgan, shaxsiy ma'lumotlarsiz `metadata`;
   - `recording_settings` (3-bo'lim);
   - ixtiyoriy `join_at`;
   - kutish va maksimal davomiylikni chegaralaydigan `automatic_leave_settings`;
   - siyosat talab qilsa, yozib olish haqida e'lon qiladigan ixtiyoriy `bot_chat_message`.
5. Qaytgan bot ID yozib olish so'rovida saqlanadi.

Kiritish platformaga bog'liq:

- Bot tashkilotchi uni kiritmaguncha **Waiting Room** (kutish zali)da turishi mumkin. Chegaralangan kutish `automatic_leave_settings`dan keladi.
- **Zoom:** Meeting SDK yoqilgan, dasturchiga tegishli Zoom ilovasi kerak. Zoom tasdig'isiz botlar faqat egasi bo'lgan akkaunt o'tkazgan uchrashuvlarga qo'shila oladi.
- **Google Meet va Teams:** anonim qo'shilish uchrashuv yoki tashkilot sozlamalari bilan bloklanishi mumkin. Attendee `google_meet_settings` va `teams_settings` orqali tizimga kirish variantlarini hujjatlashtiradi. Tizimga kirgan bot akkauntlari — xavfsiz saqlash va siyosat tasdig'ini talab qiladigan kalitlar.

## 3. Audio va video yozish

- `recording_settings.format` `mp4` (standart), `mp3` va `none`'ni qo'llab-quvvatlaydi. `view` `speaker_view`, `gallery_view` va `speaker_view_no_sidebar`'ni qo'llab-quvvatlaydi.
- Taklif qilingan standart: sinxron video ijro kerak bo'lsa `mp4` (`FR-TRN-001`), saqlash joyini kamaytirish uchun faqat audio yozishda `mp3`. Ikkala format ham qo'llab-quvvatlanadigan qabul qilish to'plamida (`FR-MED-001`).
- Yozuv aralash kompozit. Spikerlarni OnMeeting'ning o'z diarization'i belgilaydi ([spikerlarni ajratish](../research/03-speaker-diarization.md)). Attendee'ning `participant_events.speech_start_stop` hodisalari keyinroq kimga tegishlilikni aniqlashga yordam berishi mumkin. Ular tekshirilmagan va hech qachon haqiqat sifatida qaralmaydi.
- Attendee API'sida real vaqt audio WebSocket'lari va chiqish endpoint'lari (nutq, audio, video, chat) bor, lekin ular **asosiy doiradan tashqarida**.

## 3a. Spiker nomlari uchun ishtirokchi ismlari (2026-11-27 da tekshirilgan)

`FR-SPK-004` uchun qo'shilgan ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Attendee hujjatlari nimani ko'rsatadi:

| Manba | Nima beradi | Holati |
| --- | --- | --- |
| `GET /api/v1/bots/{id}/participants` | Har bir ishtirokchi uchun `id`, `name`, `uuid`, `user_uuid`, `is_host` ([Participant model](https://docs.attendee.dev/api-reference/models/Participant/index.md)) | Hujjatlashtirilgan. Maydonlar tavsifi berilmagan. |
| `participant_events` (webhook trigger va endpoint) | Qo'shilish va chiqish, gapirish boshlanishi va to'xtashi, ekran ulashish boshlanishi va to'xtashi | Hujjatlashtirilgan |
| `websocket_settings.per_participant_audio` | Har bir ishtirokchi uchun `participant_uuid` bilan belgilangan alohida real vaqt audiosi ([realtime audio doc](https://github.com/attendee-labs/attendee/blob/main/docs/realtime_audio.md)) | Hujjatlashtirilgan. Qaysi platformalarda ishlashi yozilmagan. Phase A asosida ishlatilmaydi. |
| `recording_settings.format` | `mp4`, `mp3` yoki `none`. Har bir ishtirokchi uchun alohida yozish varianti hujjatlashtirilmagan. | Saqlangan yozuv aralash. |
| Attendee transkripti (`TranscriptUtterance`) | `speaker_name`, `speaker_uuid`, `speaker_is_host`, `timestamp_ms`, `duration_ms` | Faqat Attendee tomonidagi transkripsiya yoqilganda (`transcription_settings.enabled`, standart true). Bu audioni tanlangan transkripsiya provayderiga yuboradi, shuning uchun OnMeeting'da **odatiy holatda o'chirilgan**. |

**Taklif qilingan foydalanish.**
- OnMeeting aralash yozuvni o'zi diarization qiladi.
- Keyin diarization navbatlarini Attendee'ning gapirish boshlanishi va to'xtashi hodisalari bilan moslashtirib, ishtirokchi ismlarini **tekshirilmagan** nom sifatida taklif qiladi.
- Ismlar — meeting platformasida tanlangan ko'rsatiladigan ismlar, tasdiqlangan shaxslar emas.
- Moslashtirish qanchalik yaxshi ishlashi tekshirilmagan va o'lchanishi kerak. Moslashtirish muvaffaqiyatsiz bo'lsa, umumiy nomlar qoladi.

## 4. Bot hayot sikli va yozish holatlari

Attendee 16 ta bot holatini hujjatlashtiradi. OnMeeting yozib olish holatlariga taklif qilingan moslik:

| Attendee holati | OnMeeting yozib olish holati | Foydalanuvchi uchun ma'nosi |
| --- | --- | --- |
| Ready | `bot_created` | Bot yaratildi |
| Scheduled, Staged | `scheduled` | Bot rejalashtirilgan vaqtda qo'shiladi |
| Joining | `joining` | Uchrashuvga qo'shilmoqda |
| Waiting Room | `waiting_admission` | Tashkilotchi botni kiritishini kutmoqda |
| Joined - Not Recording | `joined_not_recording` | Uchrashuvda, hali yozmayapti |
| Joined - Recording | `recording` | Yozmoqda |
| Joined - Recording Paused | `recording_paused` | Yozish pauzada |
| Joined - Recording Permission Denied | `recording_denied` | Tashkilotchi ruxsati kerak. Nima qilish kerakligi aytilgan xato. |
| Joining Breakout Room, Leaving Breakout Room | `breakout_transition` | Xonalar orasida o'tmoqda. Yozuv uzluksizligi tekshirilmagan. |
| Leaving | `leaving` | Uchrashuvdan chiqmoqda |
| Post Processing | `provider_processing` | Yozuv tayyorlanmoqda |
| Ended | `ready_for_import`, keyin `importing` va `imported` | Yozuv tayyor, keyin import qilindi |
| Fatal Error | `failed` | Mavjud bo'lsa sababi bilan xato |
| Data Deleted | `provider_data_deleted` | Provayderdagi nusxa o'chirildi, importdan keyin kutilgan holat |

Qoidalar:

- **Faqat tasdiqlangan holatlar haqida xabar berish.** Qo'shilishdan hech qachon yozilmoqda degan xulosa chiqarmaslik (`EC-REC-008`).
- **Harakatdan oldin olish.** Webhook tartibi hujjatlashtirilmagan, shuning uchun yakuniy holat bo'yicha harakat qilishdan oldin `GET /api/v1/bots/{id}` bilan asosiy bot yozuvini olish.
- **Eskirgan signallar hech narsani o'zgartirmaydi.** Aniq pauza va davom ettirishdan tashqari, har bir yozib olish so'rovi uchun o'tishlar faqat oldinga yuradi (monoton).
- **Qisman yozuvlar tekshirilmagan.** **Fatal Error**'dan keyin qisman yozuv bormi — har bir platformada tekshirilishi kerak.

```mermaid
stateDiagram-v2
    [*] --> requested
    requested --> bot_created: Attendee'da bot yaratildi
    requested --> creation_unknown: yaratishda timeout
    creation_unknown --> bot_created: solishtirish botni topdi
    creation_unknown --> requested: yo'qligi tasdiqlandi, xuddi shu kalit bilan qayta urinish
    bot_created --> scheduled
    bot_created --> joining
    scheduled --> joining
    joining --> waiting_admission
    waiting_admission --> joined_not_recording
    joining --> joined_not_recording
    joined_not_recording --> recording
    joined_not_recording --> recording_denied
    recording --> recording_paused
    recording_paused --> recording
    recording --> leaving
    leaving --> provider_processing
    provider_processing --> ready_for_import: Ended GET bilan tasdiqlandi
    ready_for_import --> importing
    importing --> imported: checksum tekshirildi, pipeline navbatga qo'yildi
    importing --> ready_for_import: qayta urinsa bo'ladigan import xatosi
    joining --> failed
    waiting_admission --> failed: kiritish timeout'i yoki rad etish
    recording_denied --> failed: vaqtida hal qilinmadi
    recording --> failed: Fatal Error
    imported --> [*]
    failed --> [*]
```

## 5. Webhook autentifikatsiyasi va hodisalardagi takrorni olib tashlash

- **Konfiguratsiya.** `bot.state_change` trigger'i bilan bot darajasidagi `webhooks` ishlatiladi, ishtirokchi trigger'lari faqat keyinroq qabul qilinsa. Attendee har bir bot yoki loyiha uchun ko'pi bilan ikkita webhook'ga ruxsat beradi. URL'lar `https://` bo'lishi kerak.
- **Autentifikatsiya.** `X-Webhook-Signature` tekshiriladi: loyiha webhook siri bilan HMAC-SHA256, base64 kodlangan. Attendee misollari kalitlari tartiblangan holda qayta serializatsiya qilingan JSON'ni imzolaydi. Aniq kanonik shakl qabul qilishdan oldin haqiqiy yetkazishlarga nisbatan tekshirilishi kerak (`NFR-SEC-005`). Imzosiz yoki noto'g'ri so'rovlar qayta ishlanmasdan rad etiladi.
- **Bog'lash.** Hodisa faqat uning `bot_id`'si mavjud yozib olish so'roviga mos kelsa va `bot_metadata`'dagi yozib olish so'rovi ID'si mos tushsa qabul qilinadi. Noma'lum botlar logga yoziladi va tashlab yuboriladi (`FR-ACL-006`).
- **Takrorni olib tashlash.** Har bir yetkazish **`idempotency_key` ustida unique cheklov** bilan webhook inbox'ga saqlanadi. Takror qayta ishlanmasdan 2xx qaytaradi.
- **Tez tasdiqlash.** Attendee 2xx bo'lmagan yoki 10 soniyadan sekin javobni eksponensial kechikish bilan 3 martagacha qayta urinadi. Shuning uchun endpoint hodisani saqlab, tez tasdiqlaydi, qayta ishlash esa asinxron bo'ladi.
- **O'tkazib yuborilgan hodisalar.** Qayta urinishlar cheklangani uchun `scheduler` yakuniy bo'lmagan yozib olish so'rovlari uchun `GET /api/v1/bots/{id}`'ni so'rab turadi. Webhook'lar — optimallashtirish, holatning yagona manbai emas.

## 6. Yozuvni olish va himoyalangan object storage

**Taklif qilingan standart: tortib olish (pull) modeli.**

1. `Ended` tasdiqlangandan keyin `worker-integrations` `GET /api/v1/bots/{id}/recording`'ni chaqiradi. U **qisqa muddatli S3 URL** va `start_timestamp_ms` qaytaradi. Muddati hujjatlashtirilmagan.
2. HTTPX faylni hajm chegaralari va SHA-256 checksum bilan, workspace doirasidagi kalit ostida OnMeeting object storage'ga oqim bilan uzatadi (`NFR-PERF-004`, `NFR-COST-002`).
3. Uni **asl media** sifatida ro'yxatdan o'tkazish (`NFR-DUR-001`) va `start_timestamp_ms`'ni yozib olish boshlanish nuqtasi sifatida saqlash.
4. Qayta urinishda muddati o'tgan URL'ni qayta ishlatmasdan, yangi URL so'rash.

Qoidalar:

- Attendee URL'i va saqlash joyi hech qachon klientlarga qaytarilmaydi yoki loglarga yozilmaydi. Ijro OnMeeting'ning ruxsatli media yetkazishidan foydalanadi (`NFR-SEC-004`).
- Tekshirilgan importdan keyin tasdiqlangan saqlash siyosatiga ko'ra `POST /api/v1/bots/{id}/delete_data` chaqiriladi; bunga faqat `ended` yoki `fatal_error` holatida ruxsat bor (`NFR-PRIV-004`, DEC-005). Attendee audit uchun bot metama'lumotlarini (ID, uchrashuv URL'i, yaratilgan vaqt) saqlab qoladi.
- **Muqobil:** `external_media_storage_settings` to'g'ridan-to'g'ri "controlled by you" (siz boshqaradigan) bucket'ga yuklashi mumkin, lekin buning uchun Attendee'ga saqlash kalitlarini berish kerak. OnMeeting'ning S3-mos omborini qo'llab-quvvatlashi tekshirilmagan, object storage mahsulotining o'zi ham hali ochiq ([ADR-0005](../adr/0005-core-technology-stack.md)).

## 7. Media pipeline bilan integratsiya

Import manbasi `external_bot` bo'lgan, yozib olish so'rovi, workspace va rozilik yozuviga bog'langan yozuv yaratadi. Keyin standart media job'ini navbatga qo'yadi (`FR-CAP-007`, `FR-MED-001`–`FR-MED-004`). Shundan keyin yuklashlardagidek tekshirish, normallashtirish, bo'laklash, STT, diarization, moslashtirish va tahlil qadamlari qo'llanadi. AI qayta ishlash sozlangan lokal yoki bulut provayderlaridan foydalanadi ([ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md)). Importlar bot ID va checksum bo'yicha idempotent, shuning uchun takroriy import hech qachon ikkinchi yozuv yoki takroriy transkript bo'laklarini yaratmaydi (`NFR-CONS-001`).

## 8. Yozib olishga rozilik va workspace ruxsati

- Yozib olish manzil workspace'da yozish ruxsatini talab qiladi. Import boshlanganda so'rovchining kirishi qayta tekshiriladi (`FR-ACL-005`).
- Rozilik tasdiqlangan siyosatga amal qiladi (DEC-005). Yordamchi mexanizmlar: oshkor qilingan bot nomi, ixtiyoriy `bot_chat_message` va platformaning o'z yozish ko'rsatkichlari va tashkilotchi ruxsati.
- `recording_denied` nima qilish kerakligi aytilgan xato sifatida ko'rsatiladi. OnMeeting hech qachon platformaning yozish nazoratini aylanib o'tishga urinmaydi.
- Uchrashuv paytida rozilik qaytarib olinsa, OnMeeting siyosatga ko'ra `pause_recording` yoki `leave`'ni chaqirishi mumkin. Kech qo'shilish tasdiqlangan siyosat bo'yicha hal qilinadi (`FR-CAP-006`, `NFR-PRIV-001`).
- Tizimga kirgan bot akkauntlari va Zoom ilovasi kalitlari Attendee'da sozlanadi, OnMeeting foydalanuvchilariga ko'rsatilmaydi va sir sifatida almashtirib turiladi.

## 9. Qayta urinish, xatodan tiklanish va takroriy botning oldini olish

- **Takrorning oldini olishning ikki qatlami.**
  1. OnMeeting: har bir manzil workspace, normallashtirilgan uchrashuv URL'i va rejalashtirilgan vaqt oralig'i uchun bitta faol yozib olish so'rovi. Aniq qoida ochiq.
  2. Attendee: yozib olish so'rovi ID'sidan olingan barqaror qiymatga teng `deduplication_key`. Shu kalitli bot yakuniy bo'lmagan holatda ekan, Attendee boshqasini yaratishni rad etadi.
- **Noaniq yaratish.** Agar `POST /bots` timeout bo'lsa, so'rov `creation_unknown` deb belgilanadi. **Xuddi shu** `deduplication_key` bilan qayta urinish. Rad etish mavjud bot borligini bildiradi. Keyingi qayta urinishdan oldin uni botlar ro'yxati va `metadata` orqali topish. Rad etish status kodlari va ro'yxatni filtrlash tekshirilishi kerak.
- **Chegaralangan qayta urinishlar.** Har bir chaqiruvga HTTPX timeout'lari va qayta urinish profillari qo'llanadi. Yaratish, so'rab turish, yozuv URL'ini olish va yuklab olish har biri chegara doirasida qayta urinadi. Yakuniy provayder xatolari (4xx validatsiya) qayta urinilmaydi (`NFR-REL-002`).
- **Attendee qayta ishga tushishi.** Celery rejimida botlar qayta ishga tushganda o'chiriladi. Tekshiruvlar natijada paydo bo'lgan `failed` yoki to'xtab qolgan holatlarni aniqlab, ko'rsatadi. OnMeeting yangi ruxsat berilgan so'rovsiz hech qachon botni uchrashuvga jimgina qayta yubormaydi.
- **Import xatosi.** Import tekshirilmaguncha provayderdagi asl nusxa o'chirilmaydi.

## 10. Resurs talablari va botlarni ajratish

- Har bir bot uchun CPU va xotira talablari ko'rib chiqilgan rasmiy manbalarda **hujjatlashtirilmagan**. Parallellik chegaralarini belgilashdan oldin ular har bir platforma va yozish formati bo'yicha o'lchanishi kerak (DEC-011).
- **Development (Compose, Celery rejimi).** Har bir worker konteynerida bitta bot ishlatiladi, chunki bitta worker'dagi botlar "share audio devices, so audio from separate meetings can bleed together" (audio qurilmalarini bo'lishadi, shuning uchun turli uchrashuvlar audiosi aralashib ketishi mumkin). Bir vaqtdagi botlar soni aniq cheklanadi.
- **Production.** Attendee har bir bot o'zining alohida pod'ida ishlashi uchun `LAUNCH_BOT_METHOD="kubernetes"` bilan Kubernetes'ni tavsiya qiladi.
- Attendee'ni OnMeeting'ning `realtime` gateway'i va real vaqt inference'idan alohida serverlar yoki resurs havzalariga joylashtirish, shunda bot yuklamasi ovoz kechikishini yomonlashtira olmaydi ([ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md)).

## 11. O'zimiz joylashtirgan development va production

| Jihat | Development (uch haftalik yetkazish) | Production |
| --- | --- | --- |
| Joylashtirish | Repozitoriy skriptlaridan ishga tushiriladigan alohida Compose loyihasi sifatida Attendee `dev.docker-compose.yaml` | Har bir bot uchun pod bilan Kubernetes. Rasmiy yo'riqnoma pullik self-hosting rejasining bir qismi. |
| Bot barqarorligi | Worker'lar qayta ishga tushganda botlar o'chiriladi | Alohida pod'lar. Qayta ishga tushish xatti-harakati hali tekshirilishi kerak. |
| Webhook'lar | `https://` talab qilinadi. Tunnel yoki lokal ishonchli TLS, yoki testlar uchun yozib olingan test fayllarini qayta ijro qilish kerak. | OnMeeting proxy ortidagi ommaviy TLS endpoint |
| Saqlash | README bo'yicha AWS ma'lumotlari. S3-mos qo'llab-quvvatlash tekshirilmagan. | Saqlash muddati siyosati bilan tasdiqlangan bucket |
| Zoom | Tasdiqlanmagan ilova faqat egasi bo'lgan akkaunt uchrashuvlariga qo'shiladi | Tashqi uchrashuvlar uchun Zoom tasdiqlagan ilova kerak |
| Litsenziya | Baholash uchun foydalanish | Production yoki tijoriy foydalanishdan oldin ELv2 huquqiy ko'rib chiqish kerak |
| Ochiqlik | Attendee admin UI va API faqat ichki tarmoqda | Xuddi shunday. API kalit va webhook siri boshqariladigan sirlar sifatida. |

## 12. Tekshiruv vazifalari

| Vazifa | Bog'liq qaror | Natija (2026-12-01) |
| --- | --- | --- |
| Attendee'ni lokal ishga tushirib, test uchrashuvlarida Zoom, Google Meet va Teams'ga qo'shilishni bajarish. Har bir platforma uchun kiritish xatti-harakati, kutish zali, yozish ruxsati va holatlar ketma-ketligini yozish. | DEC-006 | ✅ Google Meet va Teams: bot kirdi, yozdi, holatlar `joining → joined_recording → post_processing → ended`. ⏳ Zoom: Zoom ilova kalitlari kerak. |
| Haqiqiy yetkazishlarga nisbatan webhook imzosi kanonikligi, qayta urinishlar, takroriy yetkazishlar va hodisalar tartibini tekshirish | DEC-006 | ⏳ Imzo tekshiruvi kodda va unit testda bor. Haqiqiy webhook sinalmagan: polling ishlatiladi. |
| `deduplication_key` rad etish javobi, metadata bo'yicha ro'yxatni filtrlash va yakuniy holatlardan keyingi xatti-harakatni tasdiqlash | DEC-006 | ⏳ Kalit har bir botga beriladi, rad etish javobi sinalmagan. Botni chiqarish faqat ruxsat etilgan holatlarda yuboriladi. |
| Yozuv URL'i muddati, `start_timestamp_ms` ma'nosi, mp4 va mp3 chiqishi hamda xatolardan keyingi qisman yozuvlarni tasdiqlash | DEC-006, DEC-011 | ✅ URL 1800 soniya amal qiladi. `start_timestamp_ms` ishtirokchilar ovozi va gapirish hodisalarini yozuvga moslashda ishlatiladi. mp3 va mp4 ikkalasi kuzatildi. ⏳ Qisman yozuvlar sinalmagan. |
| Attendee tomonidagi transkripsiyasiz (Deepgram kalitisiz) yozishni tekshirish yoki talabni hujjatlashtirish | DEC-005, DEC-010 | ✅ `transcription_settings.enabled = false` bilan yozish ishlaydi. |
| S3-mos saqlash konfiguratsiyasi va `delete_data`'ni sinash | DEC-005, DEC-012 | ✅ Kompaniya nusxasi o'z S3'idan foydalanadi. ⏳ `delete_data` kodda chaqiriladi, natijasi alohida tekshirilmagan. |
| Har bir bot uchun CPU, xotira va diskni va xavfsiz parallellik chegarasini o'lchash | DEC-011 | ⏳ O'lchanmagan (Attendee kompaniya serverida). |
| OnMeeting'ning mo'ljallangan foydalanishi uchun Elastic License 2.0'ni huquqiy ko'rib chiqish | DEC-013 | ✅ Shu loyiha doirasi uchun ko'rib chiqilgan (DEC-013). |
| Mock regressiyadan alohida, ruxsat berilgan test uchrashuvlari bilan haqiqiy provayder qabul sinovi | DEC-013, `NFR-TEST-002` | ✅ Qo'lda: Google Meet (bir va to'rt ishtirokchi, ikki akkaunt bilan ishtirokchilar ovozi) va Teams. ⏳ Avtomatik qabul testi yo'q. |

## 13. Kuzatuvchanlik

`FR-CAP-004`, `FR-CAP-006`, `FR-CAP-007`, `FR-ACL-005`, `FR-ACL-006`, `FR-MED-001`, `FR-TRN-001`, `NFR-SEC-004`, `NFR-SEC-005`, `NFR-INT-001`, `NFR-PRIV-001`, `NFR-PRIV-004`, `NFR-REL-002`, `NFR-CONS-001`, `NFR-DUR-001`, `NFR-PERF-004`, `NFR-COST-002`, `NFR-TEST-001`, `NFR-TEST-002`, `UF-005`, `EC-REC-008`. [Funksional talablar](../requirements/03-functional-requirements.md), [foydalanuvchi oqimlari va chekka holatlar](../requirements/05-user-flows-and-edge-cases.md), [MVP qarorlar reyestri](../requirements/06-mvp-and-stretch-goals.md).
