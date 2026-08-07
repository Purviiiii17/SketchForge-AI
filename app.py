import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk

from ai_pipeline import generate_website

# -----------------------------
# Main Window
# -----------------------------

root = tk.Tk()
root.title("SketchForge AI")
root.geometry("900x720")
root.configure(bg="#F5F7FA")
root.resizable(False, False)

selected_image = None

# -----------------------------
# Title
# -----------------------------

title = tk.Label(
    root,
    text="🖌 SketchForge AI",
    font=("Segoe UI", 26, "bold"),
    bg="#F5F7FA",
    fg="#1E3A8A"
)
title.pack(pady=15)

# -----------------------------
# Image Preview Frame
# -----------------------------

image_frame = tk.Frame(
    root,
    width=550,
    height=380,
    bg="white",
    relief="solid",
    bd=2
)

image_frame.pack(pady=10)
image_frame.pack_propagate(False)

image_label = tk.Label(
    image_frame,
    bg="white",
    text="Upload a Sketch",
    font=("Segoe UI", 14),
    fg="gray"
)

image_label.pack(expand=True)

# -----------------------------
# Status
# -----------------------------

status_label = tk.Label(
    root,
    text="Status: Ready",
    font=("Segoe UI", 12, "bold"),
    bg="#F5F7FA",
    fg="#2563EB"
)

status_label.pack(pady=(10, 5))

# -----------------------------
# Progress Bar
# -----------------------------

progress = ttk.Progressbar(
    root,
    orient="horizontal",
    length=450,
    mode="determinate"
)

progress.pack(pady=10)

# -----------------------------
# Upload Image
# -----------------------------

def upload_image():

    global selected_image

    file_path = filedialog.askopenfilename(
        filetypes=[
            ("Images", "*.png *.jpg *.jpeg")
        ]
    )

    if not file_path:
        return

    selected_image = file_path

    img = Image.open(file_path)
    img.thumbnail((530, 360), Image.Resampling.LANCZOS)

    photo = ImageTk.PhotoImage(img)

    image_label.config(
        image=photo,
        text=""
    )

    image_label.image = photo

    progress["value"] = 0

    status_label.config(
        text="Status: Image Uploaded"
    )

# -----------------------------
# Generate Website
# -----------------------------

def generate_html():

    if selected_image is None:

        messagebox.showwarning(
            "Warning",
            "Please upload a sketch first."
        )
        return

    try:

        progress["value"] = 20

        status_label.config(
            text="Status: Running AI..."
        )

        root.update_idletasks()

        result = generate_website(selected_image)

        if result["success"]:

            progress["value"] = 100

            status_label.config(
                text="Status: Website Generated Successfully!"
            )

            messagebox.showinfo(
                "Success",
                "Website generated successfully!\n\nindex.html has been created."
            )

        else:

            progress["value"] = 0

            status_label.config(
                text="Status: Failed"
            )

            messagebox.showerror(
                "Error",
                "Unable to generate website."
            )

    except Exception as e:

        progress["value"] = 0

        status_label.config(
            text="Status: Error"
        )

        messagebox.showerror(
            "Error",
            str(e)
        )

# -----------------------------
# Buttons Frame
# -----------------------------

button_frame = tk.Frame(
    root,
    bg="#F5F7FA"
)

button_frame.pack(pady=20)

upload_btn = tk.Button(
    button_frame,
    text="📂 Upload Sketch",
    command=upload_image,
    font=("Segoe UI", 12, "bold"),
    width=20,
    height=2,
    bg="#2563EB",
    fg="white",
    relief="flat",
    cursor="hand2"
)

upload_btn.pack(pady=8)

generate_btn = tk.Button(
    button_frame,
    text="🚀 Generate Website",
    command=generate_html,
    font=("Segoe UI", 12, "bold"),
    width=20,
    height=2,
    bg="#16A34A",
    fg="white",
    relief="flat",
    cursor="hand2"
)

generate_btn.pack(pady=8)

# -----------------------------
# Run
# -----------------------------

root.mainloop()