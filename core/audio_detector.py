import librosa
import numpy as np

class AudioDetector:
    def __init__(self, threshold=0.4, min_silence_duration=0.5):
        self.threshold = threshold
        self.min_silence_duration = min_silence_duration

    def detect(self, audio_path, fps=30.0):
        """
        Returns list of (frame_idx, strength) corresponding to audio boundaries.
        """
        boundaries = []
        try:
            y, sr = librosa.load(audio_path, sr=None)
            
            # Compute RMS energy
            hop_length = int(sr / fps) # Align roughly with frames
            rms = librosa.feature.rms(y=y, hop_length=hop_length)[0]
            
            # Detect sudden energy drops
            # Diff between current and previous RMS
            rms_diff = np.diff(rms)
            
            # Normalized
            if np.max(np.abs(rms_diff)) > 0:
                rms_diff = rms_diff / np.max(np.abs(rms_diff))
                
            # Negative diff means energy drop
            drop_indices = np.where(rms_diff < -self.threshold)[0]
            
            for idx in drop_indices:
                boundaries.append((int(idx), abs(rms_diff[idx])))
                
            # Detect silence
            # Find continuous regions of very low RMS
            silence_thresh = 0.01 * np.max(rms)
            is_silent = rms < silence_thresh
            
            # Find lengths of silent regions
            silent_runs = []
            current_run = 0
            for i, silent in enumerate(is_silent):
                if silent:
                    current_run += 1
                else:
                    if current_run > 0:
                        duration = current_run / fps
                        if duration >= self.min_silence_duration:
                            boundaries.append((i, 1.0)) # Strong boundary at end of silence
                        current_run = 0
            if current_run > 0:
                duration = current_run / fps
                if duration >= self.min_silence_duration:
                    boundaries.append((len(is_silent)-1, 1.0))
                    
        except Exception as e:
            print(f"Error in AudioDetector: {e}")
            
        return boundaries
