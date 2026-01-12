# دليل نشر جمعية مزدهر على Google Cloud Run 🚀

## المتطلبات الأساسية

تأكد من أن لديك:
- حساب Google Cloud (مع فترة تجريبية مجانية أو كارت ائتمان)
- Google Cloud CLI مثبتة: [تثبيت gcloud](https://cloud.google.com/sdk/docs/install)
- Docker مثبتة (اختياري - لاختبار محلي)

## الخطوات خطوة بخطوة

### 1️⃣ إعداد Google Cloud Project

```bash
# تسجيل الدخول إلى حسابك على Google
gcloud auth login

# اختر مشروعك الموجود أو أنشئ واحداً جديداً
# لإنشاء مشروع جديد:
gcloud projects create mazdhaer-project --name="Mazdhaer Association"

# اضبط المشروع النشط
gcloud config set project mazdhaer-project

# تفعيل Cloud Run API و Container Registry
gcloud services enable run.googleapis.com containerregistry.googleapis.com cloudbuild.googleapis.com
```

### 2️⃣ إعداد المستودع في Container Registry

```bash
# اضبط اسم المشروع
export PROJECT_ID=$(gcloud config get-value project)
export REGION=europe-west1  # أو اختر منطقة أخرى: us-central1, asia-east1
export IMAGE_NAME=mazdhaer-app

# بناء الصورة Docker ورفعها إلى Container Registry
gcloud builds submit --tag gcr.io/$PROJECT_ID/$IMAGE_NAME --timeout=3600
```

### 3️⃣ نشر التطبيق على Cloud Run

```bash
# نشر التطبيق
gcloud run deploy $IMAGE_NAME \
  --image gcr.io/$PROJECT_ID/$IMAGE_NAME \
  --platform managed \
  --region $REGION \
  --allow-unauthenticated \
  --memory 512Mi \
  --cpu 1 \
  --timeout 3600 \
  --set-env-vars "SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')"

# ستحصل على URL للتطبيق، لاحظه!
```

### 4️⃣ ربط اسم نطاق مخصص (Domain Mapping)

بعد نشر التطبيق، يمكنك ربط اسم نطاق:

```bash
# إذا كان لديك نطاق (مثل mazdhaer.org)
gcloud run domain-mappings create \
  --service=$IMAGE_NAME \
  --domain=mazdhaer.org \
  --region=$REGION

# ستحصل على تعليمات لتحديث سجلات DNS عند مزود النطاق
```

### 5️⃣ إعدادات DNS (عند مزود النطاق)

اتبع التعليمات من الأمر أعلاه وضف سجل CNAME يشير إلى:
```
ghs.googleusercontent.com
```

### 6️⃣ تفعيل SSL/HTTPS

Google Cloud Run يتعامل مع SSL تلقائياً! ✅
- HTTPS يتم تفعيله تلقائياً
- شهادات SSL آمنة من Google

---

## أوامر مفيدة

### عرض السجلات (Logs)
```bash
gcloud run logs read $IMAGE_NAME --region $REGION --limit 100
```

### تحديث التطبيق
```bash
# بعد إجراء تعديلات محلية:
gcloud builds submit --tag gcr.io/$PROJECT_ID/$IMAGE_NAME

# تحديث الخدمة
gcloud run deploy $IMAGE_NAME \
  --image gcr.io/$PROJECT_ID/$IMAGE_NAME \
  --region $REGION
```

### حذف التطبيق
```bash
gcloud run services delete $IMAGE_NAME --region $REGION
```

### إظهار تفاصيل الخدمة
```bash
gcloud run services describe $IMAGE_NAME --region $REGION
```

---

## تحسين SEO والظهور في Google Search

### 1️⃣ إنشاء حساب Google Search Console
1. اذهب إلى: https://search.google.com/search-console
2. أضف ملكيتك للنطاق
3. أرسل خريطة الموقع

### 2️⃣ إنشاء sitemap.xml

أضف هذا الملف في `static/sitemap.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url>
        <loc>https://mazdhaer.org/</loc>
        <lastmod>2024-01-10</lastmod>
        <priority>1.0</priority>
    </url>
    <url>
        <loc>https://mazdhaer.org/join</loc>
        <lastmod>2024-01-10</lastmod>
        <priority>0.8</priority>
    </url>
    <url>
        <loc>https://mazdhaer.org/activities</loc>
        <lastmod>2024-01-10</lastmod>
        <priority>0.8</priority>
    </url>
</urlset>
```

### 3️⃣ إضافة robots.txt

أضف ملف في `static/robots.txt`:

```txt
User-agent: *
Allow: /
Disallow: /login
Disallow: /admin
Disallow: /logout

Sitemap: https://mazdhaer.org/sitemap.xml
```

### 4️⃣ أضف هذه الأسطر في app.py (بعد إنشاء التطبيق):

```python
@app.route('/robots.txt')
def robots():
    return send_from_directory('static', 'robots.txt')

@app.route('/sitemap.xml')
def sitemap():
    return send_from_directory('static', 'sitemap.xml')
```

### 5️⃣ أرسل Sitemap في Search Console
- في Search Console، اذهب إلى Sitemaps
- أضف: `https://mazdhaer.org/sitemap.xml`

---

## ملاحظات مهمة ⚠️

### قاعدة البيانات SQLite
- الملف الحالي يستخدم SQLite (database.db)
- في Cloud Run، هذا قد لا يكون مثالياً للإنتاج
- **نصيحة**: استخدم Cloud SQL (MySQL/PostgreSQL) للإنتاج
  
#### تحويل إلى Cloud SQL:
```bash
# إنشاء instance MySQL
gcloud sql instances create mazdhaer-db \
  --database-version=MYSQL_8_0 \
  --tier=db-f1-micro \
  --region=$REGION

# إنشاء قاعدة بيانات
gcloud sql databases create mazdhaer --instance=mazdhaer-db

# إنشاء مستخدم
gcloud sql users create mazdhaer --instance=mazdhaer-db --password=YOUR_PASSWORD
```

---

## معالجة الأخطاء الشائعة

### ❌ "Permission denied" عند الترقية
```bash
# تحقق من الأذونات
gcloud projects get-iam-policy $PROJECT_ID
```

### ❌ "Port already in use" أثناء الاختبار المحلي
```bash
# استخدم port مختلف
PORT=8081 python app.py
```

### ❌ الملفات المرفوعة لا تظهر
```bash
# تأكد من وجود /static/uploads في Cloud Run
# ستحتاج لاستخدام Cloud Storage بدل الملفات المحلية
```

---

## اختبار التطبيق محلياً قبل النشر

```bash
# بناء صورة Docker محلياً
docker build -t mazdhaer:latest .

# تشغيل الصورة
docker run -e PORT=8080 -p 8080:8080 mazdhaer:latest

# الوصول عبر: http://localhost:8080
```

---

## رصد الأداء والتحليلات

### استخدام Google Cloud Monitoring
```bash
# عرض الإحصائيات
gcloud monitoring dashboards create --config-from-file=dashboard.yaml
```

### Google Analytics
أضف كود Google Analytics في base.html:
```html
<script async src="https://www.googletagmanager.com/gtag/js?id=GA_MEASUREMENT_ID"></script>
<script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', 'GA_MEASUREMENT_ID');
</script>
```

---

## تكاليف التشغيل المتوقعة 💰

- **Cloud Run**: مجاني للـ 2 مليون طلب/شهر
- **Container Registry**: مجاني لـ 500MB تخزين
- **Cloud Build**: مجاني لـ 120 دقيقة/يوم
- **Cloud SQL** (اختياري): حوالي $3-5/شهر

---

## الدعم والموارد

- [Google Cloud Run Docs](https://cloud.google.com/run/docs)
- [Cloud Run Pricing](https://cloud.google.com/run/pricing)
- [SEO Starter Guide](https://developers.google.com/search/docs)

**تم تحديث التطبيق بنجاح! 🎉**
