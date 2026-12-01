# OnMeeting uchun audio asoslari

> **Doiradagi o'zgarish (2026-11-27).** Loyiha doirasi qayta jamlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Chrome extension olib tashlandi, LiveKit orqali yozib olish Phase B'ga o'tdi. Brauzer mikrofoni, yuklash va Attendee meeting boti faol yozib olish manbalari bo'lib qoladi. Quyidagi topilmalar tadqiqot tarixi sifatida saqlangan.
>
> **Amalga oshirish (2026-12-01).** Quyidagi tadqiqot tarixiy yozuv sifatida saqlangan. Amalda tanlangan va qilingan narsalar:
> - Audio ffmpeg bilan tayyorlanadi (`imageio-ffmpeg`, `services/audio.py`): mono, 16 kHz, 48 kbit/s MP3.
> - Uzun yozuv ~2 daqiqalik bo'laklarga jimlikdan bo'linadi (`silencedetect`, −35 dB, 0,4 s). Har bir bo'lakning ofseti vaqt belgilariga qo'shiladi.
> - Brauzer mikrofoni MediaRecorder bilan WebM/Opus yozadi. Ovoz chastotalari Web Audio `AnalyserNode` bilan real vaqtda chiziladi.
> - Bot faqat MP3 yozadi. Yuklangan videodan AI uchun faqat ovoz olinadi.

01-texnik tadqiqot vazifasi · Tadqiqot va nomzod dizayn

OnMeeting yozib olingan narsani saqlashi, modellarga mos audio berishi va har bir transkript segmenti hamda havolani foydalanuvchi ijro qiladigan mediaga qayta bog'lashi kerak. Yozib olish sifati, qayta ishlash formati va ijro formati — alohida dizayn tanlovlari. Bu hujjat model mosligi va sifat baholanguncha misol sifatida **16 kHz, ishorali (signed) 16-bitli mono PCM**'ni qayta ishlash formati sifatida ishlatadi.

## 1. Tovushdan raqamli namunalarga

Tovush — havo bosimining uzluksiz o'zgarishi. Mikrofon uni analog elektr signaliga aylantiradi. Analog-raqamli o'zgartirgich bu signaldan muntazam oraliqlarda namuna (sample) oladi va har bir amplitudani cheklangan qiymatlardan biriga kvantlaydi. Chiziqli PCM natijadagi amplituda kodlarini bir xil vaqt oraliqlarida saqlaydi. Namuna olish vaqt aniqligini boshqaradi. Kvantlash amplituda aniqligini boshqaradi va yaxlitlash xatosini kiritadi. Mikrofon joylashuvi, xona shovqini, analog kuchaytirish va oldingi qayta ishlash server konvertatsiyasidan oldinoq yozuvga ta'sir qilishi mumkin.

```mermaid
flowchart LR
    Sound["Tovush bosimi"] --> Mic["Mikrofon va analog signal"]
    Mic --> Filter["Anti-alias past chastota filtri"]
    Filter --> Sample["Muntazam vaqt oraliqlarida namuna olish"]
    Sample --> Quantize["Har bir amplitudani kvantlash"]
    Quantize --> PCM["Raqamli PCM namunalar"]
```

### Namuna olish chastotasi va Nyquist–Shannon tamoyili

Namuna olish chastotasi (sample rate) **har bir kanal uchun** soniyadagi namunalar sonini o'lchaydi. 48 kHz'da har bir kanalda soniyasiga 48 000 namuna qiymati bor. $B$ kenglik bilan cheklangan asosiy polosa signalini ideal tiklash uchun amalda $2B$ dan katta namuna olish chastotasi ishlatiladi. Namuna olish chastotasining yarmi — Nyquist chastotasi. Haqiqiy filtrlarga o'tish polosasi kerak, shuning uchun mo'ljallangan o'tkazish polosasi shu chegaradan pastda saqlanadi. 16 kHz to'lqin shaklining Nyquist chastotasi 8 kHz. Yetarli filtrlashsiz 16 kHz'da namuna olingan 10 kHz ohang 6 kHz'da paydo bo'lishi mumkin. Bu "buklanish" — aliasing, va uni namuna olingan to'lqin shaklidan ishonchli qaytarib bo'lmaydi. Chastotani oshirish (upsampling) oldinroq olib tashlangan chastotalarni tiklay olmaydi. [Shannon, *Communication in the Presence of Noise*, § II](https://fab.cba.mit.edu/classes/S62.12/docs/Shannon_noise.pdf), [FFmpeg resampler hujjatlari](https://ffmpeg.org/ffmpeg-resampler.html).

### Bit chuqurligi, namuna formatlari va baytlar

Ishorali $N$-bitli ikkiga to'ldiruvchi (two's-complement) PCM'da $-2^{N-1}$ dan $2^{N-1}-1$ gacha $2^N$ ta mumkin bo'lgan kod bor. Ishorali 16-bitli PCM'da −32 768 dan +32 767 gacha 65 536 ta kod bor. 32 768 ga bo'lish — bu kodlarni −1 dan +1 ga sal yetmagan qiymatgacha bo'lgan suzuvchi nuqtali qiymatlarga aylantirishning bir usuli. Butun sonli PCM — mumkin bo'lgan ko'rinishlardan biri. Dekoderlar va audio API'lar suzuvchi nuqtali buferlar, boshqa ishoralilik yoki kengroq saqlash so'zlaridan foydalanishi mumkin. Masalan, WAVE'dagi an'anaviy 8-bitli PCM ishorasiz. Haqiqiy bitlar va saqlash kengligi farq qilsa, hajm hisoblarida bir namunaga saqlangan baytlardan foydalaning. [Microsoft waveform audio ma'lumot turlari](https://learn.microsoft.com/en-us/windows/win32/multimedia/devices-and-data-types), [RTP L16 spetsifikatsiyasi](https://datatracker.ietf.org/doc/html/rfc3551#section-4.5.11).

| Ishorali 16-bitli qiymat | O'n oltilik so'z | Little-endian baytlar | Big-endian baytlar |
| ---: | --- | --- | --- |
| 0 | `0000` | `00 00` | `00 00` |
| 1 | `0001` | `01 00` | `00 01` |
| −2 | `FFFE` | `FE FF` | `FF FE` |
| −32 768 | `8000` | `00 80` | `80 00` |
| +32 767 | `7FFF` | `FF 7F` | `7F FF` |

Namuna kadri (sample frame) bir vaqt lahzasidagi har bir kanaldan bittadan namuna qiymatini o'z ichiga oladi. Zich (packed) stereo odatda qiymatlarni `L0 R0 L1 R1` tarzida navbatlashtiradi. Planar audio har bir kanal uchun bitta bufer saqlaydi. Xom PCM baytlarida o'zini tavsiflaydigan sarlavha yo'q. Yuboruvchi va qabul qiluvchi chastota, namuna ko'rinishi, bayt tartibi, kanal tartibi va zichlash bo'yicha kelishishi kerak. FFmpeg'ning `s16le` — ishorali 16-bitli little-endian xom PCM. RTP L16 big-endian baytlardan foydalanadi, shuning uchun ikkalasi turli dekodlash qoidalarini talab qiladi. [FFmpeg formatlar hujjatlari](https://ffmpeg.org/ffmpeg-formats.html), [RTP L16 spetsifikatsiyasi](https://datatracker.ietf.org/doc/html/rfc3551#section-4.5.11).

## 2. Kanallar, treklar, kodeklar va konteynerlar

**Mono**'da bitta kanal, **stereo**'da ikkita bor, **ko'p kanalli** audio esa qo'shimcha pozitsiyalar yoki manbalarni o'z ichiga olishi mumkin. Media konteyner har biri o'z kanallari va vaqt belgilariga ega bir nechta mustaqil audio treklarni saqlashi mumkin. Bitta aralash trek ichidagi stereoda ko'p spikerlar bo'lishi mumkin. Agar yozib olish tizimi treklar egaligi va vaqtini barqaror ko'rsatsa, alohida ishtirokchi treklari kimga tegishlilikni va ustma-ust nutqni saqlashi mumkin. Ishtirokchi mikrofoniga ijro qilingan yoki u ulashgan audioda baribir boshqa ovozlar bo'lishi mumkin. Trek egaligini nutqdan taxmin qilingan spiker shaxsidan alohida tuting.

**Kodek** media qanday kodlanishi va dekodlanishini tavsiflaydi. **Konteyner** kodlangan oqimlar, vaqt belgilari va metama'lumotlarni tartibga soladi. WAV odatda siqilmagan PCM'ni o'raydi. MP4 AAC audio va videoni tashishi mumkin. WebM Opus audio va videoni tashishi mumkin, Ogg esa Opus'ni o'rashi mumkin. Fayl nomi yoki MIME e'loni — faqat ishora. Qayta ishlash natijalarini qabul qilishdan oldin haqiqiy oqimlarni tekshiring (probe) va dekodlashni tasdiqlang. Remuxing manzil qo'llab-quvvatlasa, tanlangan oqimlarni qayta kodlamasdan konteynerni o'zgartiradi. Transkodlash dekodlab, qayta kodlaydi, bu yo'qotishli kodeklarda avlod yo'qotishini qo'shishi mumkin. [FFmpeg oqim tanlash va streamcopy](https://ffmpeg.org/ffmpeg.html), [Ogg Opus mapping](https://www.rfc-editor.org/rfc/rfc7845.html).

| Ko'rinish | Dekodlash nima beradi | OnMeeting uchun trade-off |
| --- | --- | --- |
| Siqilmagan chiziqli PCM | Saqlangan namuna qiymatlari | Model kirishlari va test fayllari uchun oddiy. Saqlash va uzatish namuna chastotasi, kenglik, kanallar va davomiylikka chiziqli bog'liq o'sadi. |
| FLAC kabi yo'qotishsiz siqish | Kodlangan aynan o'sha PCM namunalar | Namunalarni saqlagan holda joyni kamaytirishi mumkin. Tejash kontentga bog'liq va qabul qiluvchi vositalar kodekni qo'llab-quvvatlashi kerak. |
| Opus, AAC yoki MP3 kabi yo'qotishli siqish | Kodlangan manba signalining taxminiy nusxasi | O'tkazish kengligi va joyni tejaydi. Past bitreytlar va takroriy transkodlash nutq belgilarini, ayniqsa shovqindagi yoki ustma-ust nutqni yomonlashtirishi mumkin. |

Yo'qotishli aslni PCM'ga dekodlash dekoder chiqishini saqlaydi. U asl kodlashdagi ma'lumot yo'qotishini qaytara olmaydi. OnMeeting haqiqatan olgan materialni, mavjud bo'lsa konteyner va treklar tuzilishi bilan saqlashi kerak. [Opus spetsifikatsiyasi](https://www.rfc-editor.org/rfc/rfc6716.html), [FLAC spetsifikatsiyasi](https://www.rfc-editor.org/rfc/rfc9639.html).

## 3. Bitreyt va hajm hisoblari

Zich PCM uchun soniyadagi bitlarni olish uchun namuna chastotasini bir namunaga saqlangan bitlar va kanallar soniga ko'paytiring. Soniyadagi baytlarni olish uchun sakkizga bo'ling, keyin davomiylikka ko'paytiring. Bular foydali yuk (payload) hajmlari. Fayl sarlavhalari, to'ldirish, transport qo'shimchasi va metama'lumotlar hisobga olinmaydi. Bu yerda kbit/s va MB o'nlik birliklar, MiB esa 1 048 576 bayt. Uch soat — 10 800 soniya.

| Holat | Hisob | Natija |
| --- | --- | --- |
| Nomzod nutq PCM | 16 000 × 16 × 1 | 256 000 bit/s yoki 32 000 B/s |
| Uch soatlik nomzod PCM | 32 000 × 10 800 | 345 600 000 B = 345,6 MB ≈ 329,59 MiB |
| Uch soatlik 48 kHz 16-bitli stereo PCM | 48 000 × 16 × 2 ÷ 8 × 10 800 | 2 073 600 000 B = 2 073,6 MB ≈ 1 977,54 MiB |
| 20 ms nomzod PCM | 16 000 × 0,020 × 2 | 320 namuna kadri = 640 B |
| 30 s nomzod PCM | 32 000 × 30 | 960 000 B = 0,96 MB |
| Taxminiy o'rtacha 64 kbit/s'dagi uch soatlik siqilgan audio | 64 000 ÷ 8 × 10 800 | Qo'shimchalarsiz taxminan 86,4 MB |
| Taxminiy o'rtacha 2 Mbit/s va 128 kbit/s'dagi uch soatlik video va audio | 2 128 000 ÷ 8 × 10 800 | Qo'shimchalarsiz taxminan 2 872,8 MB |

Bular arifmetik misollar. O'zgaruvchan bitreytli kodlash va uning konteyneri hajm bo'yicha farq qiladi. Dekodlangan xotira sarfi yuklash hajmidan ancha katta bo'lishi mumkin. Masalan, 48 kHz float32 mono dekod soniyasiga 48 kHz ishorali 16-bitli stereo bilan bir xil foydali yuk baytlarini ishlatadi. Oraliq buferlar, nusxalar va parallel job'lar eng yuqori xotira sarfiga qo'shiladi.

## 4. Oqim, qayta ishlash va konvertatsiya

| Birlik | Vazifasi | OnMeeting uchun ahamiyati |
| --- | --- | --- |
| PCM namuna kadri | Har bir kanaldan bir vaqtdagi bitta namuna | PCM indeksini o'tgan vaqtga aylantirishda har bir kanal uchun namuna kadrlarini sanang. |
| Kodek kadri yoki transport xabari | Kodlash yoki yetkazish uchun ishlatiladigan kichik birlik | Paket davomiyligi va yuboruvchi guruhlashi farq qilishi mumkin. Tartib, vaqt belgilari va uzilishlarni kuzating. Tiklasa bo'ladigan audioni saqlang va qayta ulanishdan keyin takroriy yetkazishni boshqaring. |
| Recorder blob | Hodisaga asoslangan kodlangan recorder chiqishi bo'lagi | Blob vaqti farq qilishi mumkin. Alohida bo'laklar konteyner sarlavhalari yoki oldingi bo'laklarga bog'liq bo'lishi va yolg'iz ijro bo'lmasligi mumkin. Blob sonini soat sifatida ishlatmang. |
| Qayta ishlash bo'lagi (chunk) | Batch dekodlash, transkripsiya yoki diarization uchun chegaralangan birlik | Chegaralarni imkon qadar model chegaralari va nutq pauzalari bo'yicha tanlang. Bo'lak ko'p transport xabarlarini qamrashi mumkin. Kontekst va ustma-ust kesim chegarani tanishni yaxshilaydi, lekin ishni ko'paytiradi va natijalarni solishtirishni talab qiladi. |

20 ms va 30 s misollari turli birliklarni ko'rsatadi. Ularning hech biri tasdiqlangan yozish oralig'i yoki qayta ishlash bo'lagi uzunligi emas. Jonli qisman natijalar uchun qisqa buferlar javob tezligini yaxshilashi, lekin xabarlar qo'shimchasini oshirishi mumkin. Uzunroq buferlar qo'shimchani kamaytiradi va kechikish qo'shishi mumkin. [W3C MediaStream Recording](https://www.w3.org/TR/mediastream-recording/), [Opus kadrlash](https://www.rfc-editor.org/rfc/rfc6716.html).

- **Qayta namuna olish (resampling)** yaxlitlash, filtrlash va moslashtirishni hisobga olgan holda davomiylikni saqlab, soniyadagi namuna kadrlari sonini o'zgartiradi. Chastotani pasaytirish anti-alias filtrlashni talab qiladi. O'zgarmagan baytlardagi chastota yorlig'ini o'zgartirish esa ijro tezligi va ohang balandligini o'zgartiradi.
- **Kanallarni aralashtirish (downmixing)** kanallarni birlashtiradi. Tushuntiruvchi stereo aralashma: `0.5 × L + 0.5 × R`. U o'tkazish kengligini kamaytirib, model kirishini soddalashtirishi mumkin, lekin qarama-qarshi fazali signallarni o'chirib yuborishi, alohida ovozni bosib ketishi yoki makon va navbat belgilarini yo'qotishi mumkin. Mustaqil mavjud treklarni saqlang va har bir trekni alohida qayta ishlashni aralashma bilan solishtiring, ayniqsa ustma-ust gapiradigan spikerlar uchun.
- **Kesilish (clipping)** cho'qqilar ruxsat etilgan signal oralig'idan oshib, to'yinganda yuz beradi. U mikrofon zanjirida, kuchaytirish yoki aralashtirishda yoki butun sonli namunalarga aylantirishda yuz berishi mumkin. Zaxira (headroom) qoldiring va cho'qqilarni o'lchang. Oldindan kesilgan audioning kuchini pasaytirish kesilgan tafsilotni qaytara olmaydi.
- **Normallashtirish** format standartlash yoki daraja sozlashni bildirishi mumkin. Cho'qqi bo'yicha normallashtirish eng katta namuna kattaligiga qarab masshtablaydi. Balandlik (loudness) bo'yicha normallashtirish idrok qilinadigan dastur darajasini nishonga oladi va haqiqiy cho'qqilarni hisobga olishi kerak. Segment-segment kuchaytirish o'zgarishlari yoki agressiv qayta ishlash fon shovqinini kuchaytirishi va spiker belgilarini o'zgartirishi mumkin. Har qanday daraja sozlashni o'zgarmagan dekodlangan kirish bilan solishtirib baholang.

[FFmpeg resampler hujjatlari](https://ffmpeg.org/ffmpeg-resampler.html), [FFmpeg audio filtrlari, jumladan pan va loudnorm](https://ffmpeg.org/ffmpeg-filters.html).

## 5. Vaqt chizig'ini tiklash va dalillar

Ijro qilinadigan manba vaqt chizig'ini transkriptlar, spiker navbatlari, waveform va iqtibos qilingan dalillar uchun koordinata tizimi sifatida qarang. Yuborilgan media vaqt belgilari va oqim boshlanish siljishlarini saqlang. Konteyner taqdimot vaqt belgilari (PTS) har bir oqimning vaqt asosida (time base) bo'ladi. Masalan, 1/48 000 soniyalik vaqt asosidagi PTS 240 000 shu oqim vaqt belgisi koordinatasida besh soniya. Agar tanlangan ijro vaqt chizig'i boshi xuddi shu vaqt asosidagi PTS 48 000 bo'lsa, uning ijro siljishi to'rt soniya. Bir nechta trekni moslashtirishdan oldin umumiy boshni tanlang va yozib qo'ying. Kodek kechikishi, kesish, to'ldirish, kech boshlangan treklar, bo'shliqlar va qayta ulanishdan keyin soatning o'zgarishi turli oraliqlar uchun turli moslashtirishlarni talab qilishi mumkin. [FFmpeg vaqt belgilari va oqimlar hujjatlari](https://ffmpeg.org/ffmpeg.html), [FFprobe paket va kadrlarni tekshirish](https://ffmpeg.org/ffprobe.html).

Uzluksiz, chastotasi to'g'ri qayta ishlash bo'lagi uchun `umumiy vaqt = bo'lak nolinchi namunasining moslashtirilgan manba vaqti + lokal vaqt`. Mavjud bo'lsa, butun sonli namuna kadri indekslari yoki ratsional vaqt asoslaridan foydalaning, yig'ilib boradigan yaxlitlashdan qochish uchun tizim chegaralarida konvertatsiya qiling. Masalan, agar 16 kHz bo'lak manba vaqti 58,000 s'da boshlansa, lokal namuna kadri indeksi 38 400 dagi so'z 58,000 + 38 400 ÷ 16 000 = **60,400 s**'da bo'ladi. Agar oldingi bo'lak xuddi shu so'zni umumiy 60,400 s'da ko'rsatsa, ustma-ust oraliqdagi ikki kuzatuvni solishtiring. Chegarani tanlash yoki takrorni olib tashlashdan oldin vaqt, matn va trek yoki spiker kontekstini solishtiring. Haqiqiy takrorlangan so'zlar va bir vaqtdagi spiker navbatlarini saqlang. Qo'shish formulasi faqat moslashtirilgan uzluksiz oraliq ichida ishlaydi. Agar jimlik olib tashlansa yoki bo'shliqlar to'ldirilsa, moslashtirishni saqlang va bo'shliqlarni aniq ko'rsating.

```mermaid
flowchart LR
    Source["Manba vaqt belgilari va trek siljishlari"] --> Map["Yozilgan oraliqlarni ijro vaqtiga moslashtirish"]
    Map --> A["Manba boshi bilan A bo'lak"]
    Map --> B["Ustma-ust kontekstli B bo'lak"]
    A --> Local["Har bir bo'lakka nisbatan model vaqt belgilari"]
    B --> Local
    Local --> Global["Manba ijro siljishlariga aylantirish"]
    Global --> Merge["Ustma-ust qismni solishtirish va haqiqiy bir vaqtdagi nutqni saqlash"]
    Merge --> Seek["Transkript o'tishlari va dalil havolalarini tekshirish"]
```

Treklarni moslashtirish va diarization turli muammolarni hal qiladi. Trek kech qo'shilishi yoki boshqalarga nisbatan siljishi mumkin. Spiker nomi bo'lak ichida lokal bo'lishi mumkin. Shaxslarni belgilash yoki spiker navbatlarini tikishdan oldin ikkalasini ko'rib chiqing. Boshida, segment chegaralari bo'ylab, uzilishlardan keyin va uzun yozuvlar oxiriga yaqin qo'lda belgilangan nuqtalardan foydalaning. Absolyut xatolarni solishtiring va muvaffaqiyatsiz yoki yo'q moslashtirishni ochiq ayting. 04-vazifadagi uch soatlik test fayli va p95 moslashtirish xato chegarasi taklif qilingan baholash maqsadlari bo'lib qoladi.

## 6. Beshta yozib olish usuliga qo'llash

| Yozib olish usuli | Saqlanadigan asl media | Qayta ishlash va tekshiruv yo'nalishi |
| --- | --- | --- |
| Brauzer mikrofoni · `FR-CAP-001` | Brauzer yozib olish protokoli bo'yicha haqiqatan yozilgan va tiklasa bo'ladigan audio, hujjatlashtirilgan bo'shliqlar bilan. Yakunlangan asl yozuvni saqlang. | Mikrofon ruxsatini tekshiring, haqiqiy formatni kuzating, qisman va yakuniy matnni ajrating va takrorni olib tashlash bilan o'sha yozuvga qayta ulaning. Uzilish tiklasa bo'ladigan buferdagi audio yoki umuman yozilmagan oraliq qoldirishi mumkin. |
| Fayl yuklash · `FR-CAP-002` | Asl yuklangan MP3, WAV, M4A, OGG, MP4 yoki WEBM baytlari. | Tanlangan oqimlarni tekshiring. Video vaqt chizig'i va aslini saqlagan holda nutq uchun videodan audioni ajratib oling. Audio yo'q yoki qo'llab-quvvatlanmasa, buni nima qilish kerakligi aytilgan qayta ishlash natijasi sifatida qarang. |
| LiveKit orqali yozish · `FR-CAP-003` | Ruxsat berilgan yozuv chiqishi va tanlangan sozlama qo'llab-quvvatlasa, alohida ishtirokchi treklari. | Treklar mavjudligi, trek identifikatori va boshlanishlari hamda yozuv bo'shliqlarini tekshiring. Kompozit berilsa saqlang va tegishlicha har bir trek bo'yicha nutqni qayta ishlash yoki baholangan aralashmadan foydalaning. LiveKit trek egress'ni hujjatlashtiradi. Haqiqiy formatlar va imkoniyatlar proof of concept talab qiladi. |
| Tashqi meeting bot · `FR-CAP-004` | Ruxsat berilgan yozib olish so'rovi uchun yetkazilgan media, mavjud vaqt va trek metama'lumotlari bilan. | Provayder haqiqiyligi va so'rovga bog'liqligini tekshiring, keyin haqiqiy chiqishni ko'rib chiqing. Asosiy provayder Attendee bilan hujjatlashtirilgan chiqish — `start_timestamp_ms`'li aralash MP4 yoki MP3 yozuv. Alohida treklar va aniqroq vaqt tafsilotlari tekshirilmagan. Qo'llab-quvvatlanmaydigan holatdan hech qachon yozish muvaffaqiyati yoki ishtirokchi treklari haqida xulosa chiqarmang. |
| Chrome extension · `FR-CAP-005` | Qo'llab-quvvatlansa va o'rinli bo'lsa, alohida manbalar bilan ruxsat berilgan tab va mikrofon yozuvi. | Manba identifikatorini saqlang, tab va mikrofon vaqtini moslashtiring va popup yopilganda uzluksizlikni sinang. Ikkalasi ham karnaydan sizib o'tgan bir xil ovozni yozsa, aralashtirishdan oldin aks-sado va takroriy nutqni baholang. Chrome tab capture'ni hujjatlashtiradi. Mikrofon ruxsati va haqiqiy extension hayot sikli mustaqil tekshiruvni talab qiladi. |

[W3C MediaStream Recording](https://www.w3.org/TR/mediastream-recording/), [Chrome tabCapture hujjatlari](https://developer.chrome.com/docs/extensions/reference/api/tabCapture), [LiveKit track egress](https://docs.livekit.io/transport/media/ingress-egress/egress/track/).

## 7. Konseptual pipeline va katta media cheklovlari

```mermaid
flowchart TD
    Capture["Ruxsat berilgan yozib olish yoki yuklash"] --> Ingest["Umumiy qabul qilish va media tekshiruvi"]
    Ingest --> Original["Asl baytlar, treklar va mavjud manba vaqtini saqlash"]
    Original --> Play["Ruxsatli ijro yoki bog'langan ijro hosilasi"]
    Ingest --> Observe["Haqiqiy format, oqimlar va vaqtni tekshirish"]
    Observe --> Derive["Har bir nutq modeli uchun audioni tanlash, dekodlash va aylantirish"]
    Derive --> Chunk["Manba siljishlari bilan chegaralangan bo'laklarni oqim bilan uzatish yoki qayta ishlash"]
    Chunk --> Speech["Matnga aylantirish va spikerlarni belgilash"]
    Speech --> Align["Manba vaqt chizig'iga moslashtirish va ustma-ust qismlarni solishtirish"]
    Align --> Review["Sinxron transkript va dalillarni ko'rib chiqish"]
    Play --> Review
```

Bu tadqiqot taklifi. Yozib olishdan oldin ruxsat va tegishli rozilikni tekshiring, qabul qilingan asl nusxalarni aylantirilgan fayllardan mustaqil saqlang va hosilani tekshirish yoki qayta yaratish uchun yetarli manba ma'lumotini saqlang. Brauzer mosligi uchun ruxsat berilgan ijro hosilasi o'rinli bo'lishi mumkin. Uning vaqt chizig'i baribir sinalgan moslashtirishni talab qiladi. Model kirishlari vazifaga qarab farq qilishi mumkin. Oqimli STT, batch transkripsiya, diarization va spikerni moslashtirish har biri turli namuna chastotalari, kodeklar, kanal tuzilishlari yoki buferlarni qabul qilishi mumkin. 16 kHz ishorali 16-bitli mono'ni ko'rib chiqilgan test fayllarida qo'llab-quvvatlanadigan muqobillar bilan solishtiring va mavjud bo'lsa, har bir trek bo'yicha yoki yuqoriroq aniqlikdagi mediani saqlang.

Ko'p soatlik yozuvlar uchun har bir chegaradagi limitlarni solishtiring. Yuklash hajmi, dekodlangan davomiylik, treklar soni, model so'rov chegaralari, worker xotirasi, vaqtinchalik joy, ish vaqti va parallellik mustaqil bo'lishi mumkin. Format va tanlangan vositalar imkon bersa, bosqichma-bosqich oqim bilan uzating yoki vaqtinchalik faylga yozing. Ba'zi konteynerlar qidirsa bo'ladigan ma'lumot yoki fayl oxiridagi metama'lumotlarni talab qiladi, shuning uchun batch tekshiruvdan oldin chegaralangan vaqtinchalik joy va yakunlangan yuklashlarni rejalashtiring. Butun dekodlangan uchrashuvni xotiraga joylashtirmang. Asinxron job holati, chegaralangan parallellik va qayta urinishlar hamda idempotent qayta ishlashdan foydalaning. Vaqtinchalik fayllarni ko'rib chiqilgan siyosat bo'yicha tozalang. Butun yo'lni uzun audio va video test fayllari, jumladan buzilgan kirish va uzilgan ish bilan o'lchang. Asl nusxalar va hosila audioga kirishni cheklang, chunki ikkalasida ham maxfiy nutq bo'lishi mumkin.

## 8. FFprobe va FFmpeg misollari

**FFprobe** konteyner va oqim metama'lumotlari, paketlar yoki dekodlangan kadrlarni tekshiradi. Metama'lumot marshrutlash uchun foydali, lekin yo'q yoki noto'g'ri bo'lishi mumkin. Muvaffaqiyatli tekshiruv uzun fayl boshidan oxirigacha dekodlanishini isbotlamaydi. **FFmpeg** demux, dekodlash, oqimlarni aniq tanlash, filtrlash va qayta namuna olish, kodlash yoki remux qila oladi. Ko'p trekli kirishlar ongli ravishda boshqarilishi uchun oqimlarni aniq moslashtirishni afzal ko'ring. Quyidagi misollar ruxsat berilgan lokal test fayllarida ishlaydi va turli chiqish nomlaridan foydalanadi. Ular tushuntirish uchun va bu ish joyida ishga tushirilmagan. [FFprobe variantlari va JSON chiqishi](https://ffmpeg.org/ffprobe.html), [FFmpeg oqim tanlash va variantlar](https://ffmpeg.org/ffmpeg.html).

```bash
# Barcha oqimlarni tekshirish: vaqt asoslari, boshlanishlar, kodeklar va tuzilishlar.
ffprobe -v error -show_format -show_streams -of json input.mp4

# Chegaralangan oraliqda birinchi audio oqimining paket vaqt belgilarini tekshirish.
ffprobe -v error -select_streams a:0 -read_intervals "%+5" -show_packets -of json input.mp4

# Nomzod qayta ishlash formatida WAV hosilasini yaratish.
ffmpeg -nostdin -n -i input.mp4 -map 0:a:0 -vn -ac 1 -ar 16000 -c:a pcm_s16le speech.wav

# Sarlavhasiz PCM faqat qabul qiluvchi formatni allaqachon bilsa yaratiladi.
ffmpeg -nostdin -n -i input.mp4 -map 0:a:0 -vn -ac 1 -ar 16000 -c:a pcm_s16le -f s16le speech.pcm
```

`0:a:0` birinchi kirishdan birinchi audio oqimni tanlaydi. U ma'lum bir kanalni tanlamaydi yoki ishtirokchini aniqlamaydi. Agar kirishda bunday oqim bo'lmasa, bu xatoni aniq yo'naltiring. Alohida treklar uchun har bir tanlangan oqimni ongli ravishda tekshiring va moslashtiring. Yangi WAV yoki xom oqimning o'zi har bir asl oraliqning ijro siljishini saqlamaydi. Hosila vaqt belgilarini havola sifatida ishlatishdan oldin moslashtirishni job ma'lumotlari bilan birga saqlang. Tekshiruv oraliqlari qidirishni o'z ichiga olishi va aynan so'ralgan joydan boshlanmasligi mumkin. [FFprobe oraliq variantlari](https://ffmpeg.org/ffprobe.html), [FFmpeg oqim ko'rsatkichlari](https://ffmpeg.org/ffmpeg.html).

## 9. Kuzatuvchanlik va tadqiqot qarorlari

| Mavzu | Tegishli talab ID'lari | Yig'iladigan dalillar |
| --- | --- | --- |
| Beshta yozib olish yo'li va umumiy qabul qilish | `FR-CAP-001` dan `FR-CAP-007` gacha, `NFR-REL-001`, `NFR-INT-001` | Format va hayot sikli matritsasi, yozilgan va yo'q audio hisobi, mock testlardan alohida provayder tekshiruvi |
| Media tayyorlash, asl butunlik va uzun job'lar | `FR-MED-001` dan `FR-MED-004` gacha, `NFR-PERF-004`, `NFR-DUR-001`, `NFR-COST-002` | Asl checksum'lar, eng yuqori xotira va vaqtinchalik joy, har bir so'rov chegaralari, qayta urinishlar |
| Nutq oqimi va spikerlarni qayta ishlash | `FR-STT-001` dan `FR-STT-003` gacha, `FR-SPK-001` dan `FR-SPK-003` gacha, `NFR-AIQ-002`, `NFR-AIQ-003` | Qisman natija kechikishi, nutq va diarization ballari, noma'lum spikerni rad etish, har bir trek va aralash natijalar |
| Moslashtirish, ko'rib chiqish va dalillar | `FR-TRN-001`, `FR-TRN-003`, `FR-INT-002`, `NFR-AIQ-004` | Namunaviy o'tish nuqtalari, ustma-ust va uzilish testlari, manbaga bog'langan dalillar |
| Maxfiylik va rozilik | `FR-ACL-001`, `FR-CAP-006`, `NFR-PRIV-001`, `NFR-PRIV-003`, `NFR-PRIV-004` | Tasdiqlangan yozib olish qoidalari, kirish tekshiruvlari, ruxsat berilgan tashqi qayta ishlash va saqlash qoidalari |

[Funksional talablar](../requirements/03-functional-requirements.md), [nofunksional talablar](../requirements/04-non-functional-requirements.md), [foydalanuvchi oqimlari va chekka holatlar](../requirements/05-user-flows-and-edge-cases.md), [MVP doirasi va qarorlar reyestri](../requirements/06-mvp-and-stretch-goals.md).

Ochiq qarorlar: har bir modelga xos qabul qilinadigan formatlar va chastota tanlovlari, brauzer va provayder formatlari, ishtirokchi treklari mavjudligi, aralashtirish va kuchaytirish siyosatlari, ustma-ust kesim va bo'lak uzunligi, jonli buferlash va qayta ulanish xatti-harakati, treklararo soat moslashtirish va resurs chegaralari. Rozilik, saqlash muddati, tashqi AI qayta ishlash qoidalari va tasdiqlangan baholash xato chegaralari hali ko'rib chiqishni talab qiladi. Audio pipeline'ni yakunlashdan oldin bu tanlovlarni rozilik olingan yoki sintetik korpusda tekshiring. Bu yerda hech qanday benchmark natijasi da'vo qilinmaydi.

## 10. Texnik himoya savollari

| Savol | Qisqa javob |
| --- | --- |
| Audio raqamlashtirilganda nima o'zgaradi? | Namuna olish vaqtni diskret qiladi, kvantlash esa amplitudalarni cheklangan kodlarga moslashtiradi. PCM natijadagi qiymatlarni saqlaydi. |
| Nega 48 kHz signalni 16 kHz'ga aylantirishdan oldin filtrlash kerak? | Anti-alias filtrlashsiz yangi foydalanish polosasidan yuqoridagi energiya 8 kHz'dan pastga buklanishi mumkin. |
| Ishorali 16-bitli PCM'da nechta kod bor? | 65 536 ta, −32 768 dan +32 767 gacha qiymatlar. |
| Bayt tartibi nimani o'zgartiradi? | Ko'p baytli namuna qiymatining baytlari qanday joylashishini o'zgartiradi. Ikkala tomon bir xil tartibni tushunishi kerak. |
| Stereo ikkita ishtirokchi trekiga tengmi? | Stereo — bitta oqim ichidagi ikki kanal. Ishtirokchi treklari — har biri bir nechta kanalni o'z ichiga olishi mumkin bo'lgan mustaqil oqimlar. |
| Opus va WebM o'rtasidagi farq nima? | Opus audioni kodlaydi. WebM kodlangan audio, video va vaqt metama'lumotlarini tashishi mumkin. |
| Yo'qotishli audioni yo'qotishsizga transkodlash tafsilotni tiklaydimi? | U dekodlangan taxminiy nusxani saqlaydi. Oldin tashlab yuborilgan ma'lumot qaytmaydi. |
| Uch soatlik nomzod PCM qancha joy oladi? | 345,6 MB foydali yuk, taxminan 329,59 MiB. |
| Nega oqim kadrini qayta ishlash bo'lagidan ajratish kerak? | Transport o'z vaqtida yetkazish uchun kichik birliklardan foydalanadi. Batch bo'laklar model ishini chegaralaydi va bir nechta transport birliklari bo'ylab kontekstni o'z ichiga oladi. |
| Treklar mono'ga aralashtirilganda nima yo'qoladi? | Mustaqil manba belgilari va makon ma'lumoti yo'qolishi mumkin. Ustma-ust ovozlar bir-birini bosishi yoki qisman o'chirishi mumkin. |
| Normallashtirish kesilishni tuzata oladimi? | U darajani pasaytirishi yoki oshirishi mumkin, lekin kesilishda yo'qolgan signal shaklini tiklay olmaydi. |
| Lokal model vaqt belgilari ijro vaqt belgilariga qanday aylanadi? | Hosila bo'lagining boshini manba vaqt chizig'iga moslashtiring, keyin har bir lokal vaqt belgisini shu moslashtirish orqali aylantiring. Uzilishlar va ustma-ust qismlarni aniq boshqaring. |
| Brauzer uchrashuvning bir qismini umuman yozmagan bo'lsa-chi? | Mavjud materialni saqlang, bo'shliqni ko'rsating va mavjud bo'lmagan audio uchun transkript yoki dalil yaratmang. |
| FFprobe nimani tekshira oladi? | U aniqlangan oqim va vaqt ma'lumotlarini ko'rsata oladi. O'qilishi va mosligini sinash uchun to'liq dekodlash yoki maqsadli tekshiruv kerak. |
| Nega ham asl nusxalarni, ham hosilalarni saqlash kerak? | Asl nusxalar ijro va qayta ishlash uchun yuborilgan sifat, vaqt belgilari va treklarni saqlaydi. Hosilalar aniq moslik va inference ehtiyojlariga xizmat qiladi. |
| 16 kHz mono PCM butun pipeline uchun universalmi? | Bu uni qabul qiladigan modellar uchun nomzod. Asl ma'lumotlarni saqlang va formatlarni har bir model va yozib olish yo'li uchun mustaqil baholang. |
