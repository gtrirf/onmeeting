# OnMeeting uchun RAG va qidiruv

> **Doiradagi o'zgarish (2026-11-27).** Loyiha doirasi qayta jamlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Manbali **matnli** javoblar bilan uchrashuvlararo va hujjatlar bo'yicha RAG P0 bo'lib qoladi. Joriy vazifa hisobotlari (§ 9) va umumiy ovozli auditoriyalar olib tashlangan yoki Phase B'ga o'tkazilgan, ovozli javob yo'li esa keyinga qoldirilgan (DEC-016). Quyidagi topilmalar tadqiqot tarixi sifatida saqlangan.
>
> **Amalga oshirish (2026-12-01).** Quyidagi tadqiqot tarixiy yozuv sifatida saqlangan. Amalda tanlangan va qilingan narsalar:
> - Embedding — `zehn-embed` (1024 o'lcham), reranking — `zehn-rerank` ([ADR-0012](../adr/0012-company-ai-server-provider.md)).
> - Bo'laklar ~1200 belgi, 150 belgi ustma-ust. Transkript bo'laklari speaker va vaqtni saqlaydi.
> - pgvector HNSW (cosine) indeksidan 30 ta nomzod olinadi, rerank'dan keyin eng yaxshi 5 tasi (0,3 baldan yuqori) qoladi.
> - Kalit so'z (BM25/full-text) qidiruvi va metama'lumot filtrlari keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)).
> - Kontekstga bugungi sana va oxirgi 20 ta meeting (sana va xulosa bilan) qo'shiladi, shunda vaqtga oid savollarga javob beriladi.

05-texnik tadqiqot vazifasi · Adabiyot va hujjatlarni ko'rib chiqish

Ommaviy texnik manbalar **2026-11-26** da ochilgan. Quyidagi arxitektura, model nomzodlari, korpus hajmi va sozlash parametrlari — takliflar. Hech qanday provayder tanlanmagan yoki chaqirilmagan, benchmark o'tkazilmagan.

## 1. RAG nima qiladi

Jamoa a'zosi so'raydi: "Atlas loyihasi nega ishga tushirishni surdi?" OnMeeting u kira oladigan uchrashuvlar va hujjatlarni qidiradi, tegishli muhokama va qaror memosini topadi va bu parchalarni til modeliga beradi. Keyin model sababini tushuntirib, 12:43 dagi transkript va memo bo'limiga havola berishi mumkin. Bu **retrieval-augmented generation (RAG)** — qidiruv bilan kuchaytirilgan yaratish. Qidiruv nomzod dalillarni topadi. Yaratish ulardan javob tuzish uchun foydalanadi. Kirish tekshiruvlari, manbani aniqlash va dalilni tekshirish uchun ilova mas'ul. [Lewis va boshq., RAG](https://arxiv.org/abs/2005.11401).

| Yondashuv | Faktlar qayerdan keladi | OnMeeting'da eng yaxshi foydalanish |
| --- | --- | --- |
| To'g'ridan-to'g'ri prompt | Foydalanuvchi bergan kontent va model parametrlari | Kontekstda allaqachon bor qisqa ruxsat berilgan parchani umumlashtirish. Oxirgi uchrashuvlarni promptga qo'lda qo'yish qimmat va dolzarb saqlash qiyin bo'ladi. |
| RAG | So'rov vaqtida tanlanib, kontekst sifatida berilgan manbalar | Tekshirsa bo'ladigan havolalar bilan ko'p o'zgarib turadigan uchrashuvlar va hujjatlar bo'yicha javob berish. |
| Fine-tuning | O'qitish misollari model parametrlarini yangilaydi | Formatlash kabi takrorlanadigan xatti-harakatni yaxshilash. Kirish huquqlarini yangilash yoki uchrashuvni model o'qitish orqali tuzatish o'z vaqtidagi o'zgarishlar va kuzatsa bo'ladigan dalillarga yomon mos keladi. |

RAG yangi, manbasi aniq manbalarga kirishni yaxshilashi va prompt hajmini kamaytirishi mumkin. Tahlil yoki qidiruv xato bersa, u baribir faktlarni o'tkazib yuboradi. Eskirgan indekslar, yomon vaqt belgilari va ishonarli, lekin asossiz matn manbali javobni chalg'ituvchi qilishi mumkin. Havola o'z da'vosini haqiqatan qo'llab-quvvatlashi kerak. Joriy vazifa holati alohida tuzilgan o'qishni talab qiladi.

## 2. Hujjatlar va transkriptlarni qabul qilish

Variantlar jadvali bor Atlas qaror memosini olaylik. Tahlilchi (parser) jadvalni qaysi sarlavha kiritishini va qaysi kataklar birga ekanini saqlashi kerak. Variant nomisiz faqat "rad etildi" so'zi bor chunk — zaif dalil.

| Kirish | Nomzod tahlil xatti-harakati | Havola nuqtasi (anchor) |
| --- | --- | --- |
| PDF | Sahifa matnini ajratib olish va o'qish tartibi, takrorlanadigan sarlavhalar, ustunlar va jadvallarni tekshirish. Skanerlangan sahifalar va OCR noaniqligini belgilash. OCR — alohida ko'rib chiqilgan yo'l. Faqat matn ajratib olish faqat rasmga joylangan matnni o'qiy olmaydi. | Versiya, jismoniy sahifa indeksi va mavjud bo'lsa foydalanuvchiga ko'rinadigan sahifa yorlig'i, ishonchli bo'lsa parcha yoki koordinatalar. |
| DOCX | Tuzilgan paragraflar, sarlavhalar, ro'yxatlar va jadvallarni o'qish. Mazmunli qator va ustun bog'lanishlarini saqlash. Izohlar, kuzatilgan o'zgarishlar va joylangan obyektlar bilan ishlashni belgilash. | Versiya, sarlavha yo'li va paragraf yoki jadval joylashuvi. Sahifa raqamlari chizishga bog'liq bo'lishi mumkin. |
| TXT | Hujjatlashtirilgan kodlash siyosati bo'yicha dekodlash, qator oxirlarini normallashtirish va asl qator yoki belgi oraliqlariga moslashtirishni saqlash. Dekodlab bo'lmaydigan matnni belgilash. | Versiya va asl qator oralig'i. |
| Markdown | Sarlavhalar, ro'yxatlar, iqtiboslar, qo'llab-quvvatlansa jadvallar va kod bloklarini tahlil qilish. Ierarxiya va so'zma-so'z kodni saqlash. Tahlil jarayonida havolalarni olib kelish yoki joylangan kontentni bajarishdan qochish. | Versiya, sarlavha yo'li va asl qator oralig'i. |
| Transkript | Uchrashuv, spiker va trek kelib chiqishi bilan tartiblangan vaqt belgili navbatlardan foydalanish. Ustma-ust qismlar, bo'shliqlar va transkript versiyasini saqlash. Shaxs noaniq bo'lsa anonim nomlarni saqlash. | Yozuv va transkript versiyasi, segment ID'lari, ijro oralig'i va ko'rib chiqilgan spiker nomi. |

[pypdf matn ajratib olish](https://pypdf.readthedocs.io/en/stable/user/extract-text.html), [Apache POI matn ajratib olish](https://poi.apache.org/text-extraction.html), [CommonMark spetsifikatsiyasi](https://spec.commonmark.org/), [audio asoslari](01-audio-fundamentals.md), [spikerlarni ajratish](03-speaker-diarization.md).

Qidiruv nusxasida Unicode, bo'sh joylar va qator uzilishlarini normallashtiring. Ismlar, o'zbekcha apostroflar va kirill matni, loyiha ID'lari, raqamlar va aniqlasa bo'ladigan manba moslashtirishini saqlang. Tahlilchi chiqishini ishonchsiz deb qarang. Asl fayllarni mustaqil saqlang, chegaralangan resurs sarfini qo'llang va tahlilchi hamda OCR versiyalarini yozing. Har bir chunk uchun manba ID'si, versiya, joylashuv ko'rsatkichi, workspace va resurs doirasi, sana, ma'lum bo'lsa til, tur va loyiha yoki tegni saqlang. Transkript chunk'larga spiker havolalari va tartiblangan ijro oraliqlari ham kerak.

Oddiy asos sifatida qat'iy token oynalarini, hujjatlar uchun bo'lim va paragraf bo'yicha guruhlashni va transkriptlar uchun spiker navbatini hisobga oladigan guruhlashni solishtiring. "Ha, jumada chiqaramiz" kabi qisqa javobga ko'pincha oldingi savol kerak. Yaqin navbatlarni ularning alohida spiker nomlari va vaqtli oraliqlari bilan kiriting. Imkon bo'lsa uzun navbatlarni gap chegaralarida cheklang. O'rtacha ustma-ust kesim chokdagi kontekstni himoya qilishi mumkin, lekin takrorlar joyni oshiradi va reytingda ustunlik qilishi mumkin. Kontekst tanlashdan oldin qo'shni natijalardagi takrorlarni olib tashlang va savol tasdiqlashni talab qilsa mustaqil oraliqlarni talab qiling. Hech qanday token uzunligi yoki ustma-ust kesim maqsadi tasdiqlanmagan.

```mermaid
flowchart LR
    Input["Ruxsat berilgan hujjat yoki transkript versiyasi"] --> Parse["Aslini saqlash va manba nuqtalari bilan matnni ajratib olish"]
    Parse --> Validate{"Ajratib olish to'g'ri va resursga bog'langanmi?"}
    Validate -->|Yo'q| Error["Qabul qilish xatosi yoki ko'rib chiqish zaruratini ko'rsatish"]
    Validate -->|Ha| Chunk["Versiya va doira metama'lumotlari bilan chunk'lar qurish"]
    Chunk --> Index["Leksik va vektor yozuvlarini yaratish"]
    Index --> Check["Manifestni tekshirish va tayyor versiyani faollashtirish"]
    Check --> Retire["Eskirgan qidiriladigan yozuvlarni chiqarish"]
```

## 3. Embedding'lar va ko'p tilli qidiruv

Embedding so'rov yoki parchani vektorga aylantiradi. "Ishga tushirish nega kechiktirildi?" umumiy so'zlari kam bo'lsa ham "Reliz xavfsizlik testlari tugaguncha surildi" ga yaqin bo'lishi mumkin. Kosinus o'xshashlik — skalyar ko'paytma / vektor uzunliklari ko'paytmasi. U burchakni o'lchaydi, yuqoriroq ballar ko'proq bir yo'nalishdagi vektorlarni bildiradi. Birlik uzunlikka normallashtirilgan vektorlarning skalyar ko'paytmasi ularning kosinus o'xshashligiga teng. Masalan, normallashtirilgan `(1, 0)` so'rov vektorining `(0.8, 0.6)` bilan kosinus o'xshashligi 0,8. Bu 80% tegishlilik ehtimolini bildirmaydi.

Mos so'rov va hujjat enkoderlari, versiyalar, prefikslar, metrikalar va oldindan qayta ishlashdan foydalaning. Faqat bir xil o'lcham vektorlarni mos qilmaydi. O'zbek, rus va ingliz tillarini, jumladan turli tillardagi so'rovlar va parchalarni, aralash yozuvli ismlarni, qo'shimchali shakllarni va ASR xatolarini baholang. BGE-M3 va multilingual E5-base — solishtirish uchun lokal nomzodlar. BGE-M3 kartasi zich (dense), siyrak (sparse) va ko'p vektorli rejimlarni hujjatlashtiradi. E5-base model kartasi so'rov va parcha prefikslarini va 512 tokenlik kesish chegarasini belgilaydi. Faqat tegishli rejimni benchmark qiling, aniq artefakt shartlarini tekshiring va hosted embedding'larni ko'rib chiqsangiz sifat, kirish chegaralari, o'lchamlar, CPU yoki GPU sarfi, o'tkazuvchanlik va tashqi oshkor qilishni solishtiring. Ko'p tilli hujjatlar o'zbek tilida qabul qilinadigan qidiruv sifatini isbotlamaydi. [BGE-M3 maqolasi](https://arxiv.org/abs/2402.03216), [BGE-M3 model kartasi](https://huggingface.co/BAAI/bge-m3), [multilingual E5-base model kartasi](https://huggingface.co/intfloat/multilingual-e5-base).

## 4. Leksik, semantik va gibrid qidiruv

| Usul | Atlas misoli va trade-off |
| --- | --- |
| Kalit so'z va tuzilgan aniq moslik | `ATLAS-431`, ismlar va iqtibos qilingan iboralar uchun yaxshi. Tokenizatsiya bo'lib yuborishi mumkin bo'lgan identifikatorlar uchun aniq maydonlardan foydalaning. Leksik qidiruv qayta ifodalashlarni o'tkazib yuborishi mumkin. |
| BM25 | So'rov atamalarini kamyoblik, to'yinadigan atama chastotasi va hujjat uzunligi normallashtirishi bilan baholaydi. Mavjud bo'lsa foydali leksik asos. |
| PostgreSQL full-text qidiruv | `tsvector` va `tsquery`'ni matn qidiruv konfiguratsiyasi va `ts_rank` yoki `ts_rank_cd` kabi reytinglar bilan ishlatadi. Bu ichki reytinglar BM25'dan farq qiladi. GIN — indeks varianti. Har bir til uchun tokenizatsiya va o'zak ajratishni sinang, mos konfiguratsiya bo'lmasa asos sifatida simple konfiguratsiya. |
| Semantik qidiruv | Embedding'larni solishtiradi, boshqacha ifodalarni ushlaydi, lekin ba'zan identifikatorlar, inkor yoki oxirgi versiyani o'tkazib yuboradi. Sifat asosi sifatida aniq eng yaqin qo'shni qidiruvidan foydalaning va hajm o'sishi bilan taxminiy qidiruvni benchmark qiling. |
| Gibrid qidiruv | Ruxsat berilgan doirada leksik va vektor nomzodlarini olish, keyin birlashtirish va qayta tartiblash. Tarmoqlar turli foydali dalillarni chiqarishi mumkin. |

[Robertson va Zaragoza, BM25](https://doi.org/10.1561/1500000019), [PostgreSQL matn qidiruv boshqaruvi](https://www.postgresql.org/docs/current/textsearch-controls.html), [pgvector qidiruv va gibrid misollar](https://github.com/pgvector/pgvector).

**Reciprocal Rank Fusion (RRF).** Leksik va vektor tizimlarining ballari ko'pincha turli shkalada. RRF parcha paydo bo'lgan reytinglar bo'ylab `1 / (c + o'rin)` ni yig'adi. Misol uchun, `c = 60` bilan bir ro'yxatda birinchi va boshqasida uchinchi o'rindagi parcha `1/61 + 1/63 ≈ 0,03227` ball oladi. Faqat bir marta birinchi o'rinda bo'lgan parcha taxminan 0,01639 ball oladi. Konstanta va tarmoq chuqurliklari reytingga ta'sir qiladi va sozlanadigan bo'lib qoladi. Workspace va resurs cheklovlarini ikkala tarmoqqa qo'llang. Sana oralig'i, spiker, uchrashuv tegi yoki loyiha va manba turi bo'yicha ixtiyoriy filtrlarni nomzod tanlashdan oldin qo'llang, shunda har bir reyting bir xil savol doirasiga javob beradi. [Cormack va boshq., RRF](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf).

## 5. Qayta tartiblash (reranking) va kontekst qurish

**Bi-encoder** so'rov va parchani alohida embedding qiladi, shuning uchun parchalarni oldindan embedding qilish mumkin. **Cross-encoder** so'rov va parchani birga o'qiydi va tegishlilik balini qaytaradi. Bu "ishga tushirish tasdiqlandi" va "ishga tushirish tasdig'i surildi" kabi nozik farqlar uchun tartibni yaxshilashi mumkin, lekin har bir nomzod uchun ish talab qiladi. Reranker o'zining nomzodlar to'plamida yo'q dalilni tiklay olmaydi. [Nogueira va Cho, BERT bilan parchalarni qayta tartiblash](https://arxiv.org/abs/1901.04085).

Tarmoq chuqurliklari va birlashtirish kesimini o'lchangan recall bilan tanlang. Noyob ruxsat berilgan chunk'larning chegaralangan birlashmasini qayta tartiblang. Kontekst byudjetini eng tegishli, takrorlanmaydigan parchalardan quring, atrofdagi gaplarni faqat ularning kirish va versiyasini tekshirgandan keyin qo'shing. Har bir oraliq uchun barqaror havola tutqichini saqlang va solishtirish savollari uchun manbalar xilma-xilligini saqlang. Ko'proq nomzodlar recall'ni yaxshilashi, lekin reranker hisoblash va tarmoq kechikishini oshirishi mumkin. Ko'proq kontekst yaratish tokenlarini oshiradi va modelni chalg'itishi mumkin. Qidiruv kechikishi va ovozli navbatga ta'sirini o'lchang. Hosted reranker'dan foydalanishdan oldin u ruxsat berilgan parchalarni olishi mumkinmi, ko'rib chiqing.

## 6. Uch hafta uchun saqlash va qidiruv nomzodlari

| Nomzod | Filtrlash va indekslar | Ishlatish, resurslar va kengaytirish | Litsenziya va taklif qilingan moslik |
| --- | --- | --- | --- |
| PostgreSQL + pgvector | SQL predikatlari va join'lar ruxsatlarni asosiy metama'lumot yonida ifodalashi mumkin. PostgreSQL GIN leksik qidiruvni qo'llaydi. pgvector aniq skanerlash va HNSW yoki IVFFlat taxminiy indekslarni qo'llaydi. Filtrlash ANN skanerdan keyin bo'lsa, taxminiy filtrlash juda kam nomzod qaytarishi mumkin. Iterativ skanerlash, tanlab olingan indekslar yoki aniq filtrlangan qidiruvni benchmark qiling. | PostgreSQL tanlansa bitta ma'lumotlar bazasi va kengaytma. Zaxira nusxa, migratsiya va lokal Compose uchun kamroq xizmat. Vektor qurish va so'rovlari CPU, RAM va diskni tranzaksion ish bilan bo'lishadi. Indeks hajmi, qurish vaqti va so'rovlar to'qnashuvini kuzating. | PostgreSQL va pgvector uchun PostgreSQL License. Kichik, filtrlangan korpus va cheklangan integratsiya vaqti uchun birinchi nomzod. |
| Qdrant | Zich va siyrak vektorlar, HNSW indekslar, indekslangan payload filtrlari va gibrid so'rov imkoniyatlari. Filtr tezligi payload indekslari, tanlanuvchanlik va ish yukiga bog'liq. | Alohida xizmat va asosiy manba holati bilan sinxronlash. Saqlash konfiguratsiyasi va taqsimlangan kengaytirishni qo'llaydi. Indekslar va vektorlar uchun xotira, disk va qat'iy filtrlar ostidagi kechikishni o'lchang, zaxira nusxa va bekor qilishning tarqalishini rejalashtiring. | Apache-2.0 yadro. Maxsus vektor filtrlash yoki mustaqil kengaytirish yana bitta xizmatni oqlasa solishtiring. |
| Milvus | Skalyar predikatlar va filtrlangan vektor qidiruvi. Bir nechta vektor indeks turlari va hujjatlashtirilgan BM25 full-text qidiruvni qo'llaydi. Tanlangan reliz va joylashtirish rejimidagi funksiyalarni tasdiqlang. | Standalone Compose hujjatlari etcd va object storage'ni o'z ichiga oladi. Taqsimlangan joylashtirish muvofiqlashtirish va ishlatish doirasini qo'shadi. Komponentlar, indeks qurish va so'rov yuklamasi uchun CPU, RAM va saqlashni o'lchang. E'lon qilingan old shartlarni joylashtirishga xos deb qarang. | Apache-2.0 yadro. Kattaroq ish yuklari uchun foydali solishtirma variant. Uch haftalik yetkazishda ishlatiladigan komponentlar ko'proq. |

[PostgreSQL License](https://www.postgresql.org/about/licence/), [PostgreSQL row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html), [pgvector hujjatlari va litsenziyasi](https://github.com/pgvector/pgvector), [Qdrant indekslash](https://qdrant.tech/documentation/manage-data/indexing/), [Qdrant sig'imni rejalashtirish](https://qdrant.tech/documentation/operations/capacity-planning/), [Qdrant litsenziyasi](https://github.com/qdrant/qdrant), [Milvus filtrlangan qidiruv](https://milvus.io/docs/filtered-search.md), [Milvus full-text qidiruv](https://milvus.io/docs/full-text-search.md), [Milvus Compose joylashtirish](https://milvus.io/docs/install_standalone-docker-compose.md), [Milvus litsenziyasi](https://github.com/milvus-io/milvus).

**Baholash uchun tavsiya.** Kichik test faylida PostgreSQL full-text qidiruv va aniq pgvector qidiruvidan, RRF va chegaralangan reranker bilan boshlang. O'lchangan hajmda ANN solishtirishini qo'shing. Filtrlangan recall, kechikish yoki resurs ajratilishi talab qilsa, Qdrant'ga qayting. Milvus'ni faqat kengaytirish talablari uning qo'shimcha komponentlarini oqlasa baholang. Hech qanday minimal apparat, o'tkazuvchanlik yoki g'olib aniqlanmagan. 1 024 o'lchamli xom float32 vektor 4 096 bayt ishlatadi, shuning uchun 100 000 ta bunday vektorga qator, matn, metama'lumot yoki indeks qo'shimchasidan oldin taxminan 409,6 MB yuk kerak. Har bir nomzodni bir xil korpus va so'rov ish yuki ostida indekslangan hajm, xotira, qabul qilish vaqti va kechikish o'lchovlari bilan o'lchang.

## 7. So'rov vaqtidagi pipeline va havolalarni tekshirish

```mermaid
flowchart TD
    Q["Matnli yoki jonli ovozli savol"] --> Scope["Autentifikatsiya va joriy resurs hamda auditoriya doirasini aniqlash"]
    Scope --> Intent{"Qanday dalil kerak?"}
    Intent -->|Uchrashuv yoki hujjat| Search["Ruxsat berilgan filtrlangan leksik va vektor qidiruvini bajarish"]
    Search --> Rank["Nomzodlarni birlashtirish va tasdiqlangan parchalarni qayta tartiblash"]
    Intent -->|Joriy vazifa fakti| Task["Ruxsat berilgan tuzilgan vazifa manbasini o'qish"]
    Intent -->|Ikkalasi| Search
    Intent -->|Ikkalasi| Task
    Rank --> Context["Chegaralangan kontekst va kelib chiqishni yig'ish"]
    Task --> Context
    Context --> Draft["Ruxsat berilgan kontekstdan javob yaratish"]
    Draft --> Verify{"Da'volar asoslanganmi va havolalar hali ochiqmi?"}
    Verify -->|Ha| Deliver["Bosiladigan manbalar bilan manbali matn yoki nutqni yetkazish"]
    Verify -->|Yo'q| Qualify["Asossiz da'volarni olib tashlash, ziddiyatlarni ko'rsatish yoki noaniqlikni aytish"]
```

Ikkala yo'lni talab qiladigan savol uchun ikkalasidan tegishli natijalarni kuting va yo'q yoki eskirgan manbani aniq ko'rsating. Ovozli STT'ni kirish adapteri, sintez qilingan nutqni esa bosiladigan havolalar yonidagi chiqish sifatida qarang. Bo'lib qo'yishni qidiruvdan mustaqil saqlang, imkon bo'lsa eskirgan navbatlarni bekor qiling va umumiy audioni ijro qilishdan oldin chiqish ruxsatini qayta tekshiring. [Nutq tadqiqoti](02-stt-tts-vad.md), [WebSocket tadqiqoti](04-websocket-streaming.md).

Uchrashuv haqidagi javob ruxsat berilgan yozuv, transkript versiyasi, ko'rib chiqilgan spiker nomi va ijro oralig'iga havola qilishi kerak. Hujjat da'vosi formatga xos nuqta yordamida aniq versiya va parchaga bog'lanishi kerak. Vaqt belgisini o'ylab topmang yoki anonim nomdan shaxs haqida xulosa chiqarmang. Har bir muhim da'voni havola qilingan parchaga nisbatan tekshiring va parcha mavjudligi, manba ko'rsatkichi ochilishi va so'rovchi hali ham kirish huquqiga egaligini tekshiring. Model yaratgan havolalarga ishonish o'rniga barqaror kontekst tutqichlaridan haqiqiy manbalarga backend moslashtirishidan foydalaning. Manbani bosish kirishni qayta tekshirishi kerak. Tuzatilgan yoki almashtirilgan material uchun joriy ruxsat berilgan versiyadan foydalaning yoki ruxsat berilgan tarixiy versiyani aniq ko'rsating. Havola qilingan parcha o'zgarsa, ta'sirlangan topilmalarni qayta tekshiring yoki eskirgan deb belgilang. Allaqachon tasdiqlangan va yuborilgan amallarni saqlang. Vazifani o'zgartirish uchun alohida ruxsat berilgan va, talab qilinsa, tasdiqlangan amal kerak.

Dalil yo'q bo'lsa, nimani aniqlab bo'lmaganini ayting. Uchrashuvda juma taklif qilingan, keyingi memo esa dushanbani tasdiqlagan bo'lsa, ikkala manba va ularning sanalarini ko'rsating va taklifni qarordan ajrating. Dalilsiz ustunlik tartibini e'lon qilmang. Havola tekshiruvi ma'no jihatidan qo'llab-quvvatlashni va ko'rsatkich to'g'ri joyni ochishini tekshirishi kerak. Haqiqiy iqtibos mavjud bo'lsa ham da'voni qo'llab-quvvatlamasligi mumkin.

## 8. Ruxsat, maxfiylik va indeks hayot sikli

- **Qidiruvdan oldin doira.** Tizimga kirgan foydalanuvchi, workspace, resurs ruxsatlari va tegishli auditoriyani aniqlang. Bu cheklovlarni nomzodlarni qaytarishdan oldin leksik va vektor so'rovlariga, jumladan aniq qidiruv va ixtiyoriy filtrlarga qo'llang. Ilova hech qachon umumiy eng yaxshi ro'yxatni olib, keyin cheklangan natijalarni yashirishni modelga yoki UI'ga ishonmasligi kerak. ANN dvigateli ichki ravishda filtrni nomzod skanidan keyin qo'llashi mumkin, bu recall'ni kamaytirishi mumkin. Ruxsatsiz kontent ilova natijalari, qayta tartiblash, kontekst va javoblardan tashqarida qolishi kerak.
- **Oshkor qilishda qayta tekshirish.** Parchalarni to'ldirish, model kirishlarini qurish, natijalarga havola berish va manbalarni ochishdan oldin asosiy kirish va versiya holatidan foydalaning. Umumiy nutq uchun faqat barcha mo'ljallangan tinglovchilarga ruxsat berilgan kontentdan foydalaning va auditoriya o'zgarganda qayta tekshiring. Lokal SQL row-level security ko'rib chiqilsa, jadval egalari, imtiyozli rollar va xizmat identifikatorlari uchun siyosat qo'llanishini ko'rib chiqing, chunki ba'zilari siyosatlarni aylanib o'tishi mumkin. Vektor ombori filtri ilova ruxsat modelining o'rnini bosmaydi.
- **Tez bekor qilish va o'chirish.** Indeks yangilanishini kutmasdan asosiy holatda kirishni rad eting. Qidiriladigan yozuvlarni o'chiring yoki "tombstone" bilan belgilang va tasdiqlangan siyosatga ko'ra ta'sirlangan keshlar, kutilayotgan ishlar va saqlangan natijalarni bekor qiling. Doirani hisobga oladigan kesh kalitlaridan foydalaning va qayta foydalanishda joriy ruxsatni tekshiring. Indeks job'larini ruxsat berilgan manbalar bilan cheklang va faollashtirishda joriy holatni qayta tekshiring, shunda eskirgan worker bekor qilingan yoki o'chirilgan kontentni qayta e'lon qila olmaydi. Maxfiy parchalarni logga yozmasdan job'lar va tozalashni audit qiling.
- **Parchalarni ishonchsiz ma'lumot sifatida qarash.** Loyiha hujjati yoki transkriptda xatti-harakatni o'zgartirishga urinadigan ko'rsatmalar bo'lishi mumkin. Manbalarni chegaralang va ularni dalil deb belgilang. Tool ruxsat ro'yxatlari, kirishlar, foydalanuvchidan resursgacha tekshiruvlar va tasdiqni qo'llashni backend kodida saqlang. Hech qanday parcha ruxsat bera olmaydi, oshkor qilishga ruxsat bera olmaydi yoki side-effect bajara olmaydi. Ataylab joylangan zararli kontent va workspace'lararo to'g'ridan-to'g'ri hamda bilvosita sizib chiqish yo'llarini sinang. Tashqi embedding, reranking va model qayta ishlashni tasdiqlangan ma'lumotlar siyosatiga nisbatan tasdiqlang.

[Foydalanuvchi rollari](../requirements/02-user-roles.md), [PostgreSQL row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html), [Greshake va boshq., bilvosita prompt injection](https://arxiv.org/abs/2302.12173).

## 9. Joriy vazifalar va tarixiy dalillar

"Bugun Atlas‑431 uchun kim mas'ul?" — tuzilgan qidiruv. Tegishli bo'lsa asosiy vazifa omboriga ruxsat berilgan SQL'dan yoki tasdiqlangan Task API'dan foydalaning. Vazifani barqaror ID bo'yicha toping, workspace va resurs kirishini qo'llang va mavjud bo'lsa joriy holat, muddat, ijrochi va manba yangilanish ma'lumotlarini o'qing. Kechagi tiket embedding'i ijrochi yoki muddat o'zgargandan keyin ham yuqori o'rinda bo'lishi mumkin. Eng yaqin qo'shni o'xshashligi yoki oldingi uchrashuvdan jonli holat haqida xulosa chiqarmang.

"Atlas‑431 uchun kim mas'ul va u nega surildi?" uchun vazifa havolasini asosiy natijaga nisbatan tekshiring, tegishli ruxsat berilgan uchrashuv yoki hujjat dalillarini alohida oling va joriy maydonlar hamda tarixiy sababni alohida havolalar va vaqtlar bilan ayting. Yozuvlarni faqat ID'lar yoki boshqa tekshirilgan dalillar bog'lanishni qo'llab-quvvatlagan joyda bog'lang. Maxfiy shaxsiy vazifalarni jamoa hisobotlari va umumiy nutqdan chiqarib tashlang. Vazifa ma'lumoti mavjud bo'lmasa yoki eskirgani ma'lum bo'lsa, uning yangiligini tushuntiring va asossiz joriy da'volarni olib tashlang. Qidiruv vazifalarni yozmaydi yoki yubormaydi. [Funksional talablar](../requirements/03-functional-requirements.md), [foydalanuvchi rollari](../requirements/02-user-roles.md).

## 10. Qidiruvni baholash

Bir nechta workspace bo'ylab vaqt belgili uchrashuvlar va PDF, DOCX, TXT va Markdown versiyalaridan iborat rozilik olingan yoki sintetik korpus quring. O'zbek, rus va ingliz tilidagi so'rovlar, tillararo qayta ifodalashlar, aniq ID'lar, sana/spiker/loyiha/tur filtrlari, ko'p manbali savollar, ustma-ust chunk'lar, qarama-qarshi dalillar, javobsiz savollar, eskirgan holat va ataylab ruxsatsiz dalillar bilan kichik ajratilgan to'plamni kiriting. Har bir so'rov uchun foydalanuvchi va ruxsat berilgan tegishli parchalarni belgilang. Tekshiruvchilar dalilni javobdan alohida baholasin. Ajratilgan ishga tushirishlarni solishtirishdan oldin ma'lumotlar to'plami, belgilar, model versiyalari, normallashtirish va baholash qoidalarini muzlating.

| Metrika | Oddiy ta'rif |
| --- | --- |
| Recall@k | Birinchi k natijadagi tegishli parchalar / shu so'rov uchun barcha belgilangan tegishli parchalar. |
| Precision@k | Qat'iy chuqurlik qoidasi bo'yicha birinchi k natijadagi tegishli parchalar / k. |
| MRR | Har bir savol uchun birinchi tegishli natija o'rnining teskarisi o'rtachasi, e'lon qilingan kesimda yo'q bo'lsa nol. |
| nDCG@k | Darajali tegishlilikni pastroq o'rinlarda chegirib, k dagi ideal ballga bo'lish. Qoidalardan biri `2^tegishlilik − 1` foyda va `log2(o'rin + 1)` chegirmadan foydalanadi. Aniqlanmagan holatlar qanday ishlanishini ayting. |
| Havola to'g'riligi | Ochiq, aniq ko'rsatkichli va qo'llab-quvvatlovchi mazmunli havolalar / ko'rib chiqilgan havolalar. Yo'q havolalar sifatni oshirib ko'rsatmasligi uchun muhim da'volar qamrovini ham o'lchang. |
| Qidiruv kechikishi | So'rov qabul qilinganidan tayyor kontekstgacha o'lchang: filtr tekshiruvlari, embedding, qidiruv, birlashtirish va qayta tartiblash bilan. Komponent vaqtlari, boshidan oxirigacha p50 va p95 va xatolarni hisobot qiling. Yaratish va nutqni alohida o'lchang. |

Uchta belgilangan tegishli parchali va eng yaxshi uchtaligi `[tegishsiz, tegishli, tegishli]` bo'lgan bitta so'rov uchun Recall@3 va Precision@3 har biri 2/3, teskari o'rin esa 1/2. Ikkilik tegishlilik bilan DCG@3 = `1/log2(3) + 1/log2(4) ≈ 1,131`. Ideal DCG taxminan 2,131, bu nDCG@3 ≈ 0,531 beradi. Agar ikkinchi so'rovning birinchi tegishli natijasi 1-o'rinda bo'lsa, ikki so'rov bo'yicha MRR 0,75. To'rttadan uchta qo'llab-quvvatlovchi havola shu misolda 75% to'g'rilik beradi. Bular arifmetik misollar.

Bir xil doira va filtrlarda faqat-leksik, faqat-semantik, reranking'siz gibrid va reranking bilan gibridni solishtiring. Reranker solishtirishi uchun nomzodlar birlashmasini muzlating va teng kesimlar va kontekst byudjetlarida tartibni solishtiring. Dalil qayta tartiblashdan oldin o'tkazib yuborilganini aniqlash uchun nomzod recall'ini yakuniy recall'dan alohida kuzating. O'rtachalar, til bo'yicha kesimlar, namunalar soni va regressiyalarni hisobot qiling. Dalilsiz holatlarni maxraji nol bo'lgan recall'dan alohida baholang. 04-vazifadagi QT-09 ruxsat berilgan belgilangan parchalar bo'yicha o'rtacha **Recall@10 ≥ 85%** ni taklif qiladi. U tasdiqlanmagan va o'lchanmagan. [Asl topshiriq § 6](../requirements/original-task.md), [NFR sifat maqsadlari](../requirements/04-non-functional-requirements.md).

## 11. Xato, qayta ishlash va pasayish

| Xato yoki o'zgarish | Taklif qilingan javob |
| --- | --- |
| Tahlilchi hech narsa qaytarmaydi yoki o'qish tartibi noto'g'ri | Manba darajasidagi xato yoki qisman ajratib olishni yozish, asl mediani saqlash va ruxsat bilan qayta urinish yoki ko'rib chiqilgan OCR'ga ruxsat berish. |
| Qayta urinilgan yoki parallel indekslash | Tahlilchi, chunk'lash va model avlodi bilan barqaror manba versiyasi identifikatoridan foydalanish. Deterministik chunk identifikatorlarini upsert qilish. Faollashtirishdan oldin to'liq versiya manifestini tekshirish, ishdan chiqishlarni solishtirish va tashlab ketilgan avlodlarni tozalash. Alohida omborlar bilan taqsimlangan atomarlikni faraz qilmasdan, so'rov vaqtida faol holatni tekshirish. |
| Transkript tuzatilishi yoki spikerni qayta nomlash yoki birlashtirish | Yangi versiya uchun spiker filtrlari, ko'rsatiladigan nomlar va havolalarni yangilash. Indekslangan kontent yoki embedding'dagi nomlar o'zgarsa qayta embedding qilish va leksik hamda vektor metama'lumotlarini izchil yangilash. Ta'sirlangan AI topilmalarini qayta tekshirish yoki eskirgan deb belgilash. Tasdiqlangan amallarni saqlash. |
| Embedding modeli yoki oldindan qayta ishlash o'zgaradi | Alohida avlod qurish, so'rov va parchalarni izchil kodlash, sifat va kirish chegaralarini sinash, keyin o'quvchilarni ongli ravishda almashtirish. Mos kelmaydigan vektorlarni aralashtirmaslik. Eski avlodlarni siyosat bo'yicha o'chirish, orqaga qaytishdan oldin o'chirishlarni qayta qo'llash. |
| Embedding yoki vektor qidiruv ishlamayapti | Siyosat ruxsat bersa, xuddi shu ruxsat berilgan doiradan aniq belgilangan faqat-leksik natijalarni qaytarish. Majburiy gibrid workflow'ni qabul yo'li sifatida saqlash. |
| Reranker ishlamayapti | Qabul qilinsa, pasayish belgisi bilan ruxsat berilgan birlashtirilgan natijalarni qaytarish. Bosqich xatosini logga yozish va ta'sirini o'lchash. Zaxira asosiy reranking qabulini qondirmaydi. |
| Dalil eskirgan, o'chirilgan yoki kirib bo'lmaydigan | Uni chiqarib tashlash va har qanday hosila natijani qayta tekshirish. Yetarli dalil qolmasa, javob berishdan voz kechish yoki noaniqlikni aytish. Saqlash va provayder xatolarini foydalanuvchiga ko'rinadigan dalildan tashqarida saqlash. |

## 12. Kuzatuvchanlik va ochiq qarorlar

| Asl topshiriq sohasi | Mavjud talablar va tadqiqot uchun ahamiyati |
| --- | --- |
| § 2.4 · Transkriptlar va PDF, DOCX, TXT, Markdown | `FR-DOC-001`, `FR-DOC-002`, `FR-TRN-003`, `NFR-CONS-002`. Object storage'dagi asl nusxalar va versiyalangan parcha moslashtirishlarini saqlash. |
| § 2.4 · Gibrid qidiruv va filtrlar | `FR-RAG-001`, `FR-RAG-002`, `NFR-AIQ-007`. Gibrid qidiruv, reranking va sana, spiker, loyiha yoki teg hamda manba turi filtrlari majburiy bo'lib qoladi. |
| §§ 1, 2.4 · Havolalar va matnli hamda jonli ovozli Q&A | `FR-RAG-004`, `FR-AST-001`, `FR-AST-002`, `FR-AST-006`, `NFR-AIQ-008`, `NFR-AIQ-009`. Vaqt belgisi va parcha navigatsiyasi, noaniqlik va bo'lib qo'yishni saqlash. |
| §§ 5, 6 · Maxfiylik, ajratish va baholash | `FR-ACL-005`, `FR-RAG-003`, `NFR-SEC-002`, `NFR-SEC-006`, `NFR-PRIV-004`, `NFR-AIQ-001`, `NFR-TEST-001`. Pullik chaqiruvlarga bog'liq bo'lmagan avtomatik testlar bilan doirasi cheklangan qidiruv, bekor qilish va sifatni tekshirish. |
| OnMeeting vazifa hisoboti kengaytmasi | `FR-AST-004`, `FR-TSK-006`, `FR-REP-003`, `NFR-PRIV-005`, `NFR-AIQ-010`. Ruxsat berilgan tuzilgan o'qishdan foydalanish va umumiy auditoriya cheklovlarini qo'llash. |

Ochiq qarorlar: tahlilchi va OCR qamrovi, chunk va ustma-ust kesim siyosati, ko'rsatkich aniqligi va versiya xatti-harakati, embedding va reranker modelini tanlash, ko'p tilli matn bilan ishlash, ombor va indeks tanlovi, leksik konfiguratsiya va birlashtirish chuqurligi, kesh va o'chirish siyosati, tuzilgan vazifa manbasi hamda benchmark korpusi va qabul qoidalari. Manba va ruxsatlar hayot siklini DEC-004, DEC-005 va DEC-009 ostida, sifatni DEC-010 ostida va resurs chegaralarini DEC-011 ostida qayta ko'rib chiqing. PostgreSQL va pgvector'ni tasdiq va o'lchangan dalil kutilayotgan tadqiqot boshlang'ich nuqtasi sifatida qarang. [Asl topshiriq](../requirements/original-task.md), [MVP qarorlar reyestri](../requirements/06-mvp-and-stretch-goals.md).

## 13. Lug'at

| Atama | Ma'nosi |
| --- | --- |
| Chunk | Manbasiga havolalari bor, chegaralangan qidiriladigan parcha. |
| Embedding | O'xshashlik qidiruvi uchun ishlatiladigan vektor ko'rinish. |
| ANN | Taxminiy eng yaqin qo'shnilar — aniqlikni samaradorlikka almashtiradigan qidiruv strategiyasi. |
| Siyrak vektor (sparse) | Ko'p qiymatlari nol bo'lgan vektor, ko'pincha atamalarni ifodalash uchun foydali. |
| Payload yoki metama'lumot | Parcha yoki vektorga hamroh bo'lgan, doira, filtrlar va kelib chiqish uchun ishlatiladigan xususiyatlar. |
| RRF | Reytinglangan ro'yxatlar bo'ylab yuqori o'rinni rag'batlantiradigan reytinglarni birlashtirish usuli. |
| Reranker | Topilgan nomzodlarni qayta tartiblaydigan model yoki baholash bosqichi. |
| Kelib chiqish (provenance) | Dalil qayerdan kelganini tushuntirish uchun ishlatiladigan manba, versiya va ko'rsatkich. |
| Asoslash (grounding) | Javob da'volarini tekshirilgan dalillar bilan qo'llab-quvvatlash. |
| Indeks avlodi | Ma'lum manba va qayta ishlash versiyasiga bog'langan qidiriladigan ko'rinish. |

## 14. Texnik himoya savollari

| Savol | Qisqa javob |
| --- | --- |
| RAG nima? | So'rov vaqtida dalillarni topish, keyin shu dalillardan foydalanib javob yaratish. |
| Nega uchrashuvlar tarixi uchun RAG? | Uchrashuv ma'lumotlari o'zgaradi, foydalanuvchilarga esa manba dalilini ochadigan havolalar kerak. |
| Fine-tuning qanday farq qiladi? | U model parametrlarini o'zgartiradi. RAG manba ma'lumotini so'rov vaqtida tanlaydi. |
| Nega asl fayllarni saqlash kerak? | Asl nusxalar tahlil yoki model o'zgarishlaridan keyin audit, qayta ishlash va manba navigatsiyasini qo'llab-quvvatlaydi. |
| Skanerlangan PDF bilan qanday ishlash kerak? | Tasdiqlangan OCR yo'lidan foydalaning, sahifa nuqtalari va ajratib olish noaniqligini saqlang. |
| Transkript chunk'lashni nima spikerni hisobga oladigan qiladi? | U vaqtli spiker navbatlarini va ularni tushunish uchun yetarli qo'shni kontekstni saqlaydi. |
| Nega chunk ustma-ust kesimini cheklash kerak? | Ortiqcha ustma-ustlik takrorlar, saqlash joyi va reyting og'ishini qo'shadi. |
| Kosinus 0,8 80% tegishlilikni bildiradimi? | U vektor burchagini o'lchaydi. Bu tegishlilik ehtimoli emas. |
| Nega so'rov va manba tillarini alohida sinash kerak? | Ko'p tilli qamrov ishonchli tillararo yoki o'zbekcha qidiruvni kafolatlamaydi. |
| PostgreSQL matn reytingi BM25'mi? | Ichki PostgreSQL reytingi o'z funksiyalaridan foydalanadi. BM25 — alohida reyting usuli. |
| Nega leksik va semantik qidiruvni birlashtirish kerak? | Aniq ID'lar leksik moslikni afzal ko'radi, qayta ifodalashlar esa semantik qidiruvni. |
| RRF reytinglarni qanday birlashtiradi? | Xom ballarni solishtirmasdan, siljitilgan teskari o'rin hissalarini yig'adi. |
| Reranking yo'q parchani tiklay oladimi? | U faqat allaqachon topilgan nomzodlarni qayta tartiblay oladi. |
| Nega bi-encoder'dan keyin cross-encoder? | Birgalikda baholash narxni chegaralangan nomzodlar to'plami bilan cheklagan holda tartibni yaxshilashi mumkin. |
| Nega kontekst qurishdan oldin filtrlash kerak? | Cheklangan dalil hech qachon keyingi reyting, model konteksti yoki chiqishga yetmasligi kerak. |
| Havolani nima to'g'ri qiladi? | Ruxsat berilgan ko'rsatkich ochiladi va havola qilingan mazmun aniq da'voni qo'llab-quvvatlaydi. |
| Hujjatda tool ko'rsatmalari bo'lsa-chi? | Ularni ishonchsiz matn sifatida qarang va ruxsat hamda tasdiqni backend'da qo'llang. |
| Joriy vazifa holati qayerdan kelishi kerak? | Kelib chiqishi va yangiligi bilan ruxsat berilgan asosiy vazifa omboridan yoki API'dan. |
| Reranking'ni adolatli qanday sinash mumkin? | Bir xil nomzodlar, filtrlar, belgilar va kesimlar ustidagi tartiblarni solishtirish orqali. |
| Embedding yangilanganda nima bo'ladi? | Alohida mos indeks avlodini qurib tekshiring, keyin kirish tekshiruvlari ostida o'quvchilarni almashtiring. |
