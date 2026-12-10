@echo off
rem Doppelklick-Starter fuer teelicht-bootloader.ps1 (Bootloader, Port automatisch).
rem Parameter werden durchgereicht, z. B.:  teelicht-bootloader.cmd -Neustart
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0teelicht-bootloader.ps1" %*
pause
