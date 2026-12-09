# نفس الـ API مرتين: FastAPI و Django

مكتبة كتب كاملة (CRUD + بحث + صفحات + مفتاح API + اختبارات + Docker)، متعمولة مرتين بنفس العقد: مرة بـ **FastAPI** ومرة بـ **Django**. تقرأ الكود، تشغّل الاتنين جنب بعض، وتشوف بنفسك الفرق.

المشروع السادس (الأخير) من مشاريع كورس **Python من الصفر** — المستوى بتاع الأطر (Frameworks).

## ليه نفس الـ API مرتين؟

لأن السؤال الحقيقي مش "أنهي إطار أحسن؟"، السؤال "إمتى أختار ده وإمتى ده؟". ولما نفس الـ endpoints بتتعمل بالأداتين، الفرق يبقى واضح مش كلام:

| الحاجة | FastAPI | Django |
|---|---|---|
| المسار والطريقة | `@app.post("/api/books")` | مسار واحد + `request.method` |
| التحقق من البيانات | موديل Pydantic، ورسالة خطأ جاهزة | دالة تحقق بإيدك |
| الداتابيز | SQL خام (`sqlite3`) | ORM + migrations |
| التوثيق | `/docs` أوتوماتيك من الكود | ملف `docs/api.md` + index يدوي |
| لوحة إدارة | مش موجودة | جاهزة من غير كود |
| الأنسب لـ | API للخدمات، خدمات AI، شغل async | تطبيق ويب كامل، لوحة إدارة، فريق كبير |

## التشغيل

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

### نسخة FastAPI (بورت 8000)

```bash
uvicorn fastapi_app.main:app --reload --port 8000
```

- الـ docs التفاعلية: <http://127.0.0.1:8000/docs>
- البديل: <http://127.0.0.1:8000/redoc>
- الـ schema: <http://127.0.0.1:8000/openapi.json>

### نسخة Django (بورت 8001)

```bash
cd django_app
python manage.py migrate
python manage.py seed_books        # 3 كتب تجربة (اختياري)
python manage.py runserver 8001
```

- لوحة الإدارة: <http://127.0.0.1:8001/admin/> (اعمل `createsuperuser` الأول)
- فهرس الـ endpoints: <http://127.0.0.1:8001/>

## جرّب بنفسك

```bash
# قراءة (مفتوحة)
curl localhost:8000/api/books?limit=2
curl "localhost:8000/api/books?q=clean"

# إضافة (محتاجة مفتاح)
curl -X POST localhost:8000/api/books \
  -H 'Content-Type: application/json' -H 'X-API-Key: dev-key-123' \
  -d '{"title":"FastAPI للمحترفين","author":"أحمد عبد الوهاب","year":2026,"tags":["fastapi","api"]}'

# نفس الطلب على Django بالظبط (غيّر البورت بس)
curl -X POST localhost:8001/api/books \
  -H 'Content-Type: application/json' -H 'X-API-Key: dev-key-123' \
  -d '{"title":"Django للمحترفين","author":"أحمد عبد الوهاب","year":2026,"tags":["django","api"]}'
```

مخرجات حقيقية من تشغيل فعلي:

```
$ curl localhost:8000/api/books?q=clean
{"total":1,"limit":10,"offset":0,"items":[{"id":2,"title":"Clean Code","author":"Robert C. Martin","year":2008,"tags":["برمجة","جودة"],"created_at":"2026-12-09T02:21:07+00:00"}]}

$ curl -X POST localhost:8000/api/books -H 'Content-Type: application/json' -H 'X-API-Key: dev-key-123' -d '{"title":"FastAPI للمحترفين","author":"أحمد عبد الوهاب","year":2026,"tags":["fastapi","api"]}'
{"id":4,"title":"FastAPI للمحترفين","author":"أحمد عبد الوهاب","year":2026,"tags":["fastapi","api"],"created_at":"2026-12-09T02:21:14+00:00"}

$ curl -X POST localhost:8000/api/books -H 'Content-Type: application/json' -d '{"title":"x","author":"y","year":2020}'
401
```

والتحقق في FastAPI بيرجّع تفاصيل كل غلطة لوحده:

```json
{"detail":[{"type":"string_too_short","loc":["body","title"],"msg":"String should have at least 1 character","input":"","ctx":{"min_length":1}},
           {"type":"less_than_equal","loc":["body","year"],"msg":"Input should be less than or equal to 2100","input":3000,"ctx":{"le":2100}}]}
```

## عقد الـ API

الشرح الكامل مع كل الأمثلة والأكواد: [`docs/api.md`](docs/api.md)

| الطريقة | المسار | مفتاح؟ |
|---|---|---|
| GET | `/health` | لأ |
| GET | `/api/books?limit=&offset=&q=` | لأ |
| GET | `/api/books/{id}` | لأ |
| POST | `/api/books` | أيوه |
| PATCH | `/api/books/{id}` | أيوه |
| DELETE | `/api/books/{id}` | أيوه |
| GET | `/api/stats` | لأ |

المفتاح في الهيدر `X-API-Key`، والافتراضي للتجربة `dev-key-123`، وبيتغير بمتغير البيئة `LIBRARY_API_KEY`.

## الاختبارات

```bash
python -m pytest tests -q          # FastAPI: 12 اختبار
cd django_app && python manage.py test catalog   # Django: 12 اختبار
```

```
$ python -m pytest tests -q
............                                                     [100%]
12 passed, 1 warning in 0.09s

$ cd django_app && python manage.py test catalog
Ran 12 tests in 0.017s
OK
```

نفس السيناريوهات في الاتنين: قائمة، بحث، صفحات، 404، مفتاح ناقص، تحقق من البيانات، تعديل جزئي، حذف، وأرقام. أي فرق بين النسختين بيبان فورًا.

## Docker

```bash
docker compose up --build
```

- FastAPI على <http://localhost:8000/docs>
- Django على <http://localhost:8001/>

كل خدمة ليها Dockerfile، والداتابيز في volume عشان ما تضيعش مع الحاوية.

## هيكل المشروع

```
06-fastapi-django-api/
├── fastapi_app/
│   ├── main.py        # التطبيق والمسارات
│   ├── schemas.py     # موديلات Pydantic
│   ├── store.py       # SQL خام على SQLite
│   └── auth.py        # dependency المفتاح
├── django_app/
│   ├── manage.py
│   ├── config/        # settings + urls + wsgi/asgi
│   └── catalog/       # models + views + urls + admin + tests + migrations
├── tests/             # اختبارات FastAPI
├── docs/api.md        # عقد الـ API بالتفصيل
├── Dockerfile.fastapi
├── Dockerfile.django
├── docker-compose.yml
├── Makefile
└── guide_fastapi_django.pdf   # دليل المشروع من الفكرة للإنتاج
```

## من هنا للإنتاج

1. **سيرفر حقيقي بدل سيرفر التطوير:** `uvicorn fastapi_app.main:app --workers 4` لـ FastAPI، و`gunicorn config.wsgi:application --workers 4` لـ Django.
2. **داتابيز حقيقية:** PostgreSQL بدل SQLite، ومتغير بيئة للاتصال، وmigrations في CI.
3. **توثيق أقوى:** JWT أو OAuth بدل مفتاح ثابت، وصلاحيات لكل مستخدم.
4. **حماية:** HTTPS من reverse proxy (nginx/Caddy)، وCORS مضبوط، وrate limit.
5. **مراقبة:** logs منظمة، وhealth check حقيقي بيسأل الداتابيز، ومقاييس.
6. **نشر:** Docker على أي سيرفر، أو منصة زي Fly.io/Render، والـ CI بيشغّل الاختبارات قبل أي deploy.

## جرّب بنفسك

1. ضيف endpoint `GET /api/books/{id}/similar` بيرجّع كتب بنفس الـ tags.
2. ضيف حقل `rating` في النسختين، وشوف الفرق في عدد الملفات اللي هتلمسها.
3. غيّر التحقق في Django يرجّع 422 زي FastAPI، وخلي الاختبارات تعدي في الاتنين.
4. ضيف rate limit بسيط في FastAPI (middleware) واختبره.

الدليل الكامل (الهدف، خطوات البناء، ومسار المشروع للإنتاج): [`guide_fastapi_django.pdf`](guide_fastapi_django.pdf)
