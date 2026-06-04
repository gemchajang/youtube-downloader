#!/usr/bin/env python3
import sys
import os
import argparse
import subprocess

# Standard ANSI colors for premium terminal styling
class Colors:
    CYAN = "\033[96m"
    PURPLE = "\033[95m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"
    END = "\033[0m"

# Safe import of yt-dlp
try:
    import yt_dlp
except ImportError:
    print(f"{Colors.RED}{Colors.BOLD}Error: yt-dlp package is not installed.{Colors.END}")
    print(f"Please install dependencies first by running:")
    print(f"  {Colors.CYAN}pip install -r requirements.txt{Colors.END}")
    sys.exit(1)

def print_banner():
    banner = f"""
{Colors.PURPLE}{Colors.BOLD}✦ NEXUS MEDIA DOWNLOADER CLI ✦{Colors.END}
{Colors.CYAN}Local high-speed media downloader (powered by yt-dlp){Colors.END}
--------------------------------------------------"""
    print(banner)

def check_ffmpeg():
    """Verify if FFmpeg is available on the system path."""
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except FileNotFoundError:
        return False

class YTLogger:
    """Custom logger to filter out spam debug messages and show clean progress logs."""
    def debug(self, msg):
        # Only print postprocessing/ffmpeg status messages
        if msg.startswith('[ExtractAudio]') or msg.startswith('[Merger]') or msg.startswith('[VideoConvertor]'):
            print(f"{Colors.CYAN}{msg}{Colors.END}")
        elif msg.startswith('[download] Destination:'):
            dest = msg.replace('[download] Destination:', '').strip()
            print(f"{Colors.YELLOW}Destination: {Colors.BOLD}{dest}{Colors.END}")

    def warning(self, msg):
        print(f"{Colors.YELLOW}⚠️ Warning: {msg}{Colors.END}")

    def error(self, msg):
        print(f"{Colors.RED}❌ Error: {msg}{Colors.END}")

def progress_hook(d):
    """Custom progress hook to display a beautiful and clean single-line status."""
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', '0%').strip()
        speed = d.get('_speed_str', 'N/A').strip()
        eta = d.get('_eta_str', 'N/A').strip()
        # Clean control characters
        percent_clean = percent.replace('\x1b[0;32m', '').replace('\x1b[0m', '')
        
        # Calculate downloaded and total size
        total = d.get('_total_bytes_str') or d.get('_total_bytes_estimate_str') or 'N/A'
        
        # Display progress info in a clean single-line status
        sys.stdout.write(f"\r{Colors.CYAN}⚡ Downloading: {Colors.BOLD}{percent_clean}{Colors.END} | Size: {Colors.BOLD}{total}{Colors.END} | Speed: {Colors.BOLD}{speed}{Colors.END} | ETA: {Colors.BOLD}{eta}{Colors.END}   ")
        sys.stdout.flush()
    elif d['status'] == 'finished':
        # Clear the line and print completion
        sys.stdout.write(f"\r{Colors.GREEN}✓ Download finished. Processing and merging tracks...{Colors.END}\n")
        sys.stdout.flush()

def download_media(url, is_audio, quality="max", audio_format="mp3", output_dir="."):
    """Executes the download process using yt-dlp API."""
    if not check_ffmpeg():
        print(f"{Colors.YELLOW}⚠️ FFmpeg is not detected in your PATH.{Colors.END}")
        print("High-quality video formats (1080p+) require merging and audio conversion requires transcoding.")
        print("Without FFmpeg, downloads may fall back to lower-quality combined video/audio tracks (usually 720p max) and audio extraction might fail.")
        print(f"You can install FFmpeg via Homebrew: {Colors.CYAN}brew install ffmpeg{Colors.END}\n")

    # Format quality parsing
    quality_heights = {
        "2160p": "2160",
        "1440p": "1440",
        "1080p": "1080",
        "720p": "720",
        "480p": "480",
        "360p": "360"
    }
    
    height = quality_heights.get(quality, None)
    
    # Configure yt-dlp options
    ydl_opts = {
        'logger': YTLogger(),
        'progress_hooks': [progress_hook],
        'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
        'restrictfilenames': True,  # Avoid OS compatibility issues with filenames
    }

    if is_audio:
        print(f"\n{Colors.PURPLE}Preparing Audio Download:{Colors.END}")
        print(f"  • Format: {Colors.BOLD}{audio_format.upper()}{Colors.END}")
        print(f"  • Destination: {Colors.BOLD}{os.path.abspath(output_dir)}{Colors.END}\n")
        
        ydl_opts.update({
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': audio_format,
                'preferredquality': '192',
            }]
        })
    else:
        # Construct quality format filter
        format_selector = 'bestvideo+bestaudio/best'
        if height:
            format_selector = f'bestvideo[height<={height}]+bestaudio/best'
            
        print(f"\n{Colors.PURPLE}Preparing Video Download:{Colors.END}")
        print(f"  • Requested Max Resolution: {Colors.BOLD}{quality}{Colors.END}")
        print(f"  • Destination: {Colors.BOLD}{os.path.abspath(output_dir)}{Colors.END}\n")
        
        ydl_opts.update({
            'format': format_selector,
            'merge_output_format': 'mp4',  # standard mp4 container output
        })

    # Run downloader
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 Success! Media downloaded successfully.{Colors.END}\n")
        return True
    except yt_dlp.utils.DownloadError as e:
        print(f"\n{Colors.RED}{Colors.BOLD}❌ Download Error occurred:{Colors.END}")
        print(f"{Colors.RED}{e}{Colors.END}\n")
        return False
    except Exception as e:
        print(f"\n{Colors.RED}{Colors.BOLD}❌ An unexpected error occurred:{Colors.END}")
        print(f"{Colors.RED}{e}{Colors.END}\n")
        return False

def run_interactive():
    print_banner()
    
    # 1. URL Input
    while True:
        url = input(f"\n{Colors.BOLD}Enter video/playlist URL:{Colors.END} ").strip()
        if url:
            break
        print(f"{Colors.RED}URL cannot be empty.{Colors.END}")
        
    # 2. Type Selection
    print(f"\n{Colors.BOLD}Select Download Type:{Colors.END}")
    print(f"  [1] Video (MP4)")
    print(f"  [2] Audio Only")
    
    while True:
        choice = input(f"Choice (1/2): ").strip()
        if choice in ['1', '2']:
            break
        print(f"{Colors.RED}Invalid choice. Please enter 1 or 2.{Colors.END}")
        
    is_audio = (choice == '2')
    
    # 3. Format/Quality Parameters
    quality = "max"
    audio_format = "mp3"
    
    if is_audio:
        print(f"\n{Colors.BOLD}Select Audio Format:{Colors.END}")
        print(f"  [1] MP3 (High Compatibility)")
        print(f"  [2] M4A (AAC)")
        print(f"  [3] WAV (Lossless)")
        print(f"  [4] Opus (Modern High Compression)")
        
        formats_map = {'1': 'mp3', '2': 'm4a', '3': 'wav', '4': 'opus'}
        while True:
            fmt_choice = input(f"Choice (1-4) [Default 1]: ").strip()
            if not fmt_choice:
                audio_format = 'mp3'
                break
            if fmt_choice in formats_map:
                audio_format = formats_map[fmt_choice]
                break
            print(f"{Colors.RED}Invalid format choice.{Colors.END}")
    else:
        print(f"\n{Colors.BOLD}Select Video Quality Target:{Colors.END}")
        print(f"  [1] Best Available (Default)")
        print(f"  [2] 1080p (Full HD)")
        print(f"  [3] 720p (HD)")
        print(f"  [4] 480p")
        
        quality_map = {'1': 'max', '2': '1080p', '3': '720p', '4': '480p'}
        while True:
            q_choice = input(f"Choice (1-4) [Default 1]: ").strip()
            if not q_choice:
                quality = 'max'
                break
            if q_choice in quality_map:
                quality = quality_map[q_choice]
                break
            print(f"{Colors.RED}Invalid quality choice.{Colors.END}")
            
    # 4. Trigger Download
    download_media(url, is_audio, quality=quality, audio_format=audio_format)

def main():
    parser = argparse.ArgumentParser(
        description="Nexus Media Downloader CLI. Download high-quality video and audio using yt-dlp.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Examples:
  Interactive Mode:
    python3 download.py
    
  Direct Video Download (Best Quality):
    python3 download.py "https://www.youtube.com/watch?v=..."
    
  Direct Video Download (Limit to 1080p):
    python3 download.py "https://www.youtube.com/watch?v=..." -q 1080p
    
  Direct Audio Extraction (MP3 format):
    python3 download.py "https://www.youtube.com/watch?v=..." -a -f mp3
"""
    )
    
    parser.add_argument("url", nargs="?", help="URL of the video to download. If omitted, runs in interactive mode.")
    parser.add_argument("-a", "--audio", action="store_true", help="Download audio only")
    parser.add_argument("-q", "--quality", choices=["max", "2160p", "1440p", "1080p", "720p", "480p", "360p"], default="max", help="Target resolution for video download (default: max)")
    parser.add_argument("-f", "--format", choices=["mp3", "m4a", "wav", "opus"], default="mp3", help="Target audio format if extracting audio (default: mp3)")
    parser.add_argument("-o", "--output", default=".", help="Directory to save downloads (default: current directory)")

    args = parser.parse_args()

    # If no URL is provided, run the interactive prompt setup
    if not args.url:
        run_interactive()
    else:
        print_banner()
        download_media(
            url=args.url,
            is_audio=args.audio,
            quality=args.quality,
            audio_format=args.format,
            output_dir=args.output
        )

if __name__ == "__main__":
    main()
