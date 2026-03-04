#!/usr/bin/env python3
"""
Compress video files over 25 MB so the repo stays under GitHub's limits and is deployable to Digital Ocean.
Requires ffmpeg on PATH. Run from project root: python scripts/compress_videos.py
"""
import os
import subprocess
import sys

MAX_SIZE_MB = 25
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDE_DIRS = {".git", "node_modules", "__pycache__", "venv", ".venv", "env"}


def get_large_videos(root, max_bytes):
    """Yield (path, size_mb) for video files over max_bytes."""
    max_bytes = max_bytes * 1024 * 1024
    for dirpath, _dirnames, filenames in os.walk(root):
        if any(ex in os.path.normpath(dirpath).split(os.sep) for ex in EXCLUDE_DIRS):
            continue
        for name in filenames:
            if name.lower().endswith((".mp4", ".mov", ".webm", ".mkv")):
                path = os.path.join(dirpath, name)
                try:
                    size = os.path.getsize(path)
                    if size > max_bytes:
                        yield path, round(size / (1024 * 1024), 2)
                except OSError:
                    pass


def check_ffmpeg():
    try:
        subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            check=True,
            timeout=5,
        )
        return True
    except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return False


def compress_mp4(path, target_mb=MAX_SIZE_MB):
    """Overwrite path with a compressed version under target_mb. Returns True on success."""
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        return False
    size_mb = os.path.getsize(path) / (1024 * 1024)
    if size_mb <= target_mb:
        print(f"  Already under {target_mb} MB: {path}")
        return True
    # Target bitrate to land under target_mb (rough: 1 min video ~ 1 MB at low bitrate; use 80% of target)
    target_bytes = (target_mb * 0.85) * 1024 * 1024
    # Get duration with ffprobe to estimate bitrate
    try:
        out = subprocess.run(
            [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", path,
            ],
            capture_output=True,
            text=True,
            timeout=10,
        )
        duration_sec = float(out.stdout.strip()) if out.stdout and out.returncode == 0 else 60.0
    except Exception:
        duration_sec = 60.0
    # For very large files, scale to 720p to reduce size
    vf = "scale=trunc(iw/2)*2:trunc(ih/2)*2"
    if size_mb > 100:
        vf = "scale=-2:720"
    # Target bitrate in kbps (video); audio ~128k
    target_kbps = max(300, int((target_bytes * 8 / 1000) / max(1, duration_sec)) - 128)
    out_path = path + ".compressed.mp4"
    cmd = [
        "ffmpeg", "-y", "-i", path,
        "-c:v", "libx264", "-b:v", f"{target_kbps}k", "-maxrate", f"{int(target_kbps * 1.2)}k",
        "-bufsize", f"{target_kbps * 2}k",
        "-vf", vf,
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        out_path,
    ]
    print(f"  Compressing to ~{target_mb} MB: {path}")
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=600)
        os.replace(out_path, path)
        new_mb = os.path.getsize(path) / (1024 * 1024)
        print(f"  Done: {path} -> {new_mb:.1f} MB")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  ffmpeg failed: {e.stderr.decode() if e.stderr else e}")
        if os.path.isfile(out_path):
            try:
                os.remove(out_path)
            except OSError:
                pass
        return False
    except Exception as e:
        print(f"  Error: {e}")
        if os.path.isfile(out_path):
            try:
                os.remove(out_path)
            except OSError:
                pass
        return False


def main():
    os.chdir(PROJECT_ROOT)
    large = list(get_large_videos(PROJECT_ROOT, MAX_SIZE_MB))
    if not large:
        print("No video files over {} MB found.".format(MAX_SIZE_MB))
        return 0
    print("Videos over {} MB (will compress with ffmpeg):".format(MAX_SIZE_MB))
    for path, size_mb in large:
        print("  {} ({:.1f} MB)".format(path, size_mb))
    if not check_ffmpeg():
        print("\nffmpeg is not installed or not on PATH. Install it to compress:")
        print("  Windows: choco install ffmpeg  OR  https://ffmpeg.org/download.html")
        print("  Mac: brew install ffmpeg")
        print("  Linux: apt install ffmpeg / dnf install ffmpeg")
        print("\nAlternatively, compress these files manually and replace them, or add them to .gitignore.")
        return 1
    print("")
    ok = True
    for path, _ in large:
        if not compress_mp4(path):
            ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
