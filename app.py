from flask import Flask, render_template_string, jsonify
import pandas as pd
import os
import time

app = Flask(__name__)
LOG_FILE = "violations.csv"

# --- THE "COOL" DASHBOARD HTML/CSS/JS ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI SENTINEL - ADMIN CONSOLE</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Roboto+Mono:wght@300;400&display=swap" rel="stylesheet">
    
    <style>
        :root {
            --neon-blue: #00f3ff;
            --neon-green: #0aff00;
            --neon-red: #ff0055;
            --bg-dark: #050505;
            --card-bg: #111;
        }
        
        body {
            background-color: var(--bg-dark);
            color: #fff;
            font-family: 'Roboto Mono', monospace;
            margin: 0;
            padding: 20px;
            background-image: linear-gradient(0deg, transparent 24%, rgba(0, 255, 255, .03) 25%, rgba(0, 255, 255, .03) 26%, transparent 27%, transparent 74%, rgba(0, 255, 255, .03) 75%, rgba(0, 255, 255, .03) 76%, transparent 77%, transparent), linear-gradient(90deg, transparent 24%, rgba(0, 255, 255, .03) 25%, rgba(0, 255, 255, .03) 26%, transparent 27%, transparent 74%, rgba(0, 255, 255, .03) 75%, rgba(0, 255, 255, .03) 76%, transparent 77%, transparent);
            background-size: 50px 50px;
        }

        h1, h2, h3 {
            font-family: 'Orbitron', sans-serif;
            text-transform: uppercase;
            letter-spacing: 2px;
        }

        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px solid var(--neon-blue);
            padding-bottom: 15px;
            margin-bottom: 30px;
        }

        .header h1 {
            color: var(--neon-blue);
            text-shadow: 0 0 10px var(--neon-blue);
            margin: 0;
        }

        .status-badge {
            background: rgba(0, 243, 255, 0.1);
            border: 1px solid var(--neon-blue);
            color: var(--neon-blue);
            padding: 5px 15px;
            border-radius: 5px;
            box-shadow: 0 0 15px var(--neon-blue);
            animation: pulse 2s infinite;
        }

        /* Stats Grid */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .card {
            background: var(--card-bg);
            border: 1px solid #333;
            border-left: 4px solid var(--neon-blue);
            padding: 20px;
            border-radius: 5px;
            position: relative;
            overflow: hidden;
        }

        .card::before {
            content: '';
            position: absolute;
            top: 0; left: 0; width: 100%; height: 2px;
            background: linear-gradient(90deg, transparent, var(--neon-blue), transparent);
            animation: scan 3s linear infinite;
        }

        .card h3 { font-size: 0.9em; color: #888; margin-top: 0; }
        .card .value { font-size: 2.5em; font-weight: bold; }
        .card.danger { border-left-color: var(--neon-red); }
        .card.danger .value { color: var(--neon-red); text-shadow: 0 0 10px var(--neon-red); }
        .card.success { border-left-color: var(--neon-green); }
        .card.success .value { color: var(--neon-green); text-shadow: 0 0 10px var(--neon-green); }

        /* Tables & Charts */
        .content-grid {
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 20px;
        }

        .panel {
            background: var(--card-bg);
            border: 1px solid #333;
            padding: 20px;
            border-radius: 5px;
        }

        table { width: 100%; border-collapse: collapse; }
        th { text-align: left; color: #888; border-bottom: 1px solid #333; padding: 10px; }
        td { padding: 10px; border-bottom: 1px solid #222; }
        tr:hover { background: rgba(255, 255, 255, 0.05); }
        .violation-red { color: var(--neon-red); }

        @keyframes pulse { 0% { opacity: 1; } 50% { opacity: 0.5; } 100% { opacity: 1; } }
        @keyframes scan { 0% { transform: translateX(-100%); } 100% { transform: translateX(100%); } }

        /* Responsive */
        @media (max-width: 768px) { .content-grid { grid-template-columns: 1fr; } }
    </style>
</head>
<body>

    <div class="header">
        <h1>AI Sentinel <span style="font-size:0.5em">v2.0</span></h1>
        <div class="status-badge">● SYSTEM ONLINE</div>
    </div>

    <div class="stats-grid">
        <div class="card danger">
            <h3>Total Violations</h3>
            <div class="value" id="total-violations">0</div>
        </div>
        <div class="card success">
            <h3>Active Students</h3>
            <div class="value">1</div>
        </div>
        <div class="card">
            <h3>Last Event</h3>
            <div class="value" id="last-time" style="font-size: 1.2em; line-height: 2em;">--:--</div>
        </div>
    </div>

    <div class="content-grid">
        <div class="panel">
            <h2>Real-time Violation Feed</h2>
            <table>
                <thead>
                    <tr>
                        <th>TIMESTAMP</th>
                        <th>VIOLATION TYPE</th>
                        <th>STATUS</th>
                    </tr>
                </thead>
                <tbody id="log-table">
                    </tbody>
            </table>
        </div>
        <div class="panel">
            <h2>Activity Trend</h2>
            <canvas id="activityChart"></canvas>
        </div>
    </div>

    <script>
        // --- CHART SETUP ---
        const ctx = document.getElementById('activityChart').getContext('2d');
        const chart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Attentive', 'Sleeping', 'Looking Away'],
                datasets: [{
                    data: [10, 0, 0],
                    backgroundColor: ['#0aff00', '#ff0055', '#00f3ff'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                plugins: { legend: { position: 'bottom', labels: { color: '#fff' } } }
            }
        });

        // --- DATA FETCHER ---
        function updateDashboard() {
            fetch('/data')
                .then(response => response.json())
                .then(data => {
                    // Update Stats
                    document.getElementById('total-violations').innerText = data.total;
                    if(data.logs.length > 0) {
                        document.getElementById('last-time').innerText = data.logs[0].Timestamp;
                    }

                    // Update Table
                    const tbody = document.getElementById('log-table');
                    tbody.innerHTML = ''; // Clear old rows
                    data.logs.forEach(row => {
                        const tr = document.createElement('tr');
                        tr.innerHTML = `
                            <td>${row.Timestamp}</td>
                            <td class="violation-red">[!] ${row.Violation}</td>
                            <td>${row.Status}</td>
                        `;
                        tbody.appendChild(tr);
                    });

                    // Update Chart (Fake logic for demo: counts violations)
                    // In a real app, you'd calculate these counts from the CSV
                    let sleepCount = data.logs.filter(r => r.Violation.includes('Sleeping')).length;
                    let lookCount = data.logs.filter(r => r.Violation.includes('Looking')).length;
                    let total = data.total;
                    
                    chart.data.datasets[0].data = [20, sleepCount, lookCount];
                    chart.update();
                });
        }

        // Refresh every 2 seconds
        setInterval(updateDashboard, 2000);
        updateDashboard(); // Run once immediately
    </script>
</body>
</html>
"""

# --- ROUTES ---

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/data')
def get_data():
    # Read the CSV to get fresh data
    try:
        if os.path.exists(LOG_FILE):
            df = pd.read_csv(LOG_FILE)
            # Get last 10 rows, reverse order
            recent_logs = df.tail(10).iloc[::-1].to_dict(orient='records')
            total_violations = len(df)
            return jsonify({
                "total": total_violations,
                "logs": recent_logs
            })
    except Exception as e:
        print(e)
    
    return jsonify({"total": 0, "logs": []})

if __name__ == '__main__':
    app.run(debug=True, port=5000)

