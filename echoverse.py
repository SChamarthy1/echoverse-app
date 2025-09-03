import streamlit as st
import io
import base64
from datetime import datetime
import tempfile
import os
import docx
from gtts import gTTS
from googletrans import Translator
try:
    from pptx import Presentation
    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False

# Streamlit page config
st.set_page_config(
    page_title="EchoVerse - AI Audiobook Creator",
    page_icon="🎧",
    layout="wide"
)

# Futuristic Neon CSS
st.markdown("""
<style>
    body { background: #000; }
    .stApp { background: #000 !important; color: #fff; font-family: "Segoe UI", sans-serif; }
    /* Grid background */
    .grid {
        position: fixed; top: 0; left: 0; width: 200%; height: 200%;
        background: 
            linear-gradient(#0ff3 1px, transparent 1px),
            linear-gradient(90deg, #0ff3 1px, transparent 1px);
        background-size: 50px 50px;
        transform: perspective(600px) rotateX(70deg);
        animation: moveGrid 10s linear infinite;
        z-index: -1;
    }
    @keyframes moveGrid { from {background-position:0 0,0 0;} to {background-position:0 50px,50px 0;} }
    /* Title */
    .main-header { font-size: 3rem; font-weight: bold; text-align: center; text-transform: uppercase;
        color: #0ff; text-shadow: 0 0 10px #0ff, 0 0 20px #0ff, 0 0 40px #0ff; animation: pulse 2s infinite alternate; }
    @keyframes pulse { from {text-shadow:0 0 10px #0ff,0 0 20px #0ff;} to {text-shadow:0 0 20px #0ff,0 0 40px #0ff;} }
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] { gap: 20px; justify-content: center; }
    .stTabs [data-baseweb="tab"] {
        color: #0ff; font-weight: bold; text-transform: uppercase;
        border: 2px solid #0ff; border-radius: 8px; padding: 8px 16px;
        background: rgba(0,255,255,0.05);
        transition: 0.3s;
    }
    .stTabs [aria-selected="true"] {
        background: #0ff !important; color: #000 !important; box-shadow: 0 0 20px #0ff !important;
    }
    /* Buttons */
    div.stButton > button {
        padding: 12px 30px; margin: 10px; font-size: 1rem; font-weight: bold;
        text-transform: uppercase; color: #0ff !important; background: transparent !important;
        border: 2px solid #0ff !important; border-radius: 8px; transition: 0.3s;
    }
    div.stButton > button:hover { color: #000 !important; background: #0ff !important; box-shadow: 0 0 20px #0ff !important; }
    /* Panels */
    .stMarkdown, .stTextArea, .stSelectbox, .stRadio, .stFileUploader {
        background: rgba(0, 255, 255, 0.05) !important; border: 1px solid #0ff !important;
        border-radius: 12px; padding: 10px; box-shadow: 0 0 20px #0ff3;
    }
</style>
<div class="grid"></div>
""", unsafe_allow_html=True)

# Translator
translator = Translator()

# Extract text
def extract_text_from_file(uploaded_file):
    text = ""
    file_type = uploaded_file.name.split('.')[-1].lower()
    try:
        if file_type == 'txt':
            text = str(uploaded_file.read(), "utf-8")
        elif file_type in ['doc', 'docx']:
            doc = docx.Document(io.BytesIO(uploaded_file.read()))
            text = "\n".join([p.text for p in doc.paragraphs])
        elif file_type in ['ppt', 'pptx'] and PPTX_AVAILABLE:
            prs = Presentation(io.BytesIO(uploaded_file.read()))
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text += shape.text + "\n"
        else:
            st.error(f"Unsupported file type: {file_type}")
            return None
    except Exception as e:
        st.error(f"Error reading file: {str(e)}")
        return None
    return text

# Translate
def translate_text(text, target_lang):
    lang_map = {"Hindi": "hi", "Telugu": "te", "English (US)": "en"}
    lang_code = lang_map.get(target_lang, "en")
    if target_lang == "English (US)":
        return text, "en"
    translated = translator.translate(text, dest=lang_code)
    return translated.text, lang_code

# Generate audio
def generate_audio(text, lang_code):
    try:
        temp_file_path = os.path.join(tempfile.gettempdir(), f"echoverse_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.mp3")
        tts = gTTS(text=text, lang=lang_code, slow=False)
        tts.save(temp_file_path)
        with open(temp_file_path, 'rb') as f: audio_data = f.read()
        os.unlink(temp_file_path)
        return audio_data
    except Exception as e:
        st.error(f"Error generating audio: {str(e)}")
        return None

# Download link
def create_download_link(data, filename, link_text):
    b64 = base64.b64encode(data).decode()
    return f'<a href="data:application/octet-stream;base64,{b64}" download="{filename}">{link_text}</a>'

# Main
def main():
    st.markdown('<h1 class="main-header">EchoVerse</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align:center;color:#ccc;">Sci-Fi Control Panel for Your Audiobook Generator</p>', unsafe_allow_html=True)

    if 'original_text' not in st.session_state: st.session_state.original_text = ""

    # Futuristic Tabs (Control Panel)
    tabs = st.tabs(["📥 Input", "⚙️ Processing", "📤 Output"])

    with tabs[0]:
        st.subheader("Input Zone")
        method = st.radio("Choose input method:", ["Paste text", "Upload file"])
        if method == "Paste text":
            txt = st.text_area("Paste your text:", height=200)
            if txt: st.session_state.original_text = txt
        else:
            file = st.file_uploader("Upload a file", type=['txt', 'docx', 'doc'])
            if file: st.session_state.original_text = extract_text_from_file(file)

    with tabs[1]:
        st.subheader("Processing Zone")
        if st.session_state.original_text:
            st.markdown(f"<div style='padding:10px;border:1px solid #0ff;border-radius:8px;color:#0ff;'>{st.session_state.original_text}</div>", unsafe_allow_html=True)
            tone = st.selectbox("Select Tone", ["Neutral", "Suspenseful", "Inspiring", "Humorous", "Professional", "Dramatic"])
            voice = st.selectbox("Select Voice/Language", ["English (US)", "Hindi", "Telugu"])
            if st.button("🚀 Generate Audiobook"):
                text, lang_code = translate_text(st.session_state.original_text, voice)
                audio = generate_audio(text, lang_code)
                if audio:
                    st.session_state.audio = audio
                    st.success("Audiobook Generated!")

    with tabs[2]:
        st.subheader("Output Zone")
        if "audio" in st.session_state:
            st.audio(st.session_state.audio, format="audio/mp3")
            st.markdown(create_download_link(st.session_state.audio, "audiobook.mp3", "⬇️ Download MP3"), unsafe_allow_html=True)
        else:
            st.info("No output yet. Go to Processing Zone.")

if __name__ == "__main__":
    main()
