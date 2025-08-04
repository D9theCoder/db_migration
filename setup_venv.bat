@echo off
echo Setting up virtual environment for database migration...

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Virtual environment setup complete!
echo.
echo To activate the virtual environment in the future:
echo   call venv\Scripts\activate
echo.
echo To run the migration script:
echo   python database_migrator.py
echo.
pause