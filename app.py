
import threading
import traceback
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk

from ai_pipeline import generate_website


# -----------------------------
# Colors
# -----------------------------

BG = "#F3F1E8"
DARK_GREEN = "#244D3B"
SAGE = "#648B72"
LIGHT_SAGE = "#B7CDB5"
WHITE = "#FFFFFF"
MUSTARD = "#D9A441"
TEXT = "#293B30"
GRAY = "#718078"


# -----------------------------
# Main Window
# -----------------------------

root = tk.Tk()
root.title("SketchForge AI")
root.geometry("900x720")
root.configure(bg=BG)
root.resizable(False, False)

selected_image = None


# -----------------------------
# Heading
# -----------------------------

header = tk.Frame(root, bg=DARK_GREEN, height=115)
header.pack(fill="x")
header.pack_propagate(False)

title = tk.Label(
    header,
    text="✏  SketchForge AI",
    font=("Segoe UI", 29, "bold"),
    bg=DARK_GREEN,
    fg=WHITE
)
title.pack(pady=(18, 3))

subtitle = tk.Label(
    header,
    text="Turn your hand-drawn sketches into HTML & CSS",
    font=("Segoe UI", 11),
    bg=DARK_GREEN,
    fg=LIGHT_SAGE
)
subtitle.pack()


# -----------------------------
# Main Content
# -----------------------------

main_frame = tk.Frame(root, bg=BG)
main_frame.pack(fill="both", expand=True, padx=45, pady=15)


# -----------------------------
# Preview Heading
# -----------------------------

preview_title = tk.Label(
    main_frame,
    text="Your Sketch Preview",
    font=("Segoe UI", 17, "bold"),
    bg=BG,
    fg=DARK_GREEN
)
preview_title.pack(pady=(5, 10))


# -----------------------------
# Image Preview
# -----------------------------

image_frame = tk.Frame(
    main_frame,
    width=650,
    height=345,
    bg=WHITE,
    highlightbackground=LIGHT_SAGE,
    highlightthickness=2
)

image_frame.pack()
image_frame.pack_propagate(False)

image_label = tk.Label(
    image_frame,
    text="✧\n\nUpload your hand-drawn sketch here\n\nPNG  •  JPG  •  JPEG",
    font=("Segoe UI", 15),
    bg=WHITE,
    fg=GRAY,
    justify="center"
)

image_label.pack(expand=True)


# -----------------------------
# Status
# -----------------------------

status_label = tk.Label(
    main_frame,
    text="●  Status: Ready",
    font=("Segoe UI", 12, "bold"),
    bg=BG,
    fg=SAGE
)

status_label.pack(pady=(15, 5))


# -----------------------------
# Progress Bar
# -----------------------------

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Green.Horizontal.TProgressbar",
    troughcolor=LIGHT_SAGE,
    background=SAGE,
    bordercolor=BG,
    lightcolor=SAGE,
    darkcolor=SAGE,
    thickness=14
)

progress = ttk.Progressbar(
    main_frame,
    orient="horizontal",
    length=520,
    mode="determinate",
    style="Green.Horizontal.TProgressbar"
)

progress.pack(pady=8)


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

    try:

        selected_image = file_path

        img = Image.open(file_path)
        img.thumbnail((620, 325), Image.Resampling.LANCZOS)

        photo = ImageTk.PhotoImage(img)

        image_label.config(
            image=photo,
            text=""
        )

        image_label.image = photo

        progress["value"] = 0

        status_label.config(
            text="●  Status: Sketch Uploaded",
            fg=SAGE
        )

    except Exception as e:

        messagebox.showerror(
            "Upload Error",
            str(e)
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

    generate_btn.config(state="disabled")
    upload_btn.config(state="disabled")

    progress["mode"] = "indeterminate"
    progress.start(10)

    status_label.config(
        text="●  Status: AI Processing...",
        fg=MUSTARD
    )

    worker = threading.Thread(
        target=run_generation,
        args=(selected_image,),
        daemon=True
    )

    worker.start()


# -----------------------------
# Background Processing
# -----------------------------

def run_generation(image_path):

    try:

        result = generate_website(image_path)

        root.after(
            0,
            generation_success,
            result
        )

    except Exception as e:

        error_message = str(e)

        traceback.print_exc()

        root.after(
            0,
            generation_error,
            error_message
        )


# -----------------------------
# Generation Success
# -----------------------------

def generation_success(result):

    progress.stop()
    progress["mode"] = "determinate"
    progress["value"] = 100

    generate_btn.config(state="normal")
    upload_btn.config(state="normal")

    if result.get("success"):

        status_label.config(
            text="●  Status: Website Generated Successfully!",
            fg=SAGE
        )

        messagebox.showinfo(
            "Success",
            "HTML and CSS generated successfully!\n\n"
            "index.html has been created."
        )

    else:

        status_label.config(
            text="●  Status: Generation Failed",
            fg="#B54747"
        )


# -----------------------------
# Generation Error
# -----------------------------

def generation_error(error):

    progress.stop()
    progress["mode"] = "determinate"
    progress["value"] = 0

    generate_btn.config(state="normal")
    upload_btn.config(state="normal")

    status_label.config(
        text="●  Status: Error",
        fg="#B54747"
    )

    messagebox.showerror(
        "Generation Error",
        error
    )


# -----------------------------
# Buttons
# -----------------------------

button_frame = tk.Frame(
    main_frame,
    bg=BG
)

button_frame.pack(pady=15)


# Upload Button

upload_btn = tk.Button(
    button_frame,
    text="  📁 Upload Sketch  ",
    command=upload_image,
    font=("Segoe UI", 12, "bold"),
    width=22,
    height=2,
    bg=SAGE,
    fg=WHITE,
    activebackground=DARK_GREEN,
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2"
)

upload_btn.pack(side="left", padx=12)


# Generate Button

generate_btn = tk.Button(
    button_frame,
    text="  ✨ Generate HTML  ",
    command=generate_html,
    font=("Segoe UI", 12, "bold"),
    width=22,
    height=2,
    bg=MUSTARD,
    fg=DARK_GREEN,
    activebackground="#C18D2C",
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2"
)

generate_btn.pack(side="left", padx=12)


# -----------------------------
# Footer
# -----------------------------

footer = tk.Label(
    root,
    text="SketchForge AI  |  Sketch to HTML & CSS",
    font=("Segoe UI", 9),
    bg=DARK_GREEN,
    fg=WHITE,
    pady=9
)

footer.pack(side="bottom", fill="x")


# -----------------------------
# Run Application
# -----------------------------

root.mainloop()
