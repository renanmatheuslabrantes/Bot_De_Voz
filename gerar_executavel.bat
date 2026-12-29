@echo off
cd /d %~dp0
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --onefile --windowed --name BotDeVoz --icon assets\bot_icon.ico --add-data "assets;assets" --add-data "base_conhecimento.json;." Bot_De_Voz.py
echo Executavel criado em dist\BotDeVoz.exe
pause
