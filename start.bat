@echo off

start "" uvicorn balance:app --host 0.0.0.0 --port 80
start "" uvicorn new:appp --host 0.0.0.0 --port 5001
start "" uvicorn new:appp --host 0.0.0.0 --port 5002
start "" uvicorn new:appp --host 0.0.0.0 --port 5003
start "" uvicorn new:appp --host 0.0.0.0 --port 5004

echo Все 4 сервера запущены.
pause
