@echo off
REM Project Verification Script
REM Checks all project files are in place

setlocal enabledelayedexpansion

color 0A
cls

echo.
echo ============================================
echo PROJECT VERIFICATION REPORT
echo ============================================
echo.

set /a success_count=0
set /a error_count=0

REM Check backend files
echo Checking backend files...
if exist "backend\manage.py" (
  echo [OK] backend\manage.py
  set /a success_count+=1
) else (
  echo [ERROR] backend\manage.py missing
  set /a error_count+=1
)

if exist "backend\requirements.txt" (
  echo [OK] backend\requirements.txt
  set /a success_count+=1
) else (
  echo [ERROR] backend\requirements.txt missing
  set /a error_count+=1
)

if exist "backend\config\settings.py" (
  echo [OK] backend\config\settings.py
  set /a success_count+=1
) else (
  echo [ERROR] backend\config\settings.py missing
  set /a error_count+=1
)

if exist "backend\tasks\state_machine.py" (
  echo [OK] backend\tasks\state_machine.py (CORE)
  set /a success_count+=1
) else (
  echo [ERROR] backend\tasks\state_machine.py missing
  set /a error_count+=1
)

if exist "backend\tasks\intent_parser.py" (
  echo [OK] backend\tasks\intent_parser.py (AI)
  set /a success_count+=1
) else (
  echo [ERROR] backend\tasks\intent_parser.py missing
  set /a error_count+=1
)

if exist "backend\tasks\ai_service.py" (
  echo [OK] backend\tasks\ai_service.py (AI)
  set /a success_count+=1
) else (
  echo [ERROR] backend\tasks\ai_service.py missing
  set /a error_count+=1
)

REM Check frontend files
echo.
echo Checking frontend files...
if exist "frontend\package.json" (
  echo [OK] frontend\package.json
  set /a success_count+=1
) else (
  echo [ERROR] frontend\package.json missing
  set /a error_count+=1
)

if exist "frontend\public\index.html" (
  echo [OK] frontend\public\index.html
  set /a success_count+=1
) else (
  echo [ERROR] frontend\public\index.html missing
  set /a error_count+=1
)

if exist "frontend\src\App.js" (
  echo [OK] frontend\src\App.js
  set /a success_count+=1
) else (
  echo [ERROR] frontend\src\App.js missing
  set /a error_count+=1
)

if exist "frontend\src\components\AIAssistant.js" (
  echo [OK] frontend\src\components\AIAssistant.js
  set /a success_count+=1
) else (
  echo [ERROR] frontend\src\components\AIAssistant.js missing
  set /a error_count+=1
)

REM Check documentation
echo.
echo Checking documentation...
if exist "README.md" (
  echo [OK] README.md
  set /a success_count+=1
) else (
  echo [ERROR] README.md missing
  set /a error_count+=1
)

if exist "QUICK_START.md" (
  echo [OK] QUICK_START.md
  set /a success_count+=1
) else (
  echo [ERROR] QUICK_START.md missing
  set /a error_count+=1
)

if exist "ARCHITECTURE.md" (
  echo [OK] ARCHITECTURE.md
  set /a success_count+=1
) else (
  echo [ERROR] ARCHITECTURE.md missing
  set /a error_count+=1
)

if exist "API.md" (
  echo [OK] API.md
  set /a success_count+=1
) else (
  echo [ERROR] API.md missing
  set /a error_count+=1
)

REM Print results
echo.
echo ============================================
echo VERIFICATION RESULTS
echo ============================================
echo.
echo Total Passed: %success_count%
echo Total Errors: %error_count%
echo.

if %error_count% equ 0 (
  echo ^^!^! SUCCESS - PROJECT READY ^^!^!
  echo.
  echo Next Steps:
  echo 1. Run: setup.bat
  echo 2. Open 2 terminals
  echo 3. Terminal 1 - Backend: python manage.py runserver
  echo 4. Terminal 2 - Frontend: npm start
  echo 5. Navigate to http://localhost:3000
  echo.
  echo See QUICK_START.md for more details.
) else (
  echo ^^!^! ERRORS FOUND - PLEASE REVIEW ^^!^!
)

echo ============================================
echo.
pause
