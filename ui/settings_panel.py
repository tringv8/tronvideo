from PyQt6.QtWidgets import QWidget, QGridLayout, QLabel, QDoubleSpinBox, QSpinBox, QGroupBox, QVBoxLayout

class SettingsPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        main_layout = QGridLayout()
        
        # Stage 1 Settings
        stage1_group = QGroupBox("Stage 1 Settings")
        s1_layout = QGridLayout()
        
        s1_layout.addWidget(QLabel("Color Sensitivity"), 0, 0)
        self.color_sens = QDoubleSpinBox()
        self.color_sens.setRange(0.1, 1.0)
        self.color_sens.setSingleStep(0.1)
        self.color_sens.setValue(0.6)
        s1_layout.addWidget(self.color_sens, 0, 1)
        
        s1_layout.addWidget(QLabel("Audio Sensitivity"), 1, 0)
        self.audio_sens = QDoubleSpinBox()
        self.audio_sens.setRange(0.1, 1.0)
        self.audio_sens.setSingleStep(0.1)
        self.audio_sens.setValue(0.4)
        s1_layout.addWidget(self.audio_sens, 1, 1)
        
        s1_layout.addWidget(QLabel("Min Scene Duration (s)"), 2, 0)
        self.min_duration = QDoubleSpinBox()
        self.min_duration.setRange(0.5, 10.0)
        self.min_duration.setSingleStep(0.5)
        self.min_duration.setValue(1.5)
        s1_layout.addWidget(self.min_duration, 2, 1)
        
        s1_layout.addWidget(QLabel("GPU Workers"), 3, 0)
        self.gpu_workers = QSpinBox()
        self.gpu_workers.setRange(1, 8)
        self.gpu_workers.setValue(3)
        s1_layout.addWidget(self.gpu_workers, 3, 1)
        
        stage1_group.setLayout(s1_layout)
        
        # Stage 2 Settings
        stage2_group = QGroupBox("Stage 2 Settings")
        s2_layout = QGridLayout()
        
        s2_layout.addWidget(QLabel("Output videos"), 0, 0)
        self.output_videos = QSpinBox()
        self.output_videos.setRange(1, 100)
        self.output_videos.setValue(5)
        s2_layout.addWidget(self.output_videos, 0, 1)
        
        s2_layout.addWidget(QLabel("Duration (sec)"), 1, 0)
        self.target_duration = QSpinBox()
        self.target_duration.setRange(5, 3600)
        self.target_duration.setValue(60)
        s2_layout.addWidget(self.target_duration, 1, 1)
        
        stage2_group.setLayout(s2_layout)
        
        main_layout.addWidget(stage1_group, 0, 0)
        main_layout.addWidget(stage2_group, 0, 1)
        
        self.setLayout(main_layout)
        
    def get_stage1_settings(self):
        return {
            "color_sens": self.color_sens.value(),
            "audio_sens": self.audio_sens.value(),
            "min_duration": self.min_duration.value(),
            "workers": self.gpu_workers.value()
        }
        
    def get_stage2_settings(self):
        return {
            "num_videos": self.output_videos.value(),
            "target_duration": self.target_duration.value()
        }
