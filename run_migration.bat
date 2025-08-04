@echo off
echo Running database migration...

echo Activating virtual environment...
call venv\Scripts\activate

echo Starting migration process...
python database_migrator.py

pause