# 🎓 CampusAI — Smart Study Assistant  
CampusAI یک دستیار هوشمند مطالعه است که فایل PDF را خوانده و برای شما:

- خلاصه‌ی آموزشی تولید می‌کند  
- آزمون تعاملی می‌سازد  
- پاسخ‌ها را خودکار تصحیح می‌کند  

## 🚀 ویژگی‌ها
- پشتیبانی فارسی، انگلیسی، فنلاندی
- استخراج متن PDF
- خلاصه‌سازی مبتنی بر هوش مصنوعی
- تولید آزمون چندگزینه‌ای/تشریحی
- تصحیح هوشمند و امتیازدهی
- ذخیره نتیجه آزمون PDF
- UI مدرن با Streamlit

## 🤠 تکنولوژی‌ها
| ابزار | کاربرد |
| --- | --- |
| Python | منطق برنامه |
| Streamlit | رابط کاربری |
| OpenAI API | خلاصه‌سازی + آزمون |
| PyMuPDF | استخراج متن PDF |
| FPDF | خروجی PDF |

## 📦 نصب و اجرا

```bash
git clone https://github.com/mahdiyehmoghzi/CampusAI-Study-Assistant.git
cd CampusAI-Study-Assistant
pip install -r requirements.txt
streamlit run app.py
```

## 🔑 تنظیم کلید API

فایل زیر را بسازید: `.streamlit/secrets.toml`

```toml
OPENAI_API_KEY = "YOUR_KEY"
```

## 📂 ساختار پروژه

```
CampusAI-Study-Assistant/
 ├─ app.py
 ├─ requirements.txt
 ├─ assets/
 │   └─ logo.png
 └─ .streamlit/
     └─ secrets.toml.example
```

## 🌍 دموی پروژه

🤠 *به زودی Demo link اضافه می‌شود*

## 💎 آینده پروژه

- پشتیبانی صوت و فایل Word
- embedding برای پیدا کردن صفحات دقیق‌تر
- قابلیت آپلود چند فایل
- سیستم Flashcards

## ⭐️ حمایت

اگر مفید بود ستاره ⭐️ یادت نره :)
