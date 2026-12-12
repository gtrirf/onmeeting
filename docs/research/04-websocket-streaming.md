# WebSocket oqimi va yozuvni tiklash

> **Doiradagi o'zgarish (2026-11-27).** Loyiha doirasi qayta jamlandi ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). WebSocket orqali brauzerdan jonli yozish P0 bo'lib qoladi. Mustaqil ovozli yordamchi WebSocket yo'li keyinga qoldirilgan (DEC-016), LiveKit orqali o'zimizning uchrashuvlar Phase B'ga o'tdi. Quyidagi topilmalar tadqiqot tarixi sifatida saqlangan.
>
> **Amalga oshirish (2026-12-01).** Quyidagi tadqiqot tarixiy yozuv sifatida saqlangan. Amalda tanlangan va qilingan narsalar:
> - Brauzerdan WebSocket orqali jonli yozish keyinga qoldirilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)). Mikrofon yozuvi tugagach yuklanadi.
> - Koddagi yagona websocket — Attendee'dan ishtirokchilar ovozini qabul qiluvchi `wss://.../ws/attendee/audio/{id}` (meeting uchun HMAC token bilan, [ADR-0013](../adr/0013-attendee-integration-in-practice.md)).
> - UI holatni polling bilan oladi: meeting sahifasi har 3–4 soniyada.

04-texnik tadqiqot vazifasi · Protokol va tiklash nomzodlari

Rasmiy manbalar **2026-11-26** da ochilgan. Bu hujjat standartlar belgilagan transport xatti-harakatini taklif qilingan ilova xatti-harakatidan ajratadi. Namunaviy xabarlar va chegaralar dizayn tanlovlarini tushuntiradi. Hech qanday brauzer, joylashtirish yoki provayder testi bajarilmagan.

Asl topshiriqning 7-bo'limi WebSocket, MediaRecorder, FastAPI va joylashtirish resurslarini manba sifatida ko'rsatadi. 8-bo'lim arxitektura to'plami, konteynerlashtirilgan joylashtirish, pullik AI chaqiruvlarisiz avtomatik testlar, baholash dalillari va jonli yozish hamda uchrashuvlararo ovozli Q&A'ni qamraydigan demoni talab qiladi. 9-bo'lim ixtiyoriy maslahat (coaching), ijroni yaxshilash, kalendar yoki webhook simulyatsiyasi va aralash tilni qo'llab-quvvatlashni sanaydi. Bu taklif majburiy jonli WebSocket yozish, tiklash va mustaqil ovoz yo'llarini saqlaydi. Diagrammalar tadqiqotni qo'llab-quvvatlaydi va talab qilinadigan arxitektura to'plamining o'rnini bosmaydi. [Asl topshiriq](../requirements/original-task.md), [MVP va qo'shimcha maqsadlar](../requirements/06-mvp-and-stretch-goals.md).

## 1. Real vaqtdagi aloqa asoslari

| Transport | Hujjatlashtirilgan xatti-harakat | OnMeeting'da foydalanish |
| --- | --- | --- |
| HTTP so'rov-javob | Klient so'rov boshlaydi va javob oladi. Tana oqim bilan kelishi va ulanish qayta ishlatilishi mumkin. So'rov/javob modeli klient tashabbusi bilan qoladi. | Sessiya yaratish, holatni so'rash, yuklashlar va boshqaruv so'rovlari uchun nomzod. Uzun fayllar uchun alohida yuklash va job hayot sikllaridan foydalaning. |
| Server-Sent Events (SSE) | Doimiy HTTP javobi serverdan klientga UTF-8 hodisalarni yuboradi. EventSource qayta ulanishi va mavjud bo'lsa oxirgi hodisa ID'sini yuborishi mumkin. Qayta ijro server xatti-harakatiga bog'liq. | Bir tomonlama holat xabarlari uchun foydali. Brauzerdan audio yuklash alohida mexanizm talab qiladi. |
| WebSocket | Matn va ikkilik ma'lumotlarni tashiydigan uzoq yashovchi to'liq dupleks xabar transporti. An'anaviy RFC 6455 handshake HTTP/1.1 Upgrade bilan boshlanadi va qabul qilinsa 101 qaytaradi. | Bo'lak-bo'lak transkripsiya bilan majburiy brauzer yozuvi va mustaqil ovoz. Ikkilik audio va javob hodisalari bitta ulanishni bo'lishishi mumkin. Ishonchli yetkazish va ijroni bekor qilish ilova ma'nolarini talab qiladi. |
| WebRTC | Kelishilgan uchlar orasida real vaqtdagi media va ma'lumotlar. Media RTP asosidagi transport, shifrlash va mediaga xos qayta aloqa va moslashuvdan foydalanadi. O'rnatish ICE va TURN relay'ni o'z ichiga olishi mumkin. | LiveKit o'zimizning uchrashuv transportini beradi. Uchrashuv mediasi va egress'ni alohida masala sifatida saqlang. Mustaqil yordamchi xonaga qo'shilmasdan WebSocket orqali ishlatsa bo'ladigan bo'lib qoladi. |

[HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html), [WHATWG server-sent events](https://html.spec.whatwg.org/multipage/server-sent-events.html), [RFC 6455](https://www.rfc-editor.org/rfc/rfc6455.html), [W3C WebRTC](https://www.w3.org/TR/webrtc/), [LiveKit hujjatlari](https://docs.livekit.io/).

HTTP/1.1 handshake uchun brauzer Upgrade sarlavhalari, WebSocket kaliti, versiya va Origin hamda so'ralgan subprotokollarni yuboradi. Server faqat tekshiruvdan keyin qabul qiladi, hisoblangan accept qiymati bilan javob beradi va qo'llab-quvvatlanadigan subprotokolni tanlashi mumkin. Bu handshake transportni o'rnatadi. Accept qiymati foydalanuvchi shaxsining isboti emas. Ochiq holatda har ikki tomon xabar yuborishi mumkin. Tartibli yopish Close boshqaruv kadrlaridan foydalanadi. Uzilgan tarmoq, jarayon to'xtashi yoki bo'sh turgan proxy ulanishni bunday almashuvsiz tugatishi mumkin. Protokol Ping/Pong tiriklikni aniqlashi mumkin. Brauzer JavaScript WebSocket interfeysi bu boshqaruv kadrlarini ko'rsatmaydi, shuning uchun ilova darajasidagi heartbeat xabarlari qo'shimcha ravishda ilovaning javob berishini sinashi mumkin. Bo'sh turishni aniqlash timeout'lar va so'rab turish bilan oxir-oqibat izchil bo'ladi. [RFC 6455 4–7-bo'limlar](https://www.rfc-editor.org/rfc/rfc6455.html), [WHATWG WebSockets](https://websockets.spec.whatwg.org/).

TCP **bitta saqlanib qolgan ulanish ichida** tartiblangan ishonchli baytlarni beradi. Yo'qotish oldingi ma'lumot qayta yuborilayotganda keyingi baytlarni kechiktirishi mumkin. RFC 6455 kadrlari bitta WebSocket xabarini bo'laklashi mumkin, TCP segmentlari esa ikkala chegaraga ham mos kelishi shart emas. Matnli xabarlar UTF-8'dan foydalanadi va boshqaruv uchun qulay. Ikkilik xabarlar mediani base64 kengayishisiz tashiydi. Ilova xabarini qabul qilish uni ishonchli saqlashdan farq qiladi. Qayta ulanishdan keyin klient qaysi xabarlar oldingi saqlanish chegarasidan o'tganini bilmasligi mumkin. Ketma-ketlik identifikatorlari, ishonchli tasdiqlar va idempotent qayta ijro — taklif qilingan ilova xatti-harakati. [RFC 9293](https://www.rfc-editor.org/rfc/rfc9293.html), [RFC 6455 5-bo'lim](https://www.rfc-editor.org/rfc/rfc6455.html#section-5).

## 2. Brauzerda audio yozish

| API yoki ko'rinish | Vazifasi va formati | Trade-off va moslik tekshiruvlari |
| --- | --- | --- |
| MediaDevices.getUserMedia | Ruxsat so'raydi va mikrofon MediaStreamTrack'ini oladi. Yozish cheklovlari qurilma va audio sozlamalarini so'rashi mumkin. | Xavfsiz kontekst, ruxsat, qurilma mavjudligi va haqiqiy sozlamalarni tekshiring. Brauzer va qurilma qayta ishlashi signalni o'zgartirishi mumkin, shuning uchun so'ralgan chastota yoki cheklov yetkazilgan sifatning isboti emas. |
| MediaRecorder | MediaStream'ni tanlangan yoki brauzer kelishgan MIME turi va kodeklar bilan recorder Blob chiqishiga kodlaydi. | Kodlangan audio saqlash joyi va yuklashni kamaytirishi mumkin. Brauzerga xos MIME qo'llab-quvvatlash, enkoder kechikishi va blob xatti-harakatini sinash kerak. isTypeSupported'dan foydalaning va haqiqiy chiqishni tekshiring. Resurs sarfi kodek va qurilmaga bog'liq. |
| Web Audio API va AudioContext | Audioni kontekst namuna chastotasi va audio soati bilan qayta ishlash grafi orqali yo'naltiradi. | Qurilma kirishini graf chastotasiga qayta namuna olishi mumkin. Kontekstning to'xtatilishi va ruxsat yoki foydalanuvchi harakati talablarini sinash kerak. Haqiqiy chastota va kanal tuzilishini tekshiring. |
| AudioWorklet | Rendering kontekstida maxsus audio qayta ishlashni bajaradi va namuna bloklarini guruhlash uchun uzatishi mumkin. | Past kechikishli PCM va namunalar soni ustidan ko'proq nazorat, ko'proq implementatsiya ishi bilan. Rendering callback'larini chegaralangan saqlang, u yerda tarmoq I/O'dan qoching va nusxalash hamda uzatish narxini o'lchang. Yetkazilgan blok uzunligini tekshiring. |
| PCM konvertatsiyasi | Graf float namunalarini ishorali 16-bitli little-endian kabi kelishilgan formatga aylantirish. | Namunalar soni va kadrlashni aniq belgilaydi. Kerak bo'lsa anti-alias filtrlash bilan qayta namuna oling, o'ylangan aralashtirishni qo'llang, chegaradan tashqari qiymatlarni cheklang va kvantlang. Siqilmagan audio o'tkazish kengligini oshiradi. 16 kHz ham, mono ham universal emas. |

[W3C Media Capture and Streams](https://www.w3.org/TR/mediacapture-streams/), [W3C MediaStream Recording](https://www.w3.org/TR/mediastream-recording/), [W3C Web Audio](https://www.w3.org/TR/webaudio/), [audio asoslari](01-audio-fundamentals.md).

MediaRecorder `timeslice` yetkazish oraliqlarini so'raydi. Hodisalarni rejalashtirish, brauzer xatti-harakati va resurs talashuvi hodisalarni kechiktirishi yoki haddan katta blob'lar hosil qilishi mumkin. PCM tarmog'ida namunalarni sanang yoki kodlangan tarmoqda haqiqiy media vaqt belgilarini tahlil qiling. Davomiylikni blob soni × timeslice sifatida tiklashdan qoching. Yozish spetsifikatsiyasi bitta yozuvdagi alohida blob'lar yolg'iz ijro bo'lmasligiga yo'l qo'yadi. Uning kafolati tugallangan yozuvdagi blob'lar birikmasiga tegishli. Bu qoida turli recorder nusxalari yoki tugallanmagan epoxalar bo'ylab ixtiyoriy birlashtirishni kafolatlamaydi. [MDN dataavailable vaqt izohlari](https://developer.mozilla.org/en-US/docs/Web/API/MediaRecorder/dataavailable_event), [W3C MediaStream Recording](https://www.w3.org/TR/mediastream-recording/).

**Nomzod yozib olish yo'llari.** Saqlanadigan kodlangan media uchun MediaRecorder'ni va provayder brauzerning kodlangan oqimini qabul qila olmasa, past kechikishli model audiosi uchun parallel AudioWorklet hosilasini baholang. Ikkalasini ham ruxsat berilgan yozib olish manbasidan oling, soat mosligini o'lchang va siyosatdan ortiq ortiqcha nutq nusxalarini saqlamang. Agar bitta kodlangan yo'l ham ishonchlilikni, ham tanlangan STT oqimini qo'llay olsa, soddaroq yo'lni solishtiring. Faqat PCM yozish foydali nazoratli prototip, lekin o'tkazish kengligi va saqlash ehtiyojlarini o'zgartiradi. Har bir qo'llab-quvvatlanadigan brauzer uchun fon tabi, qurilma almashishi, sahifa yangilanishi va to'xtatish xatti-harakatini tekshiring. O'zimizning xonalar va boshqa yozib olish usullari o'z yozish va media formatlari bilan baribir umumiy qabul qilishga uzatadi.

## 3. Nomzod yozish protokoli va holatlari

| Birlik | Ma'nosi |
| --- | --- |
| WebSocket xabari | Ilovaga ko'rinadigan matn yoki ikkilik yuk. Bir nechta RFC 6455 kadriga bo'linishi mumkin. |
| Transport kadri | RFC 6455 kadrlash birligi. Boshqaruv kadrlari bo'laklar orasiga qo'shilishi mumkin. Ostidagi TCP segmentatsiyasi mustaqil. |
| Media bo'lagi (chunk) | Ketma-ketlik, oqim, epoxa va vaqt metama'lumotlariga ega ilova belgilagan birlik. Zich PCM yoki konteyner bog'liqliklariga ega bitta kodlangan bo'lakni tashishi mumkin. |
| Model qayta ishlash segmenti | O'z kontekst oynasi va ustma-ust kesimiga ega chegaralangan model kirishi. Vaqt chizig'i moslashtirilgandan keyin bir nechta yuklangan bo'laklarni birlashtirishi yoki bo'lishi mumkin. |

Sessiyani sozlash nomzodlari: autentifikatsiyalangan HTTP yaratish so'rovidan keyin autentifikatsiyalangan WebSocket ulanishi, yoki socket'da ruxsat bilan yaratish. Server tomonidagi qabul yozuvni joriy workspace va yozish ruxsatiga bog'laydi va rozilikni tekshiradi. Versiyalangan kodlash va oqim identifikatorini kelishing. Har bir uzluksiz yozib olish kontekstiga yozuv epoxasini bering va ulanish egaligi uchun alohida yozuvchi avlodini (writer generation) saqlang. Xuddi shu yozib olish manbasini davom ettiradigan qayta ulanish o'sha epoxani davom ettirishi mumkin. Yangi recorder yoki soat yaratadigan sahifa yangilanishi xuddi shu yozuv sessiyasi ostida yangi epoxa boshlaydi. Navbatdagi eski bo'lak baribir o'zining asl epoxasi va joriy ruxsat berilgan yozuvchi bilan qayta ijro qilinishi mumkin.

Ikkilik konvert metama'lumot va yukni bir ma'noli bog'lashi kerak. Tushuntiruvchi konvert yozuv, oqim va epoxa ID'lari, avlod, ketma-ketlik, kelishilgan format havolasi, mavjud bo'lsa manba siljishi va davomiylik, yuk uzunligi va ixtiyoriy butunlik dayjestini saqlaydi. Aniqlangan sarlavhali bitta kadrlangan xabar yoki boshqa aniq bog'langan dizaynni afzal ko'ring. Server tomonidagi tekshiruv haqiqiy bayt sonlari va hosila butunlik tekshiruvlaridan foydalanadi. JSON xabardan keyin ixtiyoriy ikkilik ma'lumot kelishi noaniq juftlashni yaratmasligi kerak. Barcha maydonlar va serializatsiyani arxitektura ko'rib chiqishi uchun ochiq qoldiring.

```json
{"type":"recording.attached","recording":"rec-a","stream":"mic","epoch":"e2","writerGeneration":4,"format":"pcm-s16le-16000-mono"}
{"type":"audio.chunk.metadata.example","recording":"rec-a","stream":"mic","epoch":"e2","writerGeneration":4,"seq":25,"sampleOffset":8000,"sampleCount":320,"payloadBytes":640}
{"type":"audio.durable","recording":"rec-a","stream":"mic","epoch":"e2","durableThrough":24,"durableRanges":[[26,27]],"missingRanges":[[25,25]]}
{"type":"transcript.partial","recording":"rec-a","span":"s7","revision":2,"text":"review the"}
{"type":"transcript.final","recording":"rec-a","span":"s7","revision":3,"text":"Review the recording."}
{"type":"recording.status","recording":"rec-a","state":"recovering"}
{"type":"recording.resume","recording":"rec-a","priorEpoch":"e2"}
{"type":"recording.stop","recording":"rec-a","operation":"stop-a","stream":"mic","epoch":"e2","lastSeq":40}
{"type":"recording.error","recording":"rec-a","code":"chunk_conflict","epoch":"e2","seq":25}
```

JSON bloki alohida tushuntiruvchi hodisalar va ikkilik bo'lakning metama'lumot ko'rinishini ko'rsatadi. U simli sxemani belgilamaydi. Ketma-ketlik raqamlari yozuv, oqim va epoxa doirasida. PCM uchun namuna siljishi har bir kanal namuna kadrlarini sanaydi. Kodlangan media uchun mavjud vaqt belgisi va vaqt asosi ma'lumotini tashing, ishga tushirish kontekstini saqlang va dekodlangan yoki konteyner vaqtiga nisbatan tekshiring. Provayder transkriptlari mavjud bo'lsa yakuniylik, oraliq identifikatori, versiya va vaqt moslashtirishini tashishi kerak. Qisman versiya hodisasi vaqtinchalik bo'lishi mumkin. Ishonchli saqlangan audio va asosiy transkript versiyalari — alohida natijalar.

| Konseptual sessiya holati | Ma'nosi va mumkin bo'lgan keyingi holat |
| --- | --- |
| Created (yaratilgan) | Ruxsat berilgan sessiya mavjud. Ulanish va ruxsat berilgan oqimni kelishish. |
| Recording (yozilmoqda) | Faol yozuvchi avlodi ostida tekshirilgan bo'laklarni qabul qilish. Lokal yozish davom etayotganda uzilish yetkazishni tiklashga o'tkazishi mumkin. |
| Recovering (tiklanmoqda) | Qayta ruxsat olish, ishonchli saqlangan oraliqlarni solishtirish, ruxsat berilgan kutilayotgan bo'laklarni qayta ijro qilish va har qanday qayta boshlashni epoxaga moslashtirish. Yozishni davom ettirish, to'xtatish yoki xatoni ko'rsatish. |
| Finalizing (yakunlanmoqda) | E'lon qilingan oqim oxirlarini muhrlash, yo'q oraliqlar va tasdiqlangan bo'shliqlarni solishtirish va mediani idempotent yakunlash amali bilan yig'ish. Takroriy chaqiruvlar bir xil natija yoki joriy holatni qaytaradi. |
| Finalized (yakunlangan) | Barqaror asl media yoki aniq bo'shliqlari bor ruxsat berilgan tiklangan yozuv mavjud. Keyingi qayta ishlash mustaqil davom etishi mumkin. |
| Xato yoki siyosat bo'yicha to'xtatilgan | Ruxsat va saqlash muddatiga ko'ra allaqachon qabul qilingan dalillarni saqlash. Natijani va mumkin bo'lgan ruxsat berilgan tiklashni ko'rsatish. |

```mermaid
sequenceDiagram
    participant B as Brauzer
    participant G as WebSocket gateway
    participant D as Ishonchli media va manifest
    participant W as Nutq worker'i
    B->>G: Joriy yozuv ruxsati bilan ulanish
    G-->>B: Yozuvchi avlodi, epoxa va saqlangan oraliqlar
    B->>B: Yozilgan audioni chegaralangan lokal spool'ga qo'yish
    B->>G: Oqim va ketma-ketlik bilan ikkilik bo'lak yuborish
    G->>D: Yuk va tiklasa bo'ladigan manifest havolasini saqlash
    D-->>G: Saqlash tasdiqlandi
    G-->>B: Ishonchli saqlash tasdig'i
    G->>W: Nutqni qayta ishlashni mustaqil rejalashtirish
    W-->>B: Gateway orqali qisman va yakuniy transkript hodisalari
    Note over B,G: Tarmoq uzilishi tasdiqni yo'qotishi mumkin
    B->>G: Qayta ruxsat olish va davom ettirish
    G-->>B: Joriy saqlangan oraliqlar va faol yozuvchi avlodi
    B->>G: Hal qilinmagan bo'laklarni asl epoxa identifikatorlari bilan qayta yuborish
    B->>G: E'lon qilingan oqim oxirlari bilan to'xtatish
    G->>D: Idempotent solishtirish va yakunlash
    G-->>B: Yakunlangan holat yoki aniq kutilayotgan bo'shliqlar
```

## 4. Tiklanish, ishonchli saqlash va idempotentlik

**Saqlanadigan audio uchun kamida bir marta (at-least-once) yuborish urinishlari**dan, qabul qiluvchida idempotent qabul bilan foydalaning. Lokal bo'lakni server tasdig'i uni qamraguncha yoki ruxsat berilgan tashlab yuborish siyosati qo'llanguncha saqlang. Nomzod bo'lak identifikatori: yozuv + oqim + epoxa + ketma-ketlik. Bir xil identifikator va bir xil tekshirilgan mazmun mavjud tasdiqni qaytarishi mumkin. Bir xil identifikator va boshqa mazmun — ziddiyat. Saqlangan ma'lumotni saqlang, ziddiyatni belgilang va ustidan yozish o'rniga manbani tekshiring. Jamlanma tasdiq faqat uzluksiz saqlangan prefiksni qamrashi mumkin. Tanlangan oraliqlar tartibsiz saqlangan bo'laklarni aniqlashi va teshiklarni ko'rsatishi mumkin. Takroriy va kechikkan tasdiqlar lokal holatni orqaga qaytarmasligi yoki boshqa doiraga ishora qilmasligi kerak.

**Nomzod ishonchli saqlash chegarasi.** Media baytlari tanlangan tiklanish shartnomasi bo'yicha saqlanganini va ishonchli metama'lumot saqlangan obyektni topa olishi va tekshira olishini tasdiqlang. Gateway qabul qilishi, xotiradagi navbatga qo'yish va provayder STT tasdig'i bu chegaraga yetmaydi. Agar metama'lumot va media ma'lumotlar bazasi va obyekt omborida yashasa, ularning yozuvlari odatiy holatda bitta tranzaksiyani bo'lishmaydi. Nomzodlardan biri: avval o'zgarmas mediani yozish, keyin faol yozuvchi avlodi ostida havola va butunlik ma'lumotini saqlash. Tizim faqat ikkalasi muvaffaqiyatli bo'lgandan keyin tasdiqlaydi. Metama'lumot saqlanishidan oldin ishdan chiqish yetim obyekt qoldirishi mumkin. Qayta ishga tushish solishtiruvchisi tugallanmagan yozuvlar va osilib qolgan havolalarni tekshiradi, tekshirilgan saqlangan mazmunni xavfsiz egallaydi yoki havolasiz ma'lumotni siyosat bo'yicha tashlaydi va yo'q yoki buzilgan media haqida xabar beradi. Qayta ishga tushishda ishonchlilikni tekshirilmagan obyekt kalitidan xulosa qilmaslik kerak. Gateway'lar va worker'lar qayta ijro, rejalashtirish, yakunlash yoki tozalashdan oldin doirani qayta tekshiradi. Idempotentlik bo'lakni qabul qilish, mediani yakunlash va hosila qayta ishlashga alohida qo'llanadi. [ASGI hayot sikli](https://asgi.readthedocs.io/en/latest/specs/www.html), [OnMeeting audio va manba siljishlari](01-audio-fundamentals.md).

| Ssenariy | Nomzod xatti-harakat |
| --- | --- |
| Sahifa faol bo'lganda tarmoq uzilishi | Rozilik va bufer chegaralari imkon bersa, lokal yozishni davom ettirish. Kutilayotgan bo'laklarni saqlash va qayta ruxsatdan keyin asl identifikatorlar bilan qayta yuborish. Yozilmagan yoki spool'dan yo'qolgan har qanday oraliq haqida xabar berish. |
| Sahifa yangilanishi | Muvaffaqiyatli saqlangan kutilayotgan manifestlar va bo'laklarni tiklash. Yangi yozuvchi avlodini va, yozish qayta boshlansa, yangi epoxani olish. Qurilma va yozish ruxsatlarini qayta tekshirish. |
| Brauzer to'xtatilishi yoki OS to'xtatib qo'yishi | Faqat ishonchli server bo'laklari va saqlangan lokal bo'laklarni tiklash. Yozilmagan kodlangan ma'lumot, kutilayotgan brauzer tranzaksiyalari va yozilmagan oraliqlar yo'qolishi mumkin. To'xtatishdan keyin uzluksiz yozuvni hech qachon nazarda tutmaslik. |
| Server yoki worker qayta ishga tushishi | Saqlangan oraliqlarni ishonchli holatdan qayta qurish, qisman ishni solishtirish va idempotent qayta urinish. Asl media saqlangan holda mustaqil nutq ishi davom etishi mumkin. |
| Yo'qolgan yoki takrorlangan tasdiq | Serverdan ishonchli holatni so'rash, kerak bo'lsa qayta yuborish va tasdiqlanmagan ma'lumotni o'chirmasdan tasdiqlarni idempotent qo'llash. |
| Yo'q ketma-ketlik | Mavjud bo'lakni qayta so'rash. Tiklab bo'lmasa, aniq ma'lum bo'shliq va uning sababini yozish. Yo'q mazmunni dalildan tashqarida saqlash. |
| Ziddiyatli takror | Ziddiyatli baytlarni rad etish, saqlangan holat va xom mediasiz diagnostikani saqlash hamda tushuntirilmagan uzilishlarni to'liq deb yakunlashdan qochish. |
| Uzilgan yakunlash | Barqaror amal identifikatori bo'yicha yakunlangan yoki kutilayotgan natijani qayta yuklash. Oqim oxirlarini solishtirish va takroriy asl fayllar yoki keyingi job'larning oldini olish. |

**Kodlangan epoxalar.** Har bir recorder nusxasining formati, ishga tushirish ma'lumotlari, mavjud bo'laklari, lokal soati va manba moslashtirishini saqlang. Har qanday remux'dan oldin har bir tiklasa bo'ladigan asl epoxani saqlang. Tugallanmagan epoxani dekodlab bo'lmasligi mumkin. Mazmunni to'qimasdan uning tiklanishini sinang. Mustaqil kodlangan WAV, MP4 yoki WebM yozuvlarini bayt sifatida birlashtirmang. Kodek, konteyner va uzluksizlikka qarab, tekshirilgan demux, remux yoki dekodlab qayta kodlash orqali ruxsat berilgan ijro hosilasini yarating. Bo'shliqlarni saqlang va hosila siljishlarini asl oraliqlarga moslashtiring. Devor soati vaqt belgilari sahifa yangilanishi bo'ylab tiklashga yordam berishi mumkin, lekin sakrashi mumkin va o'zaro tekshirishni talab qiladi. [W3C MediaStream Recording](https://www.w3.org/TR/mediastream-recording/), [audio asoslari](01-audio-fundamentals.md).

### Brauzerdagi vaqtinchalik saqlash

| Variant | Nomzod vazifasi | Cheklovlar |
| --- | --- | --- |
| IndexedDB | Ketma-ketlik metama'lumotlari va Blob yoki ikkilik yuklarni tranzaksiyalarda saqlash. Sahifa yangilangandan keyin yozuvning kutilayotgan to'plamini so'rash. | Tranzaksiya tugashi — tanlangan ishonchlilik rejimi uchun brauzer chegarasi, qurilma va brauzer ogohlantirishlari bilan. Kvota, tozalash, maxfiy rejim, chiqarib tashlash va oxirgi kutilayotgan yozuvlar tiklashni cheklashi mumkin. |
| Origin Private File System (OPFS) | Ikkilik spool fayllarini samarali saqlash, kichik alohida kuzatiladigan manifest bilan. Qo'llab-quvvatlansa worker asosidagi kirishni ko'rib chiqish. | Brauzer va origin kvotasi baribir amal qiladi. OPFS va IndexedDB bitta tranzaksiyani bo'lishmaydi. Tugallanmagan fayl yozuvlari va yetim havolalarni solishtiring. |
| Xotira | Kichik issiq bufer va chegaralangan xotirali pre-roll. | Sahifa yangilanishi yoki brauzer/jarayon to'xtatilishida yo'qoladi. Sahifa yangilanishidan tiklashning yagona mexanizmi sifatida yetarli emas. |

Saqlash baholarini ishora sifatida ishlating, kvota xatolarini boshqaring va qo'llab-quvvatlanadigan platformalarda doimiy saqlash berilishi mumkinligini baholang. Doimiylik foydalanuvchi tozalashi, profilni o'chirish, brauzer siyosati yoki qurilma yo'qolishidan himoya qilmaydi. Buferdagi audioni siyosat bo'yicha muddatini tugating. Tasdiqlangan ma'lumotni faqat xavfsiz bo'lganda o'chiring. Lokal metama'lumotni foydalanuvchi va workspace'ga bog'lang, akkaunt o'zgargandan keyin qayta ishlatishning oldini oling va server qayta ijroga mustaqil ruxsat berishini ta'minlang. Bir xil origin'dagi saqlash bir xil origin'dagi skript buzilishidan himoya emas, shuning uchun saqlanadigan audioni minimallashtiring va skript hamda kalitlarga kirishni ko'rib chiqing. [IndexedDB spetsifikatsiyasi](https://www.w3.org/TR/IndexedDB/), [MDN saqlash kvotalari va chiqarib tashlash](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria), [MDN OPFS](https://developer.mozilla.org/en-US/docs/Web/API/File_System_API/Origin_private_file_system).

## 5. Bosimni boshqarish (backpressure) va resurs nazorati

Ishlab chiqaruvchining tezligi keyingi iste'molchinikidan oshganda navbat (backlog) o'sadi. Yozish, socket'ga yuborish, ishonchli saqlash, provayderga qabul qilish va ijro — alohida bosqichlar. Brauzer `WebSocket.bufferedAmount` `send()` navbatga qo'ygan, lekin hali uzatilmagan baytlarni sanaydi. U serverning qabul qilishi yoki ishonchli saqlash haqida hech narsa demaydi va kiruvchi bosimni boshqarish mexanizmini bermaydi. Yuklashni boshqarish uchun ham lokal navbat baytlari, ham kutilayotgan ishonchli tasdiqlardan foydalaning. Server tomonidagi navbatlarga mustaqil bayt, xabar, davomiylik va parallellik chegaralari kerak.

- Socket'ga yuborishni to'xtatish va gisterezis bilan davom ettirish uchun yuqori va past suv belgilarini (watermark) ko'rib chiqing. Har bir ruxsat berilgan yozuvchi uchun faqat chegaralangan yo'ldagi audioni ushlab turing. Ishonchli tasdiq kechikishi shu oyna erishadigan o'tkazuvchanlikka ta'sir qiladi.
- Yuborish sekinlashganda yozilgan audioni ruxsat berilgan lokal spool'da saqlang. Spool sig'imi tugasa, pasaygan holatni ko'rsating va aniq bo'shliq xabari bilan yozishni pauza qiling yoki to'xtating. Sekin STT provayderi yozuv tarmog'ida yo'qotishga sabab bo'lishiga yo'l qo'ymang. Ruxsat bo'lsa, nutqni qayta ishlashni keyinga qoldiring yoki vaqtinchalik yangilanishlarni kamaytiring.
- Serverda yuqori ustuvorlikli boshqaruv va bekor qilishni og'ir qayta ishlashdan ajrating. Har bir ulanish va global navbatlarni chegaralang, chegaradan oshgan yuklarni rad eting va saqlash, provayder I/O, bo'sh turgan ulanishlar va yakunlash uchun timeout'lardan foydalaning. Klient ijro navbatlarini chegaralangan saqlang va eskirgan javoblarni tashlang.
- Transport Ping/Pong va, foydali bo'lsa, ilova heartbeat'idan foydalaning. Bo'sh turish va proxy timeout xatti-harakatini izchil sozlang. Chegaralangan eksponensial kechikish va jitter bilan qayta ulaning, faqat sog'lom ulanishdan keyin qayta o'rnating va kerak bo'lsa kalitlarni yangilang. Heartbeat tiriklikni tasdiqlaydi, bo'lak ishonchliligini emas. Uzilishda ishonchli yozuvni o'chirmasdan ulanishga xos holat, navbatlar va provayder sessiyalarini tozalang.

[MDN bufferedAmount](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket/bufferedAmount), [WHATWG WebSockets](https://websockets.spec.whatwg.org/), [Uvicorn sozlamalari](https://uvicorn.dev/settings/), [Nginx WebSocket proxy](https://nginx.org/en/docs/http/websocket.html).

### Tekshirilgan yuk misollari

Protokol, TLS, indekslash yoki konteyner qo'shimchasisiz ishorali 16-bitli little-endian mono PCM deb faraz qiling. O'nlik kbit/s va MB ishlatiladi.

| Misol | Hisob | Natija |
| --- | --- | --- |
| 16 kHz PCM yuklash | 16 000 × 16 bit | 256 kbit/s yoki 32 000 B/s |
| 24 kHz PCM yuklash | 24 000 × 16 bit | 384 kbit/s yoki 48 000 B/s |
| 16 kHz'da 20 ms | 16 000 × 0,020 × 2 B | 320 namuna kadri va 640 B |
| 24 kHz'da 100 ms | 24 000 × 0,100 × 2 B | 2 400 namuna kadri va 4 800 B |
| 16 kHz'da 30 s oflayn | 32 000 × 30 | 960 000 B yoki 0,96 MB |
| 24 kHz'da besh daqiqa oflayn | 48 000 × 300 | 14 400 000 B yoki 14,4 MB |
| Tushuntiruvchi 8 bo'lakli yo'ldagi oyna, 24 kHz'da 100 ms | 8 × 4 800 | 38 400 B va 0,8 s media |
| 160 kbit/s sof yuk o'tkazuvchanligi bilan 16 kHz'dagi tushuntiruvchi sekin aloqa | 32 000 − 160 000 ÷ 8 | 12 000 B/s navbat, yoki 30 s'da 360 000 B |

Qo'shimcha 30 soniyalik 960 000 B navbat va tiklangan aloqa davom etayotgan 32 000 B/s ishlab chiqaruvchiga qarshi 48 000 B/s sof yuk sig'imini bersa, sof bo'shatish 16 000 B/s va ideal yetib olish 60 s oladi. Haqiqiy qo'shimchalar, ishonchli tasdiq kechikishlari va raqobatlashuvchi trafik buni optimistik chegara qiladi. Yuqoridagi tezliklar, oynalar yoki buferlarning hech biri tasdiqlangan chegara emas.

## 6. FastAPI va joylashtirish nomzodlari

FastAPI WebSocket endpoint'larini Starlette va ASGI orqali beradi. Asinxron handler ulanishni qabul qilishi yoki rad etishi, kiruvchi matn yoki baytlarni kutishi va I/O bo'shatganda javoblar yuborishi mumkin. ASGI ulanish, qabul qilish, yuborish, yopish va uzilish hodisalarini modellaydi. FastAPI `WebSocketDisconnect` bilan ishlashni ko'rsatadi; haqiqiy ulanish yo'qolishi uzilish hodisasi bilan poyga qilganda yuborish ham xato berishi mumkin. Tozalash idempotent bo'lishi kerak. Bitta aniq egalik qilingan qabul siklini saqlang va chiquvchi xabarlarni ketma-ket qiling yoki chegaralangan yuboruvchi orqali yo'naltiring. Yozuv egaligi yoki ishonchli kvitansiyalar isbotini faqat ulanish obyektlarida saqlamang. [FastAPI WebSockets](https://fastapi.tiangolo.com/advanced/websockets/), [Starlette WebSockets](https://starlette.dev/websockets/), [ASGI HTTP va WebSocket spetsifikatsiyasi](https://asgi.readthedocs.io/en/latest/specs/www.html).

| Masala | Taklif qilingan ajratish |
| --- | --- |
| Gateway event loop | Xabarlarni autentifikatsiya qilish va tekshirish, chegaralangan vaqtinchalik saqlashni muvofiqlashtirish, ulanish darajasidagi holatni kuzatish va bloklanmaydigan I/O'ni kutish. Sinxron chaqiruvlarni loop'dan chiqarish. |
| Fondagi worker'lar | Potentsial uzun enkoderlar, uzun audio transkripsiyasi, moslashtirish va AI job'larini aniq parallellik va qayta urinish chegaralari bilan ishga tushirish. Ishonchli job orkestratsiyasi tiklasa bo'ladigan navbat yoki shunga o'xshash mexanizmni talab qiladi. Faqat jarayonga biriktirilgan fon vazifasi uning chiqishidan omon qolmaydi. |
| Bir nechta server jarayonlari | Har bir jarayonning mustaqil xotirasi va o'z jonli socket'lari bor. Qayta ulanish istalgan jarayonga tushishi mumkin. Asosiy yozuv jarayoni, egalik va dalillarni jarayon xotirasidan tashqarida saqlang. Sticky routing ko'pi bilan optimallashtirish. |
| Umumiy muvofiqlashtirish | Redis vaqtinchalik xabarlar, tezlik hisoblagichlari va muvofiqlashtirish uchun nomzod. Ishonchli oraliqlar va job holatini ishonchli manbalardan tiklang. Saqlash yoki bekor qilish uchun yo'qotishli xabar yetkazishga tayanmang. Yozish chegarasida da'volarni qayta tekshiring. |
| Reverse proxy | Nginx hujjatlashtirganidek HTTP/1.1 upstream yo'lida WebSocket Upgrade va Connection sarlavhalarini uzating. Bo'sh turish timeout'lari, heartbeat xatti-harakati, chegaralar, uzatilgan ishonch va TLS tugatishni tanlangan joylashtirish bilan moslashtiring. |
| Kengaytirish | Ko'proq gateway'lar ulanish sig'imini faqat CPU, xotira, saqlash, tarmoq va provayder kvotalari imkon berguncha oshiradi. Sekin iste'molchilar va kutilayotgan buferdagi baytlar xotira ehtiyojini kuchaytiradi. Uvicorn WebSocket variantlari va Ping/Pong xatti-harakati tanlangan protokol implementatsiyasiga bog'liq bo'lishi mumkin. |

[FastAPI server worker'lari](https://fastapi.tiangolo.com/deployment/server-workers/), [Uvicorn joylashtirish](https://uvicorn.dev/deployment/), [Uvicorn sozlamalari](https://uvicorn.dev/settings/), [Nginx WebSocket proxy](https://nginx.org/en/docs/http/websocket.html). Worker, broker, saqlash va joylashtirish tanlovlari vaqtinchalik qoladi.

## 7. Mustaqil ovozli yordamchi va LiveKit Agents

Suhbat kirishi va uchrashuv yozuvini alohida saqlash muddatlari bilan alohida ma'lumot oqimlari sifatida saqlang. P0 mustaqil yordamchi xonaga qo'shilmasdan ruxsat berilgan WebSocket ochadi. Mos mikrofon audiosini uzating, VAD va suhbat navbatini aniqlashni qo'llang, qisman STT chiqaring va yakuniy foydalanuvchi navbatini tasdiqlang. Qidiruv yoki himoyalangan tool'lardan oldin rol, resurs va joriy kirishni hal qiling. Ruxsat berilgan uchrashuv va hujjat dalillaridan, yoki kengaytma yoqilgan bo'lsa joriy vazifalardan javob bering. Manbali matn va javob ID'si bilan bosqichma-bosqich TTS'ni yetkazing. Cheksiz kechikishga yo'l qo'ymasdan silliq ijro uchun yetarli buferlang. Suhbatlashishga rozilik yoki ruxsat uchrashuvni yozishga ruxsat bermaydi.

Bo'lib qo'yishda lokal ijroni to'xtating va uning eski javob navbatini tezda tozalang. Gateway va faol sintez yoki yaratish provayderlariga, qo'llab-quvvatlansa, bekor qilish signalini yuboring. Har bir chiqishni sessiya va javob identifikatori bilan belgilang va almashtirilgan javoblar uchun kechikkan audioni ikkala tomonda ham rad eting. Agar bekor qilish masofaviy amalni to'xtata olmasa, keyingi e'lonning oldini oling va behuda ishni o'lchang. Qayta ulanishdan keyin qayta autentifikatsiya qiling va kirishni qayta tekshiring. Ruxsat bo'lsa ruxsat berilgan suhbat holatini tiklang, yangi chiqish avlodini boshlang va eskirgan TTS'ni qayta ijro qilmang. Mikrofon, nutq provayderi yoki audio yetkazish ishlamasa, havolalar bilan matn taklif qiling. Faqat matn majburiy ovozli qabulni qondirmaydi.

```mermaid
flowchart TD
    Mic["WebSocket orqali ruxsat berilgan mustaqil mikrofon"] --> Turn["VAD va suhbat navbatini aniqlash"]
    Turn --> STT["Avval qisman, keyin yakuniy foydalanuvchi transkripti"]
    STT --> Policy{"Joriy foydalanuvchi va yetkazish doirasi ruxsatlimi?"}
    Policy -->|Yo'q| Stop["Oshkor qilishni rad etish yoki xavfsiz holatni berish"]
    Policy -->|Ha| Tools["Doirasi cheklangan dalil qidiruvi va yoqilgan bo'lsa joriy vazifa tool'lari"]
    Tools --> Answer["Manbali javob va identifikatorli TTS javobi"]
    Answer --> Playback["Klient faqat joriy javobni buferlaydi va ijro qiladi"]
    Playback -->|Bo'lib qo'yish| Interrupt["Ijroni to'xtatish, yuqorida bekor qilish va eskirgan chiqishni tashlash"]
    Interrupt --> Turn
    Playback -->|Uzilish| Recover["Sessiyaga qayta ruxsat, eski audioni rad etish va matnli zaxiraga ruxsat"]
```

LiveKit Agents qayta ishlatiladigan STT, navbatni aniqlash, TTS, bo'lib qo'yish va o'zimizning xonada qatnashish uchun nomzod. U majburiy mustaqil WebSocket yo'lining o'rnini bosmaydi. Uning tanlangan plagin xatti-harakati, bekor qilish va egress'ni suhbatdan ajratishni alohida sinang. O'zimizning umumiy nutq uchun mo'ljallangan auditoriyani aniqlang, so'rovchi va tinglovchi kirishi kesishmasiga **qidiruv va provayderga oshkor qilishdan oldin** ruxsat bering va chiqishdan oldin va davomida qayta tekshiring. Tinglovchilar o'zgarsa yoki noma'lum bo'lsa, ta'sirlangan nutqni to'xtating yoki ushlab qoling. Hech qanday spiker nomi kirish huquqini bermaydi. Nozik tashqi amallar inson tasdig'ini talab qiladi. [LiveKit AgentSession](https://docs.livekit.io/agents/logic/sessions/), [LiveKit navbatlar va bo'lib qo'yish](https://docs.livekit.io/agents/logic/turns/), [STT, TTS va VAD](02-stt-tts-vad.md), [spikerlarni ajratish](03-speaker-diarization.md).

## 8. Xavfsizlik va maxfiylik chegaralari

| Chegara | Nomzod nazorat |
| --- | --- |
| Transport va handshake | WSS va ishonchli TLS tugatishdan foydalaning. Origin'ni aniq brauzer ruxsat ro'yxatiga qarshi tekshiring. Oddiy HTTP CORS konfiguratsiyasi WebSocket upgrade'larga ruxsat bermaydi, brauzer bo'lmagan klientlar esa Origin qiymatlarini berishi mumkin. Mustaqil autentifikatsiya qiling. |
| Brauzer kalitlari | Brauzer WebSocket konstruktorlari ixtiyoriy sarlavhalarni o'rnata olmaydi. Aniq Origin tekshiruvlari bilan xavfsiz cookie sessiyalari yoki qisqa muddatli doirasi cheklangan ulanish chiptalarini baholang. Logga yoziladigan URL'larda kalitlardan qoching. Xizmat kalitlarini faqat tasdiqlangan backend yo'llarida saqlang. |
| Workspace va yuklashlar | Yaratish, ulanish, davom ettirish, bo'lakni qabul qilish va yakunlashda harakat qiluvchi va yozuvga ruxsat bering hamda manzil workspace va oqim bir-biriga tegishli ekanini tekshiring. Klient yuborgan identifikatorlar, rozilik da'volari yoki saqlash yo'llariga ishonmang. |
| Muddat, bekor qilish va yozuvchilar | Himoyalangan amallarda sessiya va resurs ruxsatlarini qayta tekshiring va eskirgan ulanishlarni yoping yoki cheklang. Server boshqaradigan yozuvchi avlodini bering va ishonchli metama'lumot chegarasida eskirgan yozuvchilarni to'sib qo'ying. Yangi ulanish har bir eski yo'lni avtomatik tugatmaydi. Socket'i ochiq qolsa ham, eskirgan yozuvchi muvaffaqiyatsizlikka uchrashi kerak. |
| Xabar va ish yuki chegaralari | Hodisa turi, versiya, maydonlar, ikkilik uzunliklar, vaqt oraliqlari va jamlanma chegaralarni tekshiring. Kutilmagan format o'zgarishlari, haddan katta xabarlar, ziddiyatli bo'laklar va ruxsatsiz yuklash urinishlarini rad eting. Har bir foydalanuvchi va har bir yozuv bo'yicha tezliklar, ulanishlar soni, buferlar va dekompressiya yoki dekodlash ishini chegaralang. |
| Audio va loglar | Lokal kutilayotgan bo'laklar va server spool ma'lumotlarini himoyalang, siyosat bo'yicha muddatini tugating yoki o'chiring va operatsion loglarda audio, maxfiy transkriptlar yoki kalitlardan qoching. Akkaunt o'zgargandan keyin qayta ijroga qayta ruxsat bering. Qaysi provayderlar audio olishi mumkinligi va uni qanday saqlashini ko'rib chiqing. |
| Umumiy chiqish | Ruxsatsiz kirish oshkor qilinishining oldini oling va o'zimizning umumiy ijrodan oldin va davomida tinglovchi ruxsatlarini qayta tekshiring. Auditoriya o'zgarganda eskirgan javoblarni bekor qiling. Maxfiy vazifalar va yozuvlarni umumiy natijalardan tashqarida saqlang. |

[RFC 6455 Origin va xavfsizlik masalalari](https://www.rfc-editor.org/rfc/rfc6455.html), [WHATWG brauzer WebSockets](https://websockets.spec.whatwg.org/), [foydalanuvchi rollari va ruxsat modeli](../requirements/02-user-roles.md).

## 9. Baholash va xato testlari

Brauzer versiyalari, apparat, proxy sozlamalari, format, kadr va bo'lak o'lchamlari, saqlash rejimi, rozilik olingan yoki sintetik test fayllari, tarmoq sharoitlari, parallellik, soat chegaralari va xatolar jadvalini muzlating. Yozish va ijroda monoton vaqt belgilarini yig'ing. Klient va server hodisalarini ID'lar orqali bog'lang va bog'liq bo'lmagan mashina soatlarini ayirmang. Muvaffaqiyatli namunalar bo'yicha p50 va p95'ni, yo'q hodisalar, xatolar va sinovlar sonini alohida hisobot qiling. 04-vazifa chegaralarini taklif sifatida qarang.

| Ssenariy | Taklif qilingan o'lchov yoki invariant |
| --- | --- |
| Qisman transkript, QT-02 | Ibora tugashi yozishga kirganidan birinchi ko'rinadigan mos qisman natijagacha. Taklif: p95 ≤ 2 s. Yo'q yoki noto'g'ri qisman natijalarni sanang va mavjud bo'lsa transport va provayder ulushlarini yozing. |
| Ovozli navbat, QT-03 | Og'zaki savol tugashidan birinchi eshitiladigan javobgacha, gap tugashini aniqlash, RAG, sintez va ijro bilan birga. Taklif: p95 ≤ 3 s. |
| Bo'lib qo'yish, QT-04 | Bo'lib qo'yish boshlanishidan eski javobning oxirgi eshitiladigan namunasigacha. Taklif: p95 ≤ 500 ms. Bekor qilishdan keyin kech TTS kiriting va eskirgan chiqish chiqarib tashlanishini tekshiring. |
| Yetkazish va tasdiqlar | Yozilgan, lokal saqlangan, yuborilgan, ishonchli saqlangan va yo'q baytlar va ketma-ketliklarni sanang. Tasdiqlarni tashlang va takrorlang, bo'laklarni qayta yuboring, ziddiyatlar kiriting va teshiklar yetkazing. Ishonchli oraliqlarni solishtiring va yakuniy qabul qilingan mazmunni tekshiring. |
| Qayta ulanish, sahifa yangilanishi, to'xtatish | Yozish davomida tarmoqni uzing, sahifani yangilang va lokal saqlashdan oldin va keyin to'xtating. Mavjud bo'laklar, alohida qayta boshlash epoxalari, bo'shliqlar va davom ettirilgan ruxsatni tekshiring. |
| Butunlik va ko'p soatlik qayta ishlash, QT-05 va QT-06 | Bo'lak va epoxa checksum'lari, davomiylik va audio nuqtalarini test fayllari bilan solishtiring. Taklif qilingan ≥ 3 soatlik test faylidan foydalaning va xotira, vaqtinchalik joy, moslashtirish va takroriy keyingi natijalarni hisobot qiling. Taklif qilingan p95 absolyut moslashtirish xatosi ≤ 1 s. |
| Server yoki worker ishdan chiqishi | Obyekt yozilishidan oldin, obyektdan keyin lekin metama'lumotdan oldin, saqlashdan keyin lekin tasdiqdan oldin va yakunlash hamda STT qayta ishlash paytida ishdan chiqaring. Ishonchli tiklanish va bitta amaldagi yakunlashni tekshiring. |
| O'tkazish kengligi, sekin provayderlar va kvota | O'tkazish kengligini production tezligidan pastga cheklang. STT va TTS'ni kechiktiring yoki xato berdiring. Brauzer kvotasi va server navbatlarini tugating. Chegaralangan buferlar, pasayish haqida xabar va har qanday uzilish oshkor qilinishini kuzating. |
| Ruxsatlar va bir vaqtdagi ulanishlar | Yozish va javob o'rtasida ruxsatni bekor qiling, boshqa tabni qayta ulang va eskirgan hamda joriy yozuvlarni poyga qildiring. To'silgan qabul va noto'g'ri auditoriyalarga yangiroq umumiy audio yetkazilmasligini tekshiring. |

Avtomatik testlar pullik chaqiruvlarsiz deterministik soxta yozuv ma'lumotlari, provayder mock'lari, saqlashga xato kiritish va qayta ijro test fayllaridan foydalanadi. Brauzer qabuli alohida tarzda qo'llab-quvvatlanadigan brauzerlarda haqiqiy ruxsatlar, MIME chiqishi, fon xatti-harakati, saqlashdan chiqarib tashlash va sahifa yangilanishi yoki to'xtatishni tekshiradi. Haqiqiy provayder kodeklari, kechikish, xato va bekor qilish ma'nolarini kelishilgan ma'lumotlar va byudjet qoidalari bo'yicha ruxsat berilgan muhitda tekshiring. Hech qanday kuzatilgan natija da'vo qilinmaydi. [Nofunksional talablar va maqsadlar matritsasi](../requirements/04-non-functional-requirements.md).

## 10. Kuzatuvchanlik va ochiq qarorlar

| Soha | Mavjud havolalar |
| --- | --- |
| Yozib olish, formatlar va tiklanish | `FR-CAP-001`, `FR-CAP-003`, `FR-CAP-005`, `FR-CAP-006`, `FR-CAP-007`, `FR-MED-002`, `FR-MED-004`, `NFR-REL-001`, `NFR-DUR-001`, `NFR-DUR-002`, `NFR-CONS-001`, `UF-004`, `UF-006`, `UF-007`, `UF-009` |
| Jonli nutq va yordamchi | `FR-STT-001`, `FR-STT-003`, `FR-AST-001`, `FR-AST-002`, `FR-AST-004`, `FR-REP-001`, `FR-REP-003`, `NFR-PERF-002`, `NFR-AIQ-009`, `NFR-PRIV-005`, `UF-017`, `UF-018` |
| Himoya va qabul | `FR-ACL-001`, `FR-ACL-005`, `NFR-SEC-001`, `NFR-SEC-003`, `NFR-SCALE-002`, `NFR-TEST-001`, `NFR-TEST-002`, `UF-020` |

| Qaror | Tanlashdan oldin tekshiruv |
| --- | --- |
| DEC-004 | Ulanish kaliti va yozuvchi egaligi modellarini solishtirish. Origin'lararo so'rovlar, rol muddati tugashi, akkaunt almashishi va eskirgan yozuvchi poygalarini sinash. |
| DEC-005 | Lokal audio va provayder nusxalari uchun rozilik, qayta ijro, saqlash va o'chirish qoidalarini tasdiqlash. Umumiy ovoz oshkor qilish chegaralarini sinash. |
| DEC-006 | Qo'llab-quvvatlanadigan brauzer va qurilma kombinatsiyalarida MediaRecorder, AudioWorklet, kodlangan epoxa tiklanishi va IndexedDB yoki OPFS'ni sinash. LiveKit va extension yozuvini alohida tekshirish. |
| DEC-009 | Bo'lib qo'yish shartlari, chiqishni to'sish, qayta ulanish konteksti va umumiy auditoriya identifikatori hamda qayta tekshiruvni hal qilish. |
| DEC-011 | Gateway va worker sig'imlari, aniq ishonchlilik chegarasi, saqlashni solishtirish, bo'lak va tasdiq oynalari, navbat chegaralari, timeout va qayta urinish siyosatini benchmark qilish. |
| DEC-013 | Haqiqiy brauzer, joylashtirish va provayder qabul sozlamasi, ruxsat berilgan test fayllari va test kalitlarini kelishish. |

[Funksional talablar](../requirements/03-functional-requirements.md), [foydalanuvchi oqimlari](../requirements/05-user-flows-and-edge-cases.md), [qarorlar reyestri](../requirements/06-mvp-and-stretch-goals.md).

## 11. Texnik himoya savollari

| Savol | Qisqa javob |
| --- | --- |
| Nega mustaqil ovoz uchun WebSocket? | U xonani talab qilmasdan majburiy ikki tomonlama yo'l orqali uzluksiz ikkilik audio yuklash va yordamchi hodisalarini qo'llab-quvvatlaydi. |
| Nega o'zimizning uchrashuvlar uchun LiveKit va WebRTC? | WebRTC interaktiv media yetkazishni hal qiladi, LiveKit esa xona va trek infratuzilmasini beradi. |
| SSE ikki tomonlamami? | EventSource server hodisalarini javob orqali yetkazadi. Audio yuklash alohida kanal talab qiladi. |
| WebSocket handshake nimani autentifikatsiya qiladi? | U protokol upgrade'ni o'rnatadi. Ilova autentifikatsiyasi alohida qoladi. |
| WebSocket kadrlari va ilova bo'laklari tengmi? | Xabar kadrlarga bo'linishi mumkin, media bo'laklari esa ilova belgilagan birlik. |
| TCP server saqlaganini isbotlaydimi? | U ulanishda yetkazilgan baytlarni tartiblaydi. Ishonchli ilova holati alohida tasdiqni talab qiladi. |
| Nega timeslice'ni audio soati sifatida ishlatmaslik kerak? | Yuborish oraliqlari siljishi mumkin. Namunalar soni yoki dekodlangan manba vaqt belgilaridan foydalaning. |
| Yozilgan blob'larni doim mustaqil ijro qilsa bo'ladimi? | Ba'zilari o'z yozuv kontekstidagi sarlavhalar va oldingi bo'laklarga bog'liq. |
| Nega sahifa yangilangandan keyin epoxa boshlanadi? | Yangi enkoder yoki soat media siljishlari va konteyner ishga tushirilishining talqinini o'zgartiradi. |
| Tasdiq yo'qolsa nima bo'ladi? | Ishonchli oraliqlarni solishtiring va hal qilinmagan bo'laklarni asl identifikatorlari bilan qayta yuboring. |
| Ziddiyatli takror bilan qanday ishlanadi? | Almashtirishni rad eting, saqlangan baytlarni qoldiring va ziddiyat haqida xabar bering. |
| Nega object storage + manifest avtomatik atomar emas? | Ular odatda alohida saqlanadi va solishtirishni talab qiladigan ishdan chiqish oynalarini qoldiradi. |
| IndexedDB to'xtatishdan tiklanishni kafolatlay oladimi? | Faqat brauzer saqlash xatti-harakati bo'yicha saqlangan va qolgan ma'lumotni tiklash mumkin. |
| bufferedAmount nimani o'lchaydi? | Uzatishni kutayotgan brauzer yuborish navbati baytlarini, server navbati yoki saqlashni emas. |
| Nega yuqori va past suv belgilarini birlashtirish kerak? | Gisterezis bitta chegara yaqinida qayta-qayta pauza va davom ettirishdan saqlaydi. |
| Server eskirgan tabning yozishiga qanday yo'l qo'ymaydi? | Ruxsatni qayta tekshirish va saqlash chegarasida eski yozuvchi avlodlarini to'sish orqali. |
| Nega asinxron handler baribir to'xtab qolishi mumkin? | Uning event loop'idagi bloklovchi dekodlash, inference yoki sinxron I/O bog'liq bo'lmagan socket'larni kechiktiradi. |
| HTTP CORS o'zi WebSocket upgrade'ni himoya qiladimi? | WebSocket Origin'ni tekshiring va foydalanuvchini mustaqil autentifikatsiya qiling. |
| Bo'lib qo'yish uchun TTS'ni bekor qilish yetarlimi? | Klient ijrosini to'xtating, buferdagi va kech chiqishni tashlang va qo'llab-quvvatlansa yuqorida bekor qiling. |
| Tiklash nimani hech qachon qaytara olmaydi? | Umuman yozilmagan audioni yoki barcha tiklasa bo'ladigan saqlashdan yo'qolgan avval yozilgan baytlarni. |
