# OnMeeting gibrid AI provayder arxitekturasi

Arxitektura yo'nalishi · 2-bosqich uchun kirish ma'lumoti, 2026-12-01 da amaldagi holat qo'shilgan

Bu hujjat [ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md)ni batafsil ochib beradi. Port nomlari, ma'lumot toifalari, zaxira qoidalari va siyosat maydonlari — **takliflar**. Bu yerda hech qanday provayder, model yoki raqamli chegara tanlanmaydi. Tanlov DEC-010 va DEC-011 ostidagi benchmark'dan keyin bo'ladi. Nomzod nomlari [asl topshiriq](../requirements/original-task.md) § 4 va oldingi tadqiqotlardan olingan ([STT, TTS va VAD](../research/02-stt-tts-vad.md), [spikerlarni ajratish](../research/03-speaker-diarization.md), [RAG va qidiruv](../research/05-rag-and-retrieval.md), [LangGraph va AI workflow'lar](../research/06-langgraph-and-ai-workflows.md)).

## 0. Amalda (2026-12-01)

Provayder tanlandi: barcha AI qobiliyatlari uchun **kompaniya AI serveri** ([ADR-0012](../adr/0012-company-ai-server-provider.md)). Quyidagi 1–9-bo'limlar ko'p provayderli taklif sifatida saqlangan va kelajak tamoyili bo'lib qoladi.

| Port (taklif) | Amalda | Model |
| --- | --- | --- |
| Batch STT | `ZehnClient.transcribe` (segment va so'z vaqtlari) | `zehn-whisper` |
| Diarizatsiya | `ZehnClient.diarize` (butun yozuv bo'yicha) | `zehn-whisper` xizmati |
| LLM (ajratib olish, javob) | `ZehnClient.chat` va `chat_json` (JSON schema) | `glm-5.3-flash` (`ZEHN_LLM_MODEL`) |
| Embedding | `ZehnClient.embed` (32 tadan) | `zehn-embed`, 1024 o'lcham |
| Rerank | `ZehnClient.rerank` | `zehn-rerank` |
| TTS | `ZehnClient.speak` (4096 belgidan bo'ladi) | `omnivoice`, ovoz `default` |
| Real vaqt STT va TTS | Yo'q: jonli oqim keyinga qoldirilgan, jonli ovozli Q&A olib tashlangan | — |

Taklifdan farqlar:
- **Port va reyestr yo'q.** Bitta klient bor: `backend/src/onmeeting/integrations/zehn.py`.
- **Zaxira provayder va fallback yo'q (3-bo'lim).** Xato bo'lsa, meeting "xato" holatiga o'tadi va keyin qayta ishlanadi.
- **Ma'lumot toifalari siyosati (4-bo'lim) qo'llanmaydi**, chunki barcha so'rovlar kompaniya infratuzilmasi ichida qoladi.
- **Timeout va qayta urinish (5-bo'lim) amalda:**
  - har bir xizmat uchun bir vaqtda 4 tadan ortiq so'rov yuborilmaydi;
  - 429 da `Retry-After` kutiladi;
  - 503 va 504 da 1, 2, 4 soniyadan keyin qayta uriniladi;
  - STT so'roviga 180 soniya, boshqalariga 600 soniya chegara.
- **Mock (8-bo'lim):** testlar HTTP darajasida `respx` bilan mock qilinadi, alohida mock provayder yo'q.

## 1. Imkoniyat port'lari

Domen kodi **port**'ni chaqiradi — bu bitta imkoniyat uchun kichik interfeys. Reyestr har bir port'ni sozlangan **adapter**'ga bog'laydi: bu kompaniya bergan API, lokal inference server yoki mock bo'lishi mumkin.

| Port | Kim ishlatadi | Batch yoki real vaqt | Nomzod misollar (tanlanmagan) |
| --- | --- | --- | --- |
| `ChatModel`: matn yaratish, tuzilgan chiqish va toifalash | Uchrashuv tahlili, tekshiruvchi "hakam", yordamchi | Ikkalasi | Kompaniya API provayderlari yoki OpenAI-mos serveri orqali lokal vLLM |
| `EmbeddingModel` | Indekslash, so'rovni kodlash | Ikkalasi | Lokal Sentence-Transformers yoki Text Embeddings Inference, yoki kompaniya API |
| `Reranker` | Qidiruv | Real vaqt va batch baholash | Lokal BGE-Reranker yoki FlashRank, yoki kompaniya API |
| `BatchTranscriber` | Media qayta ishlash | Batch | Lokal faster-whisper yoki kompaniya API |
| `StreamingTranscriber` | Jonli subtitrlar, ovozli Q&A | Real vaqt | Kompaniyaning oqimli API'si yoki lokal oqimli sozlama |
| `Diarizer` | Media qayta ishlash | Batch | Lokal pyannote yoki kompaniya API |
| `SpeakerEmbedder` | Ro'yxatdan o'tkazish va moslashtirish | Batch | Lokal WeSpeaker, SpeechBrain yoki pyannote embedding |
| `SpeechSynthesizer` | Xulosa audiosi va yordamchi javoblarini ovozda o'qish (Phase A, kompaniya bergan API, DEC-015). Jonli ovozli javoblar va meeting agent keyinga qoldirilgan yoki Phase B'da. | Batch (xulosa audiosi), keyinroq real vaqt | Lokal Kokoro yoki Piper, yoki kompaniya API (DEC-015) |
| `VoiceActivityDetector` | Bo'laklash, gap tugashini aniqlash | Ikkalasi | Lokal Silero yoki WebRTC VAD |

Har bir port quyidagilarni belgilaydi:

- **Normallashtirilgan kirish va chiqish.** Vaqt belgilari umumiy media vaqt chizig'ida, manba matni va joylashuv ko'rsatkichlari saqlanadi.
- **Imkoniyat tavsifi.** Qo'llab-quvvatlanadigan tillar, maksimal kirish davomiyligi yoki hajmi, kontekst uzunligi, oqimni qo'llab-quvvatlash, tuzilgan chiqishni qo'llab-quvvatlash va so'z vaqt belgilari — e'lon qilingan yoki o'lchangan.
- **Umumiy xatolar taksonomiyasi:** `retryable`, `rate_limited`, `timeout`, `terminal`, `content_refused`, `capability_unsupported` va `policy_denied`.
- **Foydalanish hisoboti.** Provayder bersa, tokenlar, audio soniyalari va belgilar hisobot qilinadi (`NFR-COST-001`, `NFR-OBS-002`).
- **Kelib chiqish (provenance).** Har bir natija provayder, model va versiyani yozadi, shunda natijalar qayta tiklanadi va qayta ishlash idempotent qoladi. Transkript versiyalari, indeks avlodlari va topilmalar to'plamlari har biri o'zini yaratgan modelni yozadi (`NFR-CONS-001`).

## 2. Har bir imkoniyat bo'yicha konfiguratsiya

Tanlov muhitga asoslangan konfiguratsiya bo'lib, ishga tushishda tekshiriladi (`NFR-PORT-002`). Quyidagi shakl tushuntirish uchun, qiymatlar esa to'ldiruvchi (placeholder).

```yaml
ai:
  chat.extraction:
    primary: { adapter: local-vllm, model: "<to be benchmarked>" }
    fallback: [ { adapter: company-api-a, model: "<to be benchmarked>" } ]
    data_classes_allowed: [C2]
    policy: { timeout_profile: llm-batch, retry_profile: standard, budget: extraction-run }
  embedding.index:
    primary: { adapter: local-tei, model: "<to be benchmarked>" }
    fallback: none            # vector-space bound; see section 3
  stt.streaming:
    primary: { adapter: company-api-b }
    fallback: [ { adapter: local-streaming } ]
    data_classes_allowed: [C3]
    policy: { timeout_profile: realtime-stream, retry_profile: realtime }
  speaker.embedding:
    primary: { adapter: local-speaker }
    fallback: none
    data_classes_allowed: [C4]   # local-only by policy proposal
```

`chat.extraction`, `chat.assistant` yoki `chat.classify` kabi kichik imkoniyat kaliti turli ishlar uchun turli modellardan foydalanishga imkon beradi. Misol: niyatni aniqlash uchun kichik tez model va ajratib olish uchun kuchliroq model.

## 3. Imkoniyatni hisobga oladigan zaxira siyosatlari

Zaxira provayderga o'tishga faqat o'rinbosar **mos chiqish** bersa va ma'lumotlarning **oshkor qilish siyosati** o'rinbosar provayderga ruxsat bersa yo'l qo'yiladi.

| Imkoniyat | Zaxiraga o'tish mumkinmi? | Shartlar va oqibatlar |
| --- | --- | --- |
| Chat, batch ajratib olish va tekshiruv | Ha | O'rinbosar model topilmalar to'plamiga yoziladi. Xuddi shu tekshiruv bosqichlari qo'llanadi. Natijalar asosiy ishga tushirish bilan aralashtirilmaydi, yangi ishga tushirish identifikatori bo'ladi. |
| Chat, yordamchi javobi | Ha, navbat muddati ichida | Zaxira qolgan ovoz kechikishi byudjetini sarflaydi. Byudjet tugasa, aniq cheklangan javob qaytariladi. |
| Niyatni toifalash | Ha, yoki qoidalar | Aniq niyatlar uchun deterministik qoidalarga asoslangan marshrutlovchi pasaytirilgan yo'l bo'lishi mumkin. |
| Embedding'lar | **Sezdirmasdan zaxiraga o'tish yo'q** | Turli modellar vektorlarini solishtirib bo'lmaydi. Xuddi shu ruxsat berilgan doira ustida aniq belgilangan faqat-leksik qidiruvga o'tiladi yoki xato beriladi. Model o'zgarsa, yangi indeks avlodi kerak ([RAG tadqiqoti](../research/05-rag-and-retrieval.md) § 11). |
| Reranker | Pasaytirish | Birlashtirilgan natijalar pasayish belgisi bilan qaytariladi. Bu reranking qabul mezonini qondirmaydi. |
| Batch STT | Ha, har bir job uchun | Butun versiya bitta provayder va modeldan foydalanadi. Bitta transkript versiyasi ichida provayderlarni hech qachon aralashtirmaslik. |
| Oqimli STT | Ha, sessiya yoki navbat chegarasida | Provayderlarni faqat navbatlar orasida almashtirish. Allaqachon ko'rsatilgan qisman transkriptlar qisman deb belgilanganicha qoladi. |
| Diarization | Ha, har bir job uchun | Spiker nomlari o'zgaradi, shuning uchun natija yangi versiya bo'ladi va spikerlarni moslashtirish qayta bajarilishi kerak. |
| Spiker embedding'lari | **Yo'q** | Ro'yxatdan o'tish profillari embedding modeliga bog'langan. O'zgarish rozilik qoidalari bo'yicha qayta ro'yxatdan o'tish yoki qayta embedding'ni talab qiladi (`FR-SPK-002`). |
| TTS | Ha | Navbatlar orasida ovoz o'zgarishi qabul qilinadi. Gap o'rtasida almashtirmaslik. |
| VAD | Ha | Bo'laklash uchun ishlatilgan konfiguratsiya yoziladi. |

Umumiy qoidalar:

- Zaxira hech qachon ma'lumot oshkor qilishni kengaytirmaydi. Agar o'rinbosarga shu ma'lumot toifasini olishga ruxsat bo'lmasa, so'rov `policy_denied` bilan tugaydi.
- Zaxira faqat qayta urinsa bo'ladigan, timeout, rate-limit yoki mavjudlik xatolarida ishga tushadi, `content_refused` yoki validatsiya xatolarida emas.
- Har bir provayder uchun **circuit breaker** ishlamayotgan provayderga ma'lum vaqt trafik yuborishni to'xtatadi va pasaygan imkoniyatni UI'ga ko'rsatadi (`NFR-REL-003`).

## 4. Maxfiylik va ma'lumotlarni oshkor qilish siyosati

Taklif qilingan ma'lumot toifalari:

| Toifa | Misollar | Standart taklif |
| --- | --- | --- |
| C0 | Nozik bo'lmagan operatsion metama'lumotlar (sonlar, davomiyliklar) | Har qanday sozlangan provayder yoki telemetriya |
| C1 | Workspace metama'lumotlari (sarlavhalar, loyiha nomlari) | Tasdiqlangan provayderlar |
| C2 | Transkript matni, hujjat matni, vazifa mazmuni | Qayta ishlash siyosati bo'yicha tasdiqlangan provayderlar, ruxsat berilgan maydonlar bilan cheklangan |
| C3 | Xom uchrashuv audio va videosi | Faqat lokal yoki tasdiqlangan nutq provayderlari |
| C4 | Ovozni ro'yxatdan o'tkazish namunalari va spiker embedding'lari (biometrik) | **Faqat lokal** |
| C5 | Kalitlar, tokenlar, saqlash yo'llari | Hech qachon hech qanday AI provayderiga yuborilmaydi |

Siyosat mexanizmi:

- Har bir adapter qaysi toifalarni olishi mumkinligini e'lon qiladi. Gateway har bir chaqiruvdan oldin bu e'lonni qo'llaydi. Domen kodi uni aylanib o'ta olmaydi (`NFR-PRIV-003`).
- **Provayderni tasdiqlash:** provayder C2 yoki C3 uchun yoqilishidan oldin uning ma'lumotlar shartlari (saqlash muddati, o'qitishda foydalanish va region) ko'rib chiqiladi. Bu ko'rib chiqish DEC-005'ga tegishli.
- **Minimallashtirish.** Vazifa uchun kerakli faqat ruxsat berilgan parchalar yuboriladi, masalan, butun uchrashuvlar emas, topilgan parchalar.
- **Oshkor qilish jurnali.** Har bir tashqi chaqiruv mazmunni emas, balki provayder, imkoniyat, ma'lumot toifasi, resurs ID'lari va korrelyatsiya ID'sini yozadi. Bu audit va o'chirish so'rovlarini qo'llab-quvvatlaydi (`NFR-PRIV-004`).
- **Workspace rejimi (ochiq).** Workspace C2 va C3 uchun tashqi AI'ni taqiqlaydigan "faqat-lokal" rejimni tanlay oladimi — bu ochiq mahsulot qarori.
- Tashqi uchrashuvni yozib olish o'zimiz joylashtirgan Attendee xizmatidan foydalanadi ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)), shuning uchun xom uchrashuv mediasi OnMeeting boshqaradigan infratuzilmada qoladi. Attendee tomonidagi transkripsiya odatiy holatda o'chirilgan. Uni yoqish C3 audioni o'sha transkripsiya provayderiga yuboradi va siyosat tasdig'ini talab qiladi. Agar muqobil sifatida Recall.ai ishlatilsa, uning qayta ishlashi rozilik va saqlash muddati sozlamalari bilan boshqariladigan tashqi C3 oshkor qilish hisoblanadi.

## 5. Timeout va qayta urinish siyosatlari

Siyosatlar har bir provayder va imkoniyatga biriktiriladigan nomlangan profillar. Qiymatlar benchmark'dan keyin belgilanadi (DEC-011). Maydonlar:

| Maydon | Ma'nosi |
| --- | --- |
| `connect_timeout` | Ulanish o'rnatish vaqti |
| `total_timeout` | So'rov-javob chaqiruvlarida har bir urinish uchun qat'iy chegara |
| `first_result_timeout` | Oqim: birinchi token, qisman natija yoki audio kadrgacha vaqt |
| `idle_timeout` | Oqim: bo'laklar orasidagi maksimal bo'shliq |
| `max_attempts`, `backoff`, `jitter` | Eksponensial kechikish bilan chegaralangan qayta urinish |
| `retry_on` | Qayta urinish xavfsiz deb hisoblanadigan xato turlari |
| `respect_retry_after` | Provayderning rate-limit sarlavhalariga amal qilish |
| `deadline_budget` | Qayta urinishlar va zaxiralar bo'ylab umumiy boshidan oxirigacha byudjet, masalan bitta ovozli navbat |
| `circuit_breaker` | Xato chegarasi va "sovish" davri |

Qoidalar:

- Batch profillar tugatishni afzal ko'radi va uzoqroq qayta urinishi mumkin.
- Real vaqt profillari muddatni afzal ko'radi: kam qayta urinish, tez zaxira, keyin aniq cheklangan javob.
- AI chaqiruvlarini qayta urinish side-effect'siz. Tasdiqlangan task yaratish yoki recap yetkazish kabi side-effect **amallari** bu profillarga emas, tasdiq va idempotentlik qoidalariga amal qiladi ([LangGraph tadqiqoti](../research/06-langgraph-and-ai-workflows.md) § 3.6).
- Uzun audio chegaralangan segmentlarga bo'linadi, shunda har bir so'rov uchun timeout'lar ma'noli qoladi (`NFR-PERF-004`).

## 6. Batch va real vaqt o'rtasida resurslarni ajratish

- Batch nutq va real vaqtdagi nutq uchun alohida inference joylashtirishlarini ishga tushirish; lokal LLM'lar ishlatilsa, yordamchi trafigi uchun alohida nusxalar yoki ustuvorlik bilan rejalashtirishni ko'rib chiqish.
- Gateway ichida har bir profil uchun alohida klient havzalari va parallellik chegaralarini saqlash, shunda batch so'rovlar ovoz yo'liga kerakli ulanishlarni tugatib qo'ymaydi.
- Alohida worker jarayonlari va navbatlardan foydalanish ([tizim arxitekturasi yo'nalishi](01-system-architecture-direction.md) § 5 ga qarang).
- Har bir imkoniyat, profil va provayder bo'yicha metrikalarni yozish: kechikish persentillari, xatolar, to'yinish va foydalanish. Ular to'qnashuvni erta ko'rsatadi (`NFR-OBS-002`).

## 7. Faqat-lokal, faqat-bulut va gibrid joylashtirish

| Mezon | Faqat-lokal | Faqat-bulut | Gibrid |
| --- | --- | --- | --- |
| Ma'lumotlar nazorati | Eng kuchli. Hech qanday AI ma'lumoti joylashtirishdan chiqmaydi. | Eng kuchsiz. Barcha AI kirishlari provayderlarga ketadi. | Har bir ma'lumot toifasi uchun sozlanadi. Biometrika lokal qolishi mumkin. |
| Sifat | Mavjud apparatda ishlaydigan modellar bilan cheklangan. O'zbek va ko'p tilli sifat tekshirilmagan. | Katta hosted modellarga kirish. O'zbek tilini qamrashi hali tekshirilmagan. | Benchmark'dan keyin har bir imkoniyat uchun tanlash |
| Real vaqt kechikishi | GPU mavjudligiga bog'liq. Faqat-CPU ovoz QT-03 ga yetmasligi mumkin. | Tarmoq aylanishlari, lekin tez hosted inference | Kechikishga sezgir qadamlarni qayerda yaxshi o'lchansa, o'sha yerga qo'yish mumkin |
| Xarajat | Apparat va ishlatish. Har bir chaqiruv uchun to'lov yo'q. | Har bir chaqiruv uchun to'lov. Foydalanish bilan xavf o'sadi. | Aralash. Har bir imkoniyat uchun byudjet. |
| Apparat ehtiyoji | Yuqori (LLM va tez STT uchun ehtimol GPU) | Minimal | O'rtacha. Faqat lokal ishlaydigan imkoniyatlar uchun. |
| Ishlatish murakkabligi | Model xizmati, yangilanishlar, GPU drayverlari | API kalitlar, kvotalar, provayder uzilishlari | Eng katta konfiguratsiya yuzasi, port'lar va profillar bilan yumshatiladi |
| Provayderga bog'liqlik | Tashqi bog'liqlik yo'q | Yuqori | Past, chunki har bir imkoniyatning almashtirish yo'li bor |
| Oflayn testlar va demolar | Tabiiy | Mock'lar yoki yozuvlar kerak | Testlar uchun mock'lar. Lokal yo'l oflayn demolarni qo'llab-quvvatlashi mumkin. |
| Uch haftada amalga oshirish | To'liq sifat uchun xavfli | Ulash eng tez | Standart sozlamalar oddiy boshlanib, benchmark'dan keyin kengaytirilsa, amalga oshirsa bo'ladi |

**Ko'rib chiqish uchun taklif qilingan yondashuv.** C4 (spiker embedding'lari), VAD va ehtimol embedding'lar va reranking (kichikroq modellar) uchun lokalni birinchi tanlov qilgan gibriddan foydalanish. Batch STT va diarization'ni lokal ravishda kompaniya API'siga qarshi benchmark qilish. LLM bilan matn yaratish va oqimli nutq uchun o'lchangan sifat va kechikishga qarab tanlash. Har bir imkoniyat mock va kamida bitta hujjatlashtirilgan muqobilni saqlaydi. Yakuniy bog'lashlar DEC-010'ga tegishli.

## 8. Mock provayderlar va testlash

- Har bir port **deterministik mock adapter** bilan keladi. Misollar: qat'iy tuzilgan chiqishlar va tool chaqiruvlari bilan skriptlangan chat model, qat'iy vektorli embedding'lar, ma'lum vaqt belgilari va spikerlari bor test transkriptlari, TTS uchun jim yoki ohangli audio.
- Mock'lar xatolarni simulyatsiya qila oladi: timeout'lar, rate limit'lar, noto'g'ri formatdagi chiqish, rad etishlar va qisman oqimlar. Bu zaxira, circuit-breaker va byudjet mantiqini test qilishga imkon beradi (`NFR-REL-002`, `NFR-COST-001`).
- **Shartnoma testlari** bir xil tekshiruvlarni CI'da mock'larga qarshi, haqiqiy adapterlarga qarshi esa faqat alohida qabul sinovlarida ishga tushiradi (`NFR-TEST-002`).
- Test konfiguratsiyasi har bir imkoniyatni mock'larga bog'laydi va chiquvchi tarmoq kirishini o'chiradi, shunda testlar tasodifan pullik provayderni chaqira olmaydi (`NFR-TEST-001`).

## 9. Kuzatuvchanlik va ochiq qarorlar

| Soha | Havolalar |
| --- | --- |
| Provayder chegaralari va almashtirilishi | `NFR-INT-002`, `NFR-MAINT-001`, `NFR-PORT-002` |
| Maxfiylik | `NFR-PRIV-002`, `NFR-PRIV-003`, `NFR-PRIV-004`, `NFR-SEC-004`, `FR-SPK-002` |
| Ishonchlilik, xarajat va kuzatiluvchanlik | `NFR-REL-002`, `NFR-REL-003`, `NFR-COST-001`, `NFR-OBS-002`, `NFR-CONS-001` |
| Kechikish va ajratish | `NFR-PERF-002`, `NFR-PERF-004`, `NFR-SCALE-002`, `NFR-AIQ-009` |
| Testlash | `NFR-TEST-001`, `NFR-TEST-002` |

Ochiq qarorlar:

- **DEC-005:** provayder ma'lumot shartlarini tasdiqlash, workspace faqat-lokal rejimi va oshkor qilish jurnalini saqlash muddati.
- **DEC-010:** har bir imkoniyat uchun provayder va model bog'lashlari, qo'llab-quvvatlanadigan tillar va zaxira zanjirlari.
- **DEC-011:** apparat va GPU mavjudligi, timeout, qayta urinish va byudjet qiymatlari hamda inference nusxalari soni.
- **DEC-013:** haqiqiy provayder kalitlari va qabul muhiti.
