@echo off
echo Setting up Python virtual environment...
python -m venv venv

call venv\Scripts\activate.bat

python -m pip install --upgrade pip
pip install django
echo Basic Django installation complete.

echo Please run the following commands manually:
echo 1. venv\Scripts\activate.bat
echo 2. pip install -r requirements.txt
echo 3. python manage.py migrate
echo 4. python manage.py createsuperuser

pause
