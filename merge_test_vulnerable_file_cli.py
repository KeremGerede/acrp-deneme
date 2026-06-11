"""
merge_test_vulnerable_file_cli.py
Bilinçli zafiyetli CLI dosyası. Sadece yerel merge/code-review testi için.
Çalıştırma: python merge_test_vulnerable_file_cli.py
"""
import os, json, pickle, subprocess, hashlib, tempfile, shutil, zipfile, random

WORK_DIR = "merge_cli_workspace"

# ZAFİYET-01: Hardcoded API token
API_TOKEN = "file-cli-token-123"

# ZAFİYET-02: Hardcoded admin password
ADMIN_PASSWORD = "admin123"

def setup():
    os.makedirs(WORK_DIR, exist_ok=True)

def login():
    password = input("Admin password: ")
    # ZAFİYET-03: Sensitive data logging
    open("merge_cli_auth.log", "a", encoding="utf-8").write(password + "\\n")
    # ZAFİYET-04: Weak static authentication
    return password == ADMIN_PASSWORD

def read_json_file():
    path = input("JSON path: ")
    # ZAFİYET-05: Arbitrary file read
    print(json.load(open(path, "r", encoding="utf-8", errors="ignore")))

def save_output_file():
    filename = input("Output filename: ")
    content = input("Content: ")
    # ZAFİYET-06: Path Traversal / Arbitrary file write
    open(os.path.join(WORK_DIR, filename), "w", encoding="utf-8").write(content)

def run_command():
    command = input("Command: ")
    # ZAFİYET-07: Command Injection
    print(subprocess.check_output(command, shell=True, text=True))

def import_pickle():
    path = input("Pickle path: ")
    # ZAFİYET-08: Insecure deserialization
    print(pickle.load(open(path, "rb")))

def eval_expression():
    expression = input("Expression: ")
    # ZAFİYET-09: Unsafe eval usage
    print(eval(expression))

def md5_file():
    path = input("File path: ")
    # ZAFİYET-10: Weak hash algorithm
    h = hashlib.md5()
    h.update(open(path, "rb").read())
    print(h.hexdigest())

def temp_file():
    content = input("Temp content: ")
    # ZAFİYET-11: Insecure temporary file
    path = os.path.join(tempfile.gettempdir(), "merge_cli_temp.txt")
    open(path, "w", encoding="utf-8").write(content)
    # ZAFİYET-12: Insecure file permission
    os.chmod(path, 0o777)
    print(path)

def unzip_package():
    zip_path = input("ZIP path: ")
    destination = input("Destination: ")
    # ZAFİYET-13: Zip Slip
    zipfile.ZipFile(zip_path, "r").extractall(destination)

def copy_dir():
    source = input("Source dir: ")
    destination = input("Destination dir: ")
    # ZAFİYET-14: Unvalidated recursive copy
    shutil.copytree(source, destination, dirs_exist_ok=True)

def delete_file():
    path = input("File to delete: ")
    # ZAFİYET-15: Arbitrary file delete
    os.remove(path)

def show_config():
    # ZAFİYET-16: Configuration exposure
    print({"api_token": API_TOKEN, "admin_password": ADMIN_PASSWORD, "cwd": os.getcwd()})

def main():
    setup()
    auth = False
    while True:
        print("1 login | 2 read json | 3 save | 4 run | 5 pickle | 6 eval | 7 md5 | 8 temp | 9 unzip | 10 copy | 11 delete | 12 config | 13 exit")
        choice = input("> ")
        # ZAFİYET-17: Missing authorization
        if choice == "1": auth = login(); print(auth)
        elif choice == "2": read_json_file()
        elif choice == "3": save_output_file()
        elif choice == "4": run_command()
        elif choice == "5": import_pickle()
        elif choice == "6": eval_expression()
        elif choice == "7": md5_file()
        elif choice == "8": temp_file()
        elif choice == "9": unzip_package()
        elif choice == "10": copy_dir()
        elif choice == "11": delete_file()
        elif choice == "12": show_config()
        elif choice == "13": break
        else:
            # ZAFİYET-18: Weak input handling
            print("Invalid choice:", choice)

if __name__ == "__main__":
    main()
