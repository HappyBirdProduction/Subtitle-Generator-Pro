import os
import threading
import requests
import shutil
from dotenv import load_dotenv, set_key
import customtkinter as ctk
from PIL import Image
from tkinter import filedialog, messagebox
import webbrowser
from moviepy import VideoFileClip

# Load initial environment variables
env_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(env_path)

# ===== CONFIGURATION =====
LOGO_URL = "https://aiblackbox.co.uk/wp-content/uploads/2025/08/AIBLACKBOX-logonowe_.png"

# Supported Models (Updated 19/03/2026)
GEMINI_MODELS = [
    "gemini-3-flash-preview",
    "gemini-3.1-pro-preview",
    "gemini-3.1-flash-lite-preview",
    "gemini-2.5-pro",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite"
]

OPENAI_MODELS = ["gpt-4o", "gpt-4o-mini"]
ANTHROPIC_MODELS = ["claude-3-5-sonnet-20240620", "claude-3-opus-20240229"]
OPENROUTER_MODELS = ["google/gemini-2.0-flash-exp:free", "anthropic/claude-3.5-sonnet"]

LANGUAGES = {
    "Original (No translation)": None,
    "Polish": "Polish",
    "English": "English",
    "French": "French",
    "German": "German",
    "Russian": "Russian",
    "Chinese": "Chinese",
    "Swahili": "Swahili"
}

# Appearance Configuration
ctk.set_appearance_mode("Dark")

class SubtitleGeneratorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Basic Window Configuration
        self.title("Smart Subtitle Generator Pro")
        self.geometry("1000x850")
        self.resizable(True, True)
        
        # Style (AI BlackBox standard)
        self.bg_color = "#20212b"
        self.container_color = "#363847"
        self.accent_color = "#34ade1"
        self.text_color = "#ffffff"
        self.gray_text = "#9ea0a9"
        
        self.configure(fg_color=self.bg_color)

        # Variables
        self.input_file = ""
        self.output_dir = os.path.join(os.path.dirname(__file__), "output")
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.create_widgets()
        self.load_keys_to_ui()

    def create_widgets(self):
        # --- Custom 2D Scrollable Container ---
        # Using Canvas to allow both horizontal and vertical scrolling
        self.outer_container = ctk.CTkFrame(self, fg_color="transparent")
        self.outer_container.pack(fill="both", expand=True)

        # Scrollbars
        self.v_scrollbar = ctk.CTkScrollbar(self.outer_container, orientation="vertical")
        self.v_scrollbar.pack(side="right", fill="y")
        
        self.h_scrollbar = ctk.CTkScrollbar(self.outer_container, orientation="horizontal")
        self.h_scrollbar.pack(side="bottom", fill="x")

        self.canvas = ctk.CTkCanvas(
            self.outer_container, 
            bg=self.bg_color, 
            highlightthickness=0,
            yscrollcommand=self.v_scrollbar.set,
            xscrollcommand=self.h_scrollbar.set
        )
        self.canvas.pack(side="left", fill="both", expand=True)

        self.v_scrollbar.configure(command=self.canvas.yview)
        self.h_scrollbar.configure(command=self.canvas.xview)

        # Main frame inside canvas
        self.main_container = ctk.CTkFrame(self.canvas, fg_color="transparent", width=950, height=1200)
        
        # Place it on canvas
        self.canvas_window = self.canvas.create_window((0, 0), window=self.main_container, anchor="nw")

        # Configure scrollregion when frame size changes
        def on_frame_configure(event):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
        self.main_container.bind("<Configure>", on_frame_configure)

        # Mouse wheel support
        def on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        self.canvas.bind_all("<MouseWheel>", on_mousewheel)

        # --- Logo ---
        try:
            logo_response = requests.get(LOGO_URL, stream=True, timeout=5)
            img = Image.open(logo_response.raw)
            logo_img = ctk.CTkImage(light_image=img, dark_image=img, size=(150, 150))
            self.label_logo = ctk.CTkLabel(self.main_container, image=logo_img, text="")
        except Exception:
            self.label_logo = ctk.CTkLabel(self.main_container, text="AI BlackBox", font=("Montserrat", 40, "bold"))
            
        self.label_logo.pack(pady=(20, 10))
        self.label_logo.bind("<Button-1>", lambda e: webbrowser.open("https://aiblackbox.co.uk/"))
        self.label_logo.configure(cursor="hand2")

        # --- Header Title ---
        self.lbl_header = ctk.CTkLabel(
            self.main_container, 
            text="AI Subtitle Generator & Translator", 
            font=("Montserrat", 26),
            text_color=self.text_color
        )
        self.lbl_header.pack(pady=(0, 20))

        # --- API Keys Section ---
        self.keys_frame = ctk.CTkFrame(self.main_container, fg_color=self.container_color, corner_radius=15)
        self.keys_frame.pack(pady=10, padx=40, fill="x")
        
        ctk.CTkLabel(self.keys_frame, text="API CONFIGURATION", font=("Montserrat", 16, "bold"), text_color=self.accent_color).pack(pady=(10, 5))
        
        # Key entries
        self.key_entries = {}
        key_labels = [
            ("Google API Key:", "GOOGLE_API_KEY"),
            ("OpenAI API Key:", "OPENAI_API_KEY"),
            ("Anthropic API Key:", "ANTHROPIC_API_KEY"),
            ("OpenRouter API Key:", "OPENROUTER_API_KEY")
        ]
        
        for label_text, env_name in key_labels:
            row = ctk.CTkFrame(self.keys_frame, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=2)
            ctk.CTkLabel(row, text=label_text, width=150, anchor="w").pack(side="left")
            entry = ctk.CTkEntry(row, show="*", width=400)
            entry.pack(side="right", fill="x", expand=True)
            self.key_entries[env_name] = entry

        btn_save_keys = ctk.CTkButton(self.keys_frame, text="SAVE KEYS", font=("Roboto", 12), command=self.save_keys, width=100, height=30)
        btn_save_keys.pack(pady=10)

        # --- Settings Section ---
        self.settings_container = ctk.CTkFrame(self.main_container, fg_color=self.container_color, corner_radius=15)
        self.settings_container.pack(pady=10, padx=40, fill="x")

        # Provider/Model Row
        model_row = ctk.CTkFrame(self.settings_container, fg_color="transparent")
        model_row.pack(fill="x", padx=40, pady=(20, 10))
        
        ctk.CTkLabel(model_row, text="Provider:", font=("Roboto", 16)).pack(side="left")
        self.provider_var = ctk.StringVar(value="Gemini")
        self.provider_menu = ctk.CTkOptionMenu(
            model_row, values=["Gemini", "OpenAI", "Anthropic", "OpenRouter"], 
            variable=self.provider_var, command=self.update_model_list
        )
        self.provider_menu.pack(side="left", padx=10)
        
        ctk.CTkLabel(model_row, text="Model:", font=("Roboto", 16)).pack(side="left", padx=(20, 0))
        self.model_menu = ctk.CTkOptionMenu(model_row, values=GEMINI_MODELS)
        self.model_menu.pack(side="left", padx=10)

        # Language Row
        lang_row = ctk.CTkFrame(self.settings_container, fg_color="transparent")
        lang_row.pack(fill="x", padx=40, pady=10)
        
        ctk.CTkLabel(lang_row, text="Target Language:", font=("Roboto", 16)).pack(side="left")
        self.lang_menu = ctk.CTkOptionMenu(lang_row, values=list(LANGUAGES.keys()))
        self.lang_menu.pack(side="left", padx=10)

        # --- Media Selection Section ---
        self.media_frame = ctk.CTkFrame(self.main_container, fg_color=self.container_color, corner_radius=15)
        self.media_frame.pack(pady=10, padx=40, fill="x")
        
        file_row = ctk.CTkFrame(self.media_frame, fg_color="transparent")
        file_row.pack(fill="x", pady=20, padx=40)
        
        self.btn_input = ctk.CTkButton(
            file_row, text="Select Video/Audio", command=self.select_input, 
            width=200, height=40, font=("Roboto", 18, "bold"), fg_color=self.accent_color, hover_color="#298cb5"
        )
        self.btn_input.pack(side="left")
        
        self.lbl_input = ctk.CTkLabel(file_row, text="No file selected", font=("Roboto", 16), text_color=self.gray_text)
        self.lbl_input.pack(side="left", padx=20)

        # --- Progress & Logs ---
        self.progress_bar = ctk.CTkProgressBar(self.main_container, width=700, height=12, progress_color=self.accent_color)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=(30, 5))

        self.lbl_status = ctk.CTkLabel(self.main_container, text="READY", font=("Montserrat", 20, "bold"), text_color=self.text_color)
        self.lbl_status.pack(pady=5)

        self.log_box = ctk.CTkTextbox(
            self.main_container, width=720, height=150, font=("Consolas", 12), 
            fg_color="#000000", text_color="#4ade80", corner_radius=10
        )
        self.log_box.pack(pady=10, padx=40)
        self.log_box.configure(state="disabled")

        # --- Run Button ---
        self.btn_run = ctk.CTkButton(
            self.main_container, text="GENERATE SUBTITLES", command=self.start_process_thread,
            width=400, height=60, font=("Montserrat", 24, "bold"), fg_color=self.accent_color, hover_color="#298cb5"
        )
        self.btn_run.pack(pady=(10, 40))

        # --- Footer (Updated to match Video Cropper style) ---
        self.footer_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.footer_frame.pack(side="bottom", pady=20)

        self.lbl_disclaimer = ctk.CTkLabel(
            self.footer_frame, 
            text="Disclaimer: Subtitle generation and translation accuracy depend on audio quality and AI models.", 
            font=("Roboto", 10), 
            text_color=self.gray_text
        )
        self.lbl_disclaimer.pack()

        self.links_frame = ctk.CTkFrame(self.footer_frame, fg_color="transparent")
        self.links_frame.pack(pady=(5, 0))

        self.lbl_f1 = ctk.CTkLabel(self.links_frame, text="Brought to you by ", font=("Roboto", 11), text_color=self.gray_text)
        self.lbl_f1.pack(side="left")
        
        self.lbl_link1 = ctk.CTkLabel(self.links_frame, text="AiBlackBox.", font=("Roboto", 11, "bold"), text_color=self.accent_color, cursor="hand2")
        self.lbl_link1.pack(side="left")
        self.lbl_link1.bind("<Button-1>", lambda e: webbrowser.open("https://aiblackbox.co.uk/"))

        self.lbl_f2 = ctk.CTkLabel(self.links_frame, text=" Follow us for more AI toolkits and autonomous engineering insights at ", font=("Roboto", 11), text_color=self.gray_text)
        self.lbl_f2.pack(side="left")

        self.lbl_link2 = ctk.CTkLabel(self.links_frame, text="LinkedIn.", font=("Roboto", 11, "bold"), text_color=self.accent_color, cursor="hand2")
        self.lbl_link2.pack(side="left")
        self.lbl_link2.bind("<Button-1>", lambda e: webbrowser.open("https://www.linkedin.com/in/kamil-krzysztof-nagorski/"))

    # --- UI Logic ---

    def load_keys_to_ui(self):
        for key, entry in self.key_entries.items():
            val = os.getenv(key, "")
            entry.insert(0, val)

    def save_keys(self):
        for key, entry in self.key_entries.items():
            val = entry.get()
            set_key(env_path, key, val)
        messagebox.showinfo("Success", "API Keys saved successfully to .env file.")

    def update_model_list(self, provider):
        if provider == "Gemini":
            self.model_menu.configure(values=GEMINI_MODELS)
            self.model_menu.set(GEMINI_MODELS[0])
        elif provider == "OpenAI":
            self.model_menu.configure(values=OPENAI_MODELS)
            self.model_menu.set(OPENAI_MODELS[0])
        elif provider == "Anthropic":
            self.model_menu.configure(values=ANTHROPIC_MODELS)
            self.model_menu.set(ANTHROPIC_MODELS[0])
        elif provider == "OpenRouter":
            self.model_menu.configure(values=OPENROUTER_MODELS)
            self.model_menu.set(OPENROUTER_MODELS[0])

    def select_input(self):
        file = filedialog.askopenfilename(filetypes=[("Media files", "*.mp4 *.mkv *.mov *.mp3 *.wav *.m4a")])
        if file:
            self.input_file = file
            self.lbl_input.configure(text=os.path.basename(file), text_color=self.text_color)

    def log(self, msg):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"> {msg}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def start_process_thread(self):
        if not self.input_file:
            messagebox.showwarning("Warning", "Please select a media file.")
            return
        
        self.btn_run.configure(state="disabled", text="PROCESSING...")
        self.progress_bar.set(0)
        threading.Thread(target=self.run_process, daemon=True).start()

    # --- Core Logic ---

    def run_process(self):
        try:
            temp_audio = "temp_audio.mp3"
            target_lang_label = self.lang_menu.get()
            target_lang = LANGUAGES[target_lang_label]
            provider = self.provider_var.get()
            model = self.model_menu.get()
            
            # 1. Extract Audio
            self.after(0, lambda: (self.progress_bar.set(0.1), self.lbl_status.configure(text="EXTRACTING AUDIO...")))
            self.log("Extracting audio for analysis...")
            if self.input_file.lower().endswith(('.mp4', '.mkv', '.mov', '.avi')):
                video = VideoFileClip(self.input_file)
                video.audio.write_audiofile(temp_audio, logger=None)
                video.close()
            else:
                shutil.copy(self.input_file, temp_audio)

            # 2. Transcription to SRT
            self.after(0, lambda: (self.progress_bar.set(0.4), self.lbl_status.configure(text="GENERATING SRT...")))
            self.log(f"Transcribing via {provider} ({model})...")
            
            srt_content = self.generate_srt(temp_audio, provider, model)
            
            # 3. Optional Translation
            if target_lang:
                self.after(0, lambda: (self.progress_bar.set(0.7), self.lbl_status.configure(text=f"TRANSLATING TO {target_lang.upper()}...")))
                self.log(f"Translating subtitles to {target_lang}...")
                srt_content = self.translate_srt(srt_content, target_lang, provider, model)

            # 4. Save file
            base_name = os.path.splitext(os.path.basename(self.input_file))[0]
            suffix = f"_{target_lang}" if target_lang else "_original"
            output_file = os.path.join(self.output_dir, f"{base_name}{suffix}.srt")
            
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(srt_content)
                
            self.log(f"SUCCESS: Subtitles saved to output/{os.path.basename(output_file)}")
            
            if os.path.exists(temp_audio):
                os.remove(temp_audio)

            self.after(0, lambda: (
                self.progress_bar.set(1),
                self.lbl_status.configure(text="FINISHED!"),
                self.btn_run.configure(state="normal", text="GENERATE SUBTITLES"),
                messagebox.showinfo("Success", f"Subtitles generated successfully!\nFile: {os.path.basename(output_file)}")
            ))

        except Exception as e:
            self.log(f"ERROR: {str(e)}")
            self.after(0, lambda: (
                self.btn_run.configure(state="normal", text="GENERATE SUBTITLES"),
                self.lbl_status.configure(text="ERROR")
            ))

    def generate_srt(self, audio_path, provider, model):
        # Implementation of multimodal SRT generation or Whisper fallback
        prompt = "Generate standard SRT subtitles for this audio. Auto-detect the language. Return ONLY valid SRT text."
        
        if provider == "Gemini":
            from google import genai
            client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
            audio_file = client.files.upload(file=audio_path)
            response = client.models.generate_content(model=model, contents=[prompt, audio_file])
            return response.text.strip()
        
        elif provider == "OpenAI":
            from openai import OpenAI
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            with open(audio_path, "rb") as f:
                # Note: Whisper API translations only to English. For other target langs we use translate_srt.
                transcript = client.audio.transcriptions.create(model="whisper-1", file=f, response_format="srt")
                return transcript # For srt format openai returns string directly
            
        # Add fallbacks for Anthropic/OpenRouter if needed (usually text-only, so might need another transcription source)
        return "SRT Generation not supported for this provider yet."

    def translate_srt(self, srt_text, target_lang, provider, model):
        prompt = (
            f"Translate the following SRT subtitles to {target_lang}. "
            "Keep the numbering and time codes exactly as they are. "
            "Return ONLY the translated SRT content.\n\n"
            f"{srt_text}"
        )
        
        if provider == "Gemini":
            from google import genai
            client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
            response = client.models.generate_content(model=model, contents=prompt)
            return response.text.strip()
        
        elif provider == "OpenAI":
            from openai import OpenAI
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.choices[0].message.content.strip()
            
        elif provider == "Anthropic":
            import anthropic
            client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
            response = client.messages.create(
                model=model, max_tokens=4096,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text.strip()

        return srt_text

if __name__ == "__main__":
    app = SubtitleGeneratorApp()
    app.mainloop()