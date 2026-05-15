import yt_dlp
import os
import re
from config import DOWNLOAD_FOLDER

def sanitize_filename(title):
    return re.sub(r'[\\/*?:"<>|]', "", title)[:100]

def get_format_by_quality(quality):
    mapping = {
        'low': 'worst[height<=360][ext=mp4]',
        'medium': 'best[height<=720][ext=mp4]',
        'high': 'best[height<=1080][ext=mp4]',
        'ultra': 'bestvideo[height<=2160][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]'
    }
    return mapping.get(quality, 'best[height<=1080][ext=mp4]')

def download_video(url, quality, progress_hook=None):
    if not url or not url.strip():
        raise Exception("URL cannot be empty")
    output_template = os.path.join(DOWNLOAD_FOLDER, '%(title)s_%(id)s.%(ext)s')
    def safe_hook(d):
        if progress_hook and d and isinstance(d, dict):
            try:
                progress_hook(d)
            except Exception:
                pass
    ydl_opts = {
        'format': get_format_by_quality(quality),
        'outtmpl': output_template,
        'quiet': True,
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'referer': 'https://www.youtube.com/',
        'no_warnings': True,
        'ignoreerrors': True,
        'merge_output_format': 'mp4',
        'progress_hooks': [safe_hook] if progress_hook else [],
        'extract_flat': False,
        'no_playlist': True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if info is None:
                raise Exception("Could not extract video info")
            filepath = ydl.prepare_filename(info)
            if not os.path.exists(filepath):
                base = os.path.splitext(filepath)[0]
                for f in os.listdir(DOWNLOAD_FOLDER):
                    if f.startswith(os.path.basename(base)):
                        filepath = os.path.join(DOWNLOAD_FOLDER, f)
                        break
                else:
                    raise Exception("Downloaded file not found")
            title = info.get('title', 'unknown')
            return filepath, title
    except Exception as e:
        raise Exception(f"Download error: {str(e)}")
