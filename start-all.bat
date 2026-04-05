@echo off
echo ========================================
echo  Mini GDrive - Distributed File Storage
echo ========================================
echo.
echo Starting all services...
echo.

:: Start Storage Node 1 (port 5001)
echo [1/5] Starting Storage Node 1 on port 5001...
start "Storage Node 1" cmd /c "cd /d %~dp0storage-node && python main.py 5001"

:: Start Storage Node 2 (port 5002)
echo [2/5] Starting Storage Node 2 on port 5002...
start "Storage Node 2" cmd /c "cd /d %~dp0storage-node && python main.py 5002"

:: Start Storage Node 3 (port 5003)
echo [3/5] Starting Storage Node 3 on port 5003...
start "Storage Node 3" cmd /c "cd /d %~dp0storage-node && python main.py 5003"

:: Wait for storage nodes to boot
timeout /t 2 /nobreak > nul

:: Start Metadata Server (port 5000)
echo [4/5] Starting Metadata Server on port 5000...
start "Metadata Server" cmd /c "cd /d %~dp0metadata-server && python main.py"

:: Wait for metadata server to boot
timeout /t 2 /nobreak > nul

:: Start Next.js Client (port 3000)
echo [5/5] Starting Next.js Client on port 3000...
start "Next.js Client" cmd /c "cd /d %~dp0client && npm run dev"

echo.
echo ========================================
echo  All services started!
echo ========================================
echo.
echo  Next.js UI:        http://localhost:3000
echo  Metadata Server:   http://localhost:5000
echo  Storage Node 1:    http://localhost:5001
echo  Storage Node 2:    http://localhost:5002
echo  Storage Node 3:    http://localhost:5003
echo.
echo  Close this window or press Ctrl+C to stop info.
echo  Close individual service windows to stop them.
echo ========================================
pause
