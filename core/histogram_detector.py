import cv2
import numpy as np

class HistogramDetector:
    def __init__(self, threshold=0.6, use_gpu=False):
        self.threshold = threshold
        self.use_gpu = use_gpu

    def detect(self, video_path):
        """
        Returns list of (frame_idx, correlation) where a color boundary is detected.
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return []

        boundaries = []
        prev_hist = None
        frame_idx = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            # Resize for speed
            small_frame = cv2.resize(frame, (320, 240))
            hsv = cv2.cvtColor(small_frame, cv2.COLOR_BGR2HSV)
            
            # Compute histogram
            # 50 bins for H, 60 bins for S
            hist = cv2.calcHist([hsv], [0, 1], None, [50, 60], [0, 180, 0, 256])
            cv2.normalize(hist, hist, 0, 1, cv2.NORM_MINMAX)

            if prev_hist is not None:
                # Compare
                correlation = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL)
                if correlation < self.threshold:
                    boundaries.append((frame_idx, correlation))
                    
            prev_hist = hist
            frame_idx += 1

        cap.release()
        return boundaries
