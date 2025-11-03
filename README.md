# Smart_Process_Monitor_With_Alert_System
# Smart Process Monitor With Alert System

This project is a real-time system monitoring tool built using Python, Flask, and psutil.  
It tracks CPU, memory, disk usage, temperature, network usage, and top processes.  
A beautiful web dashboard displays live system metrics and process information, with auto-updating charts.

This tool is designed as an Operating System subject mini-project to understand **process management**, **system resource monitoring**, **performance analysis**, and **alert handling** concepts.

---

## 🚀 Features

- Live CPU, RAM, and Disk usage monitoring
- Real-time network upload and download speed
- System temperature monitoring (if supported by OS)
- Displays top running processes by CPU usage
- Web dashboard using Flask & Chart.js
- Dark mode toggle
- Tracks system info (OS, cores, uptime)
- Log history saved in CSV
- Alerts supported (Desktop & Email config ready in config file)

---

## 📂 Project Structure

| File | Purpose |
|------|---------|
| `monitor.py` | Main monitoring & web dashboard code |
| `config.json` | Thresholds and alert settings |
| `monitor_log.csv` | Logs of system metrics |
| `requirements.txt` | Required Python libraries |

---

## 🛠️ Technologies Used

- Python 3
- psutil (system data)
- Flask (web interface)
- Chart.js (graphs)
- plyer (desktop alerts)
- JSON config

---

## ⚙️ How It Works

1. Reads settings from **config.json**
2. Continuously collects system metrics
3. Keeps last 20 metric data points in memory for live chart
4. Shows real-time stats in a web UI
5. Logs data to `monitor_log.csv`
6. Checks thresholds and can trigger alerts

---

## 📑 Config File Overview (`config.json`)

Example settings:
```json
"interval_seconds": 5,
"thresholds": { "cpu_percent": 80, "memory_percent": 80, "disk_percent": 90 },
"processes_to_watch": [{"name": "python", "should_be_running": true}],
"alerts": { "desktop": true, "email": { "enabled": false } },
"flask_dashboard": { "host": "127.0.0.1", "port": 5001 }
