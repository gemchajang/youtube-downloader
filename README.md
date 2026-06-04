# Nexus Downloader CLI

A lightweight, local, and high-speed CLI tool to download video and audio from YouTube and hundreds of other media sites. Powered by `yt-dlp` and `ffmpeg`.

---

## Features
- **Zero Third-Party API Dependence**: Runs entirely locally on your machine.
- **Interactive Mode**: Simply run `./download.py` without arguments, and the tool will prompt you step-by-step for URLs, file types (video vs. audio), and quality options.
- **Direct Mode**: Provide a URL and command-line arguments to download instantly without prompts.
- **Automatic Merging**: Automatically retrieves the best video and audio streams and merges them into a clean `.mp4` using your system's `ffmpeg` (no watermarks or resolution restrictions).
- **High-Quality Audio Extraction**: Extracts audio tracks to MP3, M4A, WAV, or Opus.
- **Clean Console UI**: Beautifully colored status banners and single-line download progress indicators.

---

## Requirements
1. **Python 3.7+** (Installed!)
2. **FFmpeg** (Installed! Used to merge video & audio streams and convert files).

---

## Setup & Installation

Follow these steps to set up the project locally:

1. **Create a virtual environment (Recommended)**:
   ```bash
   python3 -m venv .venv
   ```

2. **Activate the virtual environment**:
   ```bash
   source .venv/bin/activate
   ```

3. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## Usage

### 1. Interactive Mode (Easiest)
Run the script without arguments. It will guide you through the process:
```bash
python3 download.py
# Or if you made the file executable:
./download.py
```

### 2. Direct Mode
Provide the URL directly with options to skip the prompts.

- **Download Best Quality Video**:
  ```bash
  python3 download.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
  ```

- **Download and extract Audio Only (MP3)**:
  ```bash
  python3 download.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -a
  ```

- **Limit Video Resolution (e.g. 1080p)**:
  ```bash
  python3 download.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -q 1080p
  ```

- **Download Audio in specific format (e.g. WAV)**:
  ```bash
  python3 download.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -a -f wav
  ```

- **Save to a custom directory**:
  ```bash
  python3 download.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -o ~/Downloads
  ```

---

## Keep yt-dlp Updated

YouTube frequently updates its system, which can sometimes break video downloaders. If you encounter download errors, simply update `yt-dlp` to the latest version in your virtual environment:

```bash
pip install --upgrade yt-dlp
```
