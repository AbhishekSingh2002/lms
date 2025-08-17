import os
import sys
import subprocess
from pathlib import Path

def run_command(command, cwd=None):
    """Run a shell command and return the output."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            check=True,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {command}")
        print(f"Error: {e.stderr}")
        sys.exit(1)

def main():
    print("Setting up Django LMS...\n")
    
    # Get the current directory
    base_dir = Path(__file__).parent.absolute()
    venv_dir = base_dir / "venv"
    python_exec = str(venv_dir / "Scripts" / "python.exe")
    pip_exec = str(venv_dir / "Scripts" / "pip.exe")
    
    # 1. Create virtual environment if it doesn't exist
    if not venv_dir.exists():
        print("1. Creating virtual environment...")
        run_command(f"python -m venv {venv_dir}")
    else:
        print("1. Virtual environment already exists.")
    
    # 2. Install dependencies
    print("\n2. Installing dependencies...")
    requirements_file = base_dir / "requirements.txt"
    run_command(f"{pip_exec} install -r {requirements_file}")
    
    # 3. Create .env file if it doesn't exist
    env_file = base_dir / ".env"
    env_example = base_dir / ".env.example"
    if not env_file.exists() and env_example.exists():
        print("\n3. Creating .env file...")
        with open(env_example, 'r') as src, open(env_file, 'w') as dst:
            dst.write(src.read())
    else:
        print("\n3. .env file already exists.")
    
    # 4. Run migrations
    print("\n4. Running database migrations...")
    run_command(f"{python_exec} manage.py makemigrations", cwd=base_dir)
    run_command(f"{python_exec} manage.py migrate", cwd=base_dir)
    
    # 5. Create superuser
    print("\n5. Creating superuser...")
    run_command(
        f"{python_exec} manage.py shell -c "
        "from django.contrib.auth import get_user_model; "
        "User = get_user_model(); "
        "User.objects.create_superuser('admin', 'admin@example.com', 'admin123') "
        "if not User.objects.filter(username='admin').exists() else None"
        "", 
        cwd=base_dir
    )
    
    # 6. Initialize leave balances
    print("\n6. Initializing leave balances...")
    run_command(f"{python_exec} manage.py init_leave_balances", cwd=base_dir)
    
    print("\nSetup complete!")
    print("\nYou can now run the development server with:")
    print(f"{python_exec} manage.py runserver")
    print("\nAdmin credentials:")
    print("Username: admin")
    print("Password: admin123")

if __name__ == "__main__":
    main()
