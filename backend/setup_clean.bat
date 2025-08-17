@echo off
echo Setting up clean Django environment...

REM Remove existing virtual environment if it exists
if exist venv (
    echo Removing existing virtual environment...
    rmdir /s /q venv
)

REM Create new virtual environment
echo Creating new virtual environment...
python -m venv venv

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install Django first
echo Installing Django...
pip install django==4.2.10

REM Install other requirements
echo Installing other requirements...
pip install djangorestframework==3.14.0
django-cors-headers==4.3.1
psycopg2-binary==2.9.9
djangorestframework-simplejwt==5.3.1
python-dotenv==1.0.0
django-environ==0.11.2
drf-yasg==1.21.7
django-debug-toolbar==4.2.0
pytest==7.4.4
pytest-django==4.7.0
pytest-cov==4.1.0
gunicorn==21.2.0
whitenoise==6.6.0
python-decouple==3.8

echo.
echo Environment setup complete!
echo.
echo Next steps:
echo 1. Run database migrations: python manage.py migrate
echo 2. Create superuser: python manage.py createsuperuser
echo 3. Initialize leave balances: python manage.py init_leave_balances
echo 4. Start development server: python manage.py runserver

pause
