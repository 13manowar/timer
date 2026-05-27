@echo off

rmdir /s /q build
rmdir /s /q dist

del *.spec

python -m PyInstaller ^
--onefile ^
--windowed ^
--icon=time.ico ^
--hidden-import=PyQt5 ^
--hidden-import=PyQt5.QtCore ^
--hidden-import=PyQt5.QtGui ^
--hidden-import=PyQt5.QtWidgets ^
main.py

pause