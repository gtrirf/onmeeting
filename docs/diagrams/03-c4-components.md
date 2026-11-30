# C4 3-daraja — Komponentlar (Component)

**Nimani ko'rsatadi:** muhim mantiq joylashgan to'rtta konteyner ichidagi asosiy qismlar. Har bir diagramma yuqoridan pastga o'qiladi. Web App, ma'lumotlar omborlari va Lokal AI'ning komponent ko'rinishi yo'q, chunki ularning ichki tuzilishi bizning dizaynimiz emas.

## 1. API

Har bir so'rov biror modulga yetishidan oldin bir xil kirish va ruxsat tekshiruvidan o'tadi.

```mermaid
flowchart TB
    web["Web App"] --> routers["<b>API Routers</b>"]
    hooks["Attendee webhook'lari"] --> routers
    routers --> auth["<b>Kirish va ruxsatlar</b><br/>foydalanuvchi · workspace · rol"]
    auth --> modules["<b>Modullar</b><br/>Workspace'lar · Uchrashuvlar · Transkriptlar<br/>Topilmalar · Natijalar · Tasdiqlar<br/>Hujjatlar va qidiruv · Webhook'lar · Job'lar"]
    modules --> repos["<b>Repozitoriylar</b><br/>doim workspace bo'yicha filtrlanadi"]
    repos --> data[("PostgreSQL · Redis · Object Storage")]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef key fill:#1e3a8a,stroke:#3b82f6,color:#fff
    classDef ext fill:#64748b,stroke:#475569,color:#fff
    class routers,modules ours
    class auth,repos key
    class web,hooks,data ext
```

## 2. Realtime Gateway

Bitta kirish nuqtasi ortida ikkita mustaqil oqim.

```mermaid
flowchart TB
    web["Web App"] --> ws["<b>WebSocket Handler</b>"]
    ws --> session["<b>Sessiya va ruxsatlar</b>"]
    session --> chunk["Audio bo'laklari"]
    chunk --> buffer["Saqlash va tasdiqlash"]
    buffer --> recover["Qayta ulanishda tiklash"]
    recover --> finish["Yozishni tugatish<br/>qayta ishlashni boshlash"]
    session --> question["Matnli savol"]
    question --> answer["Yordamchi<br/>LangGraph"]
    answer --> search["Manbali qidiruv"]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef key fill:#1e3a8a,stroke:#3b82f6,color:#fff
    classDef ext fill:#64748b,stroke:#475569,color:#fff
    class chunk,buffer,recover,finish,question,answer,search ours
    class ws,session key
    class web ext
```

Ovozli javoblar va bo'lib qo'yish (barge-in) keyinga qoldirilgan (DEC-016).

## 3. Media Worker

Yozuvdan spikerli transkriptgacha bitta to'g'ri pipeline.

```mermaid
flowchart TB
    job["Media job"] --> check["Faylni tekshirish"]
    check --> ffmpeg["Audioni tayyorlash<br/>FFmpeg"]
    ffmpeg --> split["Pauzalarda bo'lish"]
    split --> stt["Nutqni matnga aylantirish"]
    stt --> speakers["Spikerlar<br/>diarization, ismlar, ro'yxatdan o'tkazish"]
    speakers --> align["Vaqt belgilarini tuzatish"]
    align --> save["Transkriptni saqlash"]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef done fill:#14532d,stroke:#22c55e,color:#fff
    class job,check,ffmpeg,split,stt,speakers,align ours
    class save done
```

## 4. AI Worker va Integration Worker

AI Worker natijalarni tayyorlaydi. Integration Worker — biror narsa OnMeeting'dan tashqariga chiqadigan yagona joy.

```mermaid
flowchart TB
    ai["<b>AI Worker</b>"] --> extract["Topilmalarni ajratib olish<br/>LangGraph"]
    extract --> verify["Iqtiboslarni tekshirish"]
    verify --> findings["Topilmalarni saqlash"]
    ai --> files["JSON transkript<br/>+ MP3 xulosa"]
    ai --> index["Qidiruv uchun indekslash"]

    int["<b>Integration Worker</b>"] --> bot["Attendee botini yuborish"]
    bot --> imp["Yozuvni import qilish"]
    int --> approve["Tasdiqni kutish<br/>LangGraph"]
    approve --> send["Recap emailni yuborish<br/>aynan bir marta"]

    classDef ours fill:#2563eb,stroke:#1e40af,color:#fff
    classDef key fill:#1e3a8a,stroke:#3b82f6,color:#fff
    classDef done fill:#14532d,stroke:#22c55e,color:#fff
    class extract,verify,bot,approve ours
    class ai,int key
    class findings,files,index,imp,send done
```

Ranglar: to'q ko'k — kirish yoki umumiy qadam, yashil — natijani saqlaydigan yoki yetkazadigan qadam.
