# 🎙️👁️ VoxVision – AI-Powered Attendance System

> Automated student attendance using **face recognition**, **voice recognition** and **QR-code enrollment**.

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Frontend-000000?logo=flask&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-3ECF8E?logo=supabase&logoColor=white)
![dlib](https://img.shields.io/badge/dlib-face_recognition-orange)
![Resemblyzer](https://img.shields.io/badge/Resemblyzer-Speaker_Embeddings-purple)

> **📝 Note on accuracy of this document**
> This README was drafted from the project description, not from a line-by-line audit of the source code. Items marked **`VERIFY`** must be checked against the repository before publishing. No accuracy figures, benchmarks, or screenshots are claimed.

---

## 📑 Table of Contents

1. [Project Overview](#-project-overview)
2. [Features](#-features)
3. [Technology Stack](#-technology-stack)
4. [System Architecture](#-system-architecture)
5. [Face Recognition Workflow](#-face-recognition-workflow)
6. [Voice Recognition Workflow](#-voice-recognition-workflow)
7. [QR Code Enrollment](#-qr-code-enrollment)
8. [Database Integration](#-database-integration)
9. [Implementation Steps](#-implementation-steps)
10. [Folder Structure](#-folder-structure)
11. [Input and Output](#-input-and-output)
12. [Problems and Solutions](#-problems-and-solutions)
13. [Installation (Windows)](#-installation-windows)
14. [Testing](#-testing)
15. [Future Enhancements](#-future-enhancements)
16. [Author](#-author)

---

## 📌 Project Overview

**VoxVision** is an AI-powered student attendance management system. It automates attendance using facial recognition and voice recognition, and provides QR-code-based enrollment, teacher authentication, student management, subject management and attendance tracking.

### Problem
Traditional attendance (paper registers, roll calls, manual spreadsheets) is:
- Time-consuming for teachers.
- Prone to human error and proxy attendance ("buddy punching").
- Hard to search, audit and report on.

### Solution
VoxVision identifies students by **who they look like** (face encodings) and **how they sound** (speaker embeddings), then records attendance in a cloud database that teachers can query.

### Objectives
- Reduce time spent on manual attendance.
- Reduce proxy attendance through biometric matching.
- Provide a central, searchable attendance record.
- Offer simple student onboarding through QR codes.

### Real-world applications
Schools, colleges, coaching centers, training programs and workshops.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 Teacher authentication | Registration and login with hashed passwords (bcrypt) |
| 📚 Subject management | Teachers manage subjects/courses |
| 🧑‍🎓 Student management | Student records and enrollment |
| 📱 QR enrollment | QR codes generated with Segno for student onboarding |
| 🙂 Face attendance | Face detection, encoding and matching |
| 🎤 Voice attendance | Speaker embedding and comparison |
| 🗂️ Attendance tracking | Attendance stored in and queried from Supabase |

---

## 🧰 Technology Stack

> Libraries below are those named in the project brief. Confirm each against `requirements.txt` and imports (`VERIFY`). Libraries marked *conditional* should be removed from this README if they are not actually used.

| Technology | What it is | Why / where it is used in VoxVision |
|---|---|---|
| **Python** | General-purpose language | Core language for UI, pipelines and DB access |
| **Streamlit** | Python framework that turns scripts into web apps | Main application UI (`streamlit run app.py`) `VERIFY` |
| **Flask** | Lightweight Python web framework | Separate frontend served via `templates/` and `static/` `VERIFY` |
| **dlib** | C++ ML toolkit with Python bindings | Provides HOG/CNN face detector, 68-point landmark predictor and the deep model behind `face_recognition` |
| **face_recognition** | High-level wrapper over dlib | Detects faces and produces 128-d face encodings; compares them by Euclidean distance |
| **Resemblyzer** | Speaker-embedding library (PyTorch-based) | Converts speech into a fixed-length voice embedding (d-vector) for speaker comparison |
| **Librosa** | Audio analysis library | Audio loading/resampling/preparation `VERIFY` |
| **PyTorch** | Deep-learning framework | Runtime dependency of Resemblyzer's encoder *(conditional – confirm in dependencies)* |
| **WebRTC VAD** | Voice activity detector | Trims silence in audio; used by Resemblyzer's preprocessing *(conditional – confirm)* |
| **OpenCV** | Computer-vision library | *(conditional – include only if imported in code)* |
| **Pillow** | Image library | Opening/converting uploaded or captured images |
| **NumPy** | Numerical arrays | Stores encodings/embeddings and computes distances/similarity |
| **Segno** | Pure-Python QR code generator | Generates enrollment QR codes |
| **bcrypt** | Password hashing library | Salted hashing of teacher passwords |
| **Supabase** | Backend-as-a-service built on PostgreSQL | Hosted database + Python client for CRUD |
| **PostgreSQL** | Relational database | Underlying storage engine for Supabase |

### How the key AI components work

**Face recognition (dlib + face_recognition)**
1. A detector (HOG by default) finds face rectangles.
2. A landmark predictor locates 68 facial points for alignment.
3. A deep network maps the aligned face to a **128-dimensional vector** (encoding).
4. Two faces are "the same person" if the Euclidean distance between encodings is below a tolerance (library default is 0.6).

**Voice recognition (Resemblyzer)**
1. Audio is converted to a mono waveform, normalized and silence-trimmed (VAD).
2. Mel-spectrogram features are computed.
3. A pretrained LSTM speaker encoder outputs a **256-dimensional embedding**.
4. Embeddings are compared by cosine similarity; high similarity suggests the same speaker.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    T[👩‍🏫 Teacher] --> UI[Streamlit UI<br/>app.py + src/screens]
    S[🧑‍🎓 Student] --> UI
    S --> QR[QR Enrollment<br/>Segno]
    UI --> FP[Face Pipeline<br/>face_recognition + dlib]
    UI --> VP[Voice Pipeline<br/>Resemblyzer + Librosa]
    UI --> AUTH[Auth<br/>bcrypt]
    FP --> DB[(Supabase / PostgreSQL)]
    VP --> DB
    AUTH --> DB
    QR --> DB
    FL[Flask Frontend<br/>templates + static] --> DB
```

> `VERIFY`: whether Flask talks to Supabase directly or through the Streamlit app, and the exact component boundaries.

---

## 🙂 Face Recognition Workflow

```mermaid
flowchart TD
    A[Capture / upload image] --> B[Preprocess<br/>Pillow → RGB NumPy array]
    B --> C[Detect faces<br/>dlib]
    C --> D{Faces found?}
    D -- none --> X[Show error / retry]
    D -- multiple --> Y[Warn or handle multiple faces]
    D -- one --> E[Landmarks + 128-d encoding]
    E --> F[Compare with stored encodings]
    F --> G{Distance < tolerance?}
    G -- no --> Z[Unknown student]
    G -- yes --> H[Identify student]
    H --> I[Validate subject / duplicate]
    I --> J[(Save attendance)]
```

| Step | Library | Input | Output |
|---|---|---|---|
| Capture/upload | Streamlit | Camera/file | Image bytes |
| Preprocessing | Pillow, NumPy | Image | RGB array |
| Detection | dlib / face_recognition | Array | Face locations |
| Landmarks | dlib | Face region | 68 points (internal) |
| Encoding | face_recognition | Face | 128-d vector |
| Matching | NumPy / face_recognition | Encodings | Best match + distance |
| Validation & storage | Python + Supabase | Student + subject | Attendance row |

---

## 🎤 Voice Recognition Workflow

```mermaid
flowchart TD
    A[Record voice] --> B{Audio returned?}
    B -- None --> X[Ask user to re-record]
    B -- yes --> C[Load & resample<br/>Librosa]
    C --> D[Silence trimming / VAD]
    D --> E[Mel-spectrogram features]
    E --> F[Speaker embedding<br/>Resemblyzer]
    F --> G[Cosine similarity vs stored voices]
    G --> H{Above threshold?}
    H -- no --> Z[Unknown speaker]
    H -- yes --> I[Identify student]
    I --> J[(Save attendance)]
```

> `VERIFY`: whether explicit noise reduction is implemented (if not, say "audio preparation only"), the similarity threshold, and how enrolled voice embeddings are stored.

---

## 📱 QR Code Enrollment

- **Why QR codes?** Fast, device-independent onboarding without typing long links.
- **Generation:** Segno encodes a string (typically a URL or token) into a QR matrix and exports PNG/SVG.
- **Usage:** The student scans the code and completes enrollment (details, face and/or voice samples).
- **Validation and post-enrollment behavior:** `VERIFY` — document what the QR actually encodes (e.g., subject ID/URL), how it is validated, and what is saved after enrollment.

```python
import segno

qr = segno.make("https://example.com/enroll?subject=<id>")  # VERIFY actual payload
qr.save("enroll_qr.png", scale=8)
```

---

## 🗄️ Database Integration

**Supabase** provides a hosted **PostgreSQL** database and a Python client (`supabase-py`) that performs CRUD through its REST API. Credentials are read from environment variables (see [Installation](#-installation-windows)).

### Schema

> ⚠️ **Fill in from the real schema.** Table and column names below are intentionally not invented.

| Table | Columns | Relationships |
|---|---|---|
| _teachers_ `VERIFY` | _…_ | _…_ |
| _students_ `VERIFY` | _…_ | _…_ |
| _subjects_ `VERIFY` | _…_ | _…_ |
| _attendance_ `VERIFY` | _…_ | _…_ |

### Operations (document from `src/database/db.py`)
- Teacher registration → hash password with bcrypt → insert.
- Teacher login → fetch by identifier → `bcrypt.checkpw`.
- Student/subject CRUD → insert/select/update/delete.
- Attendance → insert record; query by subject/date/student.

```python
import bcrypt
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
ok = bcrypt.checkpw(password.encode(), hashed)
```

---

## 🛠️ Implementation Steps

1. **Environment setup** – install Python and build tools.
2. **Virtual environment** – `python -m venv venv`
3. **Dependencies** – `pip install -r requirements.txt`
4. **Database configuration** – create Supabase project/tables, set env variables.
5. **Teacher authentication** – registration/login with bcrypt.
6. **Subject management** – create/list subjects.
7. **Student enrollment** – store student data and biometric encodings.
8. **QR generation** – Segno.
9. **Face recognition** – `src/pipelines/face_pipeline.py`.
10. **Voice recognition** – Resemblyzer pipeline `VERIFY file name`.
11. **Attendance processing** – match → validate → save.
12. **Database integration** – `src/database/`.
13. **Frontend** – Streamlit screens/components; Flask templates.
14. **Testing and debugging** – see [Testing](#-testing).
15. **Run/deploy** – see [Installation](#-installation-windows).

---

## 📁 Folder Structure

> Based on paths named in the brief. Run `tree /F` in the repo root and correct this block (`VERIFY`).

```
VoxVision/
├── app.py                      # Main Streamlit entry point
├── requirements.txt            # Python dependencies
├── src/
│   ├── database/
│   │   ├── config.py           # Supabase client/config
│   │   └── db.py               # Database operations
│   ├── pipelines/
│   │   └── face_pipeline.py    # Face recognition logic
│   ├── screens/                # Streamlit pages
│   ├── components/             # Reusable UI components
│   └── ui/                     # UI helpers/styles
├── static/                     # Flask static assets
└── templates/                  # Flask HTML templates
```

---

## 🔄 Input and Output

| Feature | Input | Processing | Output |
|---|---|---|---|
| Face Attendance | Student image | Detection, encoding, matching | Identified student + attendance result |
| Voice Attendance | Voice recording | Embedding + similarity | Identified speaker + attendance result |
| QR Enrollment | QR scan | Enrollment validation | Enrollment result |
| Teacher Login | Credentials | bcrypt verification | Login success / failure |
| Attendance Tracking | Attendance data | Database query | Attendance records |

> No screenshots or metrics are included. Add real screenshots under `docs/screenshots/` and reference them here.

---

## 🧩 Problems and Solutions

> **Status legend:** ✅ confirmed fix · 🔎 identified, not confirmed in this README. Everything below is 🔎 until you mark it ✅ from your own commit history or logs.

| # | Problem | Likely cause | Suggested solution | Status |
|---|---|---|---|---|
| 1 | `dlib` fails to install on Windows | Needs CMake and C++ build tools; Python version mismatch with prebuilt wheels | Install Visual Studio Build Tools + CMake, or use a compatible Python version/wheel | 🔎 |
| 2 | Missing modules (`ModuleNotFoundError`) | Dependencies not installed in active venv | Activate venv; `pip install -r requirements.txt` | 🔎 |
| 3 | Supabase connection / auth errors | Wrong URL or API key, env vars not loaded | Verify `.env`, use correct key type, restart app | 🔎 |
| 4 | Audio recording returns `None` | Microphone permission or recording not completed | Check for `None` before processing; prompt re-record | 🔎 |
| 5 | No face detected | Poor lighting, small/angled face | Guide user; show error and retry | 🔎 |
| 6 | Multiple faces in image | Group photo | Reject, or choose largest face | 🔎 |
| 7 | `StreamlitDuplicateElementId` | Same widget created twice without unique `key` | Add unique `key=` per widget | 🔎 |
| 8 | Missing `subject_id` argument | Function signature changed without updating callers | Pass/require `subject_id` consistently | 🔎 |
| 9 | `NameError` | Variable defined only inside a branch/scope | Initialize before use / fix scope | 🔎 |
| 10 | QR generation fails | `segno` not installed | `pip install segno` | 🔎 |

---

## 💻 Installation (Windows)

### Prerequisites
- Python (version compatible with your dlib setup — `VERIFY`)
- Git
- Visual Studio Build Tools (C++) and CMake (for dlib)
- A Supabase project
- Webcam and microphone

### Steps

```powershell
git clone <your-repo-url>
cd VoxVision

python -m venv venv
venv\Scripts\activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Environment variables
Create a `.env` file (never commit it):

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_api_key
```
> `VERIFY` the variable names used in `src/database/config.py`.

### Run

```powershell
# Main Streamlit app
streamlit run app.py

# Flask frontend (VERIFY the entry file name)
python <flask_entry_file>.py
```

### Troubleshooting
- **dlib build error:** install CMake and C++ Build Tools, reopen the terminal.
- **Module not found:** confirm the venv is activated.
- **Supabase errors:** recheck URL/key and table names.
- **No camera/mic:** allow browser permissions.

---

## 🧪 Testing

> These are **suggested tests**. No test results are claimed.

| Area | How to test |
|---|---|
| Teacher registration/login | Register, log in with correct/incorrect password |
| Student enrollment | Enroll a student; confirm the DB row exists |
| Face recognition | Enrolled face, unknown face, no face, multiple faces |
| Voice recognition | Enrolled voice, different speaker, silence |
| QR code | Generate, scan, complete enrollment |
| Attendance records | Mark attendance; query by subject/date; check duplicates |
| DB integration | Verify insert/select/update/delete against Supabase |

- Cloud deployment
- Mobile app integration
- Stronger security (row-level security, encrypted biometric data, audit logs)

---
