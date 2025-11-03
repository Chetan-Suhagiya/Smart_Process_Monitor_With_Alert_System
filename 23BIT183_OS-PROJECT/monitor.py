import psutil
import platform
import json
import time
from flask import Flask, jsonify, render_template_string
from datetime import datetime

app = Flask(__name__)
history = []

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Smart Process Monitor — Live</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: var(--bg);
            color: var(--text);
            text-align: center;
            padding: 20px;
            transition: all 0.3s ease;
        }
        :root {
            --bg: #f5f5f5;
            --text: #222;
            --card: #fff;
            --accent: #007bff;
        }
        .dark {
            --bg: #121212;
            --text: #e0e0e0;
            --card: #1e1e1e;
            --accent: #1e90ff;
        }
        h1 { color: var(--accent); }
        .metrics {
            display: flex;
            justify-content: space-around;
            flex-wrap: wrap;
            margin: 20px;
        }
        .card {
            background: var(--card);
            padding: 20px;
            margin: 10px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.2);
            width: 25%;
        }
        canvas {
            background: var(--card);
            border-radius: 12px;
            padding: 10px;
            margin-top: 20px;
        }
        table {
            margin: 20px auto;
            border-collapse: collapse;
            width: 80%;
            background: var(--card);
            border-radius: 10px;
            overflow: hidden;
        }
        th, td {
            padding: 10px;
            border-bottom: 1px solid #444;
        }
        th {
            background: var(--accent);
            color: white;
        }
        button {
            background: var(--accent);
            color: white;
            border: none;
            padding: 8px 14px;
            border-radius: 8px;
            cursor: pointer;
            margin-top: 8px;
        }
        button:hover {
            opacity: 0.9;
        }
        .sysinfo {
            background: var(--card);
            margin: 20px auto;
            padding: 15px;
            border-radius: 10px;
            width: 70%;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            text-align: left;
        }
        .sysinfo h3 {
            color: var(--accent);
            text-align: center;
        }
    </style>
</head>
<body>
    <h1>Smart Process Monitor - Live</h1>
    <p>Polling every 5 seconds</p>
    <button onclick="toggleTheme()">Dark Mode</button>

    <div class="metrics">
        <div class="card"><h2>CPU</h2><p id="cpu">--%</p></div>
        <div class="card"><h2>Memory</h2><p id="memory">--%</p></div>
        <div class="card"><h2>Disk</h2><p id="disk">--%</p></div>
        <div class="card"><h2>Temperature</h2><p id="temp">-- °C</p></div>
        <div class="card"><h2>Upload</h2><p id="upload">-- KB/s</p></div>
        <div class="card"><h2>Download</h2><p id="download">-- KB/s</p></div>
    </div>

    <div class="sysinfo" id="sysinfo">
        <h3>System Info</h3>
        <p><b>Uptime:</b> <span id="uptime">--</span></p>
        <p><b>OS:</b> <span id="osinfo">--</span></p>
        <p><b>Machine:</b> <span id="machine">--</span></p>
        <p><b>Cores:</b> <span id="cores">--</span></p>
    </div>

    <canvas id="chart" width="900" height="320"></canvas>

    <h2>Top CPU Processes</h2>
    <table id="procTable">
        <tr><th>PID</th><th>Name</th><th>CPU %</th><th>Memory %</th></tr>
    </table>

    <script>
        const ctx = document.getElementById('chart').getContext('2d');
        const chart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [
                    { label: 'CPU %', data: [], borderColor: 'red', fill: false, tension: 0.3 },
                    { label: 'Memory %', data: [], borderColor: 'green', fill: false, tension: 0.3 },
                    { label: 'Disk %', data: [], borderColor: 'blue', fill: false, tension: 0.3 }
                ]
            },
            options: { scales: { y: { min: 0, max: 100 } } }
        });

        function toggleTheme() {
            document.body.classList.toggle('dark');
        }

        async function fetchData() {
            const res = await fetch('/data');
            const data = await res.json();
            const latest = data.history[data.history.length - 1];

            // Metrics
            document.getElementById('cpu').innerText = latest.cpu + '%';
            document.getElementById('memory').innerText = latest.memory + '%';
            document.getElementById('disk').innerText = latest.disk + '%';
            document.getElementById('upload').innerText = latest.upload.toFixed(2) + ' KB/s';
            document.getElementById('download').innerText = latest.download.toFixed(2) + ' KB/s';
            document.getElementById('temp').innerText = latest.temp ? latest.temp + ' °C' : 'N/A';

            // System Info
            document.getElementById('uptime').innerText = data.sysinfo.uptime;
            document.getElementById('osinfo').innerText = data.sysinfo.os;
            document.getElementById('machine').innerText = data.sysinfo.machine;
            document.getElementById('cores').innerText = data.sysinfo.cores;

            // Graph
            chart.data.labels.push(new Date(latest.timestamp).toLocaleTimeString());
            chart.data.datasets[0].data.push(latest.cpu);
            chart.data.datasets[1].data.push(latest.memory);
            chart.data.datasets[2].data.push(latest.disk);
            if (chart.data.labels.length > 20) {
                chart.data.labels.shift();
                chart.data.datasets.forEach(ds => ds.data.shift());
            }
            chart.update();

            // Top Processes
            const procTable = document.getElementById('procTable');
            procTable.innerHTML = '<tr><th>PID</th><th>Name</th><th>CPU %</th><th>Memory %</th></tr>';
            latest.top_processes.forEach(p => {
                const row = `<tr><td>${p.pid}</td><td>${p.name}</td><td>${p.cpu}</td><td>${p.mem}</td></tr>`;
                procTable.innerHTML += row;
            });
        }

        setInterval(fetchData, 5000);
        fetchData();
    </script>
</body>
</html>
"""

prev_net = psutil.net_io_counters()
prev_time = time.time()

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/data')
def get_data():
    global prev_net, prev_time

    psutil.cpu_percent(interval=None)
    time.sleep(0.5)
    cpu = psutil.cpu_percent(interval=None)
    memory = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent

    # Temperature
    temp = None
    try:
        temps = psutil.sensors_temperatures()
        if temps:
            for _, entries in temps.items():
                if entries:
                    temp = round(entries[0].current, 1)
                    break
    except Exception:
        pass

    # Network
    now_net = psutil.net_io_counters()
    now_time = time.time()
    elapsed = now_time - prev_time
    upload_speed = (now_net.bytes_sent - prev_net.bytes_sent) / elapsed / 1024
    download_speed = (now_net.bytes_recv - prev_net.bytes_recv) / elapsed / 1024
    prev_net, prev_time = now_net, now_time

    # Top Processes (cleaned up)
    time.sleep(0.2)
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            pid = proc.info['pid']
            name = proc.info['name'] or "Unknown"
            cpu_val = round(proc.info['cpu_percent'], 1)
            mem = round(proc.info['memory_percent'], 1)

            # Skip invalid/system processes or unrealistic values
            if pid == 0 or cpu_val < 0 or cpu_val > 100:
                continue

            processes.append({'pid': pid, 'name': name, 'cpu': cpu_val, 'mem': mem})
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    processes = sorted(processes, key=lambda p: p['cpu'], reverse=True)[:5]

    # Uptime and OS Info
    boot_time = datetime.fromtimestamp(psutil.boot_time())
    uptime_seconds = (datetime.now() - boot_time).total_seconds()
    uptime_str = f"{int(uptime_seconds // 3600)}h {int((uptime_seconds % 3600) // 60)}m"

    sysinfo = {
        "uptime": uptime_str,
        "os": f"{platform.system()} {platform.release()}",
        "machine": platform.machine(),
        "cores": psutil.cpu_count(logical=True)
    }

    entry = {
        'timestamp': datetime.now().isoformat(),
        'cpu': round(cpu, 1),
        'memory': round(memory, 1),
        'disk': round(disk, 1),
        'temp': temp,
        'upload': upload_speed,
        'download': download_speed,
        'top_processes': processes
    }

    history.append(entry)
    if len(history) > 20:
        history.pop(0)

    return jsonify({"history": history, "sysinfo": sysinfo})


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001, debug=False)
