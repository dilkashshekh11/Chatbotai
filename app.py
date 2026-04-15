import streamlit as st
import google.generativeai as genai
from google.generativeai import GenerativeModel
import datetime
from gtts import gTTS
from io import BytesIO
import fitz  # PyMuPDF
import docx
from PIL import Image
import pytesseract
import pandas as pd
from pptx import Presentation
from base64 import b64decode

# -----------------------------------
# GEMINI API KEY
# -----------------------------------
genai.configure(api_key="AIzaSyAoknLaq9Pfn60_n1UT7i1nLJXorfw2vos")
model = GenerativeModel("gemini-flash-latest")

# -----------------------------------
# PAGE CONFIG
# -----------------------------------
st.set_page_config(page_title="Soft Bot AI", page_icon="🤖", layout="wide")

# -----------------------------------
# SESSION STATE
# -----------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------------
# TEXT → AUDIO FUNCTION
# -----------------------------------
def text_to_audio(text):
    tts = gTTS(text=text, lang="en")
    audio_bytes = BytesIO()
    tts.write_to_fp(audio_bytes)
    audio_bytes.seek(0)
    return audio_bytes

# -----------------------------------
# AI RESPONSE FUNCTION
# -----------------------------------
def get_response(prompt):
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"⚠️ Error: {e}"

# -----------------------------------
# IMAGE GENERATION FUNCTION
# -----------------------------------
def generate_image(prompt, size="512x512"):
    try:
        img_resp = model.generate_image(prompt=prompt, size=size)
        img_bytes = BytesIO(b64decode(img_resp.data[0].b64_json))
        img = Image.open(img_bytes)
        return img
    except Exception as e:
        return f"⚠️ Image generation failed: {e}"

# -----------------------------------
# SIDEBAR
# -----------------------------------
st.sidebar.title("⚙️ Dashboard")
if st.sidebar.button("🆕 New Chat"):
    st.session_state.messages = []
    st.experimental_rerun()

tab = st.sidebar.radio(
    "Navigation",
    ["💬 Chat", "📜 History", "👤 Profile", "⬇ Download", "🗂️ File QA", "🖼️ Image Generator"]
)
if st.sidebar.button("🧹 Clear Chat"):
    st.session_state.messages = []
    st.experimental_rerun()

# -----------------------------------
# CHAT TAB
# -----------------------------------
if tab == "💬 Chat":
    st.title("🤖 Soft Bot AI")

    for i, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            st.caption(msg["time"])
            if msg["role"] == "assistant":
                audio = text_to_audio(msg["content"])
                st.audio(audio, format="audio/mp3")

    user_input = st.chat_input("Ask anything...")
    if user_input:
        now = datetime.datetime.now().strftime("%d %b %Y | %I:%M %p")
        st.session_state.messages.append({"role": "user", "content": user_input, "time": now})
        reply = get_response(user_input)
        st.session_state.messages.append({"role": "assistant", "content": reply, "time": now})
        st.experimental_rerun()

# -----------------------------------
# HISTORY TAB
# -----------------------------------
elif tab == "📜 History":
    st.title("📜 Chat History")
    for msg in st.session_state.messages:
        st.write(f"**{msg['role']}** ({msg['time']}):")
        st.write(msg["content"])
        st.divider()

# -----------------------------------
# PROFILE TAB
# -----------------------------------
elif tab == "👤 Profile":
    st.title("👤 User Profile")
    name = st.text_input("Your Name", "Student")
    goal = st.text_area("Learning Goal")
    st.success("Profile saved locally!")

# -----------------------------------
# DOWNLOAD TAB
# -----------------------------------
elif tab == "⬇ Download":
    st.title("⬇ Download Chat")
    chat_text = "\n\n".join([f"{m['role']} ({m['time']}): {m['content']}" for m in st.session_state.messages])
    st.download_button("Download Full Chat", chat_text, file_name="chat_history.txt")
    assistants = [m for m in st.session_state.messages if m["role"] == "assistant"]
    if assistants:
        last_ai = assistants[-1]["content"]
        st.download_button("Download Last Response", last_ai, file_name="response.txt")

# -----------------------------------
# FILE QA TAB
# -----------------------------------
elif tab == "🗂️ File QA":
    st.title("📄 Upload File & Ask Questions")
    uploaded_file = st.file_uploader("Upload any file")
    file_text = ""
    if uploaded_file:
        try:
            name = uploaded_file.name.lower()
            if name.endswith((".txt", ".log", ".csv", ".json")):
                file_text = uploaded_file.read().decode("utf-8")
            elif name.endswith(".pdf"):
                pdf_doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
                for page in pdf_doc:
                    file_text += page.get_text()
            elif name.endswith(".docx"):
                doc = docx.Document(uploaded_file)
                for para in doc.paragraphs:
                    file_text += para.text + "\n"
            elif name.endswith((".xlsx", ".xls")):
                df = pd.read_excel(uploaded_file, sheet_name=None)
                for sheet_name, sheet in df.items():
                    file_text += f"Sheet: {sheet_name}\n{sheet.to_string()}\n\n"
            elif name.endswith(".pptx"):
                prs = Presentation(uploaded_file)
                for slide in prs.slides:
                    for shape in slide.shapes:
                        if hasattr(shape, "text"):
                            file_text += shape.text + "\n"
            elif name.endswith((".png", ".jpg", ".jpeg", ".tiff")):
                img = Image.open(uploaded_file)
                file_text = pytesseract.image_to_string(img)
            else:
                st.warning("⚠️ File type not supported.")
        except Exception as e:
            st.error(f"⚠️ Could not read file: {e}")

        if file_text:
            st.text_area("File Content Preview", file_text, height=200)

        question = st.text_input("Ask question about the file:")
        if question and st.button("Get Answer"):
            if file_text:
                prompt = f"Based on this file:\n{file_text}\nQuestion: {question}"
                answer = get_response(prompt)
                now = datetime.datetime.now().strftime("%d %b %Y | %I:%M %p")
                st.session_state.messages.append({"role":"user","content":question,"time":now})
                st.session_state.messages.append({"role":"assistant","content":answer,"time":now})
                st.success("✅ Answer Generated:")
                st.write(answer)

# -----------------------------------
# IMAGE GENERATOR TAB
# -----------------------------------
elif tab == "🖼️ Image Generator":
    st.title("🖼️ Generate Image with AI")
    img_prompt = st.text_input("Describe the image you want:")
    img_size = st.selectbox("Select image size:", ["256x256", "512x512", "1024x1024"])
    if st.button("Generate Image") and img_prompt:
        result = generate_image(img_prompt, img_size)
        if isinstance(result, Image.Image):
            st.image(result, caption="Generated Image", use_column_width=True)
        else:
            st.error(result)