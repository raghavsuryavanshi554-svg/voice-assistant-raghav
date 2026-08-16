@echo off
cd /d "%~dp0"
title Mitra - Raghav ka voice assistant
echo.
echo   Mitra chalu ho raha hai... thoda ruk jaiye.
echo.
python run.py --text --speak
echo.
echo   Mitra band ho gaya. Window band karne ke liye koi bhi key dabaiye.
pause >nul
