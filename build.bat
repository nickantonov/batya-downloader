@echo off
:: Батя Downloader — сборка под Windows x64
:: Copyright (C) 2026 Borodachamba Studio by Nick Antonov.
:: Licensed under the GNU General Public License v3. See LICENSE.

echo ============================================
echo   БАТЯ DOWNLOADER — ХУЯК ИН ПРОДАКШЕН!
echo   Borodachamba Studio by Nick Antonov
echo ============================================
echo.

echo [1/5] Устанавливаем зависимости...
pip install -r requirements.txt -q
pip install pyinstaller -q

echo.
echo [2/5] Собираем .exe (x64)...
pyinstaller batya_downloader.spec --clean --noconfirm

echo.
echo [3/5] Собираем инсталлятор...
"%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" installer.iss

echo.
echo [4/5] Собираем портабл ZIP...
python -c "import zipfile,os; z=zipfile.ZipFile('dist\\BatyaDownloader_Portable_V3.1_auto_x64.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9); z.write('dist\\BatyaDownloader.exe','BatyaDownloader\\BatyaDownloader.exe'); z.close(); print('ZIP ok,', os.path.getsize('dist\\BatyaDownloader_Portable_V3.1_auto_x64.zip')//1024//1024, 'MB')"

echo.
echo [5/5] Готово!
echo.
echo  Программа:   dist\BatyaDownloader.exe
echo  Инсталлятор: dist\BatyaDownloader_Setup_V3.1_auto.exe
echo  Портабл:     dist\BatyaDownloader_Portable_V3.1_auto_x64.zip
echo.
pause
