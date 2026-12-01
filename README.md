# محوّل الصور إلى أبيض وأسود

تطبيق أندرويد مكتوب بلغة Python وواجهة Kivy، ينفذ التحويل محلياً على الهاتف:

1. تحويل صورة ملوّنة إلى صورة أبيض وأسود فقط.
2. تحويل صورة رمادية إلى صورة أبيض وأسود فقط.

يستخدم التطبيق عتبة 128، لذلك تكون قيم الناتج 0 أو 255 فقط، وليس تدرجاً رمادياً.

## تشغيل الاختبارات

```bash
python -m pip install pillow pytest
pytest -q
```

## بناء APK محلياً

```bash
python -m pip install buildozer
buildozer android debug
```

## البناء عبر GitHub

ملف `.github/workflows/android.yml` يبني APK تلقائياً عند تشغيل Workflow يدوياً أو دفع Tag يبدأ بـ `v`.

لإنشاء إصدار:

```bash
git tag v1.0.0
git push origin v1.0.0
```

بعد اكتمال GitHub Actions يظهر ملف APK في Artifacts، ومع الـ tag يظهر أيضاً ضمن Releases.

## الخصوصية

لا يتم رفع الصور إلى خادم. المعالجة تتم على الجهاز.
