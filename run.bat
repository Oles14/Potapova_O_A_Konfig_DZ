@echo off
python -X utf8 -m src.main %*
exit /b %errorlevel%