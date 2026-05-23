@echo off
title GRAND ROYAL SYSTEM - AZURE AUTOMATIC DEPLOYER
echo ==============================================================
echo   GRAND ROYAL HOTEL SYSTEM - AZURE AUTOMATIC ZIP DEPLOYER
echo ==============================================================
echo.
echo [1/3] Loyiha papkasiga kirilmoqda...
cd /d "C:\Users\User\.gemini\antigravity\scratch\hotel_booking_system"

echo.
echo [2/3] Loyiha siqilmoqda...
python zip_project.py
if errorlevel 1 (
    echo [INFO] 'python' topilmadi, 'py' orqali arxivlash urinib ko'rilmoqda...
    py zip_project.py
)

echo.
echo [3/3] Azure serveriga yuklanmoqda (hotel-oybek-77)...
az webapp deployment source config-zip --name hotel-oybek-77 --resource-group logistics-rg --src project.zip

echo.
echo ==============================================================
echo   DEPLOY MUVAFFAQIYATLI YAKUNLANDI!
echo   Sayt manzili: https://hotel-oybek-77.azurewebsites.net
echo ==============================================================
echo.
pause
