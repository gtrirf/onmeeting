# OnMeeting tizim arxitekturasi yo'nalishi

Arxitektura yo'nalishi · 2-bosqich uchun kirish ma'lumoti, 2026-12-01 da amaldagi holat qo'shilgan

Bu hujjat [ADR-0001](../adr/0001-modular-monolith-architecture.md), [ADR-0002](../adr/0002-hybrid-ai-provider-architecture.md), [ADR-0003](../adr/0003-livekit-plane-and-recall-integrations.md), [ADR-0004](../adr/0004-native-tasks-module.md), [ADR-0005](../adr/0005-core-technology-stack.md) va [ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)dagi qabul qilingan yo'nalishni batafsil ochib beradi. Modul nomlari, jarayon nomlari, navbat nomlari va Compose tuzilishi — 2-bosqichda ko'rib chiqish uchun **takliflar**. Bu hujjat talab qilinadigan C4, sequence, ER va LangGraph dizayn to'plamining o'rnini bosmaydi ([asl topshiriq](../requirements/original-task.md) § 3). Diagramma tushuntirish uchun.

## 0. Amalda ishlayotgan arxitektura (2026-12-01)

Birinchi ishlaydigan versiya quyidagi bo'limlardagi takliflardan soddaroq qurilgan ([ADR-0014](../adr/0014-phase-a-implementation-baseline.md)). 1–8-bo'limlar dastlabki taklif sifatida saqlangan.

### Jarayonlar

| Jarayon (Compose servisi) | Nima ishlaydi | Mas'uliyati |
| --- | --- | --- |
| `web` | React build + nginx (3000-port) | Brauzer ilovasi. Faqat statik fayllar beriladi. |
| `api` | FastAPI, uvicorn (8080-port) | REST, JWT, ruxsat, fayl yuklash, imzolangan media havolalari va Range bilan oqim (`/api/media/...`), Attendee webhook'lari, ishtirokchilar ovozi websocket'i (`/ws/attendee/audio/{id}`). Ishga tushganda migratsiyalarni qo'llaydi. |
| `worker` | Celery worker (barcha vazifalar) | Meeting Intelligence graph'i, hujjatlarni indekslash, bot polling vazifasi. |
| `beat` | Celery beat | Har 20 soniyada faol botlarni tekshirish va qotib qolgan meeting'larni qayta navbatga qo'yish. |
| `db` | PostgreSQL 17 + pgvector | Ilova jadvallari, vektorlar, LangGraph checkpoint'lari. |
| `redis` | Redis | Celery broker, graph'ning joriy qadami (UI uchun). |
| `minio` | MinIO (`latest`, qotirilmagan) | Yozuvlar, ishtirokchilar ovozi bo'laklari, hujjatlar, ovozli xulosalar. |
| Attendee | Kompaniya joylashtirgan nusxa (`attendee.i37.uz`) | Meeting botlari ([ADR-0013](../adr/0013-attendee-integration-in-practice.md)). |
| Kompaniya AI serveri | `api.zehnmind.com` | STT, diarizatsiya, TTS, LLM, embedding, rerank ([ADR-0012](../adr/0012-company-ai-server-provider.md)). |

Taklifdan farqlar:
- `proxy`, `realtime`, `worker-media/ai/integrations` va lokal inference konteynerlari **yo'q**;
- websocket va media oqimi `api` ichida;
- barcha fon ishlari bitta `worker` da.

### Kod paketlari

| Paket | Taklif qilingan modul (3-bo'lim) |
| --- | --- |
| `api/auth.py`, `api/workspaces.py`, `api/deps.py`, `core/security.py` | Identifikatsiya, workspace'lar, ruxsat |
| `api/meetings.py`, `services/meetings.py`, `services/participant_audio.py`, `api/streams.py` | Uchrashuvlar va yozib olish |
| `services/audio.py` | Media qayta ishlash |
| `services/speakers.py` | Transkriptlar va spikerlar |
| `services/findings.py`, `graphs/meeting.py` | Uchrashuv tahlili |
| `api/media.py`, `core/storage.py` | Natijalar va yetkazish (faqat platforma ichida) |
| `api/documents.py`, `services/documents.py`, `services/knowledge.py` | Bilimlar va qidiruv |
| `api/chat.py`, `graphs/assistant.py`, `services/chat.py` | Yordamchi |
| `integrations/zehn.py` | AI provider gateway (bitta provayder) |
| `integrations/attendee.py`, `api/webhooks.py` | Integratsiyalar |
| `worker.py` | Fon vazifalari va jadval |

"Tasdiqlar va amallar" moduli yo'q ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)). Tranzaksion outbox ishlatilmagan: vazifalar commit'dan keyin to'g'ridan-to'g'ri Celery'ga yuboriladi. Takroriy yuborish xavfini graph'ning idempotent qadamlari va shartli UPDATE kamaytiradi.

### Topologiya

```mermaid
flowchart LR
    Browser["Brauzer"] --> Web["web: nginx + React"]
    Browser --> API["api: FastAPI"]
    API --> PG[("db: PostgreSQL + pgvector")]
    API --> RD[("redis")]
    API --> S3[("minio")]
    RD --> Worker["worker: Celery + LangGraph"]
    Beat["beat"] --> RD
    Worker --> PG
    Worker --> S3
    Worker --> Attendee["Attendee (attendee.i37.uz)"]
    Worker --> AI["Kompaniya AI serveri"]
    API --> Attendee
    API --> AI
    Attendee -.->|"ishtirokchilar ovozi (wss, ngrok)"| API
```

## 1. Arxitektura qisqacha

| Qabul qilingan yo'nalish | OnMeeting uchun ma'nosi |
| --- | --- |
| Modulli monolit | Bitta Python kod bazasi va bitta FastAPI backend; ichki modullar o'z ma'lumotlariga egalik qiladi va xizmat interfeyslarini beradi. |
| Alohida worker jarayonlari | Xuddi shu kod bazasi batch, integratsiya va rejalashtirilgan ishlar uchun qo'shimcha kirish nuqtalarini ishga tushiradi, har biri o'z navbatlarini o'qiydi. |
| Mustaqil AI inference | Lokal modellar alohida konteynerlarda ishlaydi va har bir imkoniyat uchun konfiguratsiya bilan tanlanadi. Bulut provayderlariga xuddi shu port'lar orqali murojaat qilinadi. |
| Mustaqil tashqi xizmatlar | LiveKit (server va Egress) o'zining joylashtirishi sifatida ishlaydi. Attendee mustaqil joylashtirilgan, o'zimiz joylashtirgan meeting bot xizmati sifatida ishlaydi ([ADR-0006](../adr/0006-attendee-meeting-bot-provider.md)). |
| Vazifalarni boshqarish | **Olib tashlangan (2026-11-27, [ADR-0007](../adr/0007-phase-a-scope-refocus.md)).** ADR-0004 almashtirilgan. Tekshirilgan vazifalar meeting sahifasida ko'rsatiladi (recap email 2026-12-01 da olib tashlangan, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)). |
| Phase A va Phase B | Phase A tashqi meeting bot orqali yozib olish, jonli mikrofon, yuklash, tekshirilgan tahlil, natija fayllari va yetkazishni beradi. LiveKit orqali o'zimizning uchrashuvlar Phase B, Phase A ularga to'sqinlik qilmasligi kerak. |
| Bitta repozitoriy, Docker Compose | Uch haftalik yetkazish uchun bitta repozitoriyda ilova kodi, konfiguratsiya va Compose fayllari. |
| Muddatidan oldin mikroservislar yo'q | Ajratib olish uchun yangi ADR'da yozilgan operatsion sabab kerak. |

## 2. Jarayonlar ro'yxati (taklif)

| Jarayon yoki xizmat | Nimadan quriladi | Mas'uliyati | Ish yuki turi |
| --- | --- | --- | --- |
| `web` | Frontend kod bazasi | Brauzer ilovasi | Statik yoki SSR |
| `proxy` | Reverse proxy image (nomzodlar: Nginx, Caddy yoki Traefik) | TLS, marshrutlash, WebSocket upgrade, himoyalangan media yetkazish | Chekka (edge) |
| `api` | OnMeeting backend | FastAPI REST, autentifikatsiya, ruxsat, tasdiq qarorlari, job yuborish | Interaktiv so'rov-javob |
| `realtime` | OnMeeting backend, alohida kirish nuqtasi | Jonli yozuvni qabul qiluvchi WebSocket va manbali matnli yordamchi sessiyalari. Ovozli navbatlar va bo'lib qo'yish keyinga qoldirilgan (DEC-016). | Real vaqt va kechikishga sezgir |
| `worker-media` | OnMeeting backend | Mediani tekshirish, normallashtirish, bo'laklash, batch STT va diarization'ni boshqarish, moslashtirish | Batch, uzoq davom etadigan |
| `worker-ai` | OnMeeting backend | Meeting Intelligence graph, hujjatlarni tahlil qilish va indekslash, versiyalardan keyin qayta tekshirish | Batch, modelga bog'liq |
| `worker-integrations` | OnMeeting backend | Tasdiqni bajarish (tasdiqlangan recap email), Attendee bot hayot sikli, yozuvni import qilish va solishtirish, LiveKit Egress tugashini qayta ishlash | Side-effect va tashqi I/O |
| `scheduler` | OnMeeting backend | Davriy tekshiruvlar: osilib qolgan job'larni tiklash, tasdiqni davom ettirishni solishtirish, provayder bilan solishtirish, saqlash muddati va checkpoint'larni tozalash | Davriy |
| `meeting-agent` (Phase B) | OnMeeting backend, nomzod sifatida LiveKit Agents | O'zimizning xonalardagi AI ishtirokchi, gapirishdan oldin auditoriya tekshiruvi bilan | Real vaqtdagi media sessiya |
| `postgres` | PostgreSQL image | Ilova ma'lumotlari, pgvector, LangGraph checkpoint'lari ([ADR-0005](../adr/0005-core-technology-stack.md)) | Ma'lumotlar |
| `redis` | Redis | Celery broker, kesh, muvofiqlashtirish va bekor qilish signallari. Haqiqat manbai emas. | Ma'lumotlar |
| `object-storage` | S3-mos ombor (ochiq, ADR-0005 ga qarang) | Asl media, hujjatlar, hosila audio, Egress natijalari | Ma'lumotlar |
| `inference-*` | Model xizmat qiluvchi image'lar | Lokal AI inference ([gibrid AI provayder arxitekturasi](02-hybrid-ai-provider-architecture.md)ga qarang) | AI inference |
| `livekit`, `livekit-egress` | LiveKit image'lari | O'zimizning uchrashuvlar va yozib olish | Tashqi, mustaqil joylashtirilgan |
| Attendee | Rasmiy Attendee joylashtirishi: development'da alohida Compose loyihasi, production'da Kubernetes | Tashqi meeting botlar va yozib olish | Tashqi, mustaqil joylashtirilgan |

`realtime`'ni `api`'dan ajratish taklif qilinadi, chunki ovozli navbatlar va jonli yozish sekin REST handler'lar yoki CPU'ni ko'p yeydigan ishlar ortida kutib qolmasligi kerak (`NFR-PERF-002`). Agar dastlabki o'lchovlar to'qnashuv yo'qligini ko'rsatsa, 1-haftada ikkala kirish nuqtasi modul kodini o'zgartirmasdan bitta konteynerda ishlashi mumkin. Bu ochiq qaror.

## 3. Ichki modul chegaralari

| Modul | Nimaga egalik qiladi | Boshqa modullarga nimani beradi |
| --- | --- | --- |
| Identifikatsiya va workspace'lar | Foydalanuvchilar, sessiyalar, workspace'lar, a'zoliklar, taklifnomalar | Joriy foydalanuvchi, a'zolik so'rovlari |
| Ruxsat (avtorizatsiya) | Rollar, ruxsatnomalar, resurs siyosatlari, auditoriya tekshiruvlari | `authorize(principal, action, resource)`, doirasi cheklangan so'rov filtrlari |
| Uchrashuvlar va yozib olish | Uchrashuvlar, yozuvlar, yozib olish sessiyalari, rozilik yozuvlari | Yozib olish hayot sikli, yozuvlarga havolalar |
| Media qayta ishlash | Media fayllar, qayta ishlash job'lari, segmentlar, moslashtirish ma'lumotlari | Job yuborish va holati |
| Transkriptlar va spikerlar | Transkript versiyalari, segmentlar, spiker nomlari, ovoz profillari | Versiyani o'qish, tahrirlash buyruqlari, spikerlarni moslashtirish |
| Uchrashuv tahlili | Topilmalar to'plamlari, topilmalar, tekshiruv yozuvlari | Versiya bo'yicha topilmalar, eskirganlik yangilanishlari |
| Tasdiqlar va amallar | **Olib tashlangan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).** | — |
| Tasks | **Olib tashlangan (2026-11-27).** | — |
| Natijalar va yetkazish | Transkript fayllari, xulosa audiosi | Natijalarni yaratish va ruxsatli yuklab olish ([ADR-0008](../adr/0008-meeting-output-files.md)). Recap email olib tashlangan ([ADR-0011](../adr/0011-remove-recap-email-and-approval.md)). |
| Bilimlar va qidiruv | Hujjatlar, chunk'lar, indeks avlodlari | Havolalar bilan ruxsatli gibrid qidiruv |
| Yordamchi | Suhbatlar va navbatlar. Ovozli sessiya holati keyinga qoldirilgan. | Navbatni bajarish va oqim bilan uzatish |
| AI provider gateway | Provayderlar reyestri, siyosatlar, foydalanish yozuvlari | Imkoniyat port'lari (ADR-0002) |
| Integratsiyalar | LiveKit adapteri va Attendee adapterli meeting bot port'i (muqobillar Recall.ai va Vexa), email yuboruvchi port'i, webhook qabul qutisi (inbox) | Tekshirilgan kiruvchi hodisalar va chiquvchi klient chaqiruvlari |
| Kuzatiluvchanlik va audit | Korrelyatsiya, metrikalar, audit log yordamchilari | Kesishuvchi yordamchi vositalar |

Taklif qilingan chegara qoidalari:

1. Modul faqat o'z jadvallariga yozadi. Boshqa modullar uning xizmat interfeysini chaqiradi.
2. Modullararo faqat-o'qish so'rovlari maqsadli modul egalik qiladigan so'rov funksiyalari orqali o'tadi, shunda ular keyinroq API chaqiruvlariga aylanishi mumkin.
3. Modullararo asinxron ish **tranzaksion outbox**'dan foydalanadi: xuddi shu ma'lumotlar bazasi tranzaksiyasida yozilgan yozuv keyinroq navbatga yuboriladi. Bu hodisalarni ma'lumotlar bilan izchil saqlaydi va kelajakda ajratib olish uchun asosiy "chok" (seam) hisoblanadi.
4. Har bir vendor SDK AI provider gateway yoki integratsiyalar moduli ichida yashaydi.
5. Ruxsat — REST handler'lar, worker'lar va AI tool'lari birdek ishlatadigan yagona modul (`NFR-SEC-006`).

## 4. Tushuntiruvchi topologiya

```mermaid
flowchart LR
    Browser["Brauzer va web ilova"] --> Proxy["proxy"]
    Proxy --> API["api: FastAPI REST"]
    Proxy --> RT["realtime: yozuv va yordamchi WebSocket'lari"]
    subgraph Backend["OnMeeting modulli monoliti: bitta kod bazasi, bir nechta kirish nuqtasi"]
        API
        RT
        WM["worker-media"]
        WA["worker-ai"]
        WI["worker-integrations"]
        SCH["scheduler"]
        MA["meeting-agent, Phase B"]
    end
    subgraph Data["Ma'lumotlar xizmatlari"]
        PG[("postgres")]
        RD[("redis")]
        OS[("object storage")]
    end
    subgraph Local["Lokal inference, har bir imkoniyat uchun ixtiyoriy"]
        IB["batch nutq inference"]
        IR["real vaqtdagi nutq inference"]
        IL["LLM inference"]
        IE["embedding va rerank inference"]
    end
    Cloud["Kompaniya bergan AI API'lari"]
    Backend --> Data
    WM --> IB
    WA --> IL
    WA --> IE
    RT --> IR
    RT --> IL
    RT --> IE
    Backend -.->|"siyosat ruxsat bersa"| Cloud
    LK["LiveKit server va Egress"] --> OS
    MA --> LK
    WI --> Attendee["Attendee meeting bot xizmati"]
    Attendee -.->|"imzolangan webhook'lar"| Proxy
```

## 5. Ish yuki va resurslarni ajratish

| Masala | Taklif qilingan nazorat |
| --- | --- |
| Batch va real vaqt hisoblash | Alohida jarayonlar (`worker-media` va `worker-ai` va boshqa tomonda `realtime`). Batch nutq va real vaqtdagi nutq uchun alohida lokal inference nusxalari. Ovoz yo'li hech qachon batch navbatlaridan o'qimaydi. |
| Navbatlarni ajratish | Media, AI batch, integratsiyalar va rejalashtirilgan tekshiruvlar uchun alohida navbatlar, har birining o'z parallellik chegarasi va bosim signali bilan (`NFR-SCALE-002`). |
| Konteyner chegaralari | Har bir xizmat uchun Compose resurs chegaralari. GPU bo'lsa, Compose qurilma rezervatsiyalari orqali GPU'ga kirish. [Compose GPU support](https://docs.docker.com/compose/how-tos/gpu-support/). |
| Umumiy GPU xavfi | Faqat bitta GPU bo'lsa, batch va real vaqt inference uni talashadi. Variantlar: real vaqt uchun CPU zaxirasi, rejalashtirish ustuvorligi yoki so'rov ustuvorligi bilan vaqt bo'yicha bo'lishilgan bitta server. Apparat ma'lumotiga bog'liq (DEC-011). |
| Side-effect'lar | Tasdiqlangan tashqi amallarni faqat `worker-integrations` bajaradi, bu daftarlar va qayta urinishlarni bir joyda saqlaydi (`NFR-CONS-003`). |
| Meeting botlar | Attendee botlari OnMeeting jarayonlaridan tashqarida, alohida resurs havzasida ishlaydi: development'da har worker'da bitta bot, production'da har bir bot uchun bitta pod, shuning uchun bot yuklamasi `realtime` ovoz kechikishini yomonlashtira olmaydi. |
| Xotira xavfsizligi | Media worker'lari chegaralangan segmentlarni qayta ishlaydi va fayllarni object storage'ga va undan oqim bilan uzatadi (`NFR-PERF-004`, `NFR-COST-002`). |

## 6. Repozitoriy va Compose tuzilishi (taklif)

- Backend, frontend, joylashtirish va hujjatlarni saqlaydigan bitta repozitoriy. Backend ichida 3-bo'limdagi modul chegaralari yuqori darajadagi paketlarga mos keladi.
- Asosiy stack uchun bitta asosiy Compose fayli: `web`, `proxy`, `api`, `realtime`, worker'lar, `scheduler`, `postgres`, `redis` va `object-storage`.
- Ixtiyoriy guruhlar uchun **Compose profillari**: masalan, inference konteynerlari uchun `local-ai`, LiveKit server va Egress uchun `livekit`, Phase B meeting agent uchun `agent`. Shunda har bir yetkazish rejimi faqat o'ziga keraklisini ishga tushiradi.
- **Email** — olib tashlangan (2026-12-01, [ADR-0011](../adr/0011-remove-recap-email-and-approval.md)).
- **Attendee** o'z PostgreSQL va Redis'i bilan, alohida resurs havzasida o'zining development Compose loyihasidan ishlaydi. Uning standart Celery rejimi qayta ishga tushganda botlarni o'chiradi va bitta worker'dagi botlar orasida audioni aralashtirishi mumkin, shuning uchun development har worker'da bitta bot bilan ishlaydi. Webhook'lar `https://` URL talab qiladi, shuning uchun lokal development'ga tunnel yoki lokal ishonchli TLS, yoki yozib olingan hodisalarni qayta ijro qilish kerak. Avtomatik testlar mock provayderdan foydalanadi (`NFR-TEST-001`). Qarang: [Attendee meeting bot integratsiyasi](03-attendee-meeting-bot-integration.md).

## 7. Kelajakda ajratib olish yo'llari

Ajratib olish — maqsad emas, dalilga javob. Quyidagi har bir nomzod yangi ADR'ni oqlaydigan sababni ko'rsatadi.

| Nomzod | Ajratib olish sababi | Keyinroq arzon qoldiradigan yo'l |
| --- | --- | --- |
| `realtime` gateway | Bir vaqtdagi ovozli yoki yozish sessiyalari mustaqil kengaytirishni yoki boshqa runtime'ni talab qiladi | U allaqachon alohida kirish nuqtasi. Sessiya holatini jarayon xotirasida emas, Redis va PostgreSQL'da saqlash. |
| Lokal inference serverlari | Allaqachon alohida. Ular alohida GPU serverlarga ko'chishi mumkin. | Ularga faqat sozlanadigan endpoint'li provider port'lari orqali murojaat qilish. |
| Qidiruv xizmati | Indeks hajmi yoki so'rovlar yuklamasi PostgreSQL sig'imidan oshadi yoki alohida vektor bazasi qabul qilinadi | Barcha qidiruv ichida ruxsat filtrlari qo'llanadigan bilimlar moduli interfeysi orqali o'tadi. |
| Media qayta ishlash | Media o'tkazuvchanligi alohida serverlar yoki avtomatik kengaytirishni talab qiladi | Job'lar allaqachon navbat orqali, idempotent kirishlar va object storage orqali uzatish bilan. |
| Integratsiyalar va webhook qabul qilish | Kiruvchi hodisalar hajmi katta yoki uchinchi tomon kalitlarini ajratish kerak | Kiruvchi webhook inbox jadvali va chiquvchi adapter interfeyslaridan foydalanish. Sirlar shu modul doirasida qoladi. |
| Meeting agent | AI ishtirokchili ko'p bir vaqtdagi o'zimizning xonalar | LiveKit Agents allaqachon yuboriladigan worker'lar sifatida ishlaydi. Ruxsat chaqiruvlarini backend API'lari orqali saqlash. |

Kuchli sabab paydo bo'lmasa, quyidagilar monolitda qolishi kerak: identifikatsiya, ruxsat, tasdiqlar va bajarish daftari. Ularni ajratish eng xavfsizlikka sezgir yo'llardagi lokal tranzaksiyalarni taqsimlangan izchillik muammolariga aylantiradi.

## 8. Kuzatuvchanlik va ochiq masalalar

| Soha | Havolalar |
| --- | --- |
| Jarayonlar modeli va ajratish | `NFR-PERF-002`, `NFR-PERF-003`, `NFR-PERF-004`, `NFR-SCALE-001`, `NFR-SCALE-002`, `NFR-COST-002` |
| Modullik va joylashtirish | `NFR-MAINT-001`, `NFR-MAINT-002`, `NFR-PORT-001`, `NFR-PORT-002` |
| Integratsiyalar va natijalar | `FR-MTG-001` (Phase B), `FR-CAP-003` (Phase B), `FR-CAP-004`, `FR-CAP-008`, `FR-OUT-001`–`FR-OUT-004`, `NFR-INT-001`, `NFR-INT-002`, `NFR-SEC-005` |
| Izchillik va xavfsizlik | `NFR-CONS-003`, `NFR-DUR-002`, `NFR-SEC-002`, `NFR-SEC-006` |

Ochiq masalalar (2026-12-01 holati qavs ichida):

- `api` va `realtime` birga yoki alohida boshlanadimi (DEC-011). (Hozir bitta `api` jarayoni, alohida realtime yo'q.)
- MinIO image manbasi va qotirilgan versiya ([ADR-0005](../adr/0005-core-technology-stack.md): MinIO 2026-11-28 da hal qilingan). (Hali `latest`, qotirilmagan.)
- LiveKit Egress'dan lokal MinIO'ga TLS yo'li (DEC-006).
- Apparat va GPU mavjudligi (DEC-011).
- Meeting agent LiveKit Agents'dan foydalanadimi yoki o'zimizning ishtirokchimi (DEC-002).
- Attendee tekshiruv vazifalari ([Attendee meeting bot integratsiyasi](03-attendee-meeting-bot-integration.md) § 12). (Meet va Teams tasdiqlangan, Zoom kutilmoqda, [ADR-0013](../adr/0013-attendee-integration-in-practice.md).)

[LangGraph va AI workflow'lar tadqiqoti](../research/06-langgraph-and-ai-workflows.md) taklif qilingan uchta graph qayerda ishlashini tasvirlaydi. Amalda ikkita graph bor ([LangGraph diagrammalari](../diagrams/07-langgraph-diagrams.md)). [MVP qarorlar reyestri](../requirements/06-mvp-and-stretch-goals.md).
