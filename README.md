# جمعية القادة 🚀

جمعية القادة للتنمية البشرية وريادة الأعمال الاجتماعية.

> **تمكين الشباب | تطوير المهارات | دعم المشاريع المبتكرة**

---

## 📋 المميزات

✅ موقع ويب حديث وسريع  
✅ نظام إدارة الأعضاء  
✅ استقبال الرسائل والطلبات  
✅ معرض الأنشطة والبرامج  
✅ لوحة تحكم إدارية  
✅ تصميم متجاوب (Responsive)  
✅ جاهز للنشر على Google Cloud Run  
✅ محسّن لـ SEO  

---

## 🛠️ المتطلبات

- Python 3.8+
- Flask 3.0
- SQLite3
- Docker (للنشر)

---

## 🚀 البدء السريع

### التشغيل المحلي

```bash
# 1. استنسخ المستودع
git clone <repository-url>
cd association_site

# 2. أنشئ بيئة افتراضية
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. ثبّت المتطلبات
pip install -r requirements.txt

# 4. شغّل التطبيق
python app.py
```

ثم افتح المتصفح على: **http://localhost:8080**

---

## 📁 هيكل المشروع

```
association_site/
├── app.py                    # تطبيق Flask الرئيسي
├── init_db.py               # تهيئة قاعدة البيانات
├── requirements.txt         # المتطلبات
├── Dockerfile              # للنشر على Cloud Run
├── .gcloudignore           # ملفات تتجاهلها gcloud
├── DEPLOYMENT.md           # دليل النشر
├── README.md              # هذا الملف
├── database.db            # قاعدة البيانات (تُنشأ تلقائياً)
├── static/                # الملفات الثابتة
│   ├── style.css         # الأنماط الرئيسية
│   ├── robots.txt        # لمحركات البحث
│   ├── sitemap.xml       # خريطة الموقع
│   └── uploads/          # الملفات المرفوعة
└── templates/            # قوالب HTML
    ├── base.html        # القالب الأساسي
    ├── index.html       # الصفحة الرئيسية
    ├── join.html        # صفحة الانضمام
    ├── activities.html  # الأنشطة
    ├── member.html      # بطاقة العضو
    ├── login.html       # تسجيل الدخول
    ├── admin.html       # لوحة التحكم
    └── 404.html         # صفحة الخطأ
```

---

## 🌐 النشر على Google Cloud Run

**للنشر الكامل والتفاصيل، اقرأ [DEPLOYMENT.md](DEPLOYMENT.md)**

الملخص السريع:

```bash
# 1. تسجيل الدخول
gcloud auth login

# 2. اضبط المشروع
gcloud config set project PROJECT_ID

# 3. فعّل الخدمات
gcloud services enable run.googleapis.com containerregistry.googleapis.com

# 4. ابنِ والنشر
gcloud builds submit --tag gcr.io/PROJECT_ID/mazdhaer-app

# 5. انشر على Cloud Run
gcloud run deploy mazdhaer-app \
  --image gcr.io/PROJECT_ID/mazdhaer-app \
  --platform managed \
  --region europe-west1 \
  --allow-unauthenticated \
  --memory 512Mi
```

---

## 🔐 الأمان

- ✅ CSRF Protection
- ✅ Password Hashing (Werkzeug)
- ✅ Security Headers
- ✅ HTTPS تلقائي على Cloud Run
- ✅ Session Management آمن

---

## 🎯 قائمة الصفحات

| الصفحة | المسار | الوصف |
|-------|--------|-------|
| الرئيسية | `/` | معلومات عن الجمعية |
| الانضمام | `/join` | نموذج الانضمام للجمعية |
| الأنشطة | `/activities` | عرض الفعاليات والبرامج |
| بطاقة العضو | `/member/<id>` | صفحة العضو الفردية |
| تسجيل الدخول | `/login` | دخول الإدارة |
| لوحة التحكم | `/admin` | إدارة الأعضاء والرسائل |

---

## 📊 إحصائيات

- **عدد الأعضاء**: 100+ عضو نشيط
- **المشاريع المنجزة**: 10+ مشروع
- **الفعاليات**: منتظمة شهرياً

---

## 📧 التواصل

تواصل معنا عبر نموذج الاتصال في الموقع أو:

- 📱 **الهاتف**: [أضف رقمك]
- 📧 **البريد الإلكتروني**: [أضف بريدك]
- 📍 **الموقع**: [أضف الموقع]
- 🌐 **الموقع الإلكتروني**: https://alqada.org

---

## 📜 الترخيص

هذا المشروع محمي بموجب MIT License

---

## 🤝 المساهمة

نرحب بمساهماتك! يرجى:

1. عمل Fork للمستودع
2. إنشاء فرع للميزة (`git checkout -b feature/AmazingFeature`)
3. Commit تغييراتك (`git commit -m 'Add AmazingFeature'`)
4. Push إلى الفرع (`git push origin feature/AmazingFeature`)
5. فتح Pull Request

---

## 📝 ملاحظات التطوير

### إضافة ميزات جديدة

1. أضف الـ routes في `app.py`
2. أنشئ قوالب في `templates/`
3. أضف الأنماط في `static/style.css`
4. حدّث `init_db.py` إذا احتجت جداول جديدة

### الاختبار قبل النشر

```bash
# تشغيل محلي
python app.py

# اختبار Docker
docker build -t mazdhaer .
docker run -p 8080:8080 mazdhaer
```

---

## 🔍 تحسين SEO

تم تحسين الموقع لـ SEO بـ:
- ✅ Meta descriptions و keywords
- ✅ Open Graph tags
- ✅ robots.txt و sitemap.xml
- ✅ Structured URLs
- ✅ Alt text للصور
- ✅ Mobile-friendly design

**انظر**: [DEPLOYMENT.md](DEPLOYMENT.md) لتسجيل الموقع في Google Search Console

---

## 🐛 حل المشاكل

### المشكلة: الملفات المرفوعة لا تظهر
```
الحل: استخدم Cloud Storage بدل الملفات المحلية
```

### المشكلة: قاعدة البيانات لا تعمل
```
الحل: نقل إلى Cloud SQL للإنتاج
```

### المشكلة: بطء التطبيق
```
الحل: زد عدد workers في Dockerfile
```

---

## 📚 مراجع مفيدة

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Google Cloud Run Docs](https://cloud.google.com/run/docs)
- [SEO Best Practices](https://developers.google.com/search/docs)
- [Docker Documentation](https://docs.docker.com/)

---

**تم تطوير هذا المشروع بواسطة فريق جمعية القادة** 💙

**آخر تحديث**: 10 يناير 2024
