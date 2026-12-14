# ◼ AI People Count – Image Classifier

An AI-powered image classification application that detects the number of people in images using **YOLO (Ultralytics)** and automatically organizes them into folders based on the detected people count.

Built with Python and Streamlit, the project provides image uploads, automated people detection, duplicate prevention, processing history, and a simple web interface.

## ✨ Features

- **People Detection:** Detects people in images using the YOLO object detection model.
- **Automatic Classification:** Organizes processed images into folders such as `0_people`, `1_people`, `2_people`, and so on.
- **Multiple Upload Modes:** Supports single-image and multiple-image uploads through the Streamlit interface.
- **Duplicate Prevention:** Uses SHA-256 hashing to identify previously processed images.
- **Smart Processing:** Avoids unnecessary reprocessing when an unchanged image has already been processed and its output is available.
- **Processing History:** Stores processing information in JSON files.
- **Output Gallery:** Displays categorized images through the Streamlit application.
- **Custom UI:** Includes a minimal, Brutalist-inspired interface.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| YOLO (Ultralytics) | Person detection |
| Streamlit | Web application interface |
| OpenCV / Image Processing | Image processing support through the detection stack |
| JSON | Processing history storage |
| SHA-256 | Duplicate image identification |

## 📁 Project Structure

```text
AI-People-Count/
│
├── input_images/              # Input and uploaded images
│
├── output_images/             # Automatically categorized images
│   ├── 0_people/
│   ├── 1_people/
│   ├── 2_people/
│   └── ...
│
├── app.py                     # Streamlit web application
├── main.py                    # Standalone image processing script
├── requirements.txt           # Python dependencies
├── streamlit_history.json     # Streamlit processing history
├── processed_images.json      # Standalone script processing history
├── yolo26n.pt                 # YOLO model weights (if stored locally)
└── README.md
```

*Note: Generated folders, history files, and model weights may be created or downloaded during execution, depending on your setup.*

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/AI-People-Count.git
```

Replace the repository URL with your actual GitHub repository URL.

### 2. Navigate to the Project Folder

```bash
cd AI-People-Count
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Install Dependencies

**Windows PowerShell:**

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 5. Run the Streamlit Application

```powershell
.venv\Scripts\python.exe -m streamlit run app.py
```

The application will open in your browser.

### 6. Run the Standalone Python Script

To process images using the command-line script:

```powershell
.venv\Scripts\python.exe main.py
```

The YOLO model weights will be downloaded automatically when required, provided an internet connection is available.

## 🚀 How It Works

1. Upload one or multiple images through the Streamlit interface, or place images in the input folder for standalone processing.
2. The YOLO model identifies people in each image.
3. The application counts the detected people.
4. Processed images are organized into folders according to the detected count.
5. SHA-256 hashing helps identify previously processed images and avoid unnecessary processing.
6. Processing information is saved in JSON history files.
7. View the categorized images through the application or the output folder.

## 🎯 Example Output

```text
output_images/
│
├── 0_people/
│   └── image1.jpg
│
├── 1_people/
│   └── image2.jpg
│
├── 2_people/
│   ├── image3.jpg
│   └── image4.jpg
│
└── 3_people/
    └── image5.jpg
```

## ⚠️ Limitations

- Detection accuracy depends on image quality, lighting, camera angle, and how clearly people appear.
- People may be missed or incorrectly detected in crowded or complex images.
- The detected count is an AI prediction and may not always match the actual number of people.
- The current application processes uploaded or locally stored images; it does not provide real-time webcam detection.

## 🔮 Future Improvements

- Real-time people detection through a webcam.
- Display bounding boxes and detection confidence scores.
- Download categorized images as ZIP files.
- Add a dashboard with detection statistics and visual analytics.
- Improve detection accuracy for crowded images.
- Add more advanced image-processing and classification features.

---

**Developed using Python, YOLO & Streamlit.**

⭐ If you find this project interesting, consider giving it a star!