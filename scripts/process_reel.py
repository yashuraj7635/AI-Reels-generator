import os
import json
import subprocess
import requests
from datetime import datetime

# Configuration
OLLAMA_URL = os.getenv("OLLAMA_HOST", "http://localhost:11434") + "/api/generate"
MODEL_NAME = os.getenv("OLLAMA_MODEL", "qwen3:4b")
MEDIA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "shared_media")
os.makedirs(MEDIA_DIR, exist_ok=True)

def generate_script(topic="mind-blowing space fact"):
    """Ollama se short reel text generate karta hai."""
    prompt = (
        f"Write a short, punchy 2-sentence viral Instagram Reel hook and fact about: {topic}. "
        "Keep it under 25 words. Do not use hashtags or emojis. Return only the plain text."
    )
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        response.raise_for_status()
        text = response.json().get("response", "").strip()
        return text.replace('"', '').replace("'", "")
    except Exception as e:
        print(f"Ollama Error: {e}")
        return "Did you know a day on Venus is longer than a year on Venus?"

def create_reel_video(text, output_path):
    """FFmpeg se 1080x1920 vertical video banata hai."""
    safe_text = text.replace(":", "\\:").replace("'", "")
    
    words = safe_text.split()
    lines, current_line = [], []
    for word in words:
        if len(" ".join(current_line + [word])) <= 26:
            current_line.append(word)
        else:
            lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    formatted_text = "\n".join(lines)

    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "color=c=#111827:s=1080x1920:d=5:r=30",
        "-vf", (
            f"drawtext=text='{formatted_text}':"
            "fontcolor=white:fontsize=54:line_spacing=18:"
            "x=(w-text_w)/2:y=(h-text_h)/2"
        ),
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        output_path
    ]
    subprocess.run(cmd, check=True)
    print(f"Reel successfully generated at: {output_path}")

if __name__ == "__main__":
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(MEDIA_DIR, f"reel_{timestamp}.mp4")
    
    print("Generating script via Ollama...")
    script_text = generate_script("amazing psychology fact")
    print(f"Script: {script_text}")
    
    print("Rendering video via FFmpeg...")
    create_reel_video(script_text, output_file)
    
    print(json.dumps({"status": "success", "video_path": output_file, "caption": script_text}))
