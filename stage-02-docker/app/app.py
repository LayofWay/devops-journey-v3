import os
import socket
import html
from flask import Flask
import psycopg2

app = Flask(__name__)

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_NAME = os.getenv('DB_NAME', 'appdb')
DB_USER = os.getenv('DB_USER', 'appuser')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'SecurePass123!')

PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>GitOps Platform — Live</title>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
    background:linear-gradient(135deg,#0f0c29,#302b63,#24243e); color:#e0e0e0;
    min-height:100vh; display:flex; align-items:center; justify-content:center; padding:20px; }
  .card { background:rgba(255,255,255,0.05); backdrop-filter:blur(10px);
    border:1px solid rgba(255,255,255,0.1); border-radius:20px; padding:40px;
    max-width:720px; width:100%; box-shadow:0 20px 60px rgba(0,0,0,0.5); }
  .live { display:inline-flex; align-items:center; gap:8px; font-size:13px; color:#4ade80;
    border:1px solid #4ade8055; padding:5px 12px; border-radius:20px; margin-bottom:24px; }
  .dot { width:8px; height:8px; background:#4ade80; border-radius:50%; animation:pulse 1.5s infinite; }
  @keyframes pulse { 0%,100%{opacity:1;} 50%{opacity:0.3;} }
  h1 { font-size:28px; margin-bottom:8px; background:linear-gradient(90deg,#60a5fa,#a78bfa);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
  .subtitle { color:#9ca3af; font-size:14px; margin-bottom:28px; }
  .message { font-size:20px; line-height:1.5; padding:20px; background:rgba(96,165,250,0.1);
    border-left:4px solid #60a5fa; border-radius:8px; margin-bottom:28px; }
  .stack { display:flex; flex-wrap:wrap; gap:8px; margin-bottom:28px; }
  .badge { font-size:12px; padding:6px 12px; background:rgba(255,255,255,0.08);
    border-radius:8px; border:1px solid rgba(255,255,255,0.1); }
  .footer { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;
    gap:12px; font-size:13px; color:#9ca3af; }
  .links a { color:#fff; background:rgba(96,165,250,0.2); border:1px solid #60a5fa55;
    padding:8px 16px; border-radius:8px; text-decoration:none; margin-left:10px; transition:background .2s; }
  .links a:hover { background:rgba(96,165,250,0.45); }
  .pod { font-family:monospace; color:#a78bfa; }
</style>
</head>
<body>
  <div class="card">
    <div class="live"><span class="dot"></span> LIVE · Deployed via GitOps</div>
    <h1>🚀 Self-Managed k3s GitOps Platform</h1>
    <div class="subtitle">Terraform → Ansible → k3s → ArgoCD → Prometheus/Grafana · HTTPS · Email alerting</div>
    <div class="message">__MESSAGE__</div>
    <div class="stack">
      <span class="badge">☁️ Selectel</span><span class="badge">🏗️ Terraform</span>
      <span class="badge">⚙️ Ansible</span><span class="badge">☸️ k3s</span>
      <span class="badge">🔄 ArgoCD</span><span class="badge">📊 Prometheus</span>
      <span class="badge">📈 Grafana</span><span class="badge">🔔 Alertmanager</span>
      <span class="badge">🔒 cert-manager</span>
    </div>
    <div class="footer">
      <span>Served by pod: <span class="pod">__HOSTNAME__</span></span>
      <span class="links">
        <a href="https://argocd.my-devops-site.ru">ArgoCD</a>
        <a href="https://grafana.my-devops-site.ru">Grafana</a>
      </span>
    </div>
  </div>
</body>
</html>"""

@app.route('/')
def hello():
    msg = os.getenv('WELCOME_MESSAGE', '🚀 CI/CD работает!')
    return PAGE.replace('__MESSAGE__', html.escape(msg)).replace('__HOSTNAME__', socket.gethostname())

@app.route('/db-check')
def db_check():
    try:
        conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASSWORD)
        conn.close()
        return "✅ Соединение с PostgreSQL успешно установлено!"
    except Exception as e:
        return f"❌ Ошибка подключения к БД: {str(e)}"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
