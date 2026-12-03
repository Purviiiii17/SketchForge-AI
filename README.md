# SketchForge AI

An AI-powered desktop application that converts hand-drawn UI sketches into HTML webpages.

SketchForge AI combines computer vision, optical character recognition (OCR), and generative AI to turn visual interface designs into web code.

## Key Features

## Sketch-to-HTML Demo

![SketchForge AI Before and After](docs/images/before-after.png)

*Example of a UI sketch converted into an HTML login page using SketchForge AI.*

- Upload hand-drawn UI sketches
- Detect UI components using a trained YOLO model
- Extract text using EasyOCR
- Generate HTML using Google Gemini
- Simple desktop interface built with Tkinter

## Tech Stack

Python | YOLO | EasyOCR | Gemini API | OpenCV | Tkinter

## How It Works

1. The user uploads a hand-drawn UI sketch.
2. YOLO detects interface components such as buttons and input fields.
3. EasyOCR extracts text from the sketch.
4. The detected components and extracted text are passed to Gemini.
5. Gemini generates HTML code for the webpage.

```mermaid
flowchart LR
    A[UI Sketch] --> B[YOLO Detection]
    A --> C[EasyOCR]
    B --> D[Gemini API]
    C --> D
    D --> E[Generated HTML]
```

## Installation and Setup (Windows)

### 1. Clone the repository

```powershell
git clone https://github.com/Purviiiii17/SketchForge-AI.git
cd SketchForge-AI
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
python -m pip install python-dotenv
```

### 4. Add the trained YOLO model

The application requires a trained YOLO model (`best.pt`) to detect UI components.

The trained weights are not currently included in this GitHub repository.

Place your trained model at the following path:

```text
runs/detect/train/weights/best.pt
```

Verify that the model is available using PowerShell:

```powershell
Test-Path .\runs\detect\train\weights\best.pt
```

The command must return `True` before running the application.

Without the trained weights, the sketch-to-HTML pipeline cannot run successfully.

### 5. Configure the Gemini API key

Create a `.env` file in the project root and add:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Get your API key from [Google AI Studio](https://aistudio.google.com/apikey).

Replace the placeholder with your own API key.

**Security:** Never commit the `.env` file or expose your actual API key on GitHub.

### 6. Run the application

From the project root, run:

```powershell
python app.py
```

## Usage

1. Launch SketchForge AI.
2. Upload a hand-drawn UI sketch.
3. Click **Generate HTML**.
4. Wait for the AI pipeline to process the sketch.
5. Open the generated `index.html` file in a web browser.

## Current Limitations

- Trained YOLO weights must be provided separately.
- HTML generation requires internet access and a valid Gemini API key.
- Generation may fail temporarily if the Gemini API is unavailable.
- Output quality depends on sketch clarity, component detection, and OCR accuracy.