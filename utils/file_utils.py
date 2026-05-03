import os
import shutil

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def clear_dir(path):
    if os.path.exists(path):
        shutil.rmtree(path)
    os.makedirs(path, exist_ok=True)
