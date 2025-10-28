# app.py — CampusAI (final)
import os, time, json, textwrap
import streamlit as st

# External libs
try:
    import fitz  # PyMuPDF
except Exception:
    st.error("لطفاً PyMuPDF را نصب کنید: pip install PyMuPDF")
    st.stop()

try:
    from fpdf import FPDF
except Exception:
    st.error("لطفاً fpdf را نصب کنید: pip install fpdf")
    st.stop()

try:
    from openai import OpenAI
except Exception:
    st.error("لطفاً openai را نصب کنید: pip install openai")
    st.stop()

# ---------------- page config / style ----------------
st.set_page_config(page_title="CampusAI — Smart Study Assistant", page_icon="🎓", layout="wide")

# basic theme + dynamic direction (we will change direction per language later)
PRIMARY = "#0d9488"
st.markdown(
    f"""
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap');
      body, html, [class*="css"] {{ font-family: Inter, sans-serif; }}
      .app-card {{ background: white; border-radius:12px; padding:16px; box-shadow:0 6px 20px rgba(15,23,42,0.05); }}
      .btn {{ background:{PRIMARY}; color:white; border-radius:10px; padding:8px 14px; font-weight:600; }}
      .muted {{ color:#6b7280; }}
      .logo-fallback {{ font-weight:700; color:{PRIMARY}; font-size:20px; }}
      .progress-wrap {{ margin-top:8px; }}
    </style>
    """, unsafe_allow_html=True
)

# ---------------- OpenAI client ----------------
try:
    OPENAI_KEY = st.secrets["OPENAI_API_KEY"]
except Exception:
    st.error("❌ لطفاً کلید OPENAI_API_KEY را در فایل .streamlit/secrets.toml قرار دهید.")
    st.stop()

client = OpenAI(api_key=OPENAI_KEY)
PREFERRED_MODEL = "gpt-4o-mini"
FALLBACK_MODEL = "gpt-3.5-turbo"

def choose_model():
    return PREFERRED_MODEL

# ---------------- Translations ----------------
LANGS = ["فارسی", "English", "Suomi"]
lang = st.sidebar.radio("🌍 Language / زبان / Kieli", LANGS, index=0)

# direction and small RTL/LTR CSS
if lang == "فارسی":
    st.markdown("<style>html, body, [class*='css'] {direction: rtl; text-align: right;}</style>", unsafe_allow_html=True)
else:
    st.markdown("<style>html, body, [class*='css'] {direction: ltr; text-align: left;}</style>", unsafe_allow_html=True)

T = {
    "فارسی": {
        "app_title": "CampusAI",
        "app_sub": "دستیار هوشمند مطالعه — خلاصه و آزمون تعاملی",
        "upload": "📄 فایل PDF را آپلود کنید",
        "summary_mode": "خلاصه از کل فایل یا بازه صفحات؟",
        "entire": "کل فایل",
        "range": "محدوده صفحات",
        "start_page": "شماره صفحه شروع",
        "end_page": "شماره صفحه پایان",
        "summarize": "✨ خلاصه کن",
        
        "generate_quiz": "🧩 تولید آزمون",
        "test_type": "نوع آزمون",
        "mcq": "چند گزینه‌ای",
        "short": "تشریحی",
        "mixed": "ترکیبی",
        "num_questions": "تعداد سوالات",
        "start_test": "🚀 شروع آزمون",
        "submit": "✅ ارسال",
        "next": "➡️ سؤال بعد",
        "restart": "🔁 شروع دوباره",
        "correct_msg": "✅ پاسخ شما صحیح است.",
        "wrong_msg": "❌ پاسخ اشتباه است. پاسخ صحیح:",
        "explain": "توضیح:",
        "progress": "پیشرفت آزمون",
        "final_score": "📊 نمره نهایی"
    },
    "English": {
        "app_title": "CampusAI",
        "app_sub": "Smart Study Assistant — Summary & Interactive Quiz",
        "upload": "📄 Upload PDF file",
        "summary_mode": "Summary for full file or page range?",
        "entire": "Full file",
        "range": "Page range",
        "start_page": "Start page",
        "end_page": "End page",
        "summarize": "✨ Summarize",
        "save_pdf": "Save summary as PDF",
        "generate_quiz": "🧩 Generate Quiz",
        "test_type": "Test type",
        "mcq": "Multiple Choice",
        "short": "Short Answer",
        "mixed": "Mixed",
        "num_questions": "Number of questions",
        "start_test": "🚀 Start Test",
        "submit": "✅ Submit",
        "next": "➡️ Next",
        "restart": "🔁 Restart",
        "correct_msg": "✅ Your answer is correct.",
        "wrong_msg": "❌ Incorrect. Correct answer:",
        "explain": "Explanation:",
        "progress": "Quiz Progress",
        "final_score": "📊 Final Score"
    },
    "Suomi": {
        "app_title": "CampusAI",
        "app_sub": "Älykäs opiskeluavustaja — tiivistelmä & interaktiivinen testi",
        "upload": "📄 Lataa PDF",
        "summary_mode": "Tiivistelmä koko tiedostosta vai sivualueelta?",
        "entire": "Koko tiedosto",
        "range": "Sivualue",
        "start_page": "Aloitussivu",
        "end_page": "Lopetussivu",
        "summarize": "✨ Tiivistä",
        "save_pdf": "Tallenna tiivistelmä PDF:ksi",
        "generate_quiz": "🧩 Luo testi",
        "test_type": "Testin tyyppi",
        "mcq": "Monivalinta",
        "short": "Avoin vastaus",
        "mixed": "Sekoitettu",
        "num_questions": "Kysymysten määrä",
        "start_test": "🚀 Aloita testi",
        "submit": "✅ Lähetä",
        "next": "➡️ Seuraava",
        "restart": "🔁 Uudelleen",
        "correct_msg": "✅ Oikein.",
        "wrong_msg": "❌ Väärin. Oikea vastaus:",
        "explain": "Selitys:",
        "progress": "Testin eteneminen",
        "final_score": "📊 Lopullinen pistemäärä"
    }
}[lang]

# ---------------- Logo (assets/logo.png) ----------------
logo_path = os.path.join(os.path.dirname(__file__), "assets", "logo.png")
c1, c2 = st.columns([0.2, 1])
with c1:
    if os.path.exists(logo_path):
        st.image(logo_path, width=92)
    else:
        # fallback: simple text badge
        st.markdown(f"<div class='logo-fallback'>{T['app_title']}</div>", unsafe_allow_html=True)
with c2:
    st.markdown(f"<h3 style='color:{PRIMARY}; margin:0'>{T['app_title']}</h3>", unsafe_allow_html=True)
    st.markdown(f"<div class='muted'>{T['app_sub']}</div>", unsafe_allow_html=True)
st.markdown("---")

# ---------------- Helpers ----------------
def extract_pages_from_pdf_bytes(pdf_bytes):
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages = [p.get_text("text") or "" for p in doc]
    return pages

def save_text_to_pdf(text, filename, title="CampusAI"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=12)
    try:
        pdf.set_font("Arial", size=12)
    except Exception:
        pdf.add_font("DejaVu", "", "DejaVuSans.ttf", uni=True)
        pdf.set_font("DejaVu", size=12)
    if title:
        pdf.multi_cell(0, 8, title)
        pdf.ln(4)
    for chunk in textwrap.wrap(text, 900):
        pdf.multi_cell(0, 8, chunk)
    pdf.output(filename)
    return filename

def extract_json_from_model_output(s):
    if not s:
        return None
    s = s.strip()
    # find JSON substring
    starts = [i for i in (s.find("["), s.find("{")) if i!=-1]
    if starts:
        start = min(starts)
        if s[start] == "[":
            end = s.rfind("]")+1
        else:
            end = s.rfind("}")+1
        candidate = s[start:end]
        try:
            return json.loads(candidate)
        except Exception:
            pass
    try:
        return json.loads(s)
    except Exception:
        return None

def safe_int_page(p):
    try:
        pstr = str(p).strip()
        if pstr.isdigit():
            return int(pstr)
        # try to extract digits
        import re
        m = re.search(r"(\d+)", pstr)
        if m:
            return int(m.group(1))
    except Exception:
        pass
    return None

# ---------------- Upload PDF & choose range ----------------
uploaded = st.file_uploader(T["upload"], type=["pdf"])
if not uploaded:
    st.stop()

pdf_bytes = uploaded.read()
pages = extract_pages_from_pdf_bytes(pdf_bytes)
n_pages = len(pages)
st.success(f"✅ PDF loaded. {n_pages} pages.")

st.markdown("### 📚 " + ("Preview / پیش‌نمایش" if lang=="فارسی" else "Preview"))
st.write(textwrap.shorten("\n\n".join(pages[:min(3, n_pages)]), width=1500))

mode = st.radio(T["summary_mode"], (T["entire"], T["range"]))
if mode == T["range"]:
    sp = st.number_input(T["start_page"], min_value=1, max_value=n_pages, value=1)
    ep = st.number_input(T["end_page"], min_value=sp, max_value=n_pages, value=min(n_pages, sp+2))
    source_text = "\n\n".join(pages[sp-1:ep])
else:
    source_text = "\n\n".join(pages)

# ---------------- Summarize (OpenAI) ----------------
summary_text = ""
if st.button(T["summarize"]):
    model = choose_model()
    prompt_map = {
        "فارسی": f"متن زیر را به فارسی خلاصه کن؛ ابتدا عناوین اصلی را بیاور و سپس هر بخش را خلاصه و آموزنده توضیح بده:\n\n{source_text}",
        "English": f"Summarize the following text in English. List main topics first and briefly explain each:\n\n{source_text}",
        "Suomi": f"Tiivistä seuraava teksti suomeksi. Listaa pääaiheet ensin ja selitä kukin lyhyesti:\n\n{source_text}"
    }
    prompt = prompt_map[lang]
    with st.spinner("⏳ Generating summary..."):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role":"system","content":"You are a concise summarizer."},
                          {"role":"user","content":prompt}],
                temperature=0.0,
                max_tokens=1500
            )
            summary_text = resp.choices[0].message.content.strip()
        except Exception:
            # fallback simple summary (local)
            summary_text = textwrap.shorten(source_text, width=1200, placeholder="...")
    if summary_text:
        st.subheader("✨ " + ("خلاصه" if lang=="فارسی" else "Summary"))
        st.write(summary_text)
        

# ---------------- Quiz generation ----------------
st.markdown("---")
st.header(T["generate_quiz"])
test_type = st.selectbox(T["test_type"], (T["mcq"], T["short"], T["mixed"]))
n_questions = st.number_input(T["num_questions"], min_value=1, max_value=20, value=5, step=1)

def build_quiz_prompt(src, lang, kind, n):
    if lang == "فارسی":
        instr = f"از متن زیر یک آزمون {kind} شامل {n} سؤال تولید کن. خروجی را حتماً به صورت JSON (آرایه) بازگردان. هر سؤال: id, type ('mcq' یا 'short'), question, options (برای mcq آرایه)، answer، explanation، page داشته باشد.\n\nمتن:\n{src}"
    elif lang == "English":
        instr = f"From the text below create a {kind} quiz with {n} questions. Return EXACTLY a JSON array. Each object: id, type ('mcq' or 'short'), question, options (array for mcq), answer, explanation, page.\n\nText:\n{src}"
    else:
        instr = f"Based on the text below create a {kind} quiz with {n} questions. Return EXACTLY a JSON array with fields: id, type, question, options, answer, explanation, page.\n\nText:\n{src}"
    return instr

def generate_quiz_from_model(src, kind, n):
    model = choose_model()
    prompt = build_quiz_prompt(src, lang, kind, n)
    with st.spinner("⏳ Generating quiz..."):
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role":"system","content":"You are a helpful quiz generator. Return only JSON array."},
                          {"role":"user","content":prompt}],
                temperature=0.0,
                max_tokens=1500
            )
            raw = resp.choices[0].message.content
            parsed = extract_json_from_model_output(raw)
            if not parsed:
                st.error("Model didn't return valid JSON. Using fallback sample quiz.")
                return None
            return parsed
        except Exception:
            st.warning("Quiz generation failed; you'll get a simple fallback quiz.")
            return None

if st.button(T["generate_quiz"]):
    src_for_quiz = summary_text if summary_text else source_text
    quiz_json = generate_quiz_from_model(src_for_quiz, test_type, n_questions)
    if quiz_json:
        st.session_state.quiz = quiz_json
    else:
        # fallback simple generator (split text into chunks)
        fallback = []
        for i in range(n_questions):
            # create alternating mcq/short if mixed
            qtype = "mcq" if test_type=="چند گزینه‌ای" or (test_type=="ترکیبی" and i%2==0) else "short"
            fallback.append({
                "id": i+1,
                "type": qtype,
                "question": f"Sample question {i+1}",
                "options": ["Option A", "Option B", "Option C"] if qtype=="mcq" else [],
                "answer": "Option B" if qtype=="mcq" else "Key point",
                "explanation": "Sample explanation",
                "page": 1
            })
        st.session_state.quiz = fallback
    st.session_state.current_index = 0
    st.session_state.results = []
    st.session_state.score = 0
    st.session_state.quiz_started = True
    st.success("✅ Quiz ready. Press Start Test below.")
    st.button(T["start_test"])  # visual hint

# ---------------- Interactive quiz UI ----------------
st.markdown("---")
if st.session_state.get("quiz_started", False) and st.session_state.get("quiz"):
    quiz = st.session_state.quiz
    total_q = len(quiz)
    idx = st.session_state.get("current_index", 0)

    # progress
    prog = int((idx/total_q)*100) if total_q>0 else 0
    st.progress(prog)
    st.markdown(f"**{T['progress']}**: {idx}/{total_q}")

    def page_excerpt_safe(page):
        pn = safe_int_page(page)
        if pn and 1 <= pn <= n_pages:
            return textwrap.shorten(pages[pn-1], width=800, placeholder="...")
        return None

    if idx < total_q:
        q = quiz[idx]
        qid = q.get("id", idx+1)
        qtype = q.get("type","mcq").lower()
        st.markdown(f"### {idx+1}. {q.get('question')}")
        answer_key = f"ans_{qid}"
        if qtype == "mcq":
            options = q.get("options", [])
            if options:
                user_answer = st.radio("👇", options, key=answer_key)
            else:
                user_answer = st.text_input("Answer:", key=answer_key)
        else:
            user_answer = st.text_area("✍️", key=answer_key)

        fb_key = f"fb_{qid}"
        if fb_key not in st.session_state:
            st.session_state[fb_key] = None

        if st.button(T["submit"], key=f"submit_{qid}"):
            if not user_answer or str(user_answer).strip()=="":
                st.warning("Please enter an answer / لطفاً پاسخ دهید.")
            else:
                # grader via model
                def grade_via_model(qobj, user_ans):
                    model = choose_model()
                    if lang=="فارسی":
                        prompt = f"برای سوال زیر پاسخ کاربر را با پاسخ کلید مقایسه کن و JSON بازگردان: {{\"correct\": true/false, \"score\": 0 or 1, \"explanation\":\"...\"}}.\n\nسوال: {qobj.get('question')}\nپاسخ کلیدی: {qobj.get('answer')}\nپاسخ کاربر: {user_ans}\nاگر چند گزینه‌ای است، تطبیق معنایی کافیست؛ اگر تشریحی، از نظر مفهومی قضاوت کن."
                    else:
                        prompt = f"Compare user's answer with the correct one and return EXACT JSON: {{\"correct\": true/false, \"score\": 0 or 1, \"explanation\":\"...\"}}.\n\nQuestion: {qobj.get('question')}\nCorrect: {qobj.get('answer')}\nUser answer: {user_ans}\nIf MCQ consider semantic match; if short answer judge conceptually."
                    try:
                        resp = client.chat.completions.create(
                            model=model,
                            messages=[{"role":"system","content":"You are an objective grader. Return only JSON."},
                                      {"role":"user","content":prompt}],
                            temperature=0.0,
                            max_tokens=300
                        )
                        raw = resp.choices[0].message.content
                        parsed = extract_json_from_model_output(raw)
                        if isinstance(parsed, dict) and "correct" in parsed:
                            return parsed
                    except Exception:
                        pass
                    # fallback heuristic
                    correct = str(qobj.get("answer","")).strip().lower()
                    user = str(user_ans).strip().lower()
                    ok = (correct == user) or (correct in user) or (user in correct)
                    return {"correct": ok, "score": 1 if ok else 0, "explanation": "(auto-graded)"}

                grade = grade_via_model(q, user_answer)
                correct = bool(grade.get("correct", False))
                score = int(grade.get("score", 0))
                explanation = grade.get("explanation","")

                st.session_state.results.append({
                    "id": qid,
                    "question": q.get("question"),
                    "user_answer": user_answer,
                    "correct": correct,
                    "score": score,
                    "page": q.get("page")
                })
                st.session_state.score = st.session_state.get("score",0) + score

                if correct:
                    st.success(f"✅ {T['correct_msg']}  —  {T['explain']} {explanation}")
                else:
                    st.error(f"❌ {T['wrong_msg']} {q.get('answer')} (page: {q.get('page')})")
                    excerpt = page_excerpt_safe(q.get("page"))
                    if excerpt:
                        st.markdown("**Page excerpt:**" if lang!="فارسی" else "**خلاصه صفحه مرجع:**")
                        st.write(excerpt)
                    st.info(f"{T['explain']} {explanation}")

                st.session_state[fb_key] = True

        # show Next only if answer submitted
        if st.session_state.get(fb_key):
            if st.button(T["next"], key=f"next_{qid}"):
                st.session_state.current_index = st.session_state.get("current_index",0) + 1
                st.session_state[f"fb_{qid}"] = None
                st.rerun()

        # restart quiz
        if st.button(T["restart"], key="restart_full"):
            st.session_state.quiz_started = False
            st.session_state.quiz = []
            st.session_state.current_index = 0
            st.session_state.results = []
            st.session_state.score = 0
            st.rerun()

    else:
        st.success("🎉 " + T["final_score"])
        total = len(st.session_state.get("results",[]))
        sc = st.session_state.get("score",0)
        st.info(f"{sc} / {total}  —  {round((sc/total)*100,1) if total>0 else 0}%")
        st.markdown("### Details / جزئیات")
        st.dataframe(st.session_state.get("results", []))
        if st.button("Save results as PDF"):
            out = []
            for i,r in enumerate(st.session_state.get("results",[]), start=1):
                out.append(f"{i}. {r.get('question')}\nYour answer: {r.get('user_answer')}\nCorrect: {r.get('correct')}\nPage: {r.get('page')}\n\n")
            fname = os.path.join(os.path.expanduser("~"), f"CampusAI_results_{int(time.time())}.pdf")
            save_text_to_pdf("\n".join(out), fname, title="CampusAI - Quiz Results")
            st.success(f"Saved → {fname}")

else:
    st.info("Generate quiz and start test to begin")
