@echo off
echo Building LUMINA React Frontend...
cd frontend
echo Installing dependencies...
call npm install
echo Building React app...
call npm run build
echo Build complete!
cd ..
echo React build is ready. The backend will automatically serve it.
pause