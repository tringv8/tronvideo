from PyQt6.QtWidgets import QWidget, QVBoxLayout, QProgressBar, QLabel, QHBoxLayout
from PyQt6.QtCore import Qt

class ProgressPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.bars = {}
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout()
        self.layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.setLayout(self.layout)

    def add_video(self, video_path):
        if video_path in self.bars:
            return
            
        row = QWidget()
        row_layout = QHBoxLayout()
        row_layout.setContentsMargins(0, 0, 0, 0)
        
        import os
        name = os.path.basename(video_path)
        lbl = QLabel(name)
        lbl.setMinimumWidth(150)
        
        pb = QProgressBar()
        pb.setRange(0, 100)
        pb.setValue(0)
        
        row_layout.addWidget(lbl)
        row_layout.addWidget(pb)
        row.setLayout(row_layout)
        
        self.layout.addWidget(row)
        self.bars[video_path] = pb

    def update_progress(self, video_path, value):
        if video_path in self.bars:
            self.bars[video_path].setValue(value)

    def clear(self):
        for i in reversed(range(self.layout.count())): 
            widget = self.layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        self.bars.clear()
