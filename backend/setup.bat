@echo off
echo Setting up Django LMS...

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
) else (
    echo Virtual environment already exists.
)

REM Activate virtual environment
call venv\Scripts\activate

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Set up environment variables
if not exist ".env" (
    echo Creating .env file...
    copy .env.example .env
) else (
    echo .env file already exists.
)

REM Run migrations
echo Running database migrations...
python manage.py makemigrations
python manage.py migrate

REM Create superuser
echo Creating superuser...
python manage.py createsuperuser --noinput --username admin --email admin@example.com

REM Set default password for superuser
echo Setting up superuser password...
python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); user = User.objects.get(username='admin'); user.set_password('admin123'); user.save()"

REM Initialize leave balances
echo Initializing leave balances...
python manage.py init_leave_balances

echo Setup complete!
echo.
echo You can now run the development server with:
echo python manage.py runserver
echo.
echo Admin credentials:
echo Username: admin
echo Password: admin123

pause
