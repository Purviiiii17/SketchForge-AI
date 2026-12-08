import os
import time
import base64
import webbrowser
from io import BytesIO

import requests
import easyocr
import numpy as np
from PIL import Image, ImageEnhance, ImageOps
from ultralytics import YOLO
from dotenv import load_dotenv


# Load API key and models

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

model = YOLO("model/best_v2.pt")
reader = easyocr.Reader(["en"])

print("MODEL LOADED SUCCESSFULLY")
print(model.names)



# Gemini API

URL = (
    "https://generativelanguage.googleapis.com/v1beta/"
    f"models/gemini-3.5-flash:generateContent?key={API_KEY}"
)


# Detect UI components

def detect_components(image_path):

    results = model.predict(
        source=image_path,
        conf=0.50,
        iou=0.50,
        imgsz=640,
        max_det=100,
        verbose=False
    )

    components = []

    for result in results:
        for box in result.boxes:

            class_id = int(box.cls[0])
            coordinates = box.xyxy[0].tolist()

            components.append({
                "type": model.names[class_id],
                "bbox": coordinates
            })

    return components


# Extract text using EasyOCR

def extract_text(image_path):

    img = Image.open(image_path).convert("RGB")

    # Improve the image to help OCR read the text
    img = img.resize(
        (img.width * 2, img.height * 2),
        Image.Resampling.LANCZOS
    )

    img = ImageOps.grayscale(img)
    img = ImageOps.autocontrast(img)
    img = ImageEnhance.Contrast(img).enhance(1.3)
    img = img.convert("RGB")

    results = reader.readtext(np.array(img))

    corrections = {
        "LoGo": "Logo",
        "MyAPp": "MyApp",
        "Dont": "Don't",
        "Sign_Up": "Sign Up",
        "Password ?": "Password?"
    }

    ignore = ["=", "|", "_", "-", ".", ","]
    text_list = []

    for item in results:

        word = item[1].strip()
        confidence = item[2]

        if word == "" or word in ignore:
            continue

        if confidence < 0.15:
            continue

        if word in corrections:
            word = corrections[word]

        if word not in text_list:
            text_list.append(word)

    return text_list


# Create prompt for Gemini

def generate_prompt(components, text, image_path):

    img = Image.open(image_path)
    image_width, image_height = img.size

    # Sort components from top to bottom
    components = sorted(
        components,
        key=lambda item: item["bbox"][1]
    )

    component_info = []

    for component in components:

        x1, y1, x2, y2 = component["bbox"]

        info = (
            f"Component: {component['type']}, "
            f"x: {round(x1 / image_width, 2)}, "
            f"y: {round(y1 / image_height, 2)}, "
            f"width: {round((x2 - x1) / image_width, 2)}, "
            f"height: {round((y2 - y1) / image_height, 2)}"
        )

        component_info.append(info)

    prompt = f"""
You are a frontend developer.

Convert the uploaded hand-drawn sketch into a complete webpage.

Detected UI components:
{component_info}

Text found in the sketch:
{text}

Instructions:
- Look carefully at the complete original sketch.
- Use the sketch as the main design reference.
- Keep the layout and component positions similar.
- Use detected components as suggestions.
- Do not add duplicate components.
- Use the text visible in the sketch.
- Do not invent extra names, prices or details.
- Include every visible section from top to bottom.
- Do not ignore the lower half of the sketch.
- Keep the same number of product cards shown in the sketch.
- Include all visible sidebar filters.
- Include pagination if it is shown.
- Include the newsletter section if it is shown.
- Include the complete footer if it is shown.
- Do not leave large empty spaces where content should be.
- Use simple image placeholders if product images are not available.
- Use HTML and CSS in one file.
- Put all CSS inside a style tag.
- Make the webpage responsive.
- Keep the design clean and simple.
- Keep the HTML and CSS reasonably compact.
- Close every HTML tag properly.
- Return only the complete HTML document.
"""

    return prompt


# Generate HTML using Gemini

def generate_html(prompt, image_path):

    if not API_KEY:
        raise Exception("GEMINI_API_KEY is missing from .env")

    # Resize and compress the sketch
    img = Image.open(image_path).convert("RGB")
    img.thumbnail((1600, 1600))

    buffer = BytesIO()
    img.save(buffer, format="JPEG", quality=85)

    image_data = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    payload = {
        "contents": [{
            "parts": [
                {"text": prompt},
                {
                    "inline_data": {
                        "mime_type": "image/jpeg",
                        "data": image_data
                    }
                }
            ]
        }],
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": 16384
        }
    }

    # Try the request up to 3 times
    for attempt in range(3):

        try:

            print("Gemini request:", attempt + 1, "/3")

            response = requests.post(
                URL,
                json=payload,
                timeout=180
            )

            if response.status_code == 200:

                data = response.json()

                if "candidates" not in data:
                    raise Exception("Gemini did not return a response.")

                candidate = data["candidates"][0]

                # Check if Gemini stopped before completing the HTML
                if candidate.get("finishReason") == "MAX_TOKENS":
                    raise Exception(
                        "Gemini reached the output limit. "
                        "Try a shorter sketch or a model with a larger output limit."
                    )

                html = candidate["content"]["parts"][0]["text"]

                html = html.replace("```html", "")
                html = html.replace("```", "")
                html = html.strip()

                # Check that the HTML document is complete
                if not html.lower().startswith("<!doctype html"):
                    raise Exception("Gemini did not return a complete HTML document.")

                if "</html>" not in html.lower():
                    raise Exception("Gemini returned incomplete HTML. Please try again.")

                return html

            # Retry temporary server and rate-limit errors
            if response.status_code in [429, 500, 502, 503, 504]:

                print("Gemini is temporarily unavailable.")

                if attempt < 2:
                    print("Trying again in 3 seconds...")
                    time.sleep(3)
                    continue

            raise Exception(
                f"Gemini API Error {response.status_code}: "
                f"{response.text[:500]}"
            )

        except (requests.ConnectionError, requests.Timeout):

            print("Connection problem.")

            if attempt < 2:
                print("Trying again in 3 seconds...")
                time.sleep(3)
            else:
                raise

    raise Exception("Unable to generate website after 3 attempts.")


# Save and open HTML

def save_html(html):

    file_path = os.path.abspath("index.html")

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(html)

    webbrowser.open_new_tab("file://" + file_path)

    return file_path

# Complete AI pipeline

def generate_website(image_path):

    print("=" * 40)
    print("SketchForge AI Started")
    print("=" * 40)

    # Step 1: Detect UI components
    print("Running YOLO...")
    components = detect_components(image_path)
    print("Components detected:", len(components))

    # Step 2: Extract text
    print("Running EasyOCR...")
    detected_text = extract_text(image_path)
    print("Text detected:", detected_text)

    # Step 3: Create prompt
    print("Generating prompt...")
    prompt = generate_prompt(
        components,
        detected_text,
        image_path
    )

    # Step 4: Generate webpage
    print("Contacting Gemini...")
    html = generate_html(prompt, image_path)

    # Step 5: Save webpage
    print("Saving HTML...")
    save_html(html)

    print("Website generated successfully!")

    return {
        "success": True,
        "components": components,
        "text": detected_text
    }
