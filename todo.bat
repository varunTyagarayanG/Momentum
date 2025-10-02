@echo off
REM TaskLine launcher (module mode)
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"
python -m todo_cli.cli %*
