import subprocess
import re
from typing import Tuple


# NVENC preset/quality mappings
SPEED_PRESETS = {'slow': 'p6', 'normal': 'p4', 'fast': 'p2'}
QUALITY_PRESETS = {'ultra': '18', 'high': '24', 'normal': '26', 'low': '28'}


def parse_ffmpeg_progress(line: str) -> str:
    """Only extract useful fields from ffmpeg progress line"""
    parts = []
    for field in ['time=', 'elapsed=', 'speed=']:
        match = re.search(rf'{field}(\S+)', line)
        if match:
            parts.append(f"{field}{match.group(1)}")

    # \033[K clears from cursor to end of line to prevent leftover chars
    return (' '.join(parts) + '\033[K') if parts else line.strip()


def run_ffmpeg_with_progress(
    cmd: list[str],
    progress_prefix: str = "",
    cwd: str | None = None
) -> tuple[int, str]:
    """Run an FFmpeg subprocess with real time progress display"""
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=cwd)
    stderr_lines = []
    for line in process.stderr:
        stderr_lines.append(line)
        if 'frame=' in line:
            print(f"\r{progress_prefix}{parse_ffmpeg_progress(line)}", end='', flush=True)
    process.wait()
    print()
    return process.returncode, "".join(stderr_lines)


def get_video_info(video_path: str) -> Tuple[int, int, float, float]:
    """
    Get video dimensions, framerate, and duration
    Returns: width, height, fps, duration_seconds
    """
    cmd = [
        'ffprobe', '-v', 'error',
        '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height,r_frame_rate:format=duration',
        '-of', 'csv=p=0',
        video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"❌ ffprobe failed: {result.stderr}")
    
    lines = result.stdout.strip().split('\n')
    w, h, fps_str = lines[0].split(',')
    duration = float(lines[1]) if len(lines) > 1 else 0
    
    # parse fps fraction (60/1)
    if '/' in fps_str:
        num, den = fps_str.split('/')
        fps = float(num) / float(den)
    else:
        fps = float(fps_str)
    
    return int(w), int(h), fps, duration


def get_video_codec(video_path: str) -> str:
    """Return the codec name of the first video stream (av1, hevc, h264)"""
    cmd = [
        'ffprobe', '-v', 'error',
        '-select_streams', 'v:0',
        '-show_entries', 'stream=codec_name',
        '-of', 'csv=p=0',
        video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return ''
    return result.stdout.strip()


_av1_encode_supported: bool | None = None

def supports_av1_encode() -> bool:
    """Check if the GPU supports AV1 encoding"""
    global _av1_encode_supported
    if _av1_encode_supported is not None:
        return _av1_encode_supported

    cmd = [
        'ffmpeg', '-y', '-hide_banner', '-loglevel', 'error',
        '-f', 'lavfi', '-i', 'nullsrc=s=256x256:d=0.04:r=25',
        '-c:v', 'av1_nvenc', '-frames:v', '1',
        '-f', 'null', '-'
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    _av1_encode_supported = result.returncode == 0
    return _av1_encode_supported


def get_output_encoder(video_path: str) -> str:
    """Return 'av1_nvenc' if input is AV1 and GPU supports it, otherwise 'hevc_nvenc'"""
    if get_video_codec(video_path) == 'av1' and supports_av1_encode():
        return 'av1_nvenc'
    return 'hevc_nvenc'