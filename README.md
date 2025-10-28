# 🎓 CampusAI — Smart Study Assistant

CampusAI is an intelligent study assistant that reads a PDF file and for you:

- Generates an educational summary
- Builds an interactive quiz
- Automatically grades the answers

## 🚀 Features

- Supports Persian, English, Finnish
- Extracts text from PDFs
- AI-powered summarization
- Generates multiple-choice and short-answer quizzes
- Smart grading and scoring
- Save quiz results as PDF
- Modern UI built with Streamlit

## 🧠 Technologies

| Tool | Purpose |
|-----------|-------------------|
| Python | Core application logic |
| Streamlit | User interface |
| OpenAI API | Summarization & quiz generation |
| PyMuPDF | PDF text extraction |
| FPDF | PDF output |

## 📦 Installation & Usage

```
git clone https://github.com/YOUR_USERNAME/CampusAI-Study-Assistant.git
cd CampusAI-Study-Assistant
pip install -r requirements.txt
streamlit run app.py
```

## 🔑 API Key Setup

Create a file `.streamlit/secrets.toml` with your OpenAI API key:

```toml
OPENAI_API_KEY = "YOUR_KEY"
```

## 📂 Project Structure

```
CampusAI-Study-Assistant/
 ├── app.py
 ├── requirements.txt
 ├── README.md
 ├── assets/
 │   └── logo.png
 └── .streamlit/
     └── secrets.toml.example
```

## 🌍 Demo

A live demo will be added soon.

## 💡 Future Roadmap

- Voice and Word document support
- Better page detection with embeddings
- Multiple file uploads
- Flashcard system

## ⭐️ Support

If you find this project useful, please star the repository!
