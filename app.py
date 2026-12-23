import io
import requests
import streamlit as st
from deep_translator import GoogleTranslator
from gtts import gTTS
from ui import header

header("Language Translation Tool", "Type in one language, read and hear it in another.",
       "#4338ca", "#0e7490")

languages = GoogleTranslator().get_supported_languages(as_dict=True)  # {name: code}
names = [n.title() for n in languages]

@st.cache_data(show_spinner=False)  # the same sentence is not requested twice
def translate(text, source, target):
    response = requests.get(
        "https://translate.googleapis.com/translate_a/single",
        params={"client": "gtx", "sl": source, "tl": target, "dt": "t", "q": text},
        timeout=15)
    response.raise_for_status()
    return "".join(part[0] for part in response.json()[0] if part[0])

left, right = st.columns(2)
source = left.selectbox("From", ["Auto detect"] + names)
target = right.selectbox("To", names, index=names.index("Hindi"))
text = st.text_area("Your text", height=150, max_chars=1500, placeholder="Type or paste here")

if st.button("Translate"):
    if not text.strip():
        st.warning("Type some text first.")
    else:
        src = "auto" if source == "Auto detect" else languages[source.lower()]
        dest = languages[target.lower()]
        try:
            with st.spinner("Translating..."):
                result = translate(text, src, dest)
            st.subheader("Translation")
            st.code(result, language=None, wrap_lines=True)  # includes a copy button
            try:
                audio = io.BytesIO()
                gTTS(result, lang=dest).write_to_fp(audio)
                st.audio(audio.getvalue(), format="audio/mp3")
            except Exception:
                st.info("Audio is not available right now.")
        except Exception as error:
            st.error(f"Translation failed. Wait a few minutes and try again. ({error})")
