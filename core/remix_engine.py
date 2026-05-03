import os
import random
from .ffmpeg_handler import FFmpegHandler

class RemixEngine:
    def __init__(self, pool_dir, output_dir, num_videos=5, target_duration=60):
        self.pool_dir = pool_dir
        self.output_dir = output_dir
        self.num_videos = num_videos
        self.target_duration = target_duration

    def remix(self, progress_callback=None):
        if not os.path.exists(self.pool_dir):
            return []
            
        pool_clips = [os.path.join(self.pool_dir, f) for f in os.listdir(self.pool_dir) if f.endswith(".mp4")]
        if not pool_clips:
            return []
            
        # Pre-calculate durations
        clip_durations = {}
        for c in pool_clips:
            clip_durations[c] = FFmpegHandler.get_duration(c)
            
        pool_clips = [c for c in pool_clips if clip_durations[c] > 0]
        
        output_files = []
        
        for i in range(self.num_videos):
            if progress_callback:
                progress_callback(int(100 * (i / self.num_videos)))
                
            shuffled = list(pool_clips)
            random.shuffle(shuffled)
            
            selected_clips = []
            current_duration = 0.0
            last_clip = None
            
            while current_duration < self.target_duration:
                # Need to add a clip
                # Find the first clip in shuffled that is not last_clip
                chosen = None
                for c in shuffled:
                    if c != last_clip:
                        chosen = c
                        break
                
                if chosen is None:
                    # Only happens if pool has 1 clip and we need more, or pool exhausted
                    if len(pool_clips) <= 1:
                        # Can't satisfy rule, just break or duplicate
                        if len(shuffled) > 0:
                            chosen = shuffled[0]
                        else:
                            break
                    else:
                        # Reshuffle
                        shuffled = list(pool_clips)
                        random.shuffle(shuffled)
                        continue
                
                selected_clips.append(chosen)
                current_duration += clip_durations[chosen]
                last_clip = chosen
                shuffled.remove(chosen)
                
                if not shuffled:
                    shuffled = list(pool_clips)
                    random.shuffle(shuffled)
                    
            if not selected_clips:
                continue
                
            overshoot = current_duration - self.target_duration
            if overshoot > 0 and len(selected_clips) > 0:
                last_c = selected_clips[-1]
                last_c_dur = clip_durations[last_c]
                trimmed_dur = last_c_dur - overshoot
                
                if trimmed_dur > 1.0:
                    # Create a trimmed temp clip
                    trimmed_path = os.path.join(self.output_dir, f"temp_trim_{i}.mp4")
                    FFmpegHandler.extract_scene(last_c, 0, trimmed_dur, trimmed_path, False)
                    selected_clips[-1] = trimmed_path
                else:
                    selected_clips.pop()
                    
            out_name = f"output_{i+1:03d}.mp4"
            out_path = os.path.join(self.output_dir, out_name)
            list_file = os.path.join(self.output_dir, f"list_{i}.txt")
            
            FFmpegHandler.concat_videos(selected_clips, out_path, list_file)
            
            # Clean up temp trim if exists
            temp_trim = os.path.join(self.output_dir, f"temp_trim_{i}.mp4")
            if os.path.exists(temp_trim):
                os.remove(temp_trim)
                
            output_files.append(out_path)
            
        if progress_callback:
            progress_callback(100)
            
        return output_files
