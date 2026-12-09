# عقد الـ API

نفس العقد متعمول مرتين: مرة بـ FastAPI (بورت 8000) ومرة بـ Django (بورت 8001). أي عميل بيشتغل مع واحد بيشتغل مع التاني.

## نقاط النهاية

| الطريقة | المسار | محتاج مفتاح؟ | بيرجّع |
|---|---|---|---|
| GET | `/health` | لأ | `{"status": "ok"}` |
| GET | `/api/books?limit=&offset=&q=` | لأ | `{total, limit, offset, items[]}` |
| GET | `/api/books/{id}` | لأ | كتاب واحد، أو 404 |
| POST | `/api/books` | أيوه | 201 والكتاب الجديد |
| PATCH | `/api/books/{id}` | أيوه | 200 والكتاب بعد التعديل |
| DELETE | `/api/books/{id}` | أيوه | 204 من غير جسم |
| GET | `/api/stats` | لأ | `{total, authors, oldest_year, newest_year}` |

المفتاح بيتنقل في الهيدر: `X-API-Key: dev-key-123` (بيتغير بمتغير البيئة `LIBRARY_API_KEY`).

## شكل الكتاب

```json
{
  "id": 1,
  "title": "أساسيات بايثون",
  "author": "أحمد عبد الوهاب",
  "year": 2026,
  "tags": ["python", "تعليم"],
  "created_at": "2026-12-09T02:21:07+00:00"
}
```

## أمثلة حقيقية

### قائمة مع بحث

```bash
curl "localhost:8000/api/books?q=clean&limit=5"
```

```json
{"total":1,"limit":10,"offset":0,"items":[{"id":2,"title":"Clean Code","author":"Robert C. Martin","year":2008,"tags":["برمجة","جودة"],"created_at":"2026-12-09T02:21:07+00:00"}]}
```

### إضافة كتاب

```bash
curl -X POST localhost:8000/api/books \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: dev-key-123' \
  -d '{"title":"FastAPI للمحترفين","author":"أحمد عبد الوهاب","year":2026,"tags":["fastapi","api"]}'
```

```json
{"id":4,"title":"FastAPI للمحترفين","author":"أحمد عبد الوهاب","year":2026,"tags":["fastapi","api"],"created_at":"2026-12-09T02:21:14+00:00"}
```

### تعديل جزئي

```bash
curl -X PATCH localhost:8000/api/books/1 \
  -H 'Content-Type: application/json' -H 'X-API-Key: dev-key-123' \
  -d '{"year": 2027}'
```

### أخطاء متوقعة

| الحالة | الكود | الشكل |
|---|---|---|
| مفتاح ناقص أو غلط | 401 | `{"detail": "مفتاح API غلط أو ناقص. ابعت X-API-Key."}` |
| كتاب مش موجود | 404 | `{"detail": "مفيش كتاب برقم 999"}` |
| بيانات غلط في FastAPI | 422 | قائمة أخطاء Pydantic بالحقل والسبب |
| بيانات غلط في Django | 400 | `{"detail": "title لازم يكون نص مش فاضي"}` |
| طريقة مش مدعومة | 405 | `{"detail": "الطريقة دي مش مدعومة على المسار ده"}` |

> ملاحظة مقصودة: FastAPI بيرجّع 422 للتحقق (ده سلوكه الافتراضي)، وDjango في المشروع بيرجّع 400 لأن التحقق مكتوب بإيدنا. لو عايز نفس الرقم في الاتنين، اكتب `400` في `RequestValidationError` handler.

## الفرق بين النسختين في الكود

| الحاجة | FastAPI | Django |
|---|---|---|
| المسار + الطريقة | decorator واحد لكل طريقة (`@app.post`) | مسار واحد لدالة، والفرق في `request.method` |
| التحقق | موديل Pydantic (`Field(ge=..., max_length=...)`) | دالة `validate_book` بإيدك |
| قاعدة البيانات | SQL خام + `sqlite3` | ORM (`Book.objects`) + migrations |
| الـ docs | `/docs` و `/redoc` و `/openapi.json` أوتوماتيك | `docs/api.md` + index يدوي |
| لوحة إدارة | لأ (محتاجة تشتغل بنفسك) | `admin/` جاهزة |
| الاختبارات | `pytest` + `TestClient` | `manage.py test` + `TestCase` |
| الهيكل | ملف واحد بيبدأ صغير | مشروع + app + settings من الأول |
