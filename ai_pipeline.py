from ultralytics import YOLO
import easyocr
from PIL import Image
import numpy as np
import requests
import webbrowser
import os
from dotenv import load_dotenv

load_dotenv()

# -----------------------------
# Load Models (Loads only once)
# -----------------------------

model = YOLO("runs/detect/train/weights/best.pt")

reader = easyocr.Reader(['en'])

# -----------------------------
# Gemini API
# -----------------------------

API_KEY = os.getenv("GEMINI_API_KEY")

URL = (
    "https://generativelanguage.googleapis.com/v1beta/"
    f"models/gemini-3.5-flash:generateContent?key={API_KEY}"
)

# -----------------------------
# Detect UI Components
# -----------------------------

def detect_components(image_path):

    results = model.predict(
        source=image_path,
        conf=0.25,
        verbose=False
    )

    components = []

    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])

            components.append({
                "type": model.names[cls],
                "bbox": box.xyxy[0].tolist()
            })

    return components

# -----------------------------
# Extract Text using EasyOCR
# -----------------------------

def extract_text(image_path):

    img = Image.open(image_path).convert("RGB")
    img = np.array(img)

    result = reader.readtext(img)

    text = []

    ignore = {
        "=",
        "|",
        "_",
        "-",
        ".",
        ","
    }

    seen = set()

    for item in result:

        word = item[1].strip()

        if not word or word in ignore:
            continue

        # Fix common OCR mistakes
        corrections = {
            "LoGo": "Logo",
            "MyAPp": "MyApp",
            "Dont": "Don't",
            "Sign_Up": "Sign Up",
            "Password ?": "Password?"
        }

        word = corrections.get(word, word)

        # Remove duplicates
        if word not in seen:
            seen.add(word)
            text.append(word)

    return text

# -----------------------------
# Generate Prompt for Gemini
# -----------------------------

def generate_prompt(components, text):

    component_info = ""

    for component in components:

        component_info += (
            f"Component: {component['type']}\n"
            f"Bounding Box: {component['bbox']}\n\n"
        )

    text_info = "\n".join(text)

    prompt = f"""
You are an expert UI/UX Designer and Frontend Developer.

Your task is to convert a hand-drawn UI wireframe into a real webpage.

Detected UI Components:

{component_info}

Detected Text:

{text_info}

Requirements:

- Generate complete HTML5.
- Put all CSS inside a <style> tag.
- Make the webpage fully responsive.
- Use semantic HTML elements.
- Create a clean and modern design.
- Match the detected text with the most suitable UI elements.
- Use cards, buttons, input fields, navigation bars and images wherever appropriate.
- Use proper spacing and alignment.
- Make the page visually attractive.
- Preserve the logical layout as much as possible.
- Do not include explanations.
- Return ONLY valid HTML.

"""

    return prompt

# Generate HTML using Gemini
# -----------------------------

def generate_html(prompt):

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ]
    }

    response = requests.post(
        URL,
        json=payload
    )

    if response.status_code != 200:
        raise Exception(
            f"Gemini API Error: {response.text}"
        )

    data = response.json()

    html = data["candidates"][0]["content"]["parts"][0]["text"]

    # Remove Markdown code fences if present
    html = (
        html.replace("```html", "")
            .replace("```", "")
            .strip()
    )

    return html

# -----------------------------
# Save HTML
# -----------------------------

import os
import webbrowser

def save_html(html):

    file_path = os.path.abspath("index.html")

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(html)

    webbrowser.open_new_tab("file://" + file_path)

# -----------------------------
# Complete AI Pipeline
# -----------------------------

def generate_website(image_path):

    print("=" * 50)
    print("SketchForge AI Started")
    print("=" * 50)

    # Step 1 - Detect UI Components
    print("Running YOLO...")
    components = detect_components(image_path)

    print("Components Detected:")
    print(components)

    # Step 2 - OCR
    print("\nRunning EasyOCR...")
    detected_text = extract_text(image_path)

    print("Detected Text:")
    print(detected_text)

    # Step 3 - Prompt
    print("\nGenerating Prompt...")
    prompt = generate_prompt(
        components,
        detected_text
    )

    # Step 4 - Gemini
    print("Contacting Gemini...")
    html = generate_html(prompt)

    # Step 5 - Save HTML
    print("Saving HTML...")
    save_html(html)

    print("\nWebsite Generated Successfully!")
    return {
        "success": True,
        "components": components,
        "text": detected_text
        }