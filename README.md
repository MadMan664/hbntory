<h1 align="center">HBntory</h1>

<p align="center" dir="rtl">نظام إدارة المخزون متعدد الفروع والاستعلام عن المنتجات باستخدام مساعد ذكي.</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white">
  <img alt="SQLAlchemy" src="https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white">
  <img alt="MCP" src="https://img.shields.io/badge/MCP-stdio-635BFF?style=flat-square">
  <img alt="OpenAI" src="https://img.shields.io/badge/OpenAI-Responses_API-412991?style=flat-square">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white">
</p>

---

<h2 dir="rtl" align="right">نبذة عن المشروع</h2>

<p dir="rtl" align="right">مشروع تكاملي ضمن <bdi>Holberton School</bdi> لإدارة مخزون المنتجات في عدة فروع. يتيح للموظفين إضافة الكميات وخصمها والتحقق من توفر المنتجات في فروعهم، وللمدير إدارة حسابات الموظفين وتحديد فروعهم.</p>

<p dir="rtl" align="right">يوفر النظام أيضًا واجهة محادثة للعملاء للاستعلام عن الأسعار والكميات والفروع التي تتوفر فيها المنتجات، دون الحاجة إلى تسجيل الدخول. يستخدم المساعد بروتوكول <bdi>Model Context Protocol (MCP)</bdi> للوصول إلى بيانات الكتالوج والمخزون من خلال أدوات محددة للقراءة فقط.</p>

<h2 dir="rtl" align="right">وظائف النظام</h2>

<h3 dir="rtl" align="right">لوحة الإدارة — Backoffice</h3>

<ul dir="rtl" align="right">
  <li>تسجيل الدخول والخروج وإدارة الجلسات.</li>
  <li>إنشاء حسابات الموظفين وتعديلها وتعطيلها بواسطة المدير.</li>
  <li>ربط كل موظف بفرع واحد ومنع الوصول إلى مخزون الفروع الأخرى.</li>
  <li>عرض المخزون والتحقق من الكميات وإضافة الوحدات وخصمها.</li>
  <li>التحقق من صحة المنتج والكمية ومنع المخزون السالب.</li>
</ul>

<h3 dir="rtl" align="right">واجهة العملاء — Client Web</h3>

<ul dir="rtl" align="right">
  <li>البحث عن المنتجات والاستعلام عن تفاصيلها وأسعارها.</li>
  <li>الاستعلام عن توفر منتج في جميع الفروع أو عرض مخزون فرع محدد.</li>
  <li>التحقق من إمكانية توفير قائمة مشتريات من فرع واحد أو عدة فروع.</li>
  <li>تحديد الكميات الناقصة عندما لا يكفي المخزون لتلبية القائمة.</li>
</ul>

<h2 dir="rtl" align="right">معمارية النظام</h2>

```mermaid
flowchart TB
    Staff["Admin / Employee"] --> Backoffice["Backoffice | :5000"]
    Customer["Customer"] --> Client["Client Web | :5500"]
    Client -->|REST / JSON| AI["AI Query Service | :5002"]
    AI <-->|Responses API| OpenAI["OpenAI"]
    AI -->|MCP / stdio| MCP["Product MCP Server"]
    Backoffice -->|SQLAlchemy: read / write| DB[("SQLite Inventory")]
    MCP -->|Read-only SQL| DB
    Backoffice -->|HTTP| Catalog["External Product API | :5001"]
    MCP -->|HTTP| Catalog
```

<p dir="rtl" align="right">يتكون النظام من أربع خدمات محلية تعمل على منافذ مستقلة، وخادم <bdi>MCP</bdi> تبدأه خدمة الذكاء الاصطناعي تلقائيًا عبر <code>stdio</code> دون الحاجة إلى منفذ إضافي.</p>

| Component | Port | Responsibility |
| :--- | :---: | :--- |
| Backoffice | `5000` | Staff authentication, user management and stock operations |
| External Product API | `5001` | Read-only supplier catalog |
| AI Query Service | `5002` | Customer questions and agent orchestration |
| Client Web | `5500` | Public chat interface |
| Product MCP Server | — | Catalog and read-only inventory tools |
| SQLite | — | Users, branches and stock quantities |

<h3 dir="rtl" align="right">معالجة سؤال العميل</h3>

```mermaid
sequenceDiagram
    actor Customer
    participant Web as Client Web
    participant AI as AI Query Service
    participant LLM as OpenAI
    participant MCP as MCP Server
    participant Data as Product API / SQLite
    Customer->>Web: Ask a question
    Web->>AI: POST /ask
    AI->>MCP: Discover allowed tools
    AI->>LLM: Question + tool definitions
    loop When a tool is required
        LLM-->>AI: Function call
        AI->>MCP: Execute tool
        MCP->>Data: Read requested data
        Data-->>MCP: Result
        MCP-->>AI: Tool output
        AI->>LLM: Tool output
    end
    LLM-->>AI: Final answer
    AI-->>Web: JSON response
    Web-->>Customer: Display answer
```

<p dir="rtl" align="right">يعتمد المساعد على نتائج الأدوات للحصول على الأسعار والكميات بدل تخزينها في النموذج. يظل كل سؤال مستقلًا، ولا ينفذ المساعد أي عمليات تعديل للمخزون أو حجز للمنتجات.</p>

<h2 dir="rtl" align="right">التقنيات المستخدمة</h2>

| Technology | Usage |
| :--- | :--- |
| Python / Flask / Jinja | Backend services and server-rendered Backoffice |
| HTML / CSS / JavaScript | Customer web interface |
| SQLAlchemy / SQLite | Relational models and inventory persistence |
| Argon2id | Password hashing |
| MCP | Tool discovery and execution over stdio |
| OpenAI Responses API | Natural-language queries and function calling |
| Docker Compose | External product catalog |
| Playwright | Browser integration tests |

<h2 dir="rtl" align="right">قاعدة البيانات</h2>

```mermaid
erDiagram
    BRANCHES ||--o{ USERS : assigns
    BRANCHES ||--o{ STOCK : contains
    BRANCHES {
        int id PK
        string name UK
    }
    USERS {
        int id PK
        string username UK
        string password_hash
        string role
        int branch_id FK
        boolean is_deleted
    }
    STOCK {
        int id PK
        int branch_id FK
        int product_id
        int quantity
    }
```

<ul dir="rtl" align="right">
  <li>تخزن قاعدة البيانات المستخدمين والفروع وكميات المنتجات فقط. تأتي الأسماء والأسعار والوصف من كتالوج المنتجات الخارجي.</li>
  <li>يمثل الحقل <code>product_id</code> معرّف المنتج في الكتالوج الخارجي، وليس مفتاحًا أجنبيًا لجدول منتجات محلي.</li>
  <li>يُمنع تكرار سجل المنتج داخل الفرع نفسه، وتُفرض قاعدة عدم السماح بكمية سالبة على مستوى قاعدة البيانات.</li>
  <li>يرتبط الموظف بفرع واحد، بينما لا يرتبط المدير بأي فرع.</li>
</ul>

<h2 dir="rtl" align="right">هيكلة المستودع</h2>

```text
hbntory/
├── backoffice/
│   ├── app.py                 # Flask application
│   ├── config.py              # Environment configuration
│   ├── db.py                  # Database connection
│   ├── models.py              # SQLAlchemy models
│   ├── init_db.py             # Database initialization
│   ├── routes/                # Auth, admin and stock routes
│   ├── services/              # Security, catalog and stock rules
│   ├── templates/             # Jinja templates
│   └── static/                # Backoffice styles
├── client_web/
│   ├── index.html
│   ├── script.js
│   └── style.css
├── product_mcp_server/
│   ├── server.py              # MCP tool registration
│   ├── product_tools.py       # External catalog tools
│   ├── stock_tools.py         # Read-only stock tools
│   ├── database.py            # Read-only SQLite access
│   ├── test_mcp.py
│   └── test_stock.py
├── ai_service/
│   ├── app.py                 # REST API
│   ├── agent.py               # Agent and tool calling
│   ├── config.py              # Provider configuration
│   ├── .env.example
│   ├── test_agent.py
│   └── test_connection.py
├── tests/
│   ├── integration_test.py
│   └── requirements.txt
├── docs/
└── README.md
```

<h2 dir="rtl" align="right">تشغيل المشروع محليًا</h2>

<h3 dir="rtl" align="right">1. المتطلبات</h3>

<p dir="rtl" align="right">تحتاج إلى Python وGit وDocker مع إضافة Docker Compose، ومفتاح OpenAI API صالح لاستخدام المساعد. اختُبر المشروع محليًا على Windows باستخدام Python 3.14. يلزم أيضًا متصفح Microsoft Edge لتشغيل اختبار التكامل الآلي الحالي.</p>

<h3 dir="rtl" align="right">2. تنزيل المستودعات</h3>

<p dir="rtl" align="right">استنسخ المشروع وكتالوج المنتجات الخارجي المقدم ضمن المشروع التعليمي في المجلد نفسه.</p>

```bash
git clone https://github.com/MadMan664/hbntory.git
git clone https://github.com/hbtn-edu/hbntory-products-api.git
cd hbntory
```

<h3 dir="rtl" align="right">3. إنشاء البيئة الافتراضية وتثبيت المكتبات</h3>

**Windows — PowerShell**

```powershell
python -m venv backoffice/venv
.\backoffice\venv\Scripts\Activate.ps1
```

**Linux / macOS — Bash**

```bash
python3 -m venv backoffice/venv
source backoffice/venv/bin/activate
```

<p dir="rtl" align="right">من جذر المشروع وبعد تفعيل البيئة، ثبّت متطلبات الخدمات الثلاث في البيئة نفسها؛ إذ يستخدم خادم MCP مفسر Python الخاص بخدمة الذكاء الاصطناعي.</p>

```bash
python -m pip install -r backoffice/requirements.txt -r product_mcp_server/requirements.txt -r ai_service/requirements.txt
```

<h3 dir="rtl" align="right">4. إعداد متغيرات البيئة</h3>

<p dir="rtl" align="right">أنشئ الملف <code>backoffice/.env</code> وأضف الإعدادات التالية. استبدل القيم النموذجية بقيم خاصة بك. تُنشأ قاعدة SQLite تلقائيًا داخل مجلد Backoffice عند التهيئة، لذلك لا يلزم تحديد مسارها في التشغيل الافتراضي.</p>

```dotenv
ADMIN_PASSWORD=replace_with_your_password
SECRET_KEY=replace_with_your_random_secret
PRODUCT_API_URL=http://localhost:5001
```

<p dir="rtl" align="right">انسخ محتوى <code>ai_service/.env.example</code> إلى ملف جديد باسم <code>ai_service/.env</code>، ثم أضف مفتاحك الفعلي:</p>

```dotenv
AI_API_KEY=your_openai_api_key
AI_BASE_URL=https://api.openai.com/v1
AI_MODEL=gpt-5.4-mini
```

<p dir="rtl" align="right">لا ترفع ملفات <code>.env</code> أو المفاتيح الحقيقية إلى GitHub. يستخدم Backoffice وخادم MCP ملف قاعدة البيانات نفسه. إذا احتجت إلى تغيير مساره، فاضبط <code>DATABASE_URL</code> باستخدام مسار SQLite مطلق في <code>backoffice/.env</code>.</p>

<h3 dir="rtl" align="right">5. تهيئة قاعدة البيانات</h3>

```bash
python backoffice/init_db.py
```

<p dir="rtl" align="right">ينشئ الأمر حساب المدير <code>admin</code> باستخدام كلمة المرور التي حددتها، بالإضافة إلى فروع الرياض وجدة والدمام ومخزون تجريبي. لا يؤدي تغيير كلمة المرور في ملف البيئة إلى تغيير كلمة مرور حساب مدير سبق إنشاؤه.</p>

<h3 dir="rtl" align="right">6. تشغيل الخدمات</h3>

<p dir="rtl" align="right">افتح أربع نوافذ طرفية. نفّذ كل مجموعة أوامر من جذر مستودع HBntory. فعّل البيئة الافتراضية في نوافذ Python قبل التشغيل.</p>

**Terminal 1 — External Product API**

```bash
cd ../hbntory-products-api
docker compose up --build -d
```

**Terminal 2 — Backoffice**

```bash
python -m flask --app backoffice/app.py run --host 127.0.0.1 --port 5000
```

**Terminal 3 — AI Query Service**

```bash
python ai_service/app.py
```

**Terminal 4 — Client Web**

```bash
python -m http.server 5500 --bind 127.0.0.1 --directory client_web
```

<p dir="rtl" align="right">أبقِ الخدمات قيد التشغيل أثناء الاستخدام. لا تشغّل خادم MCP يدويًا؛ تبدأه خدمة الذكاء الاصطناعي عند معالجة السؤال.</p>

| Service | URL |
| :--- | :--- |
| Backoffice login | http://127.0.0.1:5000/login |
| Product API health | http://127.0.0.1:5001/health |
| AI service health | http://127.0.0.1:5002/health |
| Customer interface | http://127.0.0.1:5500 |

<h2 dir="rtl" align="right">طريقة الاستخدام</h2>

<ol dir="rtl" align="right">
  <li>سجّل الدخول إلى Backoffice بحساب المدير، وأنشئ حساب موظف وحدد فرعه.</li>
  <li>سجّل الدخول بحساب الموظف لإدارة المخزون في الفرع المحدد.</li>
  <li>افتح واجهة العملاء وأرسل سؤالًا عن أحد المنتجات أو الفروع.</li>
  <li>غيّر كمية المنتج من Backoffice ثم أعد السؤال؛ يقرأ المساعد الكمية الحالية عند الاستعلام.</li>
</ol>

<p dir="rtl" align="right">أمثلة للأسئلة التي تدعمها واجهة العملاء:</p>

```text
What is the price of product ID 1?
Which branches have product ID 8 in stock?
What products are available in Riyadh?
Can I get 3 laptops and 4 keyboards from one branch?
```

<h2 dir="rtl" align="right">واجهات API وأدوات MCP</h2>

<h3 dir="rtl" align="right">خدمة الاستعلام الذكي</h3>

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Service health check |
| `POST` | `/ask` | Submit a customer question |

**Request — POST /ask**

```json
{
  "question": "What is the available quantity of product ID 1 in Riyadh?"
}
```

**Example response — HTTP 200**

```json
{
  "answer": "There are 10 units available in Riyadh."
}
```

<p dir="rtl" align="right">هذه استجابة توضيحية مبنية على بيانات التهيئة الأصلية، وتتغير الكمية بحسب المخزون الحالي. تقبل الخدمة سؤالًا نصيًا غير فارغ لا يتجاوز 1000 حرف، وتعيد <code>400</code> للمدخلات غير الصالحة و<code>413</code> للطلب الكبير و<code>503</code> عند فشل الخدمة.</p>

<h3 dir="rtl" align="right">أدوات MCP</h3>

| Tool | Input | Purpose |
| :--- | :--- | :--- |
| `list_products` | `query`, `limit`, `offset` | Search and paginate catalog products |
| `get_product_details` | `product_id` | Retrieve product information and price |
| `get_product_stock` | `product_id` | Check quantities across branches |
| `get_branch_stock` | `branch_name` | List available stock in a branch |
| `check_shopping_list` | `items` | Check fulfillment and identify shortages |

<p dir="rtl" align="right">تحدد أداة قوائم المشتريات الفروع القادرة على توفير القائمة كاملة. وإذا لم يكفِ فرع واحد، تتحقق من إجمالي المخزون ثم تقترح توزيع الكميات على الفروع أو تعرض النواقص. لا تضمن الخوارزمية اختيار أقل عدد ممكن من الفروع.</p>

<h2 dir="rtl" align="right">الأمان والصلاحيات</h2>

<ul dir="rtl" align="right">
  <li>تجزئة كلمات المرور باستخدام <bdi>Argon2id</bdi> وعدم تخزينها كنص صريح.</li>
  <li>التحقق من صلاحيات المدير والموظف على الخادم باستخدام <bdi>RBAC</bdi>.</li>
  <li>تحديد الفرع من حساب الموظف المسجل، وليس من البيانات التي يرسلها العميل.</li>
  <li>منع خصم كمية أكبر من المخزون باستخدام عملية تحديث شرطية في قاعدة البيانات.</li>
  <li>فتح قاعدة SQLite في وضع القراءة فقط داخل خادم MCP، وقصر استعلاماته على الفروع والمخزون.</li>
  <li>حصر الأدوات المتاحة للمساعد في الأدوات الخمس وعدم إتاحة أدوات تعديل المخزون أو الوصول إلى بيانات الموظفين.</li>
</ul>

<h2 dir="rtl" align="right">الاختبارات</h2>

<p dir="rtl" align="right">من جذر المستودع وبعد تشغيل الخدمات وتفعيل البيئة الافتراضية، يمكن تشغيل الاختبارات التالية. يتوقع اختبار المخزون بيانات التهيئة الأصلية؛ استخدم قاعدة بيانات تجريبية.</p>

```bash
python product_mcp_server/test_mcp.py
python product_mcp_server/test_stock.py
python ai_service/test_connection.py
python ai_service/test_agent.py
```

<p dir="rtl" align="right">لتشغيل اختبار التكامل الآلي، ثبّت مكتبات الاختبار وتأكد من وجود متصفح Microsoft Edge. يستخدم الاختبار حساب موظف تجريبيًا في الرياض أو ينشئ حسابًا مؤقتًا باستخدام إعدادات المدير. يُشغّل على بيئة محلية تجريبية فقط؛ لأنه يغير المخزون مؤقتًا ويوقف حاوية كتالوج المنتجات ثم يعيد تشغيلها.</p>

```bash
python -m pip install -r tests/requirements.txt
python tests/integration_test.py
```

<h3 dir="rtl" align="right">نتائج اختبار التكامل المحلي المسجلة</h3>

| Scenario | Observed result | Status |
| :--- | :--- | :---: |
| Live stock update | `10 → 15 → 10` units | PASS |
| Product API outage and recovery | `UNAVAILABLE` / service restarted | PASS |

<p dir="rtl" align="right">نجح الاختباران في التشغيل المحلي المسجل قبل الدمج النهائي. لا تمثل هذه النتائج اختبارات CI/CD أو إعادة تشغيل مؤكدة للنسخة المدمجة. تفاصيل الاختبارات متوفرة في <a href="docs/integration_tests.md">وثيقة اختبار التكامل</a>.</p>

<h2 dir="rtl" align="right">القرارات التقنية الرئيسية</h2>

<ul dir="rtl" align="right">
  <li><b>واجهة Backoffice بـ Server-Side Rendering (Flask + Jinja2):</b> تطبيق واحد يبني الصفحات ويتحقق من الصلاحيات، بدون JavaScript تقريبًا. العيب: كل عملية تعيد تحميل الصفحة.</li>
  <li><b>الاتصال بين واجهة العملاء وخدمة الذكاء الاصطناعي بـ REST:</b> كل سؤال مستقل، فيكفي طلب واحد ورد واحد، وهو أبسط في البناء والاختبار من WebSocket. العيب: الجواب يظهر كاملًا مرة واحدة بدون بث تدريجي.</li>
  <li><b>تسجيل الدخول بالجلسات (Flask session):</b> الصفحات يقدّمها نفس التطبيق، فالمتصفح يرسل الكوكي تلقائيًا، بدون الحاجة لتخزين Token وإرساله.</li>
  <li><b>تشفير كلمات المرور بـ Argon2id:</b> مصمم لكلمات المرور، بطيء ويستهلك ذاكرة مع Salt عشوائي، بعكس SHA256 السريع اللي يسمح بتجربة مليارات الاحتمالات في الثانية.</li>
  <li><b>الصلاحيات في الخادم:</b> كل مسار محمي بـ <code>admin_required</code> أو <code>common_required</code>، وفرع الموظف يُؤخذ من حسابه وليس من الطلب.</li>
  <li><b>بيانات المنتجات من Product API فقط:</b> قاعدة البيانات تحفظ رقم المنتج فقط، والأسماء والتفاصيل تُجلب عند الحاجة.</li>
  <li><b>وصول الذكاء الاصطناعي للمخزون عبر أدوات قراءة فقط في خادم MCP الخاص بنا:</b> بدل أداة قاعدة بيانات عامة، فالوكيل لا يستطيع تعديل البيانات أو قراءة جدول المستخدمين أو تنفيذ SQL عشوائي. العيب: نكتب الأدوات بأنفسنا، ويجيب فقط عن الأسئلة اللي تغطيها.</li>
  <li><b>اتصال الوكيل بخادم MCP عبر stdio:</b> خدمة الذكاء الاصطناعي تشغّل الخادم بنفسها، فلا يحتاج منفذًا أو خدمة إضافية.</li>
</ul>

<p dir="rtl" align="right">التفاصيل في <a href="docs/decision_record.md">سجل القرارات</a> و<a href="docs/auth.md">توثيق الصلاحيات</a> و<a href="docs/backoffice_ui.md">توثيق الواجهات</a>.</p>

<h2 dir="rtl" align="right">حدود النسخة الحالية</h2>

<ul dir="rtl" align="right">
  <li>يعتمد المساعد على توفر مزود الذكاء الاصطناعي وكتالوج المنتجات الخارجي.</li>
  <li>لا يدعم التطبيق حجز المنتجات أو تنفيذ عمليات الشراء أو حفظ سجل المحادثة.</li>
  <li>يقتصر وصول خادم MCP إلى قاعدة البيانات حاليًا على SQLite.</li>
  <li>إعداد التشغيل مخصص للتطوير المحلي، وليس للنشر الإنتاجي.</li>
</ul>

<h2 dir="rtl" align="right">التوثيق التقني</h2>

<ul dir="rtl" align="right">
  <li><a href="docs/architecture.md">معمارية النظام</a></li>
  <li><a href="docs/database.md">تصميم قاعدة البيانات</a></li>
  <li><a href="docs/auth.md">المصادقة والصلاحيات</a></li>
  <li><a href="docs/decision_record.md">القرارات الهندسية</a></li>
  <li><a href="docs/backoffice_ui.md">واجهات Backoffice والعميل</a></li>
  <li><a href="docs/mcp_tests.md">اختبارات MCP</a></li>
  <li><a href="docs/ai_tests.md">اختبارات المساعد</a></li>
  <li><a href="docs/integration_tests.md">اختبارات التكامل</a></li>
</ul>

<h2 dir="rtl" align="right">فريق العمل</h2>

<ul dir="rtl" align="right">
  <li>محمد البديع</li>
  <li>محمد الماضي</li>
  <li>راكان الجزار</li>
</ul>
