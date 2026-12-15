# tamrin7-8
Smart Team Task Manager
> **Course:** Special Topics in Programming (مباحث ویژه در برنامه‌نویسی)  
> **Assignments:** Chapter 3 (Architecture & API) | Chapter 4 (Docker) | Chapter 5 (Testing & CI/CD) | Chapter 6 (Security) | Chapter 7 (Storage & NoSQL) | Chapter 8 (AI Feature & Final Project)  
> **Architecture Pattern:** Modular Monolith  
> **Lead Architect & DevOps:** Melina  
---
📌 Executive Summary
Smart Team Task Manager is a collaborative productivity platform designed for engineering and cross-functional teams. This repository documents the initial baseline architecture and strict RESTful API contracts established during the system design phase.
The architecture adopts the Modular Monolith pattern: it combines the simplicity of single-unit deployment and local developer velocity with high domain cohesion, isolated module boundaries, and zero cross-module database coupling.
---
🏛️ High-Level System Architecture
Modular Monolith Architecture Diagram
The system comprises four principal layers:
Front-End Layer: Single Page Application (SPA) / Mobile Client.
API Gateway & Routing Layer: Cross-cutting concerns (CORS, Rate Limiting, JWT Authentication).
Modular Monolith Backend Application:
Auth Module: Credential authentication, password hashing, JWT generation & verification.
Users Module: User registration, profile management, and role-based access.
Tasks Module: Task lifecycle management, status workflows, priorities, and filtering.
Shared Kernel & Infrastructure: Database abstraction, connection pool, and in-memory event bus.
Database Layer: Relational persistence (PostgreSQL) ensuring ACID transactional guarantees.
```mermaid
flowchart TD
    subgraph ClientLayer ["Client / Presentation Layer"]
        UI["Web SPA / Frontend Client<br/>(React / Vue / Mobile)"]
        HTTPClient["HTTP Client Service<br/>(Axios / Fetch with JWT Interceptors)"]
        UI --> HTTPClient
    end

    subgraph GatewayLayer ["API Gateway & Middleware Layer"]
        CORS["CORS & Security Headers Middleware"]
        RateLimiter["Rate Limiter & Request Sanitizer"]
        AuthMiddleware["JWT Authentication Guard"]
        
        CORS --> RateLimiter --> AuthMiddleware
    end

    subgraph BackendCore ["Modular Monolith Backend Core"]
        subgraph AuthModule ["Auth Module"]
            AuthController["AuthController<br/>• POST /api/users/login"]
            AuthService["AuthService<br/>(JWT Token Engine & Bcrypt / Argon2)"]
            AuthController --> AuthService
        end

        subgraph UsersModule ["Users Module"]
            UsersController["UsersController<br/>• POST /api/users/register<br/>• GET /api/users/me"]
            UsersService["UsersService<br/>(User Entity Management & Profile)"]
            UsersRepo["UsersRepository"]
            
            UsersController --> UsersService --> UsersRepo
        end

        subgraph TasksModule ["Tasks Module"]
            TasksController["TasksController<br/>• /api/tasks CRUD"]
            TasksService["TasksService<br/>(Task Domain Rules & State Engine)"]
            TasksRepo["TasksRepository"]
            
            TasksController --> TasksService --> TasksRepo
        end

        subgraph SharedKernel ["Shared Kernel & Common Infrastructure"]
            EventBus["In-Memory Domain Event Bus"]
            DBContext["Database Pool & Unit of Work"]
        end
    end

    subgraph PersistenceLayer ["Persistence Layer (PostgreSQL)"]
        DB[("Relational Database")]
        UsersTable[("users table")]
        TasksTable[("tasks table")]
        DB --- UsersTable
        DB --- TasksTable
    end

    %% Network & Request Routing
    HTTPClient -->|"HTTPS / REST (JSON)"| CORS
    AuthMiddleware -->|"Route /api/users/login"| AuthController
    AuthMiddleware -->|"Route /api/users/register, /me"| UsersController
    AuthMiddleware -->|"Route /api/tasks/*"| TasksController

    %% Inter-Module In-Memory Calls
    AuthService -.->|"Query User by Email"| UsersService
    TasksService -.->|"Verify Assignee Validity"| UsersService
    TasksService -.->|"Publish Domain Events"| EventBus

    %% Persistence Access
    UsersRepo --> DBContext
    TasksRepo --> DBContext
    DBContext -->|"SQL Connection Pool & Transactions"| DB
```
---
📡 RESTful API Contract Specification
All endpoints adhere to strict REST conventions: resource-oriented paths, plural nouns, standard HTTP verbs (`GET`, `POST`, `PUT`, `DELETE`), and canonical status codes.
Full specification with complete schemas is also available at `docs/api-contract.md`.
Summary Table
Resource	Method	Path	Description	HTTP Status Codes
Users	`POST`	`/api/users/register`	Register new user	`201 Created`, `400 Bad Request`, `409 Conflict`
Users	`POST`	`/api/users/login`	Authenticate & generate JWT	`200 OK`, `400 Bad Request`, `401 Unauthorized`
Users	`GET`	`/api/users/me`	Get authenticated user profile	`200 OK`, `401 Unauthorized`
Tasks	`GET`	`/api/tasks`	List tasks with query params	`200 OK`, `401 Unauthorized`
Tasks	`POST`	`/api/tasks`	Create task	`201 Created`, `400 Bad Request`, `401 Unauthorized`
Tasks	`GET`	`/api/tasks/:id`	Get task details by ID	`200 OK`, `401 Unauthorized`, `404 Not Found`
Tasks	`PUT`	`/api/tasks/:id`	Full update of task by ID	`200 OK`, `400 Bad Request`, `401 Unauthorized`, `404 Not Found`
Tasks	`DELETE`	`/api/tasks/:id`	Remove task by ID	`204 No Content`, `401 Unauthorized`, `404 Not Found`
---
1. Users Resource Endpoints
1.1 `POST /api/users/register`
Creates a new user profile with securely hashed credentials.
Status Codes:
`201 Created`: Registration successful.
`400 Bad Request`: Validation failure (e.g. malformed email or weak password).
`409 Conflict`: An account with this email address already exists.
Sample Request Payload:
```json
{
  "name": "Melina",
  "email": "melina@example.com",
  "password": "SecurePassword#2026"
}
```
Sample Response Payload (`201 Created`):
```json
{
  "success": true,
  "data": {
    "id": "u-45120",
    "name": "Melina",
    "email": "melina@example.com",
    "role": "MEMBER",
    "createdAt": "2026-11-12T19:05:00.000Z"
  }
}
```
---
1.2 `POST /api/users/login`
Authenticates user credentials and issues a signed JWT access token.
Status Codes:
`200 OK`: Authentication succeeded; JWT returned.
`400 Bad Request`: Missing email or password in request body.
`401 Unauthorized`: Invalid credentials provided.
Sample Request Payload:
```json
{
  "email": "melina@example.com",
  "password": "SecurePassword#2026"
}
```
Sample Response Payload (`200 OK`):
```json
{
  "success": true,
  "data": {
    "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1LTQ1MTIwIiwiZW1haWwiOiJoYWJpYkBleGFtcGxlLmNvbSIsInJvbGUiOiJNRU1CRVIiLCJpYXQiOjE3OTQ1MTM5MDAsImV4cCI6MTc5NDUxNzUwMH0.signatureSampleKey",
    "tokenType": "Bearer",
    "expiresIn": 3600,
    "user": {
      "id": "u-45120",
      "name": "Melina",
      "email": "melina@example.com",
      "role": "MEMBER"
    }
  }
}
```
---
1.3 `GET /api/users/me`
Retrieves identity and permissions for the currently authenticated user.
Header: `Authorization: Bearer <accessToken>`
Status Codes:
`200 OK`: Profile details returned.
`401 Unauthorized`: Token is missing, invalid, or expired.
Sample Response Payload (`200 OK`):
```json
{
  "success": true,
  "data": {
    "id": "u-45120",
    "name": "Melina",
    "email": "melina@example.com",
    "role": "MEMBER",
    "teams": [
      {
        "id": "team-01",
        "name": "Core Engineering",
        "role": "TEAM_LEAD"
      }
    ],
    "createdAt": "2026-11-12T19:05:00.000Z",
    "updatedAt": "2026-11-12T19:15:00.000Z"
  }
}
```
---
2. Tasks Resource Endpoints
2.1 `GET /api/tasks`
Lists tasks with filtering and pagination.
Header: `Authorization: Bearer <accessToken>`
Query Parameters: `page`, `limit`, `status`, `priority`, `assignedTo`, `search`
Status Codes:
`200 OK`: Task list successfully returned.
`401 Unauthorized`: Unauthenticated request.
Sample Response Payload (`200 OK`):
```json
{
  "success": true,
  "data": {
    "items": [
      {
        "id": "t-1001",
        "title": "Design Initial API Contract and Architecture",
        "description": "Formulate OpenAPI specification and Modular Monolith diagram for Chapter 3 assignment.",
        "status": "IN_PROGRESS",
        "priority": "HIGH",
        "assignedTo": {
          "id": "u-45120",
          "name": "Melina",
          "email": "melina@example.com"
        },
        "dueDate": "2026-11-15T23:59:59.000Z",
        "createdAt": "2026-11-12T19:10:00.000Z",
        "updatedAt": "2026-11-12T19:20:00.000Z"
      }
    ],
    "pagination": {
      "currentPage": 1,
      "pageSize": 20,
      "totalItems": 1,
      "totalPages": 1,
      "hasNextPage": false,
      "hasPreviousPage": false
    }
  }
}
```
---
2.2 `POST /api/tasks`
Creates a new task in the workspace.
Header: `Authorization: Bearer <accessToken>`
Status Codes:
`201 Created`: Task created.
`400 Bad Request`: Missing title or invalid parameters.
`401 Unauthorized`: Authentication missing or failed.
Sample Request Payload:
```json
{
  "title": "Setup Continuous Integration Pipeline",
  "description": "Configure GitHub Actions workflow for linting, unit tests, and automatic deployment.",
  "priority": "HIGH",
  "status": "TODO",
  "assignedToId": "u-45120",
  "dueDate": "2026-11-20T18:00:00.000Z"
}
```
Sample Response Payload (`201 Created`):
```json
{
  "success": true,
  "data": {
    "id": "t-1002",
    "title": "Setup Continuous Integration Pipeline",
    "description": "Configure GitHub Actions workflow for linting, unit tests, and automatic deployment.",
    "status": "TODO",
    "priority": "HIGH",
    "createdBy": "u-45120",
    "assignedTo": {
      "id": "u-45120",
      "name": "Melina"
    },
    "dueDate": "2026-11-20T18:00:00.000Z",
    "createdAt": "2026-11-12T19:22:00.000Z",
    "updatedAt": "2026-11-12T19:22:00.000Z"
  }
}
```
---
2.3 `GET /api/tasks/:id`
Retrieves detailed information of an individual task.
Header: `Authorization: Bearer <accessToken>`
Status Codes:
`200 OK`: Task found and returned.
`401 Unauthorized`: Unauthenticated request.
`404 Not Found`: Task does not exist.
Sample Response Payload (`200 OK`):
```json
{
  "success": true,
  "data": {
    "id": "t-1001",
    "title": "Design Initial API Contract and Architecture",
    "description": "Formulate OpenAPI specification and Modular Monolith diagram for Chapter 3 assignment.",
    "status": "IN_PROGRESS",
    "priority": "HIGH",
    "assignedTo": {
      "id": "u-45120",
      "name": "Melina",
      "email": "melina@example.com"
    },
    "createdBy": {
      "id": "u-45120",
      "name": "Melina"
    },
    "dueDate": "2026-11-15T23:59:59.000Z",
    "createdAt": "2026-11-12T19:10:00.000Z",
    "updatedAt": "2026-11-12T19:20:00.000Z"
  }
}
```
---
2.4 `PUT /api/tasks/:id`
Replaces or fully updates an existing task.
Header: `Authorization: Bearer <accessToken>`
Status Codes:
`200 OK`: Task updated.
`400 Bad Request`: Validation failure.
`401 Unauthorized`: Authentication missing or failed.
`404 Not Found`: Task does not exist.
Sample Request Payload:
```json
{
  "title": "Design Initial API Contract and Architecture (Completed)",
  "description": "Formulate OpenAPI specification and Modular Monolith diagram for Chapter 3 assignment with review.",
  "status": "DONE",
  "priority": "URGENT",
  "assignedToId": "u-45120",
  "dueDate": "2026-11-13T12:00:00.000Z"
}
```
Sample Response Payload (`200 OK`):
```json
{
  "success": true,
  "data": {
    "id": "t-1001",
    "title": "Design Initial API Contract and Architecture (Completed)",
    "description": "Formulate OpenAPI specification and Modular Monolith diagram for Chapter 3 assignment with review.",
    "status": "DONE",
    "priority": "URGENT",
    "assignedTo": {
      "id": "u-45120",
      "name": "Melina"
    },
    "dueDate": "2026-11-13T12:00:00.000Z",
    "createdAt": "2026-11-12T19:10:00.000Z",
    "updatedAt": "2026-11-12T19:30:00.000Z"
  }
}
```
---
2.5 `DELETE /api/tasks/:id`
Deletes a task from the system.
Header: `Authorization: Bearer <accessToken>`
Status Codes:
`204 No Content`: Task successfully deleted; empty body returned.
`401 Unauthorized`: Unauthenticated request.
`404 Not Found`: Task does not exist.
Sample Response (`204 No Content`):
(Empty response body)
---
🔒 Security & Data Integrity
Password Storage: Salted and hashed using Argon2id or Bcrypt (`work factor = 12`).
Token Security: Short-lived JWT Access Tokens (1 hour) signed using `RS256` or `HS256` with strong secret rotation.
Input Validation: Strict DTO schema validation on all inputs before reaching domain service layers.
Data Protection: All endpoints enforce TLS 1.3 in transit and column-level encryption for sensitive tokens.
---
🐳 Docker Containerization (Chapter 4)
The backend service is fully containerized using a hardened, non-root `python:3.11-slim` container image adhering to production Docker best practices.
1. Build the Docker Image
To package and build the container image locally:
```bash
docker build -t smart-task-api .
```
2. Run Container with Port Mapping
Run the container in detached mode with host port `8000` mapped to container port `8000`:
```bash
docker run -d -p 8000:8000 --name smart-task-app smart-task-api
```
`-d`: Run container in background (detached mode).
`-p 8000:8000`: Maps port `8000` on the host to port `8000` inside the container.
`--name smart-task-app`: Assigns a memorable container identifier.
`smart-task-api`: The target image name tagged during the build stage.
3. Verify Container Status & Logs
Check that the container is up and running healthy:
```bash
docker ps
```
Stream and verify runtime application logs:
```bash
docker logs smart-task-app
```
Follow logs in real-time:
```bash
docker logs -f smart-task-app
```
Verify the API health check endpoint:
```bash
curl http://localhost:8000/api/health
```
4. Stop and Remove Container
When stopping and cleaning up the running container instance:
```bash
docker stop smart-task-app
docker rm smart-task-app
```
---
🧪 فصل پنجم: آزمون‌های خودکار و پایپ‌لاین یکپارچه‌سازی و استقرار مداوم (CI/CD)
این بخش مستندات فنی و عملیاتی مربوط به فصل پنجم درس مباحث ویژه در برنامه‌نویسی است که بر پیاده‌سازی آزمون‌های خودکار چندلایه (Automated Multi-Layer Testing)، برپایی خط لوله CI/CD با استفاده از GitHub Actions، مدیریت شکست فرآیند ساخت (Breaking the Build) و تبیین ارتباط عمیق میان کانتینرسازی داکر و پایپ‌لاین تمرکز دارد.
---
۱. ماتریس و سناریوهای آزمون (5 Detailed Test Cases)
برای تضمین کیفیت، پایداری و عملکرد صحیح نرم‌افزار، ۵ سناریوی آزمون جامع در سطوح واحد (Unit Test)، یکپارچه‌سازی (Integration Test) و سیستم (System / E2E Test) طراحی و پیاده‌سازی شده است که دو ماژول حیاتی سامانه یعنی احراز هویت (Auth) و مدیریت تسک‌ها (Tasks) را پوشش می‌دهند.
خلاصه ماتریس پوشش آزمون‌ها:
شناسه تست	سطح تست (Level)	ماژول هدف	نوع سناریو	وضعیت
TC-AUTH-01	Unit Test	Authentication & Users	اعتبارسنجی قوانین رمز عبور و فرمت RFC ایمیل در DTO	✅ PASS
TC-TASK-02	Unit Test	Task Management	اعتبارسنجی الگوهای مجاز اولویت و وضعیت تسک (Regex Enum)	✅ PASS
TC-INT-03	Integration Test	Auth & In-Memory Store	ثبت‌نام، کشف تداخل ایمیل تکراری (409) و صدور توکن لاگین (JWT)	✅ PASS
TC-INT-04	Integration Test	Tasks & Query Service	چرخه حیات تسک: ایجاد، ویرایش و فیلترگذاری بر اساس وضعیت	✅ PASS
TC-SYS-05	System (E2E) Test	End-to-End System	سناریوی کامل سلامت سرور، احراز هویت، ایجاد، بازیابی، حذف و اعتبارسنجی عدم دسترسی	✅ PASS
---
📋 جزئیات تفصیلی تست‌کیس‌ها بر اساس استاندارد مهندسی نرم‌افزار
۱. تست‌کیس TC-AUTH-01: اعتبارسنجی مدل ثبت‌نام کاربر (Unit Test)
شناسه تست: `TC-AUTH-01`
سطح تست: Unit Testing (تست واحد مستقل از دیتابیس و شبکه)
ماژول هدف: ماژول احراز هویت و کاربران (`app.main.UserRegisterRequest`)
هدف آزمون: اطمینان از این‌که ورودی‌های نامعتبر (رمز عبور کمتر از ۸ نویسه یا ایمیل با فرمت غلط) بلافاصله در لایه DTO توسط موتور اعتبارسنجی Pydantic متوقف شده و به خطای اعتبارسنجی منجر می‌شوند، در حالی که ورودی استاندارد بدون خطا تایید می‌گردد.
پیش‌شرط (Preconditions): پکیج `pydantic` و `email-validator` در محیط فعال باشند.
مراحل اجرا (Test Steps):
تلاش برای ساخت نمونه `UserRegisterRequest` با گذرواژه کوتاه ۵ کاراکتری (`short`).
تلاش برای ساخت نمونه با ایمیل فاقد ساختار استاندارد (`invalid-email-address`).
ساخت نمونه با داده‌های کاملاً استاندارد و بررسی صحت فیلدها.
داده‌های ورودی (Input Data):
ورودی نامعتبر ۱: `{ "name": "Test", "email": "valid@example.com", "password": "short" }`
ورودی نامعتبر ۲: `{ "name": "Test", "email": "invalid-email", "password": "ValidPass123!" }`
ورودی معتبر ۳: `{ "name": "Valid User", "email": "valid.user@example.com", "password": "ValidPassword2026!" }`
نتیجه مورد انتظار (Expected Result):
در مراحل ۱ و ۲ خطای `pydantic.ValidationError` پرتاب شود.
در مرحله ۳ شیء با موفقیت ساخته شده و `name` و `email` دقیقا برابر ورودی باشند.
نتیجه واقعی و وضعیت: اجرا شده در تست `test_unit_user_register_validation` با وضعیت PASS.
---
۲. تست‌کیس TC-TASK-02: اعتبارسنجی الگوی اولویت و وضعیت تسک (Unit Test)
شناسه تست: `TC-TASK-02`
سطح تست: Unit Testing
ماژول هدف: ماژول مدیریت وظایف (`app.main.TaskCreateRequest`)
هدف آزمون: اعتبارسنجی قوانین الگوی کسب‌وکار (Domain Regex Constraints)؛ اولویت فقط باید یکی از مقادیر `LOW | MEDIUM | HIGH | URGENT` و وضعیت فقط یکی از مقادیر `TODO | IN_PROGRESS | IN_REVIEW | DONE` باشد.
پیش‌شرط: دسترسی به کلاس `TaskCreateRequest`.
مراحل اجرا:
ارسال درخواست با اولویت نامعتبر `SUPER_URGENT`.
ارسال درخواست با وضعیت نامعتبر `BLOCKED`.
ارسال درخواست با مقادیر مجاز (`priority="HIGH"` و `status="IN_PROGRESS"`).
داده‌های ورودی:
ورودی نامعتبر ۱: `{ "title": "Deploy release", "priority": "SUPER_URGENT", "status": "TODO" }`
ورودی نامعتبر ۲: `{ "title": "Deploy release", "priority": "HIGH", "status": "BLOCKED" }`
ورودی معتبر ۳: `{ "title": "Valid Task Definition", "priority": "HIGH", "status": "IN_PROGRESS" }`
نتیجه مورد انتظار:
رخداد استثنای `ValidationError` در مراحل ۱ و ۲.
اعتبارسنجی موفق و بازگشت مقادیر صحیح در مرحله ۳.
نتیجه واقعی و وضعیت: اجرا شده در تست `test_unit_task_priority_and_status_validation` با وضعیت PASS.
---
۳. تست‌کیس TC-INT-03: جریان ثبت‌نام، مدیریت ایمیل تکراری و ورود به سیستم (Integration Test)
شناسه تست: `TC-INT-03`
سطح تست: Integration Testing (تست یکپارچگی مسیر API و حافظه پایگاه داده)
ماژول هدف: روت‌های احراز هویت (`/api/users/register` و `/api/users/login`)
هدف آزمون: اعتبارسنجی همگرایی لایه مسیرها، سرویس‌ها و مخزن داده در ثبت کاربر جدید، ممانعت از ثبت ایمیل تکراری با کد وضعیت `409 Conflict`، و لاگین موفق با صدور توکن JWT استاندارد (`200 OK`).
پیش‌شرط: نمونه اپلیکیشن FastAPI با TestClient فعال باشد.
مراحل اجرا:
فراخوانی متد `POST /api/users/register` با ایمیل و رمزعبور معتبر.
فراخوانی مجدد همان آدرس با همان ایمیل تکراری جهت ارزیابی مکانیزم حفاظت از تکرار.
فراخوانی متد `POST /api/users/login` با اطلاعات کاربر ثبت‌نام‌شده.
داده‌های ورودی:
```json
  { "name": "Ali Alavi", "email": "new.engineer@example.com", "password": "SecurePassword2026!" }
  ```
نتیجه مورد انتظار:
مرحله ۱: بازگشت کد `201 Created`، بازگشت ساختار `{ success: true, data: { email: ... , role: "MEMBER" } }`.
مرحله ۲: بازگشت کد وضعیت `409 Conflict` همراه با پیغام خطا مبنی بر وجود ایمیل.
مرحله ۳: بازگشت کد وضعیت `200 OK` شامل آبجکت حاوی `accessToken` و `tokenType: "Bearer"`.
نتیجه واقعی و وضعیت: اجرا شده در تست `test_integration_auth_flow` با وضعیت PASS.
---
۴. تست‌کیس TC-INT-04: چرخه حیات و فیلترگذاری وظایف (Integration Test)
شناسه تست: `TC-INT-04`
سطح تست: Integration Testing
ماژول هدف: روت‌های وظایف (`/api/tasks`)
هدف آزمون: اطمینان از صحت جریان ثبت تسک جدید، اعمال تغییرات روی فیلدها و فیلترگذاری صحیح وظایف بر اساس پارامتر کوئری وضعیت (`?status=IN_PROGRESS`).
پیش‌شرط: آماده‌سازی شناسه کاربر معتبر در سیستم.
مراحل اجرا:
ارسال درخواست ایجاد تسک با متد `POST /api/tasks` با وضعیت اولیه `TODO`.
ارسال درخواست ویرایش وضعیت تسک به `IN_PROGRESS` و اولویت `URGENT` با متد `PUT /api/tasks/{task_id}`.
استعلام لیست تسک‌ها با فیلتر `GET /api/tasks?status=IN_PROGRESS` و اطمینان از وجود تسک به‌روزشده در لیست.
داده‌های ورودی:
داده ایجاد: `{ "title": "Set up CI/CD Pipeline Automation", "priority": "HIGH", "status": "TODO" }`
داده ویرایش: `{ "status": "IN_PROGRESS", "priority": "URGENT" }`
نتیجه مورد انتظار:
ایجاد موفقیت‌آمیز با کد `201 Created` و تخصیص شناسه یکتای تسک.
به‌روزرسانی با کد `200 OK` و همگام‌سازی فیلد `updatedAt`.
فیلترگذاری موفق با کد `200 OK` و تطابق شناسه تسک با تسک بازگشتی.
نتیجه واقعی و وضعیت: اجرا شده در تست `test_integration_task_crud_and_filtering` با وضعیت PASS.
---
۵. تست‌کیس TC-SYS-05: سناریوی جامع پایان‌به‌پایان سیستم (System / E2E Test)
شناسه تست: `TC-SYS-05`
سطح تست: System Testing / End-to-End Testing
ماژول هدف: کل سیستم (Core Infrastructure + Auth + Tasks)
هدف آزمون: اجرای یک سناریوی تجاری کامل از منظر کاربر نهایی و مدیر سیستم؛ از ارزیابی سلامت زیرساخت، دریافت پروفایل، ثبت وظیفه، واکشی شناسه، تا حذف ایمن و اثبات عدم دسترسی بعدی.
پیش‌شرط: کلیه سرویس‌ها و روت‌های بک‌اند فعال باشند.
مراحل اجرا:
فراخوانی `GET /api/health` جهت اطمینان از سلامت سرویس.
فراخوانی `GET /api/users/me` جهت بررسی پروفایل و نقش کاربر جاری.
ایجاد یک تسک اختصاصی جهت تست سیستم با متد `POST /api/tasks`.
واکشی مستقیم تسک با `GET /api/tasks/{id}` و بررسی درستی داده‌ها.
حذف کامل تسک با `DELETE /api/tasks/{id}`.
تلاش مجدد برای واکشی همان تسک با `GET /api/tasks/{id}` جهت راستی‌آزمایی پاکسازی.
داده‌های ورودی:
داده تسک سیستم: `{ "title": "System E2E Verification Task", "priority": "MEDIUM", "status": "TODO" }`
نتیجه مورد انتظار:
پاسخ سلامت با کد `200 OK` و بدنه `{ "status": "UP" }`.
ایجاد با کد `201 Created`.
حذف با کد `204 No Content` و بدنه خالی.
واکشی پس از حذف باید بدون استثناء خطای `404 Not Found` بازگرداند.
نتیجه واقعی و وضعیت: اجرا شده در تست `test_system_full_business_workflow` با وضعیت PASS.
---
۲. دیاگرام جریان پایپ‌لاین CI/CD (Pipeline Workflow Diagram)
دیاگرام زیر معماری و جریان خط لوله یکپارچه‌سازی و استقرار مداوم (CI/CD) را با استفاده از GitHub Actions نمایش می‌دهد. در این پایپ‌لاین، روند کاری از ارسال کد آغاز شده و مراحل دریافت، آماده‌سازی محیط، نصب پیش‌نیازها، اجرای خودکار تست‌ها و ساخت ایمیج نهایی داکر به صورت متوالی طی می‌شوند.
```mermaid
flowchart TD
    %% Events
    subgraph TriggerStage ["۱. رویداد فعال‌ساز (Trigger Stage)"]
        GitPush["توسعه‌دهنده: Push به شاخه main"]
        GitPR["توسعه‌دهنده: ایجاد Pull Request به main"]
        GitPush --> EventBusHub{"سیستم کنترل نسخه GitHub"}
        GitPR --> EventBusHub
    end

    %% CI Pipeline Runner
    subgraph CIEnvironment ["۲. محیط اجرای پایپ‌لاین (Runner: ubuntu-latest)"]
        EventBusHub -->|"فعال‌سازی Workflow"| StepCheckout["مرحله ۱: دریافت آخرین سورس کد<br/>(actions/checkout@v4)"]
        StepCheckout --> StepPython["مرحله ۲: آماده‌سازی محیط پایتون ۳.۱۱<br/>(actions/setup-python@v5 با Pip Cache)"]
        StepPython --> StepInstall["مرحله ۳: نصب وابستگی‌های پروژه<br/>(pip install -r requirements.txt)"]
        
        StepInstall --> StepTest["مرحله ۴: اجرای خودکار آزمون‌ها<br/>(pytest -v)"]
        
        %% Quality Gate & Fail-Fast Decision
        StepTest --> TestDecision{"آیا تمام ۵ تست‌کیس<br/>با موفقیت پاس شدند؟"}
    end

    %% Failure Branch
    subgraph FailureHandling ["۳. مدیریت خطا (Fail-Fast & Breaking the Build)"]
        TestDecision -->|"خیر (Exit Code != 0)"| BuildFail["شکست پایپ‌لاین (Build Broken)"]
        BuildFail --> BlockPR["مسدودسازی ادغام (Block PR Merge)"]
        BuildFail --> AlertDev["ارسال فوری نوتیفیکیشن خطا به تیم"]
    end

    %% Success Branch & Packaging
    subgraph PackagingStage ["۴. ساخت آرتفکت و کانتینر (Docker Packaging)"]
        TestDecision -->|"بله (Exit Code == 0)"| StepDocker["مرحله ۵: ساخت ایمیج سبک داکر<br/>(docker build -t smart-task-api .)"]
        StepDocker --> DockerVerify["تأیید ایمیج در رجیستری محلی رانر<br/>(docker images)"]
    end

    %% Continuous Deployment
    subgraph CDDeployment ["۵. تحویل و استقرار مداوم (CD Stage)"]
        DockerVerify --> PushRegistry["ارسال ایمیج برچسب‌خورده به Container Registry<br/>(GHCR / Docker Hub)"]
        PushRegistry --> DeployStaging["استقرار خودکار روی محیط تست/عملیات<br/>(Docker Host / Kubernetes Cluster)"]
    end

    %% Styling
    style TriggerStage fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#f8fafc
    style CIEnvironment fill:#0f172a,stroke:#64748b,stroke-width:2px,color:#f8fafc
    style FailureHandling fill:#450a0a,stroke:#ef4444,stroke-width:2px,color:#fee2e2
    style PackagingStage fill:#064e3b,stroke:#10b981,stroke-width:2px,color:#ecfdf5
    style CDDeployment fill:#1e1b4b,stroke:#8b5cf6,stroke-width:2px,color:#f5f3ff
```
---
۳. مدیریت شکست آزمون‌ها و فلسفه توقف ساخت (Breaking the Build)
یکی از اصول بنیادین مهندسی قابلیت اطمینان سایت (SRE) و فرهنگ DevOps، اصل "شکست سریع" (Fail-Fast Principle) است. در فرآیند توسعه مدرن، پایپ‌لاین CI به عنوان قدرتمندترین دروازه کنترل کیفیت (Quality Gate) عمل می‌کند.
۱. مکانیزم سیستمی کدهای خروج (Process Exit Codes)
در سیستم‌های یونیکسی و رانرهای گیت‌هاب اکشنز، هر دستوری پس از اتمام یک کد وضعیت عددی بازمی‌گرداند:
کد خروج `0`: نشان‌دهنده اجرای موفقیت‌آمیز و بدون خطای دستور است.
کد خروج غیر صفر (`1` یا بالاتر): نشان‌دهنده بروز خطا در اجرای دستور است. ابزار `pytest` در صورتی که حتی ۱ تست از ۵ تست شکست بخورد، با کد خروج غیر صفر خارج می‌شود.
۲. واکنش گیت‌هاب اکشنز به خطای تست (Breaking the Build)
پایپ‌لاین با رویکرد متوالی و وابسته به موفقیت مراحل قبلی طراحی شده است. به‌محض این‌که دستور `pytest` خطایی ثبت کند:
توقف آنی پایپ‌لاین (Immediate Halt): گیت‌هاب اکشنز ادامه اجرای مراحل بعدی (از جمله مرحله حیاتی ساخت ایمیج داکر `docker build` و استقرار نهایی) را فوراً متوقف می‌کند.
عدم تولید آرتفکت معیوب (Preventing Bad Artifacts): هیچ ایمیج کانتینری از کدی که تست‌های آن رد شده است ساخته یا تگ نمی‌شود؛ این امر از انتشار نسخه‌های باگ‌دار یا مخرب در سرورهای ابری یا محلی ممانعت می‌کند.
قفل شاخه اصلی (Branch Protection Rules): با فعال‌سازی قوانین حفاظت از برنچ در گیت‌هاب، تا زمانی که تمام بررسی‌های CI سبز (`Passed`) نشوند، امکان ادغام (Merge) برای Pull Requestها مسدود می‌ماند.
ارسال بازخورد فوری به مهندسان (Rapid Developer Feedback): لاگ تفصیلی خطا (Stack Trace)، فایل و خط دقیق شکست آزمون در داشبورد گیت‌هاب ثبت شده و نوتیفیکیشن سریع ارسال می‌شود تا خطا پیش از ورود به چرخه نهایی رفع گردد.
---
۴. ارتباط بنیادین بین پایپ‌لاین CI/CD و کانتینرسازی با داکر
ترکیب خط لوله CI/CD با فناوری کانتینرسازی (Docker Containerization) ستون فقرات تحویل نرم‌افزارهای مدرن (Cloud-Native Software Delivery) را تشکیل می‌دهد. دلایل هم‌افزایی و رابطه مستقیم این دو مفهوم عبارتند از:
۱. کانتینر به عنوان آرتفکت نهایی تغییرناپذیر (Immutable Artifact & Single Source of Truth)
پیش از پیدایش کانتینرها، پایپ‌لاین‌های سنتی پکیج‌هایی مانند فایل‌های `.zip` یا کدهای خام را منتقل می‌کردند که به شدت به سیستم‌عامل، نسخه مفسر پایتون و کتابخانه‌های نصب‌شده روی سرور مقصد وابسته بودند. در معماری استاندارد کنونی ما:
خروجی پایپ‌لاین CI یک Docker Image مستقل و پلمپ‌شده (`smart-task-api`) است که کد منبع، کتابخانه‌های پایتون، متغیرهای محیطی و وب‌سرور Uvicorn را در قالب یک بسته تغییرناپذیر کپسوله کرده است.
۲. حل همیشگی معضل "روی سیستم من کار می‌کرد!" (Works on My Machine)
محیطی که در پایپ‌لاین تست می‌شود (سیستم‌عامل لینوکس با پایتون ۳.۱۱) دقیقا منطبق بر لایه‌های داکر بر اساس `python:3.11-slim` است. این یکپارچگی تضمین می‌کند که هیچ ناهمگونی پنهانی میان محیط توسعه محلی، محیط سرور CI و کانتینر پروداکشن رخ نخواهد داد.
۳. استفاده از مکانیزم حافظه پنهان لایه‌ای (Docker Layer Caching) در CI
در پایپ‌لاین CI، ساخت ایمیج بلافاصله پس از قبولی تست‌ها قرار دارد. با توجه به ساختار بهینه‌شده `Dockerfile`:
فایل `requirements.txt` در لایه‌ای جداگانه کپی و نصب می‌شود.
در صورتی که کتابخانه‌های پروژه تغییر نکرده باشند، رانر CI از لایه‌های کَش‌شده قبلی بهره برده و سرعت ساخت ایمیج را به حداکثر می‌رساند.
۴. استقرار خودکار و قابلیت بازگشت به عقب بدون قطعی (Zero-Downtime Rollback)
در مرحله CD، هر ایمیج تولیدشده در پایپ‌لاین با استفاده از هش کامیت گیت (`git commit SHA`) برچسب‌گذاری (Tag) می‌شود. در صورت بروز هرگونه مشکل پیش‌بینی‌نشده در محیط عملیاتی، سیستم ارکستراسیون (مانند Kubernetes یا Docker Compose) می‌تواند در کسری از ثانیه به ایمیج کامیت پایدار قبلی بازگردد.
---
۵. پیکربندی پایپ‌لاین خودکار در GitHub Actions
فایل تنظیمات خط لوله CI در مسیر `.github/workflows/ci-pipeline.yml` پیاده‌سازی شده است:
```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [ "main" ]
  pull_request:
    branches: [ "main" ]

jobs:
  test-and-build:
    name: Test & Docker Build Pipeline
    runs-on: ubuntu-latest

    steps:
      - name: 1. Checkout code
        uses: actions/checkout@v4

      - name: 2. Setup Python environment
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: "pip"

      - name: 3. Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      - name: 4. Run automated test runner
        run: |
          pytest -v

      - name: 5. Build Docker image
        run: |
          docker build -t smart-task-api .
```
---
۶. راهنمای اجرای محلی تست‌ها و اعتبارسنجی پایپ‌لاین
توسعه‌دهندگان می‌توانند پیش از ارسال کد به مخزن گیت‌هاب، کلیه مراحل را به صورت محلی اجرا و تایید نمایند:
```bash
# ۱. ساخت و فعال‌سازی محیط مجازی پایتون
python3 -m venv venv
source venv/bin/activate

# ۲. نصب وابستگی‌های اجرایی و پکیج‌های آزمون
pip install -r requirements.txt

# ۳. اجرای خودکار آزمون‌های پنج‌گانه با pytest
PYTHONPATH=. pytest -v

# ۴. ساخت محلی کانتینر داکر
docker build -t smart-task-api .

# ۵. اجرای کانتینر و آزمایش سلامت سرویس
docker run -d -p 8000:8000 --name smart-task-app smart-task-api
curl http://localhost:8000/api/health
```

---
فعالیت فصل ۶: امنیت نرمافزار (Security Review)
در این بخش، ارزیابی جامع امنیتی سامانه Smart Team Task Manager از منظر کنترل دسترسی مبتنی بر نقش (RBAC)، ممیزی نقاط پایانی حساس (Sensitive Endpoints Audit) و تحلیل ریسک‌های امنیتی به همراه راهکارهای فنی مقابله (Technical Mitigations) ارائه شده است.
---
۱. ماتریس کنترل دسترسی مبتنی بر نقش (RBAC Matrix)
مدل دسترسی سیستم بر اساس اصل کمترین دسترسی (Principle of Least Privilege - PoLP) در سه سطح نقش `Admin` (مدیر کل سیستم)، `Manager` (مدیر تیم/پروژه) و `Member` (عضو تیم) طراحی شده است. کلیه بررسی‌های مجوز باید در سمت سرور (Server-Side Authorization Middleware) پیش از اجرای منطق تجاری اعمال شوند.
سطح دسترسی / عملیات (Privilege)	Admin (مدیر سیستم)	Manager (مدیر تیم)	Member (عضو تیم)	توضیحات کنترلی
View Tasks (مشاهده وظایف)	✅ تمام وظایف سیستم	✅ وظایف تیم / پروژه تحت مدیریت	🟡 فقط وظایف تخصیص‌داده‌شده یا شخصی	اعمال فیلتر در سطح کوئری بر اساس `team_id` و `assignee_id`
Create/Update Own Tasks (ایجاد و ویرایش وظایف شخصی)	✅ دسترسی کامل	✅ دسترسی کامل	✅ فقط برای وظایف متعلق به خود	اعتبارسنجی مالکیت رکورد (`owner_id == current_user.id`)
Assign Tasks / Modify Deadlines (تخصیص وظایف و تغییر ددلاین)	✅ دسترسی کامل	✅ در محدوده اعضای تیم خود	❌ غیرمجاز	جلوگیری از تغییر ددلاین یا ارجاع کار توسط اعضای عادی
Delete Tasks (حذف وظایف)	✅ دسترسی کامل	🟡 فقط وظایف تیم تحت مدیریت	❌ غیرمجاز	ثبت رویداد در Audit Log پیش از حذف (ترجیحاً Soft Delete)
System/User Management (مدیریت سیستم و کاربران)	✅ دسترسی کامل	❌ غیرمجاز	❌ غیرمجاز	محدود به نقش `Admin` برای تغییر نقش‌ها، مسدودسازی و تنظیمات
> **راهنما:** ✅ دسترسی کامل / مجاز در محدوده مشخص‌شده | 🟡 دسترسی محدود (مشروط به مالکیت یا محدوده تیم) | ❌ عدم دسترسی (`403 Forbidden`)
---
۲. ممیزی نقاط پایانی حساس (Sensitive Endpoints Audit)
در ممیزی APIهای سیستم، چهار نقطه پایانی زیر به عنوان سطوح حمله حساس (Critical Attack Surfaces) شناسایی شده‌اند که نیازمند کنترل‌های امنیتی سخت‌گیرانه هستند:
نقطه پایانی (Endpoint)	سطح ریسک	بردار تهدید (Threat Vector)	کنترل‌ها و الزامات امنیتی
`POST /api/users/login`	🔴 بحرانی	Authentication & Brute-Force Surface<br>حملات Brute-Force، Credential Stuffing، و افشای نام کاربری (User Enumeration).	اعمال Rate Limiting با Redis (بر اساس IP و ایمیل)، تاخیر تدریجی (Exponential Backoff)، پیام خطای یکسان برای ایمیل یا رمز اشتباه، و استفاده از توکن JWT با عمر کوتاه.
`PATCH /api/users/:id/role`	🔴 بحرانی	Privilege Escalation / Role Modification<br>ارتقای غیرمجاز دسترسی از `Member` به `Admin` و دور زدن کنترل‌های RBAC.	احراز هویت اجباری با بررسی نقش `Admin` در سمت سرور، جلوگیری از تغییر نقش خودِ کاربر (Self-Privilege Modification)، اعتبارسنجی مقادیر مجاز نقش (Allowlist) و ثبت اجباری در Audit Log.
`DELETE /api/tasks/:id`	🟠 بالا	Data Deletion / Destructive Action<br>حذف غیرمجاز داده‌های دیگران (BOLA/IDOR) و از دست رفتن اطلاعات حیاتی تیم.	بررسی دقیق RBAC (`Admin` یا `Manager` پروژه) و مالکیت پروژه، استفاده از Soft Delete (`deleted_at`) جهت بازیابی، و ثبت شناسه کاربر درخواست‌دهنده در لاگ‌های امنیتی.
`POST /api/ai/suggest-priority`	🟠 بالا	AI Model Invocation & Resource Abuse<br>سوءاستفاده از منابع پردازشی، افزایش هزینه APIهای هوش مصنوعی (Denial of Wallet) و Prompt Injection.	محدودسازی نرخ درخواست (Quota / Rate Limiting) به ازای هر کاربر، اعتبارسنجی طول و فرمت ورودی‌ها (Input Sanitization)، تنظیم Timeout و استفاده از کلید API فقط در سمت سرور.
---
۳. ریسک‌های امنیتی و راهکارهای فنی مقابله (Security Risks & Technical Mitigations)
۱. تزریق کد SQL (SQL Injection)
شرح ریسک: الحاق مستقیم ورودی‌های کاربر به رشته‌های کوئری SQL به مهاجم اجازه می‌دهد ساختار کوئری را دستکاری کرده، داده‌های حساس را استخراج کند، یا رکوردهای پایگاه داده را تغییر دهد و حذف نماید.
راهکار فنی (Mitigation):
استفاده انحصاری از کوئری‌های پارامتری (Parameterized Queries / Prepared Statements) و لایه انتزاعی ORM (مانند SQLAlchemy) به جای ساخت رشته‌های SQL با `f-string` یا `+`.
اعتبارسنجی دقیق انواع داده (Type & Schema Validation) در لایه ورودی با ابزارهایی مانند `Pydantic` پیش از رسیدن داده به لایه دیتابیس.
۲. حملات جستجوی فراگیر روی احراز هویت (Brute Force Attacks on Authentication)
شرح ریسک: ارسال خودکار هزاران ترکیب رمز عبور به نقطه پایانی `POST /api/users/login` برای تصاحب حساب‌های کاربری، به‌ویژه حساب‌های دارای نقش `Admin` و `Manager`.
راهکار فنی (Mitigation):
پیاده‌سازی Rate Limiting دوگانه (هم بر اساس آدرس IP و هم بر اساس شناسه حساب کاربری / ایمیل) با استفاده از Redis (الگوی Sliding Window یا Token Bucket، برای مثال حداکثر ۵ تلاش ناموفق در هر دقیقه و قفل موقت ۱۵ دقیقه‌ای پس از ۱۰ تلاش ناموفق).
فعال‌سازی قفل موقت حساب (Account Lockout) یا چالش CAPTCHA پس از عبور از آستانه مجاز و ارسال هشدار امنیتی برای ورودهای مشکوک.
۳. نشت اسرار و کلیدهای API (Secret & API Key Leakage)
شرح ریسک: قرار گرفتن کلیدهای محرمانه (مانند `JWT_SECRET_KEY`، کلید سرویس هوش مصنوعی، یا رشته اتصال پایگاه داده) در کد منبع یا ایمیج داکر منجر به دسترسی کامل مهاجم به زیرساخت و سوءاستفاده مالی می‌شود.
راهکار فنی (Mitigation):
جداسازی کامل اسرار از کد و تزریق آن‌ها از طریق متغیرهای محیطی (Environment Variables) یا سرویس‌های مدیریت اسرار (Secrets Manager).
مسدودسازی فایل‌های حاوی اطلاعات حساس (`.env`، `.env.*` به جز `.env.example`) در فایل‌های `.gitignore` و `.dockerignore` تا هرگز در تاریخچه گیت یا لایه‌های کانتینر ذخیره نشوند.
اجرای اسکن خودکار اسرار (Secret Scanning) در پایپ‌لاین CI پیش از ادغام کد.
۴. ذخیره‌سازی ناامن رمزهای عبور (Insecure Password Storage)
شرح ریسک: ذخیره رمز عبور به صورت متن ساده (Plaintext) یا استفاده از توابع هش سریع و قدیمی مانند `MD5` یا `SHA-256` بدون نمک (Salt)، باعث می‌شود در صورت نشت پایگاه داده، رمزها در چند ثانیه با Rainbow Table یا GPU شکسته شوند.
راهکار فنی (Mitigation):
هش کردن تمام رمزهای عبور پیش از ذخیره‌سازی با الگوریتم‌های مقاوم در برابر سخت‌افزار یعنی `Argon2id` (استاندارد پیشنهادی OWASP) یا `bcrypt` با ضریب هزینه (Cost Factor) مناسب (`>= 12`).
تولید نمک یکتا و تصادفی رمزنگاری‌شده (Unique Cryptographic Salt) برای هر کاربر که به صورت خودکار توسط کتابخانه‌های استاندارد (`passlib` / `argon2-cffi` / `bcrypt`) مدیریت می‌شود.
۵. نقص در مجوزدهی سطح شیء (Broken Object Level Authorization - BOLA / IDOR)
شرح ریسک: زمانی که کاربر احراز هویت شده بتواند با تغییر شناسه در URL (مثلاً تغییر `/api/tasks/101` به `/api/tasks/102`) به وظایف متعلق به سایر کاربران یا تیم‌های دیگر دسترسی پیدا کند، آن‌ها را ویرایش نماید یا حذف کند.
راهکار فنی (Mitigation):
اعمال اعتبارسنجی مالکیت و سطح دسترسی در سمت سرور (Server-Side Ownership Validation) درون لایه منطق تجاری (Business Logic Layer) پیش از هرگونه خواندن یا تغییر منبع.
استخراج هویت کاربر (`current_user.id` و `current_user.role`) صرفاً از توکن امضاشده JWT (و هرگز از بدنه یا پارامتر درخواست کاربر) و تطبیق آن با `owner_id` / `team_id` رکورد هدف؛ در صورت عدم انطباق، بازگرداندن فوری پاسخ `403 Forbidden`.
---
💾 معماری ذخیره‌سازی داده (Storage Architecture - Chapter 7)
در این فصل، الگوی Polyglot Persistence برای تفکیک داده‌ها بر اساس ساختار، تراکنش‌پذیری و سرعت دسترسی در پروژه پیاده‌سازی و مستندسازی شده است.  
مشخصات کامل و دیاگرام تفصیلی در فایل `docs/storage-architecture.md` و پیکربندی سرویس‌ها در `docker-compose.yml` قرار دارد.
۱. جداسازی داده اصلی، Cache و داده متغیر
نوع داده	نمونه‌ها در Smart Team Task Manager	فناوری انتخاب‌شده	دلیل فنی انتخاب
داده اصلی (Core Data)	کاربران، تیم‌ها، تسک‌ها، نقش‌های RBAC	PostgreSQL (SQL)	نیاز به Schema ثابت، روابط دقیق (Foreign Keys) و تضمین تراکنش‌های ACID.
کش و داده موقت (Cache)	کش لیست تسک‌ها، Sessionها، Rate Limiting لاگین و AI	Redis (Key-Value)	سرعت بسیار بالا در حافظه (In-Memory) و پشتیبانی از TTL / Expiration؛ جایگزین دیتابیس اصلی و Backup نیست.
داده متغیر (Variable / Logs)	Audit Logها، تاریخچه تغییرات تسک، متادیتای پاسخ‌های AI	MongoDB (Document DB)	ساختار منعطف (Dynamic Schema) برای داده‌های نیمه‌ساختاریافته با حجم بالا.
۲. دیاگرام معماری ذخیره‌سازی
```mermaid
flowchart LR
    API["Back-End API (FastAPI)"]
    PG[("PostgreSQL<br/>Core Relational Data")]
    RD[("Redis Cache<br/>TTL & Rate Limiting")]
    MG[("MongoDB<br/>Audit Logs & AI Metadata")]

    API -->|"ACID Transactions / ORM"| PG
    API -->|"In-Memory Fast Lookup"| RD
    RD -.->|"Cache Miss"| PG
    API -->|"Flexible JSON Documents"| MG
```
۳. اجرای یکپارچه زیرساخت داده با Docker Compose
```bash
docker compose up -d
```
---
🤖 طراحی قابلیت هوش مصنوعی و معماری نهایی (AI Feature & Final Demo - Chapter 8)
در فصل پایانی، قابلیت پیشنهاد هوشمند اولویت تسک (Smart Task Priority Suggestion) به بک‌اند اضافه شد تا ترکیب نهایی پروژه شامل API + Database + Security + Docker + CI/CD + AI Feature کامل شود.  
مستندات کامل طراحی در فایل `docs/ai-feature-design.md` قابل مشاهده است.
۱. مشخصات Endpoint هوش مصنوعی
مسیر: `POST /api/ai/suggest-priority`
امنیت اتصال: کلید AI API صرفاً در سمت سرور (Environment Variable) نگهداری می‌شود و هرگز در Front-End قرار نمی‌گیرد.
ورودی (Input) و پرامپت (Prompt)
```json
{
  "title": "Fix login security issue",
  "description": "Patch JWT signature validation bypass vulnerability"
}
```
پرامپت ساختاریافته سیستم، مدل را ملزم به انتخاب یکی از مقادیر مجاز (`LOW`, `MEDIUM`, `HIGH`, `URGENT`) در قالب JSON و نادیده گرفتن دستورالعمل‌های مخرب داخل متن تسک (Prompt Injection) می‌کند.
خروجی (Output) و اعتبارسنجی (Validation)
```json
{
  "success": true,
  "data": {
    "priority": "URGENT",
    "confidence": 0.94,
    "reason": "Detected critical security or production-blocking keywords.",
    "validationPassed": true,
    "requiresHumanReview": true
  }
}
```
Output Validation: تابع `validate_ai_priority_output` خروجی را با Allowlist (`LOW`, `MEDIUM`, `HIGH`, `URGENT`) و بازه اطمینان `[0.0, 1.0]` تطبیق می‌دهد و در صورت بروز Hallucination یا خطای فرمت، به صورت امن مقدار `MEDIUM` را برمی‌گرداند.
Human-in-the-Loop: پرچم `requiresHumanReview: true` تضمین می‌کند اولویت پیشنهادی تنها پس از تایید کاربر روی تسک اعمال شود.
۲. سناریوی نمایش در Demo
اجرای کانتینر پروژه: `docker run -d -p 8000:8000 --name smart-task-app smart-task-api`
باز کردن مستندات تعاملی Swagger در مرورگر: `http://localhost:8000/docs`
فراخوانی `POST /api/ai/suggest-priority` با یک عنوان تسک (مثلاً امنیتی یا مستندسازی) و مشاهده اولویت پیشنهادی و دلیل آن.
تایید انسانی و ثبت تسک نهایی با `POST /api/tasks` و مشاهده وضعیت سلامت در `GET /api/health`.
