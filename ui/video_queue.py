from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QListWidget, QListWidgetItem, QPushButton, QHBoxLayout, QFileDialog
from PyQt6.QtCore import Qt, pyqtSignal

class VideoQueue(QWidget):
    videos_dropped = pyqtSignal(list)
    video_removed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)
        self.videos = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Header
        header_layout = QHBoxLayout()
        self.label = QLabel("Drop videos here or click to browse")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet("border: 2px dashed #aaa; padding: 20px; font-size: 14px;")
        
        self.browse_btn = QPushButton("Browse")
        self.browse_btn.clicked.connect(self.browse_videos)
        
        header_layout.addWidget(self.label)
        header_layout.addWidget(self.browse_btn)
        
        layout.addLayout(header_layout)
        
        # List
        self.list_widget = QListWidget()
        layout.addWidget(self.list_widget)
        
        self.setLayout(layout)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        video_files = [f for f in files if f.lower().endswith(('.mp4', '.avi', '.mov', '.mkv'))]
        if video_files:
            self.add_videos(video_files)
            
    def browse_videos(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Select Videos", "", "Video Files (*.mp4 *.avi *.mov *.mkv)")
        if files:
            self.add_videos(files)
            
    def add_videos(self, files):
        for f in files:
            if f not in self.videos:
                self.videos.append(f)
                item = QListWidgetItem(f)
                self.list_widget.addItem(item)
        self.videos_dropped.emit(self.videos)

    def get_videos(self):
        return self.videos
