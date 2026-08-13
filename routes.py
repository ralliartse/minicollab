from flask import Blueprint, request, render_template, make_response, jsonify, request, redirect, url_for, flash, current_app
from datetime import datetime
from zoneinfo import ZoneInfo
from logger import save_session, reset_session, import_session, load_requests, save_request
import random
import config
from dns_logger import load_dns_logs


def parse_time(t):
    try:
        return datetime.fromisoformat(t)
    except:
        return datetime.mi

bp = Blueprint("routes", __name__)

def extract_id_from_http(r):
    path = r.get("path", "").strip("/")
    return path.split("/")[0] if path else None


def extract_id_from_dns(d):
    return d.get("subdomain")


@bp.route("/<path>/save", methods=["POST"])
def save(path):
    if not check_path(path):
        return "Not Found", 404
    save_session()
    return redirect(f"/{path}")


@bp.route("/<path>/reset", methods=["POST"])
def reset(path):
    if not check_path(path):
        return "Not Found", 404
    reset_session()
    return redirect(f"/{path}")


@bp.route("/<path>/import", methods=["POST"])
def import_json(path):
    
    if not check_path(path):
        return "Not Found", 404
    file = request.files.get("file")
    if file:
        content = file.read().decode("utf-8")
        import_session(content)
    return redirect(f"/{path}")


@bp.route("/", defaults={'path': ''}, methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
@bp.route("/<path:path>", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
def catch_all(path):
    
    if path == current_app.config["UI_PATH"]:
        http_requests = load_requests()
        dns_requests = load_dns_logs()

        groups = {}

        # HTTP
        for r in http_requests:
            req_id = extract_id_from_http(r)
            key = req_id if req_id else "no-id"

            if key not in groups:
                groups[key] = {"id": key, "events": []}

            groups[key]["events"].append({
                "type": "HTTP",
                "method": r["method"],
                "target": r["url"],
                "data": r,
                "time": r["time"],
                "time_ago": time_ago(r["time"]),
                "source_ip": r.get("ip")
            })

        # DNS
        for d in dns_requests:
            req_id = extract_id_from_dns(d)
            key = req_id if req_id else "no-id"

            if key not in groups:
                groups[key] = {"id": key, "events": []}

            groups[key]["events"].append({
                "type": "DNS",
                "method": "DNS",
                "target": d["query"],
                "data": d,
                "time": d["time"],
                "time_ago": time_ago(d["time"]),
                "source_ip": d.get("client_ip")
            })

        # filter events
        for g in groups.values():
            g["events"].sort(key=lambda x: parse_time(x["time"]), reverse=True)

        group_list = sorted(
            groups.values(),
            key=lambda g: parse_time(g["events"][0]["time"]),
            reverse=True
        )

        return render_template("index.html", groups=group_list, ui_path=path)

    if path == "api":
        return send_fake_api_response()
    
        
    raw_body = request.get_data(as_text=True)
    content_type = request.headers.get("Content-Type", "")

    parsed_body = {
        "type": "unknown",
        "content": None
    }

    if request.is_json:
        parsed_body["type"] = "json"
        parsed_body["content"] = request.get_json(silent=True)

    elif "application/x-www-form-urlencoded" in content_type:
        parsed_body["type"] = "form"
        parsed_body["content"] = request.form.to_dict()

    elif "multipart/form-data" in content_type:
        parsed_body["type"] = "multipart"
        parsed_body["content"] = request.form.to_dict()

    else:
        parsed_body["type"] = "raw"
        parsed_body["content"] = raw_body

    entry = {
        "time": datetime.now(ZoneInfo("America/Toronto")).isoformat(),
        "ip": request.remote_addr or "unknown",
        "method": request.method,
        "url": request.url,
        "path": path,
        "host": request.host,
        "content_type": content_type,
        "headers": dict(request.headers),
        "args": request.args.to_dict(),
        "body_raw": raw_body,
        "body_parsed": parsed_body
    }
    # Log the request
    save_request(entry)

    if request.path.startswith("/ui"):
        return "UI ignored", 204

    if request.path == "/favicon.ico":
        return "", 204

    if "image" in request.path:
        return "", 404

    return build_stealth_response()


def check_path(path):
    return path == current_app.config["UI_PATH"]


def send_fake_api_response():
    import time
    import random

    time.sleep(random.uniform(0.2, 1.5))

    responses = [
        {"status": "ok"},
        {"success": True},
        {"count": 1234}
    ]

    # Random response choice
    response_data = random.choice(responses)

    # Create a proper json response
    resp_json = jsonify(response_data)
    resp = make_response(resp_json, 200)

    # Realistic headers 
    resp.headers["Server"] = "nginx/1.18.0"
    resp.headers["X-Powered-By"] = "PHP/7.4"
    resp.headers["Content-Type"] = "application/json"
    return resp

    
def build_stealth_response():
    import random
    import time

    if not config.STEALTH_MODE:
        return "OK", 200

    time.sleep(random.uniform(0.2, 1.5))
    # List of responses
    responses = [
        ("Not Found", 404),
        ("Internal Server Error", 500),
        ("Forbidden", 403),
    ]
    # Pick a random responses
    body, code = random.choice(responses)

    resp = make_response(body, code)
    # Realistic headers 
    resp.headers["Server"] = "nginx/1.18.0"
    resp.headers["X-Powered-By"] = "PHP/7.4"

    return resp


def time_ago(timestamp_str):
    try:
        t = datetime.fromisoformat(timestamp_str)
        now = datetime.now(ZoneInfo("America/Toronto"))

        diff = now - t
        seconds = int(diff.total_seconds())

        if seconds < 60:
            return f"{seconds}s ago"

        minutes = seconds // 60
        if minutes < 60:
            return f"{minutes}m ago"

        hours = minutes // 60
        if hours < 24:
            return f"{hours}h ago"

        days = hours // 24
        return f"{days}d ago"

    except:
        return "?"
