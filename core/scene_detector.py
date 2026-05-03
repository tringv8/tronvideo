import os
import tempfile
import threading
from .ffmpeg_handler import FFmpegHandler
from .histogram_detector import HistogramDetector
from .audio_detector import AudioDetector
from .boundary_merger import BoundaryMerger

class SceneDetector:
    def __init__(self, color_sens=0.6, audio_sens=0.4, sync_window=15, min_scene_duration=1.5, use_gpu=False):
        self.color_sens = color_sens
        self.audio_sens = audio_sens
        self.sync_window = sync_window
        self.min_scene_duration = min_scene_duration
        self.use_gpu = use_gpu

    def process_video(self, video_path, pool_dir, progress_callback=None):
        if progress_callback:
            progress_callback(5)
            
        duration = FFmpegHandler.get_duration(video_path)
        fps = FFmpegHandler.get_fps(video_path)
        if duration <= 0:
            return []
            
        color_bounds = []
        audio_bounds = []
        
        # We need a temp file for audio
        temp_dir = tempfile.mkdtemp()
        temp_audio = os.path.join(temp_dir, "temp.wav")
        
        def run_color():
            nonlocal color_bounds
            hd = HistogramDetector(self.color_sens, self.use_gpu)
            color_bounds = hd.detect(video_path)
            
        def run_audio():
            nonlocal audio_bounds
            if FFmpegHandler.extract_audio(video_path, temp_audio):
                ad = AudioDetector(self.audio_sens)
                audio_bounds = ad.detect(temp_audio, fps)

        t1 = threading.Thread(target=run_color)
        t2 = threading.Thread(target=run_audio)
        
        t1.start()
        t2.start()
        
        if progress_callback:
            progress_callback(20)
            
        t1.join()
        t2.join()
        
        if progress_callback:
            progress_callback(60)
            
        if os.path.exists(temp_audio):
            os.remove(temp_audio)
        os.rmdir(temp_dir)
            
        merged_frames = BoundaryMerger.merge(color_bounds, audio_bounds, fps, self.sync_window)
        
        # Convert frames to timestamps
        timestamps = [f / fps for f in merged_frames]
        
        # Create intervals
        intervals = []
        start_time = 0.0
        for ts in timestamps:
            if ts - start_time >= self.min_scene_duration:
                intervals.append((start_time, ts))
                start_time = ts
        
        if duration - start_time >= self.min_scene_duration:
            intervals.append((start_time, duration))
            
        # Extract clips
        base_name = os.path.splitext(os.path.basename(video_path))[0]
        clips = []
        
        total_clips = len(intervals)
        for i, (start_t, end_t) in enumerate(intervals):
            out_name = f"{base_name}_scene_{i:03d}.mp4"
            out_path = os.path.join(pool_dir, out_name)
            
            FFmpegHandler.extract_scene(video_path, start_t, end_t, out_path, self.use_gpu)
            clips.append(out_path)
            
            if progress_callback:
                progress = 60 + int(40 * ((i + 1) / total_clips))
                progress_callback(progress)
                
        if progress_callback:
            progress_callback(100)
            
        return clips
