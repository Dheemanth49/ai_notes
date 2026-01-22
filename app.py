import streamlit as st
import os
import tempfile
import json
from dotenv import load_dotenv

# Internal checks to ensure we can load our utils
# Internal checks to ensure we can load our utils
# Lazy loading to allow app to start even if dependencies aren't fully installed
transcribe_audio_stream = None
generate_content = None
NOTES_PROMPT = QUIZ_PROMPT = FLASHCARDS_PROMPT = ""
utils_error = None

# Ensure FFmpeg is available via imageio-ffmpeg if not in system PATH
try:
    import imageio_ffmpeg
    ffmpeg_path = os.path.dirname(imageio_ffmpeg.get_ffmpeg_exe())
    if ffmpeg_path not in os.environ["PATH"]:
        os.environ["PATH"] += os.pathsep + ffmpeg_path
except ImportError:
    pass

try:
    from utils.transcriber import transcribe_audio_stream
    from utils.gemini_client import generate_content
    from utils.prompts import NOTES_PROMPT, QUIZ_PROMPT, FLASHCARDS_PROMPT
except ImportError as e:
    utils_error = str(e)

# Load environment variables
load_dotenv()

# Custom CSS for Minimal Design
st.markdown("""
<style>
    /* Remove default top padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    /* Hide default menu and footer for clean look */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Style buttons */
    .stButton > button {
        width: 100%;
        border-radius: 8px;
        height: 3em;
        font-weight: 500;
    }
    
    /* Clean up expander look */
    .streamlit-expanderHeader {
        font-size: 1rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎓 Lecture Voice-to-Notes")
st.caption("Transform audio lectures into clear notes, quizzes, and flashcards.")

# Sidebar Configuration
with st.sidebar:
    st.header("Settings")
    
    # API Key Management
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        api_key_input = st.text_input("Gemini API Key", type="password", placeholder="Paste key here (starts with AIza...)")
        if api_key_input:
            if api_key_input.startswith("AIza"):
                os.environ["GEMINI_API_KEY"] = api_key_input
                st.rerun() # Rerun to update state
            else:
                st.error("Invalid Key Format (must start with 'AIza')")
    
    if os.getenv("GEMINI_API_KEY"):
        st.success("✓ API Key Active")
        if st.button("Change Key", type="secondary", use_container_width=True):
            del os.environ["GEMINI_API_KEY"]
            st.rerun()
    else:
        st.info("Please enter your Gemini API key to use AI features.")

    st.markdown("---")
    model_size = st.selectbox(
        "Model Quality", 
        ["tiny", "base", "small", "medium"], 
        index=1,
        format_func=lambda x: x.capitalize() + " (Faster)" if x in ["tiny", "base"] else x.capitalize() + " (Better)"
    )

# Session State
if "transcript" not in st.session_state:
    st.session_state.transcript = None
if "notes" not in st.session_state:
    st.session_state.notes = None
if "quiz" not in st.session_state:
    st.session_state.quiz = None
if "flashcards" not in st.session_state:
    st.session_state.flashcards = None

# Main Interface
uploaded_file = st.file_uploader("Drop your lecture file here", type=["mp3", "wav", "m4a", "mp4"])

if utils_error:
    st.error(f"Setup Error: {utils_error}")

if uploaded_file is not None:
    # Transcription
    if st.button("🎙️ Start Transcription", type="primary", disabled=bool(utils_error)):
        if not utils_error:
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    tmp_file_path = tmp_file.name
                
                progress_bar = st.progress(0)
                status_text = st.empty()
                status_text.text("Processing audio...")
                
                full_transcript = ""
                for current_time, total_duration, segment_text in transcribe_audio_stream(tmp_file_path, model_size):
                    progress = min(current_time / total_duration, 1.0)
                    progress_bar.progress(progress)
                    status_text.caption(f"Transcribing: {int(progress*100)}%")
                    full_transcript += segment_text
                
                st.session_state.transcript = full_transcript
                
                progress_bar.empty()
                status_text.empty()
                os.unlink(tmp_file_path)
                st.toast("Transcription Complete!", icon="✅")
                
            except Exception as e:
                st.error(f"Transcription failed: {e}")

# Content Generation Section
if st.session_state.transcript:
    # Collapsible Transcript (Clean UI)
    with st.expander("📄 View Transcript", expanded=False):
        st.session_state.transcript = st.text_area("Edit text:", st.session_state.transcript, height=200)

    st.markdown("### Generate Content")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📝 Notes"):
            if not os.getenv("GEMINI_API_KEY"):
                st.error("Need API Key")
            else:
                with st.spinner("Writing notes..."):
                    try:
                        prompt = NOTES_PROMPT.format(text=st.session_state.transcript)
                        st.session_state.notes = generate_content(prompt)
                    except Exception as e:
                        st.error(f"Error: {e}")

    with col2:
        if st.button("❓ Quiz"):
            if not os.getenv("GEMINI_API_KEY"):
                st.error("Need API Key")
            else:
                with st.spinner("Creating quiz..."):
                    try:
                        # Determine number of questions based on length
                        word_count = len(st.session_state.transcript.split())
                        if word_count < 500:
                            num_questions = 3
                        elif word_count < 1500:
                            num_questions = 5
                        else:
                            num_questions = 10
                        
                        # Request JSON format with dynamic count
                        prompt = QUIZ_PROMPT.format(text=st.session_state.transcript, num_questions=num_questions)
                        content = generate_content(prompt)
                        # Extract JSON
                        if content:
                             content = content.replace("```json", "").replace("```", "").strip()
                             # Attempt to find array
                             start = content.find('[')
                             end = content.rfind(']') + 1
                             if start != -1:
                                 st.session_state.quiz = content[start:end]
                             else:
                                 st.session_state.quiz = content # Fallback
                        else:
                            st.error("Empty response")
                    except Exception as e:
                        st.error(f"Error: {e}")

    with col3:
        if st.button("🗂️ Flashcards"):
            if not os.getenv("GEMINI_API_KEY"):
                st.error("Need API Key")
            else:
                with st.spinner("Making cards..."):
                    try:
                        prompt = FLASHCARDS_PROMPT.format(text=st.session_state.transcript)
                        content = generate_content(prompt)
                        if content:
                            content = content.replace("```json", "").replace("```", "").strip()
                            start = content.find('[')
                            end = content.rfind(']') + 1
                            if start != -1:
                                st.session_state.flashcards = content[start:end]
                            else:
                                st.session_state.flashcards = None # Failed parse
                        else:
                            st.error("Empty response")
                    except Exception as e:
                        st.error(f"Error: {str(e)[:100]}")

    # Results Tabs
    if st.session_state.notes or st.session_state.quiz or st.session_state.flashcards:
        st.markdown("---")
        t1, t2, t3 = st.tabs(["📝 Smart Notes", "❓ Interactive Quiz", "🗂️ Flashcards"])
        
        with t1:
            if st.session_state.notes:
                st.markdown(st.session_state.notes)
                st.download_button("Download Notes", st.session_state.notes, "notes.md")
            else:
                st.caption("Generate notes to see them here.")
                
        with t2:
            if st.session_state.quiz:
                try:
                    quiz_data = json.loads(st.session_state.quiz)
                    
                    with st.form("quiz_form"):
                        st.write(f"**Topic Quiz** ({len(quiz_data)} Questions)")
                        for i, q in enumerate(quiz_data):
                            st.markdown(f"**{i+1}. {q['question']}**")
                            st.radio("Select Answer:", q['options'], key=f"q_{i}", index=None)
                            st.divider()
                        
                        submitted = st.form_submit_button("Submit & Check Score", type="primary")
                        
                    if submitted:
                        score = 0
                        for i, q in enumerate(quiz_data):
                            user_answer = st.session_state.get(f"q_{i}")
                            if user_answer == q['answer']:
                                score += 1
                        
                        st.success(f"### 🎉 Score: {score} / {len(quiz_data)}")
                        
                        # Show corrections
                        with st.expander("See Correct Answers"):
                            for i, q in enumerate(quiz_data):
                                st.write(f"**Q{i+1}:** {q['question']}")
                                st.write(f"✅ Correct Answer: {q['answer']}")
                                st.write("---")
                    
                    st.download_button("Download Quiz JSON", st.session_state.quiz, "quiz.json")
                except json.JSONDecodeError:
                    st.warning("Quiz format issue. Viewing raw text:")
                    st.markdown(st.session_state.quiz)
                st.caption("Generate a quiz to practice.")
                
        with t3:
            if st.session_state.flashcards:
                try:
                    cards = json.loads(st.session_state.flashcards)
                    # Display as a grid of expanders
                    cols = st.columns(2)
                    for i, card in enumerate(cards):
                        with cols[i % 2]:
                            with st.expander(f"📌 {card['front']}", expanded=False):
                                st.write(f"**{card['back']}**")
                    
                    st.download_button("Download Flashcards JSON", st.session_state.flashcards, "flashcards.json")
                except:
                    st.write("Raw Flashcards:", st.session_state.flashcards)
            else:
                st.caption("Generate flashcards to study.")

