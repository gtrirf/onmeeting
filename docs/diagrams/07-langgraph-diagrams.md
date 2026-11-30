# LangGraph diagrammalari

**Nimani ko'rsatadi:** uchta LangGraph workflow'i, ularning qadamlari, qarorlari va qayerda pauza qilishi, saqlashi yoki qayta urinishi. Har bir graph alohida ishlaydi ([06-tadqiqot](../research/06-langgraph-and-ai-workflows.md), [ADR-0005](../adr/0005-core-technology-stack.md)).

Belgilar:
- yumaloq quti: boshlanish yoki tugash;
- romb: qaror;
- to'q sariq punktir quti: **inson uchun pauza**;
- punktir strelka: **qayta urinish**.

Holat har bir qadamdan keyin PostgreSQL'ga saqlanadi (`PostgresSaver`, sync durability), shuning uchun ishdan chiqqandan keyin oxirgi tugagan qadamdan davom etadi.

## 1. Meeting Intelligence (uchrashuv tahlili)

Transkriptni tekshirilgan topilmalar, JSON transkript va xulosa audiosiga aylantiradi. AI Worker'da ishlaydi.

```mermaid
flowchart TB
    start([Boshlanish]) --> load["Transkript versiyasini yuklash"]
    load --> extract["Topilmalarni ajratib olish<br/>xulosa, qarorlar, vazifalar, xavflar"]
    extract --> quote["Iqtibos borligini tekshirish<br/>spiker va vaqt transkriptdan"]
    quote --> meaning["Ma'no da'voni qo'llashini tekshirish"]
    meaning --> ok{"Tekshirildimi?"}
    ok -->|"ha"| save["Topilmalar to'plamini saqlash"]
    ok -->|"yo'q, urinish qoldi"| extract
    ok -->|"yo'q, urinishlar tugadi"| mark["Tasdiqlanmagan deb belgilash"]
    mark --> save
    save --> files["JSON transkript<br/>va MP3 xulosani yozish"]
    files --> done([Tugash])

    linkStyle 6 stroke:#f59e0b,stroke-dasharray:5 5
    classDef step fill:#2563eb,stroke:#1e40af,color:#fff
    classDef save fill:#14532d,stroke:#22c55e,color:#fff
    class load,extract,quote,meaning,mark step
    class save,files save
```

| Saqlanadigan holat | Misol |
| --- | --- |
| Qaysi uchrashuv va versiya | `meeting_id`, `revision_id` |
| Taklif qilingan topilmalar | da'vo, iqtibos, segment ID'lari |
| Tekshiruv natijalari | iqtibos topildi, ma'no belgisi |
| Qayta urinish hisoblagichi | har bir topilma uchun urinishlar (cheklangan) |

## 2. Assistant (matnli savollar)

Savolga manbalar bilan javob beradi. Realtime Gateway'da ishlaydi. "Tinglash" (text to speech) javobdan keyin alohida chaqiruv.

```mermaid
flowchart TB
    start([Savol]) --> scope["Foydalanuvchi va workspace'ni tekshirish"]
    scope --> kind{"Savol uchrashuvlar yoki hujjatlar haqidami?"}
    kind -->|"yo'q"| decline["Xushmuomalalik bilan rad etish"]
    kind -->|"ha"| search["Ruxsat berilgan parchalardan qidirish"]
    search --> enough{"Dalil yetarlimi?"}
    enough -->|"ha"| answer["Manbalar bilan javob yozish"]
    enough -->|"yo'q"| unsure["Nima yetishmayotganini aytish"]
    answer --> check["Har bir manbani tekshirish"]
    check --> done([Javob])
    unsure --> done
    decline --> done

    classDef step fill:#2563eb,stroke:#1e40af,color:#fff
    class scope,search,answer,check,unsure,decline step
```

| Saqlanadigan holat | Misol |
| --- | --- |
| Savol va workspace | matn, `workspace_id` |
| Topilgan parchalar | manbali chunk ID'lari |

## 3. Recap Approval (recap tasdig'i)

Recap emailni faqat Owner tasdiqlagandan keyin va faqat bir marta yuboradi. Integration Worker'da ishlaydi.

```mermaid
flowchart TB
    start([Recap taklif qilindi]) --> prepare["Emailni tayyorlash<br/>xulosa, qarorlar, vazifalar"]
    prepare --> store["So'rov versiyasini saqlash"]
    store --> wait["Owner'ni kutish<br/>(pauza)"]
    wait --> decision{"Owner qarori"}
    decision -->|"rad etildi"| stop([Tugash, hech narsa yuborilmadi])
    decision -->|"tahrirlandi"| store
    decision -->|"tasdiqlandi"| recheck{"Hali ham ruxsat bormi va o'zgarmaganmi?"}
    recheck -->|"yo'q"| blocked([Tugash, bloklandi])
    recheck -->|"ha"| claim["Yuborishni bir marta band qilish"]
    claim --> send["SMTP orqali yuborish"]
    send --> result{"Natija"}
    result -->|"yuborildi"| record["Yuborildi deb belgilash"]
    result -->|"timeout"| reconcile["Har qanday qayta urinishdan oldin tekshirish"]
    reconcile -.->|"yuborilmagan"| send
    reconcile -->|"allaqachon yuborilgan"| record
    record --> done([Tugash])

    classDef step fill:#2563eb,stroke:#1e40af,color:#fff
    classDef pause fill:#fff7ed,stroke:#f59e0b,color:#92400e,stroke-width:2px,stroke-dasharray:5 5
    classDef save fill:#14532d,stroke:#22c55e,color:#fff
    class prepare,claim,send,reconcile step
    class wait pause
    class store,record save
```

| Saqlanadigan holat | Misol |
| --- | --- |
| So'rov va versiya | `request_id`, `version`, `payload_hash` |
| Owner qarori | tasdiqlandi, rad etildi, tahrirlandi |
| Yuborish yozuvi | idempotency key, yuborildi yoki noma'lum |

- **Pauza.** Pauza LangGraph `interrupt()`'dan foydalanadi. Davom ettirilganda graph davom ettirish xabariga ishonish o'rniga Owner qarorini ma'lumotlar bazasidan qayta yuklaydi.
- **Qayta ishga tushish.** Kutish paytida qayta ishga tushish so'rovni kutish holatida qoldiradi va hech narsa yuborilmaydi.
