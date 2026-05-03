import os
import concurrent.futures
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QFileDialog, QMessageBox, QLineEdit)
from PyQt6.QtCore import Qt, QThread, pyqtSignal

from core.scene_detector import SceneDetector
from core.remix_engine import RemixEngine
from utils.gpu_check import is_cuda_available
from .video_queue import VideoQueue
from .settings_panel import SettingsPanel
from .progress_panel import ProgressPanel

class WorkerThread(QThread):
    progress = pyqtSignal(str, int)
    finished = pyqtSignal(str, list)
    error = pyqtSignal(str, str)

    def __init__(self, detector, video_path, pool_dir):
        super().__init__()
        self.detector = detector
        self.video_path = video_path
        self.pool_dir = pool_dir

    def run(self):
        try:
            clips = self.detector.process_video(
                self.video_path, 
                self.pool_dir, 
                lambda p: self.progress.emit(self.video_path, p)
            )
            self.finished.emit(self.video_path, clips)
        except Exception as e:
            self.error.emit(self.video_path, str(e))

class RemixThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(list)
    error = pyqtSignal(str)

    def __init__(self, engine):
        super().__init__()
        self.engine = engine

    def run(self):
        try:
            files = self.engine.remix(lambda p: self.progress.emit(p))
            self.finished.emit(files)
        except Exception as e:
            self.error.emit(str(e))

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Scene Detector")
        self.setMinimumSize(800, 600)
        
        self.pool_dir = os.path.join(os.getcwd(), "pool")
        self.output_dir = os.path.join(os.getcwd(), "output")
        
        os.makedirs(self.pool_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.init_ui()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout()
        
        # Queue
        self.queue = VideoQueue()
        layout.addWidget(self.queue)
        
        # Directories
        dir_layout = QHBoxLayout()
        
        self.pool_input = QLineEdit(self.pool_dir)
        pool_btn = QPushButton("Browse Pool")
        pool_btn.clicked.connect(self.browse_pool)
        
        self.output_input = QLineEdit(self.output_dir)
        output_btn = QPushButton("Browse Output")
        output_btn.clicked.connect(self.browse_output)
        
        dir_layout.addWidget(QLabel("Pool Folder:"))
        dir_layout.addWidget(self.pool_input)
        dir_layout.addWidget(pool_btn)
        
        dir_layout.addWidget(QLabel("Output Folder:"))
        dir_layout.addWidget(self.output_input)
        dir_layout.addWidget(output_btn)
        
        layout.addLayout(dir_layout)
        
        # Settings
        self.settings = SettingsPanel()
        layout.addWidget(self.settings)
        
        # GPU Status
        cuda_ok = is_cuda_available()
        gpu_status = f"GPU: CUDA {'Available ✅' if cuda_ok else 'Not Found ❌ (Using CPU)'}"
        self.gpu_label = QLabel(gpu_status)
        self.gpu_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.gpu_label)
        
        # Progress
        self.progress_panel = ProgressPanel()
        layout.addWidget(self.progress_panel)
        
        # Action Buttons
        btn_layout = QHBoxLayout()
        self.btn_stage1 = QPushButton("▶ STAGE 1: DETECT SCENES")
        self.btn_stage1.setStyleSheet("background-color: #2b5c8f; color: white; padding: 10px; font-weight: bold;")
        self.btn_stage1.clicked.connect(self.run_stage1)
        
        self.btn_stage2 = QPushButton("▶ STAGE 2: REMIX")
        self.btn_stage2.setStyleSheet("background-color: #2b8f44; color: white; padding: 10px; font-weight: bold;")
        self.btn_stage2.clicked.connect(self.run_stage2)
        
        btn_layout.addWidget(self.btn_stage1)
        btn_layout.addWidget(self.btn_stage2)
        layout.addLayout(btn_layout)
        
        central.setLayout(layout)

    def browse_pool(self):
        d = QFileDialog.getExistingDirectory(self, "Select Pool Directory")
        if d:
            self.pool_input.setText(d)
            self.pool_dir = d

    def browse_output(self):
        d = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if d:
            self.output_input.setText(d)
            self.output_dir = d

    def run_stage1(self):
        videos = self.queue.get_videos()
        if not videos:
            QMessageBox.warning(self, "Error", "No videos added!")
            return
            
        s1 = self.settings.get_stage1_settings()
        
        self.btn_stage1.setEnabled(False)
        self.btn_stage2.setEnabled(False)
        self.progress_panel.clear()
        
        for v in videos:
            self.progress_panel.add_video(v)
            
        self.active_workers = 0
        self.detector = SceneDetector(
            color_sens=s1["color_sens"],
            audio_sens=s1["audio_sens"],
            min_scene_duration=s1["min_duration"],
            use_gpu=is_cuda_available()
        )
        
        self.workers = []
        
        for v in videos:
            worker = WorkerThread(self.detector, v, self.pool_dir)
            worker.progress.connect(self.progress_panel.update_progress)
            worker.finished.connect(self.worker_done)
            worker.error.connect(self.worker_error)
            self.workers.append(worker)
            
        self.worker_queue = list(self.workers)
        self.running_workers = []
        self.max_workers = s1["workers"]
        self.start_next_workers()

    def start_next_workers(self):
        while len(self.running_workers) < self.max_workers and self.worker_queue:
            w = self.worker_queue.pop(0)
            self.running_workers.append(w)
            w.start()
            
        if not self.running_workers and not self.worker_queue:
            QMessageBox.information(self, "Done", "Stage 1 Complete!")
            self.btn_stage1.setEnabled(True)
            self.btn_stage2.setEnabled(True)

    def worker_done(self, video_path, clips):
        for w in self.running_workers:
            if w.video_path == video_path:
                self.running_workers.remove(w)
                break
        self.start_next_workers()

    def worker_error(self, video_path, err):
        QMessageBox.critical(self, "Error", f"Error processing {video_path}:\n{err}")
        self.worker_done(video_path, [])

    def run_stage2(self):
        s2 = self.settings.get_stage2_settings()
        
        self.btn_stage1.setEnabled(False)
        self.btn_stage2.setEnabled(False)
        self.progress_panel.clear()
        self.progress_panel.add_video("Remixing...")
        
        engine = RemixEngine(
            self.pool_dir, 
            self.output_dir, 
            num_videos=s2["num_videos"], 
            target_duration=s2["target_duration"]
        )
        
        self.remix_thread = RemixThread(engine)
        self.remix_thread.progress.connect(lambda p: self.progress_panel.update_progress("Remixing...", p))
        self.remix_thread.finished.connect(self.remix_done)
        self.remix_thread.error.connect(self.remix_error)
        self.remix_thread.start()

    def remix_done(self, files):
        QMessageBox.information(self, "Done", f"Stage 2 Complete! Created {len(files)} videos.")
        self.btn_stage1.setEnabled(True)
        self.btn_stage2.setEnabled(True)
        
    def remix_error(self, err):
        QMessageBox.critical(self, "Error", f"Error during Stage 2:\n{err}")
        self.btn_stage1.setEnabled(True)
        self.btn_stage2.setEnabled(True)
