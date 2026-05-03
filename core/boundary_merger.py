class BoundaryMerger:
    @staticmethod
    def merge(color_boundaries, audio_boundaries, fps, sync_window_frames=15):
        """
        Combine results from Color and Audio analysis.
        color_boundaries: list of (frame_idx, correlation)
        audio_boundaries: list of (frame_idx, strength)
        Returns: list of confirmed boundary frame indices (sorted)
        """
        confirmed = []
        
        # Sort both lists by frame_idx
        cb_sorted = sorted(color_boundaries, key=lambda x: x[0])
        ab_sorted = sorted(audio_boundaries, key=lambda x: x[0])
        
        # Rule 1: overlap
        for c_frame, c_corr in cb_sorted:
            matched = False
            for a_frame, a_str in ab_sorted:
                if abs(c_frame - a_frame) <= sync_window_frames:
                    confirmed.append(c_frame)
                    matched = True
                    break
            
            # Rule 2: strong color boundary (correlation < 0.3)
            if not matched and c_corr < 0.3:
                confirmed.append(c_frame)
                
        # Rule 3: strong audio boundary (strength == 1.0 -> silence gap)
        for a_frame, a_str in ab_sorted:
            if a_str == 1.0:
                # Add if not already added within sync_window
                is_close = any(abs(c - a_frame) <= sync_window_frames for c in confirmed)
                if not is_close:
                    confirmed.append(a_frame)
                    
        return sorted(list(set(confirmed)))
