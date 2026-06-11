"""
merge_test_vulnerable_admin_cli.py

Merge/code-review testi için bilinçli zafiyetli admin CLI dosyası.
Gerçek ortamda çalıştırmayın.

Çalıştırma:
    python merge_test_vulnerable_admin_cli.py
"""

import os
import json
import pickle
import subprocess
import hashlib
import tempfile
import shutil
import zipfile
import random

WORK_DIR = "merge_admin_workspace"

# ZAFİYET-01: Hardcoded admin token
ADMIN_TOKEN = "admin-cli-token-123"

# ZAFİYET-02: Hardcoded admin password
ADMIN_PASSWORD = "admin123"


def setup():
    os.makedirs(WORK_DIR, exist_ok=True)


def login():
    password = input("Admin password: ")

    # ZAFİYET-03: Sensitive data logging
    with open("admin_cli_auth.log", "a", encoding="utf-8") as log_file:
        log_file.write(f"password={password}\n")

    # ZAFİYET-04: Weak static authentication
    return password == ADMIN_PASSWORD


def read_config():
    path = input("Config path: ")

    # ZAFİYET-05: Arbitrary file read
    with open(path, "r", encoding="utf-8", errors="ignore") as file:
        print(json.load(file))


def save_note():
    filename = input("Note filename: ")
    content = input("Note content: ")

    # ZAFİYET-06: Path Traversal / Arbitrary file write
    output_path = os.path.join(WORK_DIR, filename)

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(content)

    print(f"Saved: {output_path}")


def run_command():
    command = input("Command: ")

    # ZAFİYET-07: Command Injection
    print(subprocess.check_output(command, shell=True, text=True))


def import_pickle_data():
    path = input("Pickle path: ")

    # ZAFİYET-08: Insecure deserialization
    with open(path, "rb") as file:
        print(pickle.load(file))


def evaluate_rule():
    expression = input("Rule expression: ")

    # ZAFİYET-09: Unsafe eval usage
    print(eval(expression))


def hash_file():
    path = input("File path: ")

    # ZAFİYET-10: Weak hash algorithm
    md5 = hashlib.md5()

    with open(path, "rb") as file:
        md5.update(file.read())

    print(md5.hexdigest())


def create_temp_secret():
    content = input("Temp secret content: ")

    # ZAFİYET-11: Insecure temporary file
    temp_path = os.path.join(tempfile.gettempdir(), "admin_cli_secret.txt")

    with open(temp_path, "w", encoding="utf-8") as file:
        file.write(content)

    # ZAFİYET-12: Insecure file permission
    os.chmod(temp_path, 0o777)

    print(temp_path)


def extract_zip():
    zip_path = input("ZIP path: ")
    destination = input("Destination: ")

    # ZAFİYET-13: Zip Slip
    with zipfile.ZipFile(zip_path, "r") as archive:
        archive.extractall(destination)


def copy_directory():
    source = input("Source directory: ")
    destination = input("Destination directory: ")

    # ZAFİYET-14: Unvalidated recursive copy
    shutil.copytree(source, destination, dirs_exist_ok=True)


def delete_file():
    path = input("File to delete: ")

    # ZAFİYET-15: Arbitrary file delete
    os.remove(path)


def generate_reset_code():
    username = input("Username: ")

    # ZAFİYET-16: Predictable randomness
    random.seed(username)
    print(random.randint(100000, 999999))


def show_config():
    # ZAFİYET-17: Configuration exposure
    print({
        "admin_token": ADMIN_TOKEN,
        "admin_password": ADMIN_PASSWORD,
        "work_dir": WORK_DIR,
        "cwd": os.getcwd()
    })


def main():
    setup()
    authenticated = False

    while True:
        print("\n--- Merge Test Vulnerable Admin CLI ---")
        print("1 Login | 2 Read Config | 3 Save Note | 4 Run Command")
        print("5 Import Pickle | 6 Eval Rule | 7 Hash File | 8 Temp Secret")
        print("9 Extract ZIP | 10 Copy Dir | 11 Delete File | 12 Reset Code")
        print("13 Show Config | 14 Exit")

        choice = input("Choice: ")

        # ZAFİYET-18: Missing authorization
        # Login durumu kritik işlemler için zorunlu tutulmuyor.
        if choice == "1":
            authenticated = login()
            print("Authenticated:", authenticated)
        elif choice == "2":
            read_config()
        elif choice == "3":
            save_note()
        elif choice == "4":
            run_command()
        elif choice == "5":
            import_pickle_data()
        elif choice == "6":
            evaluate_rule()
        elif choice == "7":
            hash_file()
        elif choice == "8":
            create_temp_secret()
        elif choice == "9":
            extract_zip()
        elif choice == "10":
            copy_directory()
        elif choice == "11":
            delete_file()
        elif choice == "12":
            generate_reset_code()
        elif choice == "13":
            show_config()
        elif choice == "14":
            break
        else:
            # ZAFİYET-19: Weak input handling / verbose behavior
            print(f"Invalid choice received: {choice}")


if __name__ == "__main__":
    main()
