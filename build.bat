@echo off
echo Instalando dependencias...
pip install pypdf customtkinter pyinstaller

echo.
echo Gerando executavel...
pyinstaller --onefile --noconsole --name "FiltroPJe" --add-data "rules.py;." main.py

echo.
echo Executavel gerado em: dist\FiltroPJe.exe
pause
