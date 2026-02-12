@echo off
echo ===================================================
echo   Starting Heritage System (Backend & Frontend)
echo ===================================================

echo [1/2] Starting Django Backend...
start "Heritage Backend" cmd /k "cd heritage_backend && python manage.py runserver"

echo [2/2] Starting Vue Frontend...
start "Heritage Frontend" cmd /k "cd heritage_frontend && npm run dev"

echo. 
echo ===================================================
echo   System Started!
echo   Frontend Access: http://localhost:5173
echo   Backend Access:  http://127.0.0.1:8000
echo   Admin Panel:     http://127.0.0.1:8000/admin
echo ===================================================
pause
