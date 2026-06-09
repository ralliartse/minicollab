import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "storage", "requests.json")

# Flask listening on IP
HOST = "0.0.0.0"
# Flask listening on PORT
PORT = 8000
DEBUG = True


STEALTH_MODE = True

STEALTH_RESPONSE = {
    "mode": "random",  # random | 404 | 500 | json | html

    "html": "<html><body><h1>404 Not Found</h1></body></html>",

    "json": {
        "error": "Not Found"
    }
}
