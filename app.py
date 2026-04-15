import streamlit as st
from pypdf import PdfReader
import google.generativeai as genai
from googletrans import Translator
from gtts import gTTS
from PIL import Image
from dotenv import load_dotenv
import os

load_dotenv()

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Procurement Negotiation Assistant",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Global CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ---------- Google Font ---------- */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap');

/* ---------- Root variables ---------- */
:root {
    --primary:        #4F6AF0;
    --primary-dark:   #3B52CC;
    --primary-light:  #EEF1FE;
    --accent:         #22C55E;
    --accent-dark:    #16A34A;
    --bg:             #F4F6FB;
    --surface:        #FFFFFF;
    --border:         #E2E8F0;
    --text-primary:   #1E293B;
    --text-secondary: #64748B;
    --text-muted:     #94A3B8;
    --shadow-sm:      0 1px 3px rgba(0,0,0,.07), 0 1px 2px rgba(0,0,0,.04);
    --shadow-md:      0 4px 16px rgba(79,106,240,.10);
    --shadow-lg:      0 8px 32px rgba(79,106,240,.14);
    --radius:         14px;
    --radius-sm:      8px;
}

/* ---------- Reset & base ---------- */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
    color: var(--text-primary) !important;
}

.stApp {
    background: var(--bg) !important;
}

/* ---------- Hide default Streamlit chrome ---------- */
#MainMenu, footer, header { visibility: hidden; }
.block-container {
    padding: 0 2rem 4rem !important;
    max-width: 1100px !important;
}

/* ---------- Hero header ---------- */
.hero {
    background: linear-gradient(135deg, #4F6AF0 0%, #6366F1 60%, #818CF8 100%);
    border-radius: var(--radius);
    padding: 2.8rem 3rem 2.4rem;
    margin: 1.8rem 0 2rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    width: 340px; height: 340px;
    border-radius: 50%;
    background: rgba(255,255,255,.07);
    top: -80px; right: -60px;
}
.hero::after {
    content: '';
    position: absolute;
    width: 180px; height: 180px;
    border-radius: 50%;
    background: rgba(255,255,255,.05);
    bottom: -50px; left: 30px;
}
.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(255,255,255,.18);
    border: 1px solid rgba(255,255,255,.25);
    color: #fff !important;
    font-size: .72rem;
    font-weight: 600;
    letter-spacing: .06em;
    text-transform: uppercase;
    padding: 4px 12px;
    border-radius: 999px;
    margin-bottom: .9rem;
}
.hero h1 {
    color: #fff !important;
    font-size: 2.1rem;
    font-weight: 700;
    margin: 0 0 .45rem;
    letter-spacing: -.02em;
    line-height: 1.2;
}
.hero p {
    color: rgba(255,255,255,.82) !important;
    font-size: 1rem;
    margin: 0;
    font-weight: 400;
}

/* ---------- Section card ---------- */
.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.6rem 1.8rem;
    margin-bottom: 1.2rem;
    box-shadow: var(--shadow-sm);
}
.section-label {
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: .08em;
    text-transform: uppercase;
    color: var(--primary) !important;
    margin-bottom: .55rem;
}
.card-title {
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-primary) !important;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* ---------- Upload boxes ---------- */
[data-testid="stFileUploader"] {
    border: 2px dashed var(--border) !important;
    border-radius: var(--radius-sm) !important;
    background: var(--primary-light) !important;
    padding: .5rem !important;
    transition: border-color .2s;
}
[data-testid="stFileUploader"]:hover {
    border-color: var(--primary) !important;
}
[data-testid="stFileUploader"] label {
    font-size: .85rem !important;
    font-weight: 500 !important;
    color: var(--text-secondary) !important;
}

/* ---------- Text input ---------- */
[data-testid="stTextInput"] > div > div > input {
    border-radius: var(--radius-sm) !important;
    border: 1.5px solid var(--border) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: .9rem !important;
    padding: .65rem 1rem !important;
    background: #fff !important;
    color: #1E293B !important;
    transition: border-color .2s, box-shadow .2s;
}
[data-testid="stTextInput"] > div > div > input::placeholder {
    color: #94A3B8 !important;
}
[data-testid="stTextInput"] > div > div > input:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 3px rgba(79,106,240,.12) !important;
    outline: none !important;
}

/* ---------- Select box ---------- */
[data-testid="stSelectbox"] > div > div {
    border-radius: var(--radius-sm) !important;
    border: 1.5px solid var(--border) !important;
    background: #fff !important;
    font-size: .9rem !important;
    color: #1E293B !important;
}
[data-testid="stSelectbox"] * {
    color: #1E293B !important;
}
[data-testid="stSelectbox"] svg {
    fill: #1E293B !important;
}

/* ---------- Primary button ---------- */
.stButton > button {
    background: linear-gradient(135deg, var(--accent) 0%, var(--accent-dark) 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: var(--radius-sm) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: .92rem !important;
    font-weight: 600 !important;
    padding: .65rem 2rem !important;
    cursor: pointer !important;
    box-shadow: 0 2px 8px rgba(34,197,94,.28) !important;
    transition: transform .15s, box-shadow .15s !important;
    width: 100% !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 16px rgba(34,197,94,.35) !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
}

/* ---------- Result output cards ---------- */
.result-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.5rem 1.8rem;
    margin-bottom: 1rem;
    box-shadow: var(--shadow-md);
    position: relative;
    overflow: hidden;
}
.result-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 4px;
    border-radius: 4px 0 0 4px;
}
.result-card.eval::before  { background: #4F6AF0; }
.result-card.insight::before { background: #22C55E; }
.result-card.strategy::before { background: #F59E0B; }

.result-card-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 1rem;
}
.result-icon {
    width: 36px; height: 36px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.1rem;
    flex-shrink: 0;
}
.icon-blue   { background: #EEF1FE; }
.icon-green  { background: #DCFCE7; }
.icon-amber  { background: #FEF3C7; }
.result-card-title {
    font-size: 1rem;
    font-weight: 700;
    color: var(--text-primary) !important;
    margin: 0;
}
.result-card-subtitle {
    font-size: .75rem;
    color: var(--text-muted) !important;
    margin: 0;
}
.result-body {
    font-size: .9rem;
    color: var(--text-secondary) !important;
    line-height: 1.7;
    white-space: pre-wrap;
}

/* ---------- Divider ---------- */
.fancy-divider {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 1.5rem 0;
    color: var(--text-muted) !important;
    font-size: .78rem;
    font-weight: 500;
    letter-spacing: .05em;
    text-transform: uppercase;
}
.fancy-divider::before, .fancy-divider::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
}

/* ---------- Audio card ---------- */
.audio-card {
    background: linear-gradient(135deg, #F8FAFF 0%, #EEF1FE 100%);
    border: 1px solid #D6DCFD;
    border-radius: var(--radius);
    padding: 1.2rem 1.6rem;
    margin-top: 1rem;
}
.audio-label {
    font-size: .8rem;
    font-weight: 600;
    color: var(--primary) !important;
    margin-bottom: .5rem;
    display: flex;
    align-items: center;
    gap: 6px;
}

/* ---------- Translation card ---------- */
.trans-card {
    background: #F8FAFF;
    border: 1px solid #D6DCFD;
    border-radius: var(--radius-sm);
    padding: 1rem 1.2rem;
    margin-top: .8rem;
    font-size: .88rem;
    color: var(--text-secondary) !important;
    line-height: 1.65;
}
.trans-label {
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: .07em;
    text-transform: uppercase;
    color: var(--primary) !important;
    margin-bottom: .4rem;
}

/* ---------- Step badges ---------- */
.step-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 24px; height: 24px;
    border-radius: 50%;
    background: var(--primary);
    color: #fff !important;
    font-size: .7rem;
    font-weight: 700;
    flex-shrink: 0;
}

/* ---------- Spinner override ---------- */
[data-testid="stSpinner"] {
    color: var(--primary) !important;
}

/* ---------- Audio player ---------- */
audio {
    width: 100%;
    border-radius: var(--radius-sm);
    margin-top: .3rem;
}

/* ---------- Responsive ---------- */
@media (max-width: 768px) {
    .hero { padding: 1.8rem 1.4rem; }
    .hero h1 { font-size: 1.6rem; }
    .block-container { padding: 0 1rem 3rem !important; }
}
</style>
""", unsafe_allow_html=True)

# ── API & model setup ──────────────────────────────────────────────────────────
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")

# ── Hero Header ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-badge">🤝 AI-Powered · Procurement Suite</div>
    <h1>Procurement Negotiation Assistant</h1>
    <p>Upload a vendor quotation, ask your question, and let AI evaluate pricing,<br>
       surface key insights, and craft a winning negotiation strategy.</p>
</div>
""", unsafe_allow_html=True)

# ── Input Section ──────────────────────────────────────────────────────────────
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">📂 Document Upload</p>', unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    st.markdown('<p class="card-title"><span class="step-badge">1</span> Vendor PDF Quotation</p>', unsafe_allow_html=True)
    pdf = st.file_uploader("Upload PDF", type="pdf", label_visibility="collapsed")

with col2:
    st.markdown('<p class="card-title"><span class="step-badge">2</span> Supporting Image (optional)</p>', unsafe_allow_html=True)
    image_file = st.file_uploader("Upload Image", type=["jpg","jpeg","png"], label_visibility="collapsed")

st.markdown('</div>', unsafe_allow_html=True)

# ── Question & Language ────────────────────────────────────────────────────────
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">💬 Query & Preferences</p>', unsafe_allow_html=True)

q_col, lang_col = st.columns([3, 1])
with q_col:
    st.markdown('<p class="card-title"><span class="step-badge">3</span> Your Question</p>', unsafe_allow_html=True)
    prompt = st.text_input(
        "Question",
        placeholder="e.g. Are the prices competitive? What can I negotiate on?",
        label_visibility="collapsed"
    )

with lang_col:
    st.markdown('<p class="card-title"><span class="step-badge">4</span> Output Language</p>', unsafe_allow_html=True)
    lang = st.selectbox("Language", ["English", "Malayalam", "Hindi", "Tamil"], label_visibility="collapsed")

st.markdown("<br>", unsafe_allow_html=True)
analyze_btn = st.button("🔍  Analyze & Generate Strategy")
st.markdown('</div>', unsafe_allow_html=True)

# ── PDF text extraction ────────────────────────────────────────────────────────
text = ""
if pdf:
    reader = PdfReader(pdf)
    for page in reader.pages:
        text += page.extract_text()

lang_code = {
    "English": "en",
    "Malayalam": "ml",
    "Hindi": "hi",
    "Tamil": "ta"
}

SYSTEM_PROMPT = """
You are an LLM-powered Procurement Negotiation Assistant.

Your tasks:
1. Analyze the vendor proposal from the given PDF text.
2. Benchmark and evaluate pricing (check totals, detect mismatches, identify high/low prices if possible).
3. Generate negotiation strategy recommendations.

STRICT RULES:
- Answer ONLY the user's question.
- Use ONLY the provided PDF content.
- DO NOT summarize the full document unless explicitly asked.
- DO NOT add external assumptions or general knowledge.

If pricing data is present, structure your answer as:

1. Price Evaluation:
- Total cost calculation
- Any errors or mismatches

2. Key Insights:
- Payment terms
- Delivery timeline
- Warranty or conditions

3. Negotiation Strategy:
- Cost reduction suggestions
- Payment negotiation
- Value-add recommendations

If a specific question is asked:
- Answer directly and only what is asked.

If the answer is not found in the PDF:
- Say: "Answer not found in the provided document."
"""

# ── Analysis & Results ─────────────────────────────────────────────────────────
if analyze_btn:
    if not pdf and not image_file:
        st.warning("⚠️  Please upload at least a PDF or image to continue.")
    else:
        with st.spinner("Analyzing your document with AI…  this usually takes 10-20 seconds."):
            final_text = text + " " + prompt

            if image_file:
                img = Image.open(image_file)
                res = model.generate_content([img, final_text + SYSTEM_PROMPT])
            else:
                res = model.generate_content(final_text + SYSTEM_PROMPT)

            raw = res.text

            # ── Parse sections from response ───────────────────────────────
            def extract_section(full_text, heading):
                import re
                pattern = rf"(?i){re.escape(heading)}[:\-\s]*([\s\S]*?)(?=\n\s*\d+\.|$)"
                m = re.search(pattern, full_text)
                return m.group(1).strip() if m else ""

            eval_text     = extract_section(raw, "1. Price Evaluation") or extract_section(raw, "Price Evaluation")
            insight_text  = extract_section(raw, "2. Key Insights")     or extract_section(raw, "Key Insights")
            strategy_text = extract_section(raw, "3. Negotiation Strategy") or extract_section(raw, "Negotiation Strategy")
            fallback      = raw if not (eval_text or insight_text or strategy_text) else ""

        # ── Output header ──────────────────────────────────────────────────
        st.markdown('<div class="fancy-divider">Analysis Results</div>', unsafe_allow_html=True)

        # ── Three result cards ─────────────────────────────────────────────
        if eval_text or fallback:
            st.markdown(f"""
            <div class="result-card eval">
                <div class="result-card-header">
                    <div class="result-icon icon-blue">💰</div>
                    <div>
                        <p class="result-card-title">Price Evaluation</p>
                        <p class="result-card-subtitle">Cost breakdown & mismatch detection</p>
                    </div>
                </div>
                <div class="result-body">{eval_text or fallback}</div>
            </div>
            """, unsafe_allow_html=True)

        if insight_text:
            st.markdown(f"""
            <div class="result-card insight">
                <div class="result-card-header">
                    <div class="result-icon icon-green">📊</div>
                    <div>
                        <p class="result-card-title">Key Insights</p>
                        <p class="result-card-subtitle">Payment terms, delivery & conditions</p>
                    </div>
                </div>
                <div class="result-body">{insight_text}</div>
            </div>
            """, unsafe_allow_html=True)

        if strategy_text:
            st.markdown(f"""
            <div class="result-card strategy">
                <div class="result-card-header">
                    <div class="result-icon icon-amber">🎯</div>
                    <div>
                        <p class="result-card-title">Negotiation Strategy</p>
                        <p class="result-card-subtitle">Cost reduction & value-add recommendations</p>
                    </div>
                </div>
                <div class="result-body">{strategy_text}</div>
            </div>
            """, unsafe_allow_html=True)

        # ── Translation & Voice ────────────────────────────────────────────
        st.markdown('<div class="fancy-divider">Translation & Voice</div>', unsafe_allow_html=True)

        with st.spinner(f"Translating to {lang}…"):
            translator = Translator()
            translated = translator.translate(raw, src='en', dest=lang_code[lang])

        st.markdown(f"""
        <div class="trans-card">
            <p class="trans-label">🌐 Translated Output — {lang}</p>
            {translated.text}
        </div>
        """, unsafe_allow_html=True)

        with st.spinner("Generating voice output…"):
            tts = gTTS(text=translated.text, lang=lang_code[lang])
            tts.save("output.mp3")

        st.markdown('<div class="audio-card">', unsafe_allow_html=True)
        st.markdown('<p class="audio-label">🔊 Voice Output</p>', unsafe_allow_html=True)
        st.audio("output.mp3")
        st.markdown('</div>', unsafe_allow_html=True)