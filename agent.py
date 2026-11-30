import hashlib, os, socket, time, requests

SERVER = "http://127.0.0.1:5000/api/report"   # адрес вашего сервера
FILES = ["config.txt"]
INTERVAL = 5

def get_hash(path):
    if not os.path.exists(path):
        return "NOT_FOUND"
    try:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except PermissionError:
        return "NO_ACCESS"

while True:
    payload = {"host": socket.gethostname(),
               "files": {p: get_hash(p) for p in FILES}}
    try:
        requests.post(SERVER, json=payload, timeout=5)
    except requests.RequestException as e:
        print("Сервер недоступен:", e)
    time.sleep(INTERVAL)