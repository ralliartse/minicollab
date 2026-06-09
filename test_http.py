import requests

session = requests.Session()
url = "http://127.0.0.1:8000"

get_r = session.get(f"{url}/user/details")
print(f"Get request sent.\nResponse code: {get_r.status_code}")

data = {
    "user": "test-user",
    "pass": "abc123"
}
post_r = session.post(f"{url}/user/login", json=data)
print(f"Post request sent.\nResponse code: {post_r.status_code}")