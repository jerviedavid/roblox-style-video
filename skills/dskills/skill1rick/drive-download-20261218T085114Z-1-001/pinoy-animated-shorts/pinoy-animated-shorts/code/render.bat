@echo off
rem Windows: double-click -> pick a video -> checks -> render on YOUR computer (output in the out folder).
cd /d "%~dp0"
where node >nul 2>nul || (echo Install Node.js LTS from https://nodejs.org, then run this again. & pause & exit /b 1)
if not exist node_modules\remotion (echo First run: installing, a few minutes... & call npm install || (echo npm install failed & pause & exit /b 1))
echo Videos:
set i=0
for /d %%D in (src\videos\0*) do (set /a i+=1 & call echo   %%i%%^) %%~nxD)
set /p n=Which video number? 
set i=0
for /d %%D in (src\videos\0*) do (set /a i+=1 & call :pick %%~nxD)
goto :go
:pick
if "%i%"=="%n%" set VIDEO=%1
exit /b
:go
if "%VIDEO%"=="" (echo No such video. & pause & exit /b 1)
echo == checks for %VIDEO% ==
call npx tsx --tsconfig src/videos/%VIDEO%/tsconfig.json src/engine/check/gates.ts || (echo CHECKS FAILED - send this window to Claude. & pause & exit /b 1)
set /p c=1) Preview 540x960   2) Full HD 1080x1920 : 
if "%c%"=="2" (set COMP=Video& set SUF=full) else (set COMP=Preview& set SUF=preview)
if not exist out mkdir out
set F=out\%VIDEO%_%SUF%.mp4
if exist "%F%" set F=out\%VIDEO%_%SUF%_%RANDOM%.mp4
call npx remotion render src/index.ts %COMP% "%F%" --codec h264 --concurrency=2 && echo Saved: %F% && start "" out
pause
