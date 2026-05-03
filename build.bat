@echo off
echo ============================
echo  Building Smart Scene Detector
echo ============================

:: Install/update dependencies
pip install -r requirements.txt

:: Clean previous build
rmdir /s /q build
rmdir /s /q dist

:: Build .exe with PyInstaller
pyinstaller ^
  --onefile ^
  --windowed ^
  --name="SmartSceneDetector" ^
  --add-binary="ffmpeg.exe;." ^
  --hidden-import=cv2 ^
  --hidden-import=librosa ^
  main.py

echo.
echo Build complete! Find SmartSceneDetector.exe in /dist
pause
