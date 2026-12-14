
import streamlit as st
from pathlib import Path
from ultralytics import YOLO
import hashlib
import json
import os
import platform
import subprocess

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

INPUT_DIR = BASE_DIR / "input_images"
OUTPUT_DIR = BASE_DIR / "output_images"
HISTORY_FILE = BASE_DIR / "streamlit_history.json"

MODEL_NAME = "yolo26n.pt"
CONFIDENCE_THRESHOLD = 0.25
PERSON_CLASS_ID = 0

SUPPORTED_FORMATS = ["jpg", "jpeg", "png"]

INPUT_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


# --------------------------------------------------
# 2. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI PEOPLE COUNTER",
    page_icon="◼",
    layout="wide"
)


# --------------------------------------------------
# 3. DASHBOARD STYLING
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Mono:wght@400;700&display=swap');

:root {
    --page: #0b0f0e;
    --panel: #121917;
    --panel-2: #18211e;
    --line: #293630;
    --muted: #9aa9a0;
    --text: #edf4ef;
    --accent: #c5f467;
}
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: var(--page); color: var(--text); }
.block-container { max-width: 1240px; padding-top: 2rem; padding-bottom: 3rem; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"] { right: 1rem; }
h1, h2, h3, h4, p, label { color: var(--text); }
.caption, [data-testid="stCaptionContainer"] { color: var(--muted) !important; }
.hero {
    position: relative; overflow: hidden; padding: 34px 38px;
    border: 1px solid var(--line); border-radius: 22px;
    background: radial-gradient(circle at 88% 12%, rgba(197,244,103,.15), transparent 28%), linear-gradient(135deg,#18231e,#101614 65%);
    margin-bottom: 26px;
}
.hero-kicker { color: var(--accent); font: 700 11px 'Space Mono', monospace; letter-spacing: 2px; text-transform: uppercase; }
.hero-title { color: var(--text); font-size: clamp(34px,5vw,56px); font-weight: 800; line-height: 1.02; letter-spacing: -2px; margin-top: 12px; }
.hero-title span { color: var(--accent); }
.hero-subtitle { color: #aab8ae; font-size: 14px; margin-top: 14px; }
.hero-meta { margin-top: 22px; display: flex; gap: 10px; flex-wrap: wrap; }
.pill { display: inline-block; padding: 7px 11px; border: 1px solid #3a4b40; border-radius: 999px; color: #c7d3ca; font: 11px 'Space Mono', monospace; background: rgba(8,13,11,.35); }
.section-label { margin: 30px 0 14px; padding-bottom: 11px; border-bottom: 1px solid var(--line); color: var(--accent); font: 700 11px 'Space Mono', monospace; letter-spacing: 1.5px; }
div[data-testid="stFileUploader"] { background: var(--panel); border: 1px dashed #526653; border-radius: 16px; padding: 14px; }
div[data-testid="stFileUploader"] section { background: transparent; }
div[data-testid="stFileUploader"] button { border-radius: 9px; }
div[role="radiogroup"] { gap: 14px; }
div[role="radiogroup"] label { color: var(--text); }
.stButton > button { background: var(--accent); color: #172014 !important; border: 1px solid var(--accent); border-radius: 11px; min-height: 46px; font-weight: 800; transition: all .18s ease; }
.stButton > button p, .stButton > button span, .stButton > button div { color: #172014 !important; }
.stButton > button:disabled, .stButton > button:disabled p, .stButton > button:disabled span, .stButton > button:disabled div { color: #34432a !important; opacity: 1 !important; }
.stButton > button:hover { background: #d6ff88; color: #172014 !important; border-color: #d6ff88; transform: translateY(-1px); }
.stButton > button:hover p, .stButton > button:hover span, .stButton > button:hover div { color: #172014 !important; }
.stButton > button:focus { box-shadow: 0 0 0 3px rgba(197,244,103,.2); }
div[data-testid="stMetric"] { background: var(--panel); border: 1px solid var(--line); border-radius: 15px; padding: 18px 20px; }
div[data-testid="stMetricLabel"] { color: var(--muted) !important; font: 11px 'Space Mono', monospace; }
div[data-testid="stMetricValue"] { color: var(--accent) !important; font-weight: 800; }
div[data-testid="stImage"] img { border-radius: 12px; border: 1px solid var(--line); }
div[data-testid="stVerticalBlockBorderWrapper"] { background: var(--panel); border: 1px solid var(--line); border-radius: 13px; }
.stProgress > div > div > div { background: var(--accent); }
[data-testid="stAlert"] { border-radius: 12px; }
hr { border-color: var(--line); }
footer { visibility: hidden; }
@media (max-width: 700px) {
  .block-container { padding: 1rem 1rem 2rem; }
  .hero { padding: 25px 22px; border-radius: 16px; }
  .hero-title { letter-spacing: -1px; }
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 4. LOAD MODEL
# --------------------------------------------------

@st.cache_resource
def load_model():
    return YOLO(MODEL_NAME)


# --------------------------------------------------
# 5. HISTORY MANAGEMENT
# --------------------------------------------------

def load_history():

    if not HISTORY_FILE.exists():
        return {}

    try:
        with open(HISTORY_FILE, "r") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        st.error(
            "Could not read processing history. "
            "Check streamlit_history.json before continuing."
        )
        st.stop()


def save_history(history):

    temporary_file = BASE_DIR / "streamlit_history.tmp"

    with open(temporary_file, "w") as file:
        json.dump(history, file, indent=4)

    temporary_file.replace(HISTORY_FILE)


# --------------------------------------------------
# 6. FILE HANDLING
# --------------------------------------------------

def get_file_hash(file_bytes):
    return hashlib.sha256(file_bytes).hexdigest()


def save_uploaded_image(uploaded_file):

    file_bytes = uploaded_file.getvalue()

    file_hash = get_file_hash(file_bytes)

    original_name = Path(uploaded_file.name).name
    extension = Path(original_name).suffix.lower()

    safe_name = Path(original_name).stem
    safe_name = "".join(
        char if char.isalnum() or char in "-_" else "_"
        for char in safe_name
    )

    filename = f"{safe_name}_{file_hash[:12]}{extension}"

    image_path = INPUT_DIR / filename

    if not image_path.exists():
        image_path.write_bytes(file_bytes)

    return image_path, file_hash


# --------------------------------------------------
# 7. PEOPLE DETECTION
# --------------------------------------------------

def detect_people(model, image_path):

    results = model.predict(
        source=str(image_path),
        classes=[PERSON_CLASS_ID],
        conf=CONFIDENCE_THRESHOLD,
        imgsz=640,
        verbose=False
    )

    result = results[0]

    if result.boxes is None:
        return 0

    return len(result.boxes)


# --------------------------------------------------
# 8. IMAGE PROCESSING
# --------------------------------------------------

def process_uploaded_images(uploaded_files):

    history = load_history()

    model = load_model()

    processed = 0
    skipped = 0
    errors = 0

    results_summary = []

    progress = st.progress(0)
    status = st.empty()

    total = len(uploaded_files)

    for index, uploaded_file in enumerate(uploaded_files):

        status.write(
            f"PROCESSING {index + 1} / {total}: "
            f"{uploaded_file.name}"
        )

        try:

            image_path, file_hash = save_uploaded_image(
                uploaded_file
            )

            # Skip identical images already processed
            old_record = history.get(file_hash)

            if old_record:

                old_destination = (
                    BASE_DIR / old_record["destination"]
                )

                if old_destination.is_file():

                    skipped += 1

                    results_summary.append({
                        "name": uploaded_file.name,
                        "count": old_record["people_count"],
                        "status": "Already processed"
                    })

                    progress.progress((index + 1) / total)
                    continue

            # Detect people
            people_count = detect_people(
                model,
                image_path
            )

            # Create output folder
            destination_folder = (
                OUTPUT_DIR / f"{people_count}_people"
            )

            destination_folder.mkdir(
                parents=True,
                exist_ok=True
            )

            # Copy image into output folder
            destination_path = (
                destination_folder / image_path.name
            )

            destination_path.write_bytes(
                image_path.read_bytes()
            )

            # Save processing history
            history[file_hash] = {
                "original_name": uploaded_file.name,
                "people_count": people_count,
                "destination": str(
                    destination_path.relative_to(BASE_DIR)
                )
            }

            save_history(history)

            processed += 1

            results_summary.append({
                "name": uploaded_file.name,
                "count": people_count,
                "status": "Processed"
            })

        except Exception as error:

            errors += 1

            results_summary.append({
                "name": uploaded_file.name,
                "count": "-",
                "status": f"Error: {error}"
            })

        progress.progress((index + 1) / total)

    status.success("PROCESSING COMPLETED")

    return processed, skipped, errors, results_summary


# --------------------------------------------------
# 9. OPEN OUTPUT FOLDER
# --------------------------------------------------

def open_output_folder():

    try:

        if platform.system() == "Windows":
            os.startfile(str(OUTPUT_DIR))

        elif platform.system() == "Darwin":
            subprocess.Popen(["open", str(OUTPUT_DIR)])

        else:
            subprocess.Popen(["xdg-open", str(OUTPUT_DIR)])

    except Exception as error:
        st.error(f"Could not open folder: {error}")


# --------------------------------------------------
# 10. DISPLAY OUTPUT IMAGES
# --------------------------------------------------

def show_output_images():

    image_files = []

    for folder in OUTPUT_DIR.iterdir():

        if folder.is_dir():

            for image_path in folder.iterdir():

                if image_path.suffix.lower() in [
                    ".jpg", ".jpeg", ".png"
                ]:
                    image_files.append(image_path)

    image_files.sort(
        key=lambda path: (
            path.parent.name,
            path.name
        )
    )

    if not image_files:
        st.info("No processed images available yet.")
        return

    st.markdown(
        '<div class="section-label">SORTED IMAGES</div>',
        unsafe_allow_html=True
    )

    folders = sorted(
        [folder for folder in OUTPUT_DIR.iterdir()
         if folder.is_dir()],
        key=lambda folder: folder.name
    )

    for folder in folders:

        images = [
            path for path in folder.iterdir()
            if path.suffix.lower() in [
                ".jpg", ".jpeg", ".png"
            ]
        ]

        if not images:
            continue

        st.markdown(f"### {folder.name.upper()}")

        columns = st.columns(3)

        for index, image_path in enumerate(sorted(images)):

            with columns[index % 3]:

                st.image(
                    str(image_path),
                    use_container_width=True
                )

                st.caption(image_path.name)


# --------------------------------------------------
# 11. MAIN APPLICATION UI
# --------------------------------------------------

st.markdown("""
<div class="hero">
  <div class="hero-kicker">Computer Vision / Image Intelligence</div>
  <div class="hero-title">AI PEOPLE <span>COUNTER.</span></div>
  <div class="hero-subtitle">Upload images, detect people with YOLO, and automatically organise results by detected count.</div>
  <div class="hero-meta">
    <span class="pill">MODEL · YOLO26N</span>
    <span class="pill">TASK · PERSON DETECTION</span>
    <span class="pill">FORMATS · JPG / JPEG / PNG</span>
  </div>
</div>
""", unsafe_allow_html=True)

# Upload section
st.markdown('<div class="section-label">01 / ADD YOUR IMAGES</div>', unsafe_allow_html=True)
upload_mode = st.radio(
    "UPLOAD MODE", ["Single Image", "Multiple Images"],
    horizontal=True, index=1
)

uploaded_files = st.file_uploader(
    "Choose image files", type=SUPPORTED_FORMATS,
    accept_multiple_files=(upload_mode == "Multiple Images"),
    label_visibility="collapsed", key="image_uploader"
)

selected_files = []
if uploaded_files:
    selected_files = [uploaded_files] if upload_mode == "Single Image" else list(uploaded_files)
    st.markdown(f"**{len(selected_files)} image(s) ready to analyse**")
    with st.expander("View selected files", expanded=False):
        for file in selected_files:
            st.caption(f"▸ {file.name}")
else:
    st.caption("No images selected yet. Choose one or more images to get started.")

# Processing section
st.markdown('<div class="section-label">02 / RUN DETECTION</div>', unsafe_allow_html=True)
run_col, info_col = st.columns([1, 2])
with run_col:
    run_detection = st.button("RUN PEOPLE DETECTION  →", use_container_width=True)
with info_col:
    st.caption("Your original uploads are retained. Results are copied into folders based on the detected people count.")

if run_detection:
    if not selected_files:
        st.warning("Add at least one image before starting detection.")
    else:
        with st.spinner("Loading the model and analysing your images..."):
            processed, skipped, errors, summary = process_uploaded_images(selected_files)

        st.markdown('<div class="section-label">03 / PROCESSING REPORT</div>', unsafe_allow_html=True)
        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("PROCESSED", processed)
        metric2.metric("ALREADY PROCESSED", skipped)
        metric3.metric("ERRORS", errors)

        st.markdown("#### Image-by-image results")
        if summary:
            for item in summary:
                with st.container(border=True):
                    name_col, count_col, status_col = st.columns([3, 1, 1.5])
                    name_col.markdown(f"**{item.get('name', 'Unknown')}**")
                    count = item.get("count", "-")
                    count_col.markdown(f"**{count}** people" if count != "-" else "Count unavailable")
                    result_status = item.get("status", "Unknown")
                    if result_status == "Processed":
                        status_col.success("Processed")
                    elif result_status == "Already processed":
                        status_col.info("Already processed")
                    elif result_status.startswith("Error:"):
                        status_col.error("Failed")
                        st.caption(result_status)
                    else:
                        status_col.warning(result_status)

# Output section
st.markdown('<div class="section-label">04 / EXPLORE YOUR RESULTS</div>', unsafe_allow_html=True)
view_col, open_col = st.columns(2)
with view_col:
    if st.button("VIEW SORTED IMAGE GALLERY", use_container_width=True):
        st.session_state["show_gallery"] = True
with open_col:
    if st.button("OPEN OUTPUT FOLDER  ↗", use_container_width=True):
        open_output_folder()

if st.session_state.get("show_gallery", False):
    show_output_images()

# Footer
st.markdown("""
<div style="border-top:1px solid #293630; margin-top:38px; padding-top:18px; text-align:center; color:#819087; font:10px 'Space Mono',monospace; letter-spacing:1px;">
  AI PEOPLE COUNTER · YOLO OBJECT DETECTION · IMAGE CLASSIFICATION
</div>
""", unsafe_allow_html=True)
