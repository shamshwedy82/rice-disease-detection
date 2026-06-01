# 🌾 حارس الزرع — نظام كشف أمراض الأرز

تطبيق ذكاء اصطناعي يساعد الفلاح على كشف أمراض الأرز الأربعة وعلاجها بمجرد تصوير النبات.

## الأمراض المكتشفة

| المرض | الاسم عربي |
|-------|-----------|
| Bacterial Blight | اللفحة البكتيرية |
| Rice Blast | بلاست الأرز |
| Sheath Blight | لفحة الغمد |
| Tungro | مرض تنجرو |

---

## ⚡ طريقة التشغيل (خطوة بخطوة)

### الخطوة 1 — تثبيت Python
تأكد إن Python 3.9 أو أحدث مثبت على جهازك.
تحقق بـ: `python --version`

### الخطوة 2 — تثبيت المتطلبات
```bash
pip install -r requirements.txt
```

### الخطوة 3 — وضع النموذج
ضع ملف `best.pt` (الناتج من التدريب) في **نفس مجلد** `app.py`

```
rice_disease_app/
├── app.py          ✅
├── best.pt         ✅  ← ضعه هنا
├── requirements.txt
└── README.md
```

### الخطوة 4 — تشغيل التطبيق
```bash
streamlit run app.py
```

افتح المتصفح على: `http://localhost:8501`

---

## 🏋️ تدريب النموذج (على Google Colab)

```python
from ultralytics import YOLO

model = YOLO('yolov8n.pt')
model.train(
    data='data.yaml',
    epochs=50,
    imgsz=640,
    batch=16,
    device='cuda'   # أو 'cpu' لو مفيش GPU
)
```

بعد التدريب، حمّل الملف من:
`runs/detect/train/weights/best.pt`

---

## 📊 نتائج التدريب الحالية (5 epochs تجريبية)

| المقياس | القيمة |
|---------|--------|
| mAP@0.5 | 0.540 |
| Precision | 0.60 |
| Recall | 0.61 |

> ⚠️ للحصول على دقة أعلى، درّب لـ 50-100 epoch

---

## 📁 هيكل المشروع

```
rice_disease_app/
├── app.py              # التطبيق الرئيسي (Streamlit)
├── best.pt             # النموذج المدرب (أضفه يدوياً)
├── requirements.txt    # المتطلبات
├── data.yaml           # إعدادات بيانات التدريب
├── .gitignore
└── README.md
```

---

## 🌐 نشر التطبيق على الإنترنت (مجاناً)

### Streamlit Cloud (الأسهل)
1. ارفع المشروع على GitHub (بدون `best.pt` — كبير جداً)
2. اذهب إلى [share.streamlit.io](https://share.streamlit.io)
3. اختر الـ repo وملف `app.py`
4. ارفع `best.pt` عبر Streamlit Secrets أو استضافة خارجية

---

## 📜 الرخصة
البيانات: CC BY 4.0 — [Roboflow Universe](https://universe.roboflow.com/rice-disease-f5b7p/rice-disease-3k7wz)
