from flask import Flask, render_template_string, jsonify
import hashlib
import time
import threading
import os

app = Flask(__name__)
FILE_TO_WATCH = "config.txt"
ALERTS = [] # Храним алерты в памяти (для хакатона сойдет)

# --- HTML Шаблон прямо в коде (без папок templates) ---
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Контроль конфигураций</title>
    <style>
        body { font-family: monospace; background: #1e1e1e; color: #00ff00; padding: 20px; }
        .alert { background: #8b0000; color: white; padding: 10px; margin: 5px 0; border-radius: 5px; animation: flash 1s; }
        @keyframes flash { 0% { background: #ff0000; } 100% { background: #8b0000; } }
        #status { font-size: 24px; font-weight: bold; }
    </style>
</head>
<body>
    <h1>🛡️ Система контроля целостности (HIDS)</h1>
    <div id="status">Статус: <span style="color: #00ff00;">Мониторинг активен...</span></div>
    <h3>Журнал событий:</h3>
    <div id="logs"></div>

    <script>
        // Простой поллинг каждые 2 секунды
        async function fetchAlerts() {
            const res = await fetch('/api/alerts');
            const data = await res.json();
            const logsDiv = document.getElementById('logs');
            const statusDiv = document.getElementById('status');
            
            if (data.length > 0) {
                logsDiv.innerHTML = data.map(a => `<div class="alert">🚨 ${a}</div>`).join('');
                statusDiv.innerHTML = 'Статус: <span style="color: #ff0000;">ОБНАРУЖЕНА АНОМАЛИЯ!</span>';
            }
        }
        setInterval(fetchAlerts, 2000);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_PAGE)

@app.route('/api/alerts')
def get_alerts():
    return jsonify(ALERTS)

def get_hash(filepath):
    if not os.path.exists(filepath): return "NOT_FOUND"
    with open(filepath, "rb") as f: return hashlib.sha256(f.read()).hexdigest()

def monitor():
    baseline = get_hash(FILE_TO_WATCH)
    print(f"[*] Эталон: {baseline}")
    while True:
        time.sleep(2)
        current = get_hash(FILE_TO_WATCH)
        if current != baseline:
            msg = f"Изменен файл: {FILE_TO_WATCH} в {time.strftime('%H:%M:%S')}"
            ALERTS.insert(0, msg) # Добавляем в начало
            print(f"[!] АЛЕРТ: {msg}")
            baseline = current # Обновляем эталон, чтобы не спамить

# Запускаем мониторинг в фоновом потоке
threading.Thread(target=monitor, daemon=True).start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)