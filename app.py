import streamlit as st
from PIL import Image
import numpy as np
import os

st.set_page_config(
    page_title="حارس الزرع - كشف أمراض الأرز",
    page_icon="🌾",
    layout="centered"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Tajawal', sans-serif;
    direction: rtl;
}

.header-box {
    background: linear-gradient(135deg, #2d5a1b, #4a8c2a);
    border-radius: 16px;
    padding: 2rem;
    text-align: center;
    color: white;
    margin-bottom: 2rem;
    box-shadow: 0 4px 20px rgba(45,90,27,0.3);
}
.header-box h1 { font-size: 2.2rem; font-weight: 900; margin: 0; }
.header-box p  { font-size: 1rem; opacity: 0.85; margin: 0.5rem 0 0; }

.disease-card {
    background: white;
    border-radius: 12px;
    padding: 1.5rem;
    margin-top: 1.5rem;
    border-right: 6px solid #4a8c2a;
    box-shadow: 0 2px 12px rgba(0,0,0,0.08);
}
.disease-name  { font-size: 1.5rem; font-weight: 900; color: #2d5a1b; }
.arabic-name   { font-size: 1rem; color: #666; margin-bottom: 1rem; }

.section-title {
    font-size: 1rem;
    font-weight: 700;
    color: #2d5a1b;
    border-bottom: 2px solid #e0d5c0;
    padding-bottom: 0.3rem;
    margin: 1rem 0 0.5rem;
}
.treatment-item {
    background: #f0f7eb;
    border-radius: 8px;
    padding: 0.5rem 0.8rem;
    margin: 0.3rem 0;
    font-size: 0.95rem;
    color: #333;
}
.confidence-bar {
    background: #e0e0e0;
    border-radius: 10px;
    height: 12px;
    margin: 0.5rem 0;
    overflow: hidden;
}
.confidence-fill {
    background: linear-gradient(90deg, #4a8c2a, #7bc142);
    height: 100%;
    border-radius: 10px;
}
.warn-box {
    background: #fff3cd;
    border: 1px solid #ffc107;
    border-radius: 10px;
    padding: 1rem;
    margin: 1rem 0;
    color: #856404;
    font-size: 0.9rem;
}
</style>
""", unsafe_allow_html=True)

# ---- بيانات الأمراض ----
DISEASE_INFO = {
    "Bacterial Blight": {
        "arabic": "اللفحة البكتيرية",
        "emoji": "🔵",
        "description": "مرض بكتيري يسبب اصفرار وذبول حواف الأوراق ثم جفافها، وينتشر بالمياه والرياح.",
        "symptoms": [
            "اصفرار حواف الأوراق",
            "ظهور بقع مائية داكنة",
            "ذبول وجفاف الأوراق",
            "إفراز سائل أصفر عند الضغط"
        ],
        "treatment": [
            "رش مبيد نحاسي مثل كبريتات النحاس أو Copper Oxychloride",
            "تجنب الري بالرش المفرط",
            "إزالة النباتات المصابة وحرقها بعيداً",
            "استخدام بذور مقاومة للمرض",
            "تقليل الأسمدة الآزوتية"
        ],
        "warning": "المرض ينتشر بسرعة مع الرياح والمطر — ارش كامل الحقل وليس الجزء المصاب فقط."
    },
    "Rice Blast": {
        "arabic": "بلاست الأرز",
        "emoji": "🟡",
        "description": "أخطر أمراض الأرز الفطرية، يصيب الأوراق والسنابل ويسبب خسائر كبيرة في المحصول.",
        "symptoms": [
            "بقع رمادية بيضاوية الشكل على الأوراق",
            "حواف بنية للبقع",
            "اصفرار حول البقع",
            "تلف السنابل وفقدان الحبوب"
        ],
        "treatment": [
            "رش مبيدات فطرية مثل Tricyclazole أو Isoprothiolane",
            "ابدأ الرش فور ظهور الأعراض",
            "تجنب التسميد الزائد بالآزوت",
            "تحسين صرف الحقل وتهويته",
            "استخدام أصناف مقاومة في الموسم القادم"
        ],
        "warning": "البلاست يشتد في الجو البارد ليلاً والحار نهاراً مع رطوبة عالية — ارش وقائياً عند هذه الظروف."
    },
    "Sheath Blight": {
        "arabic": "لفحة الغمد",
        "emoji": "🟢",
        "description": "مرض فطري يصيب غمد الأوراق ويسبب تعفن الساق، ينتشر في ظروف الرطوبة العالية والزراعة الكثيفة.",
        "symptoms": [
            "بقع بيضاوية على غمد الورقة",
            "حواف بنية داكنة للبقع",
            "تعفن الساق من الداخل",
            "سقوط النبات عند الإصابة الشديدة"
        ],
        "treatment": [
            "رش مبيد Validamycin أو Hexaconazole أو Propiconazole",
            "تقليل كثافة الزراعة في المتر الواحد",
            "تصريف مياه الحقول جيداً",
            "إزالة بقايا المحصول السابق وحرقها",
            "تقليل تسميد النيتروجين"
        ],
        "warning": "المرض يبدأ من قاع النبات ويصعد لأعلى — افحص السوق والغمد بانتظام وليس الأوراق فقط."
    },
    "Tungro": {
        "arabic": "مرض تنجرو",
        "emoji": "🔴",
        "description": "مرض فيروسي ينتقل عبر حشرة النطاط الأخضر، يسبب اصفراراً شديداً وتقزماً للنبات.",
        "symptoms": [
            "اصفرار وتبرتق الأوراق",
            "تقزم النبات وضعف النمو",
            "تأخر النضج",
            "قلة عدد السنابل أو خلوها من الحبوب"
        ],
        "treatment": [
            "مكافحة حشرة النطاط الأخضر الناقلة بمبيدات مناسبة",
            "رش Imidacloprid أو Carbofuran للقضاء على الحشرة",
            "إزالة النباتات المصابة فوراً ومنع انتشار الفيروس",
            "استخدام أصناف مقاومة للفيروس",
            "الزراعة في الوقت المناسب لتجنب أوج انتشار النطاط"
        ],
        "warning": "لا يوجد علاج مباشر للفيروس — الحل الوحيد هو القضاء على الحشرة الناقلة وإزالة النباتات المصابة فوراً."
    }
}

CLASS_NAMES = ['Bacterial Blight', 'Rice Blast', 'Sheath Blight', 'Tungro']

# ---- تحميل النموذج ----
@st.cache_resource
def load_model():
    model_path = "best.pt"
    if not os.path.exists(model_path):
        return None, "ملف النموذج best.pt غير موجود في مجلد التطبيق"
    try:
        from ultralytics import YOLO
        model = YOLO(model_path)
        return model, None
    except ImportError:
        return None, "مكتبة ultralytics غير مثبتة — شغّل: pip install ultralytics"
    except Exception as e:
        return None, f"خطأ في تحميل النموذج: {str(e)}"

model, model_error = load_model()

# ---- Header ----
st.markdown("""
<div class="header-box">
    <h1>🌾 حارس الزرع</h1>
    <p>صوّر نباتك — النظام يكشف المرض ويعطيك العلاج فوراً</p>
</div>
""", unsafe_allow_html=True)

# حالة النموذج
if model:
    st.success("✅ النموذج محمّل وجاهز للتحليل")
else:
    st.markdown(f"""
    <div class="warn-box">
        ⚠️ <strong>النموذج غير محمّل:</strong> {model_error}<br>
        ضع ملف <code>best.pt</code> في نفس مجلد <code>app.py</code> ثم أعد تشغيل التطبيق.
    </div>
    """, unsafe_allow_html=True)

# ---- رفع الصورة ----
st.markdown("### 📸 ارفع صورة النبات")
uploaded_file = st.file_uploader(
    "اختر صورة",
    type=["jpg", "jpeg", "png", "webp"],
    label_visibility="collapsed"
)
st.caption("الصيغ المدعومة: JPG, JPEG, PNG, WEBP")

if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(image, caption="الصورة المرفوعة", use_container_width=True)

    if st.button("🔍 تحليل الصورة", use_container_width=True, type="primary"):

        if not model:
            st.error("❌ لا يمكن التحليل — النموذج غير محمّل. ضع ملف best.pt وأعد التشغيل.")
        else:
            with st.spinner("🌿 جاري فحص الصورة..."):
                try:
                    results = model(image)
                    boxes = results[0].boxes

                    if boxes is not None and len(boxes) > 0:
                        class_ids   = boxes.cls.cpu().numpy().astype(int)
                        confidences = boxes.conf.cpu().numpy()

                        # أعلى نتيجة ثقة
                        best_idx   = int(np.argmax(confidences))
                        class_id   = class_ids[best_idx]
                        confidence = float(confidences[best_idx])

                        if class_id < len(CLASS_NAMES):
                            detected = CLASS_NAMES[class_id]
                            info     = DISEASE_INFO[detected]
                            conf_pct = confidence * 100

                            st.markdown(f"""
                            <div class="disease-card">
                                <div class="disease-name">{info['emoji']} {detected}</div>
                                <div class="arabic-name">{info['arabic']}</div>
                                <div style="margin-bottom:0.5rem">
                                    <span style="font-size:0.85rem;color:#666">نسبة الثقة: {conf_pct:.1f}%</span>
                                    <div class="confidence-bar">
                                        <div class="confidence-fill" style="width:{conf_pct:.1f}%"></div>
                                    </div>
                                </div>
                                <div class="section-title">📋 وصف المرض</div>
                                <p style="color:#444;font-size:0.95rem;line-height:1.7">{info['description']}</p>
                                <div class="section-title">🔬 الأعراض</div>
                                {''.join([f'<div class="treatment-item">• {s}</div>' for s in info['symptoms']])}
                                <div class="section-title">💊 خطوات العلاج</div>
                                {''.join([f'<div class="treatment-item">✅ {t}</div>' for t in info['treatment']])}
                                <div class="section-title">⚠️ تحذير مهم</div>
                                <div class="warn-box">{info['warning']}</div>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.warning("⚠️ تم اكتشاف شيء ما لكن تعذر تحديد نوع المرض بدقة.")
                    else:
                        st.success("✅ لم يتم اكتشاف أي مرض — النبات يبدو سليماً! تابع مراقبته بانتظام.")

                except Exception as e:
                    st.error(f"❌ خطأ أثناء التحليل: {str(e)}")

# ---- Footer ----
st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#888;font-size:0.85rem'>"
    "🌾 حارس الزرع | مدعوم بـ YOLOv8 | بيانات: Roboflow CC BY 4.0"
    "</div>",
    unsafe_allow_html=True
)
