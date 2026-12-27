@echo off
setlocal
title Instalar Arkhan AO
cd /d "%~dp0"
set "EXE=Arkhan Ao 3.0.exe"
set "DEST=%SystemDrive%\Arkhan AO"

if not exist "%~dp0%EXE%" goto SinExtraer
if not exist "%~dp0INIT\Graficos.ind" goto SinExtraer

rem Hacen falta permisos para registrar los componentes en Windows
net session >nul 2>&1
if not errorlevel 1 goto ConPermiso
if "%~1"=="permiso" goto SinPermiso
set "YO=%~f0"
powershell -NoProfile -Command "Start-Process -FilePath $env:ComSpec -ArgumentList ('/c \"\"' + $env:YO + '\" permiso\"') -Verb RunAs"
if errorlevel 1 goto SinPermiso
exit /b

:ConPermiso
echo.
echo   Instalando Arkhan AO en "%DEST%"
echo   No cierres esta ventana.
echo.

tasklist /fi "imagename eq %EXE%" 2>nul | find /i "Arkhan" >nul
if not errorlevel 1 (
  echo   Cerra el juego y volve a abrir este instalador.
  goto Fin
)

echo   1 de 3 - Copiando el juego...
set "NOPISAR="
if exist "%DEST%\INIT\Config.ini" set "NOPISAR=/XF Config.ini"
if /i "%~dp0"=="%DEST%\" goto Copiado
robocopy "%~dp0." "%DEST%" /E /R:2 /W:2 /NFL /NDL /NJH /NJS /NP %NOPISAR% >nul
if errorlevel 8 goto MalCopia
:Copiado
rem El juego guarda su configuracion y se actualiza solo: necesita escribir en su carpeta
icacls "%DEST%" /grant "*S-1-5-32-545:(OI)(CI)M" /Q >nul

echo   2 de 3 - Registrando componentes...
set "SYS=%SystemRoot%\SysWOW64"
if not exist "%SYS%\regsvr32.exe" set "SYS=%SystemRoot%\System32"
set "MAL="
if not exist "%SYS%\msvbvm60.dll" set "MAL=msvbvm60.dll"
rem dx8vb.dll no se puede registrar si falta d3dxof.dll
if not exist "%SYS%\d3dxof.dll" copy /y "%DEST%\d3dxof.dll" "%SYS%\d3dxof.dll" >nul
call :Registrar "%DEST%\librerias\RICHTX32.OCX" RICHTX32.OCX
call :Registrar "%DEST%\MSCOMCTL.OCX" MSCOMCTL.OCX
call :Registrar "%DEST%\DX8VB.DLL" dx8vb.dll
if defined MAL goto MalComponente

echo   3 de 3 - Creando el acceso directo...
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('CommonDesktopDirectory')+'\Arkhan AO.lnk'); $s.TargetPath=$env:DEST+'\'+$env:EXE; $s.WorkingDirectory=$env:DEST; $s.Save()"

echo.
echo   LISTO. Abri "Arkhan AO" desde el escritorio.
echo   Ya podes borrar el zip y la carpeta que extrajiste.
goto Fin

:Registrar
if not exist "%SYS%\%~2" copy /y "%~1" "%SYS%\%~2" >nul
"%SYS%\regsvr32.exe" /s "%SYS%\%~2"
if errorlevel 1 set "MAL=%~2"
exit /b 0

:SinExtraer
echo.
echo   Primero hay que extraer el zip.
echo   Clic derecho sobre el zip, "Extraer todo", y abri este archivo desde la carpeta nueva.
goto Fin

:SinPermiso
echo.
echo   Windows no dio permiso. Volve a abrir este archivo y elegi "Si" cuando pregunte.
goto Fin

:MalCopia
echo.
echo   No se pudo copiar el juego. Fijate que haya 1 GB libre en el disco.
goto Fin

:MalComponente
echo.
echo   No se pudo registrar %MAL%. Manda una captura de esta ventana por Discord.

:Fin
echo.
pause
