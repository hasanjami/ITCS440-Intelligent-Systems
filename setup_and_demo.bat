@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3 -m venv .venv
)
call .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python main.py --demo
echo.
echo Results are in the outputs folder. The report is in the report folder.
pause
