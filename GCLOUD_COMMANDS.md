# ⚡ أوامر Gcloud السريعة

## 📋 المتطلبات الأولية

```bash
# 1. تثبيت Google Cloud CLI
# Windows/Mac/Linux: https://cloud.google.com/sdk/docs/install

# 2. تسجيل الدخول
gcloud auth login

# 3. اختر المنطقة (Region)
# أشهر الخيارات:
# - europe-west1 (بلجيكا - موصى به للعربية)
# - us-central1 (أمريكا)
# - asia-east1 (آسيا)

export REGION=europe-west1
export PROJECT_ID=YOUR_PROJECT_ID
export IMAGE_NAME=mazdhaer-app
```

---

## 🚀 أوامر النشر الأساسية

### 1️⃣ إنشاء مشروع جديد (إذا لم يكن موجوداً)

```bash
# إنشاء مشروع
gcloud projects create mazdhaer-project --name="Mazdhaer Association"

# الحصول على معرّف المشروع
gcloud projects list --format="table(projectId,name)"

# اضبط المشروع النشط
gcloud config set project $PROJECT_ID
```

### 2️⃣ تفعيل الخدمات المطلوبة

```bash
gcloud services enable \
    run.googleapis.com \
    containerregistry.googleapis.com \
    cloudbuild.googleapis.com
```

### 3️⃣ بناء الصورة Docker ورفعها

```bash
# الطريقة الأولى: باستخدام Google Cloud Build (موصى به)
gcloud builds submit --tag gcr.io/$PROJECT_ID/$IMAGE_NAME --timeout=3600

# الطريقة الثانية: بناء محلي ورفع (إذا كان Docker مثبتاً)
docker build -t gcr.io/$PROJECT_ID/$IMAGE_NAME .
docker push gcr.io/$PROJECT_ID/$IMAGE_NAME
```

### 4️⃣ نشر على Cloud Run

```bash
gcloud run deploy $IMAGE_NAME \
    --image gcr.io/$PROJECT_ID/$IMAGE_NAME \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --memory 512Mi \
    --cpu 1 \
    --timeout 3600 \
    --set-env-vars "SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

**سيظهر الرابط الخاص بتطبيقك! 🎉**

---

## 🔧 أوامر مفيدة أثناء التطوير

### عرض معلومات الخدمة
```bash
gcloud run services describe $IMAGE_NAME --region $REGION
```

### عرض سجلات الخطأ والعمليات
```bash
# آخر 50 سطر
gcloud run logs read $IMAGE_NAME --region $REGION --limit 50

# تتبع السجلات مباشرة (مثل tail)
gcloud run logs read $IMAGE_NAME --region $REGION --follow
```

### تحديث الخدمة بعد تعديلات
```bash
# بعد تعديل الكود:
gcloud builds submit --tag gcr.io/$PROJECT_ID/$IMAGE_NAME

# تحديث الخدمة
gcloud run deploy $IMAGE_NAME \
    --image gcr.io/$PROJECT_ID/$IMAGE_NAME \
    --region $REGION
```

### حذف الخدمة (إذا أردت)
```bash
gcloud run services delete $IMAGE_NAME --region $REGION
```

---

## 🌐 ربط النطاق المخصص

### الخطوة 1️⃣: إنشاء Domain Mapping

```bash
gcloud run domain-mappings create \
    --service=$IMAGE_NAME \
    --domain=mazdhaer.org \
    --region=$REGION
```

### الخطوة 2️⃣: الحصول على سجل DNS

```bash
gcloud run domain-mappings describe mazdhaer.org \
    --format="value(status.resourceRecords[0])"
```

### الخطوة 3️⃣: تحديث DNS عند مزود النطاق

أضف سجل CNAME:
```
Name: mazdhaer (أو @ للنطاق الرئيسي)
Type: CNAME
Value: ghs.googleusercontent.com.
```

---

## 🔐 إدارة متغيرات البيئة

### إضافة/تحديث متغير بيئة
```bash
gcloud run services update $IMAGE_NAME \
    --region $REGION \
    --set-env-vars "KEY=value"
```

### حذف متغير بيئة
```bash
gcloud run services update $IMAGE_NAME \
    --region $REGION \
    --unset-env-vars "KEY"
```

### عرض متغيرات البيئة الحالية
```bash
gcloud run services describe $IMAGE_NAME \
    --region $REGION \
    --format="value(spec.template.spec.containers[0].env)"
```

---

## 📊 مراقبة الأداء

### عرض إحصائيات الخدمة
```bash
gcloud monitoring dashboards create \
    --config-from-file=dashboard.yaml
```

### عرض استخدام الموارد
```bash
gcloud run services describe $IMAGE_NAME \
    --region $REGION \
    --format="table(spec.template.spec.containers[0].resources)"
```

---

## 🎯 تحسين SEO - تسجيل في Google Search

### 1. إنشاء حساب Google Search Console
- اذهب إلى: https://search.google.com/search-console
- أضف ملكيتك للنطاق

### 2. إرسال Sitemap
```bash
# الرابط المباشر:
https://mazdhaer.org/sitemap.xml

# يمكنك أيضاً عرض سجل الفهرسة:
gcloud logging read "resource.type=api" --limit 10
```

### 3. طلب إعادة الفهرسة
في Search Console، اختر:
- URL Inspection
- الصق رابط صفحتك
- اضغط "Request Indexing"

---

## 💾 النسخ الاحتياطية

### عمل نسخة احتياطية من قاعدة البيانات
```bash
# تحميل database.db من Cloud Run
gcloud run services proxy-commands $IMAGE_NAME \
    -- cat database.db > backup.db
```

---

## 🚨 معالجة الأخطاء الشائعة

### ❌ خطأ: "Permission denied"
```bash
# حل: تأكد من الأذونات
gcloud projects get-iam-policy $PROJECT_ID
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member=user:YOUR_EMAIL \
    --role=roles/run.admin
```

### ❌ خطأ: "Image not found"
```bash
# تأكد أن الصورة موجودة
gcloud container images list --repository=gcr.io/$PROJECT_ID
```

### ❌ خطأ: "Service already exists"
```bash
# قم بحذفها أولاً
gcloud run services delete $IMAGE_NAME --region $REGION

# ثم أنشئها من جديد
```

### ❌ التطبيق بطيء
```bash
# زيادة الذاكرة
gcloud run deploy $IMAGE_NAME \
    --image gcr.io/$PROJECT_ID/$IMAGE_NAME \
    --memory 1Gi \
    --region $REGION

# أو زيادة عدد workers في Dockerfile
```

---

## 📱 اختبار محلي قبل النشر

```bash
# 1. بناء الصورة محلياً
docker build -t mazdhaer:latest .

# 2. تشغيل الصورة
docker run -e PORT=8080 -p 8080:8080 mazdhaer:latest

# 3. افتح المتصفح على:
# http://localhost:8080
```

---

## 🔑 أوامر مساعدة أخرى

### عرض جميع الخدمات المنتشرة
```bash
gcloud run services list --region $REGION
```

### عرض جميع المشاريع
```bash
gcloud projects list
```

### اضبط المشروع الافتراضي
```bash
gcloud config set project $PROJECT_ID
gcloud config set run/region $REGION
```

### عرض الإعدادات الحالية
```bash
gcloud config list
```

---

## 📞 دعم وموارد إضافية

| الموضوع | الرابط |
|---------|--------|
| Google Cloud Run Docs | https://cloud.google.com/run/docs |
| Pricing | https://cloud.google.com/run/pricing |
| IAM & Security | https://cloud.google.com/run/docs/securing |
| SEO Basics | https://developers.google.com/search/docs |
| Flask Deployment | https://flask.palletsprojects.com/en/latest/deploying |

---

## ✨ ملخص الخطوات السريعة

```bash
# نسخ واحتفظ بهذا الأمر:
gcloud builds submit --tag gcr.io/PROJECT_ID/mazdhaer-app --timeout=3600 && \
gcloud run deploy mazdhaer-app \
    --image gcr.io/PROJECT_ID/mazdhaer-app \
    --platform managed \
    --region europe-west1 \
    --allow-unauthenticated \
    --memory 512Mi
```

**استبدل PROJECT_ID بمعرّف مشروعك!**

---

**آخر تحديث**: 10 يناير 2024
**الحالة**: ✅ جاهز للإنتاج
