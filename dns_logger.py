import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo

LOG_FILE = os.path.join("storage", "dns_requests.json")


def load_dns_logs():
    try:
        with open(LOG_FILE, "r") as f:
            return json.load(f)
    except:
        return []


def save_dns_request(query_name, client_ip):
    os.makedirs("storage", exist_ok=True)

    entry = {
        "time": datetime.now(ZoneInfo("America/Toronto")).isoformat(),
        "client_ip": client_ip,
        "query": query_name,
        "subdomain": query_name.split('.')[0]
    }

    data = load_dns_logs()
    data.append(entry)

    with open(LOG_FILE, "w") as f:
        json.dump(data, f, indent=2)