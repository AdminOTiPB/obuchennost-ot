@echo off
chcp 65001 >nul
echo Публикация новой версии дашборда на GitHub
echo.
if "%~1"=="" (
  echo Перетащите файл дашборда ^(.html^) на этот ярлык
  echo или запустите:  обновить.bat "Обученность_ОТ_ННР_v22.html"
  pause
  exit /b 1
)
python "%~dp0publish.py" %*
echo.
pause
