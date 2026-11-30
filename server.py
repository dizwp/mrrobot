from flask import Flask, request, jsonify, render_template_string
import time

app = Flask(__name__)
BASELINES = {}   # {host: {путь: хеш}} - эталон, первый отчёт агента
LAST_SEEN = {}   # {host: время последнего отчёта}
ALERTS = []

HTML = """
<!DOCTYPE html><html><head><meta charset="utf-8"><title>Контроль конфигураций</title>
<style>
 body{font-family:monospace;background:#1e1e1e;color:#0f0;padding:20px}
 .alert{background:#8b0000;color:#fff;padding:8px;margin:4px 0;border-radius:5px}
 .on{color:#0f0}.off{color:#f55}
</style></head><body>
<h1>🛡️ Контроль конфигураций</h1>
<h3>Узлы:</h3><div id="hosts"></div>
<h3>Журнал событий:</h3><div id="logs"></div>
<script>
async function load(){
  const h = await (await fetch('/api/hosts')).json();
  document.getElementById('hosts').innerHTML = h.map(x =>
    `<div>${x.online ? '<span class="on">●</span>' : '<span class="off">●</span>'} ${x.host}</div>`).join('');
  const a = await (await fetch('/api/alerts')).json();
  document.getElementById('logs').innerHTML = a.map(x =>
    `<div class="alert">🚨 [${x.time}] ${x.host}: ${x.path}<br>было: ${x.old}<br>стало: ${x.new}</div>`).join('');
}
setInterval(load, 2000); load();
</script></body></html>
"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/report', methods=['POST'])
def report():
    data = request.get_json()
    host, files = data['host'], data['files']
    LAST_SEEN[host] = time.time()
    base = BASELINES.setdefault(host, dict(files))  # первый отчёт = эталон
    for path, h in files.items():
        if base.get(path) != h:
            ALERTS.insert(0, {
                "host": host, "path": path,
                "old": (base.get(path) or "нет")[:12],
                "new": h[:12],
                "time": time.strftime('%H:%M:%S')})
            print(f"[!] {host}: изменён {path}")
            base[path] = h
    return jsonify(ok=True)

@app.route('/api/alerts')
def alerts():
    return jsonify(ALERTS)

@app.route('/api/hosts')
def hosts():
    return jsonify([{"host": h, "online": time.time() - t < 15}
                    for h, t in LAST_SEEN.items()])

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)