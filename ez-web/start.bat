@echo off
echo Starting EZ Web Frontend...
cd frontend
start cmd /k "npm run dev"
echo Frontend starting on http://localhost:3000
pause
