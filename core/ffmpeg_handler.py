import subprocess
import os
import logging

class FFmpegHandler:
    @staticmethod
    def extract_audio(video_path, output_audio_path):
        """Extract audio as wav."""
        cmd = [
            "ffmpeg", "-y", "-i", video_path, 
            "-vn", "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2",
            output_audio_path
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return os.path.exists(output_audio_path)

    @staticmethod
    def extract_scene(video_path, start_time, end_time, output_path, use_gpu=False):
        """Extract a segment from start_time to end_time."""
        cmd = ["ffmpeg", "-y"]
        if use_gpu:
            cmd.extend(["-hwaccel", "cuda"])
            
        cmd.extend(["-i", video_path, "-ss", str(start_time), "-to", str(end_time)])
        
        if use_gpu:
            cmd.extend(["-c:v", "h264_nvenc", "-preset", "p6", "-tune", "hq", "-c:a", "copy"])
        else:
            cmd.extend(["-c:v", "libx264", "-preset", "fast", "-c:a", "copy"])
            
        cmd.append(output_path)
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return os.path.exists(output_path)

    @staticmethod
    def concat_videos(video_list, output_path, list_file_path="concat_list.txt"):
        """Concatenate a list of videos."""
        with open(list_file_path, "w", encoding="utf-8") as f:
            for vid in video_list:
                f.write(f"file '{os.path.abspath(vid).replace(os.sep, '/')}'\n")
        
        cmd = [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", 
            "-i", list_file_path, "-c", "copy", output_path
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(list_file_path):
            os.remove(list_file_path)
        return os.path.exists(output_path)

    @staticmethod
    def get_duration(video_path):
        """Get video duration in seconds."""
        cmd = [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration", "-of",
            "default=noprint_wrappers=1:nokey=1", video_path
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            return float(result.stdout.strip())
        except ValueError:
            return 0.0

    @staticmethod
    def get_fps(video_path):
        cmd = [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=r_frame_rate", "-of",
            "default=noprint_wrappers=1:nokey=1", video_path
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            num, den = result.stdout.strip().split('/')
            return float(num) / float(den)
        except (ValueError, ZeroDivisionError):
            return 30.0
