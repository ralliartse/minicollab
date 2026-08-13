import json
import threading
import os
from datetime import datetime
from config import BASE_DIR

lock = threading.Lock()

CURRENT_LOG_FILE = os.path.join(BASE_DIR, "storage", "requests_tmp.json")


def get_current_log():
    return CURRENT_LOG_FILE


def set_current_log(path):
    global CURRENT_LOG_FILE
    CURRENT_LOG_FILE = path


def load_requests():
    try:
        with open(CURRENT_LOG_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_request(entry):
    with lock:
        data = load_requests()
        data.append(entry)

        with open(CURRENT_LOG_FILE, "w") as f:
            json.dump(data, f, indent=2)


def save_session():
    global CURRENT_LOG_FILE

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    new_name = os.path.join(
        BASE_DIR, "storage", f"requests_{timestamp}.json"
    )

    os.rename(CURRENT_LOG_FILE, new_name)

    # new temp file
    CURRENT_LOG_FILE = os.path.join(BASE_DIR, "storage", "requests_tmp.json")

    with open(CURRENT_LOG_FILE, "w") as f:
        json.dump([], f)

    return new_name

def reset_session():
    global CURRENT_LOG_FILE

    # ✅ reset HTTP
    CURRENT_LOG_FILE = os.path.join(BASE_DIR, "storage", "requests_tmp.json")

    with open(CURRENT_LOG_FILE, "w") as f:
        json.dump([], f)

    # ✅ reset DNS
    dns_file = os.path.join(BASE_DIR, "storage", "dns_requests.json")

    with open(dns_file, "w") as f:
        json.dump([], f)

def import_session(file_content):
    try:
        global CURRENT_LOG_FILE

        data = json.loads(file_content)

        with open(CURRENT_LOG_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"An error occured while importing the file.\nError: {e}")