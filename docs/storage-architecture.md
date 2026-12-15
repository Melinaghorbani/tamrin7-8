# معماری ذخیره‌سازی داده (Storage Architecture) — فصل ۷

> **پروژه:** Smart Team Task Manager  
> **الگوی ذخیره‌سازی:** Polyglot Persistence (ذخیره‌سازی چندگانه متناسب با ماهیت داده)  

---

## ۱. تفکیک داده‌ها (Data Classification)

در سیستم **Smart Team Task Manager** داده‌ها بر اساس ساختار، تراکنش‌پذیری و الگوی دسترسی (Access Pattern) به سه دسته مجزا تفکیک می‌شوند:

| دسته داده | نمونه‌ها در پروژه | ویژگی کلیدی | فناوری پیشنهادی |
| :--- | :--- | :--- | :--- |
| **۱. داده اصلی و ساختاریافته (Core Relational Data)** | حساب‌های کاربری (`users`)، تیم‌ها (`teams`)، تسک‌ها (`tasks`)، نقش‌های دسترسی (`roles`) | نیاز به Schema ثابت، روابط Foreign Key قوی، و تضمین **ACID** در تراکنش‌ها | **PostgreSQL (SQL)** |
| **۲. حافظه موقت و کش (Cache & Ephemeral Data)** | کش لیست تسک‌های پرتکرار، نشست‌های فعال (Sessions)، شمارنده‌های **Rate Limiting** برای لاگین و AI | نیاز به سرعت بسیار بالا (In-Memory)، ساختار Key-Value و قابلیت **TTL / Expiration** | **Redis (Key-Value Cache)** |
| **۳. داده‌های متغیر و نیمه‌ساختاریافته (Flexible / Metadata & Logs)** | لاگ‌های ممیزی (Audit Logs)، تاریخچه تغییرات تسک، پاسخ‌ها و متادیتای پیشنهادهای AI، پیوست‌های سفارشی | ساختار انعطاف‌پذیر (Dynamic Schema)، حجم بالا و بدون نیاز به JOIN پیچیده | **MongoDB (Document DB)** |

---

## ۲. دیاگرام معماری ذخیره‌سازی (Polyglot Persistence Diagram)

```mermaid
flowchart LR
    API["Back-End API<br/>(FastAPI Modular Monolith)"]

    subgraph CoreSQL ["1. داده اصلی (ACID & Relational)"]
        PG[("PostgreSQL<br/>Users, Teams, Tasks, RBAC")]
    end

    subgraph FastCache ["2. کش و داده‌های موقت (In-Memory)"]
        RD[("Redis Cache<br/>Rate Limit, Sessions, Task List Cache (TTL)")]
    end

    subgraph FlexNoSQL ["3. داده‌های متغیر و لاگ (Document Store)"]
        MG[("MongoDB<br/>Audit Logs, Task Activity History, AI Metadata")]
    end

    API -->|"Parameterized SQL / ORM<br/>(Primary Persistence)"| PG
    API -->|"Fast Lookup / Cache-Aside<br/>(TTL & Rate Limiting)"| RD
    RD -.->|"Cache Miss -> Fetch & Populate"| PG
    API -->|"Async Append / Flexible JSON<br/>(Variable Schema)"| MG
```

---

## ۳. توجیه فنی انتخاب فناوری‌ها (Why SQL, Redis, and MongoDB?)

1. **چرا PostgreSQL (SQL) برای داده‌های اصلی؟**
   * اطلاعات کاربران، تیم‌ها و وضعیت تسک‌ها دارای روابط دقیق (`User -> Team -> Task`) هستند و به یکپارچگی ارجاعی (Referential Integrity) و تراکنش‌های اتمیک (ACID) نیاز دارند.
   * عملیات فیلتر ترکیبی (`status`, `priority`, `assignedTo`) با ایندکس‌گذاری استاندارد SQL کارایی بسیار بالایی دارد.

2. **چرا Redis برای Cache و Rate Limiting؟**
   * برای جلوگیری از حملات Brute-Force روی `POST /api/users/login` و محدودسازی مصرف روی `POST /api/ai/suggest-priority` (که در فصل ۶ شناسایی شد)، وجود یک شمارنده سریع در حافظه با قابلیت انقضای خودکار (TTL) ضروری است.
   * Redis بار کوئری‌های تکراری روی PostgreSQL را کاهش می‌دهد، اما **جایگزین پایگاه داده اصلی و Backup نیست**.

3. **چرا MongoDB (Document DB) برای داده‌های متغیر؟**
   * داده‌هایی مانند تاریخچه تغییرات (Activity Feed)، متادیتای سفارشی تسک‌ها و لاگ درخواست‌ها/پاسخ‌های AI ساختار ثابتی ندارند و با تکامل سیستم تغییر می‌کنند. ذخیره آن‌ها به صورت Document در MongoDB از تغییر مداوم Schema در PostgreSQL جلوگیری می‌کند.
