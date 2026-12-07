@echo off
REM Push AI-Powered Threat Detection to GitHub - double-click this file
REM Run this inside the unzipped ai-powered-threat-detection folder
REM (copy this file into that folder first, then double-click it)
cd /d "%~dp0"
echo Checking git...
git --version
if errorlevel 1 (
  echo Git is not installed. Install it from https://git-scm.com/downloads then run this again.
  pause
  exit /b 1
)
echo.
echo Setting your GitHub identity...
git config user.name "Akhil-Bade"
git config user.email "badeakhil.k@gmail.com"
echo.
echo Connecting to GitHub...
git remote remove origin 2>nul
git remote add origin https://github.com/Akhil-Bade/ai-powered-threat-detection.git
git branch -M main
echo.
echo Pushing - GitHub will ask you to sign in as Akhil-Bade in your browser...
git push --force origin main
echo.
if errorlevel 1 (
  echo Push did not finish. Copy the error above and send it to Muse.
) else (
  echo Done! Check https://github.com/Akhil-Bade/ai-powered-threat-detection - it should show 10 commits by Akhil-Bade.
)
pause
