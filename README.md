# 🎬 Smart Subtitle Generator Pro

An AI-powered tool to automatically generate and translate video subtitles in `.srt` format.

## 🌟 Features

- **Automatic Transcription**: Uses AI to detect and transcribe speech with high accuracy.
- **Multimodal Gemini Integration**: Supports direct SRT generation from audio/video files using the latest Gemini models.
- **Whisper Support**: Fallback to OpenAI Whisper for robust transcription.
- **Subtitle Translation**: Translate your subtitles into:
  - Polish 🇵🇱
  - English 🇬🇧
  - French 🇫🇷
  - German 🇩🇪
  - Russian 🇷🇺
  - Chinese 🇨🇳
  - Swahili 🇰🇪
- **Modern GUI**: Sleek "AI BlackBox" Dark Mode interface.
- **API Management**: Easily configure your API keys for Gemini, OpenAI, Anthropic, and OpenRouter directly in the app.

## 🛠️ Prerequisites

- Python 3.10+
- **FFmpeg** — required for audio extraction.

### Installing FFmpeg

**Windows:**
1. Download from [ffmpeg.org/download.html](https://ffmpeg.org/download.html)
2. Extract to `C:\ffmpeg\bin\`
3. Add `C:\ffmpeg\bin` to your system `PATH`

## 🚀 Installation & Setup

1. **Navigate to the project folder:**
   ```bash
   cd 07_Subtitle_Generator
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## 🎮 How to Use

1. Run the application:
   ```bash
   python subtitles.py
   ```
2. **Configure API Keys**: Enter your keys in the "API CONFIGURATION" section and click "SAVE KEYS".
3. **Select Provider**: Choose Gemini (or others) and pick a model.
4. **Choose Language**: Select the target language for translation (or "Original" for transcription only).
5. **Load Media**: Select your video or audio file.
6. **Process**: Click "GENERATE SUBTITLES".

The output will be saved in the `output/` folder.

---
*Brought to you by [aiBlackBox](https://aiblackbox.co.uk/).*