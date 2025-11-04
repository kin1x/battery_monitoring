#!/usr/bin/env python3
"""
Скрипт для управления миграциями базы данных
"""

import os
import sys
import subprocess

def run_command(command, description):
    """Выполняет команду и выводит результат"""
    print(f"\n{description}...")
    print(f"Команда: {command}")
    
    try:
        result = subprocess.run(
            command.split(),
            capture_output=True,
            text=True,
            check=True
        )
        print("Успешно!")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print("Ошибка!")
        if e.stderr:
            print(f"Stderr: {e.stderr}")
        if e.stdout:
            print(f"Stdout: {e.stdout}")
        return False

def main():
    print("Управление миграциями базы данных")
    print("=" * 50)
    
    if len(sys.argv) < 2:
        print("Использование:")
        print("  python run_migrations.py init          - инициализация миграций")
        print("  python run_migrations.py create <msg>  - создать миграцию")
        print("  python run_migrations.py upgrade       - применить миграции")
        print("  python run_migrations.py downgrade     - откатить миграцию")
        print("  python run_migrations.py status        - статус миграций")
        print("  python run_migrations.py history       - история миграций")
        return
    
    command = sys.argv[1]
    
    if command == "init":
        # Удаляем старую папку migrations если существует
        if os.path.exists("migrations"):
            print("Удаляем старую папку migrations...")
            import shutil
            shutil.rmtree("migrations")
        
        # Инициализируем Alembic
        run_command("alembic init migrations", "Инициализация Alembic")
        
        print("\nНе забудьте настроить:")
        print("  1. migrations/env.py - настройки подключения к БД")
        print("  2. alembic.ini - URL базы данных")
        
    elif command == "create":
        if len(sys.argv) < 3:
            print("Укажите сообщение для миграции")
            return
        message = " ".join(sys.argv[2:])
        run_command(f'alembic revision --autogenerate -m "{message}"', "Создание миграции")
    
    elif command == "upgrade":
        run_command("alembic upgrade head", "Применение миграций")
    
    elif command == "downgrade":
        if len(sys.argv) > 2:
            revision = sys.argv[2]
            run_command(f"alembic downgrade {revision}", f"Откат к ревизии {revision}")
        else:
            run_command("alembic downgrade -1", "Откат последней миграции")
    
    elif command == "status":
        run_command("alembic current", "Текущий статус миграций")
    
    elif command == "history":
        run_command("alembic history", "История миграций")
    
    else:
        print(f"Неизвестная команда: {command}")

if __name__ == "__main__":
    main()