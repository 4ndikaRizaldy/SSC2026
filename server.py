from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import socket
import os
import sys

# Lokasi berkas data lokal
DATA_DIR = os.path.dirname(os.path.abspath(__file__))
TEAMS_FILE = os.path.join(DATA_DIR, 'data_teams.json')
SETTINGS_FILE = os.path.join(DATA_DIR, 'data_settings.json')

# Data di memori
teams_data = []
view_mode = {"mode": "all"}
competition_mode = {"mode": "reguler"} # 'reguler' atau 'final'

def load_persisted_data():
    global teams_data, view_mode, competition_mode
    # Muat data tim
    if os.path.exists(TEAMS_FILE):
        try:
            with open(TEAMS_FILE, 'r', encoding='utf-8') as f:
                teams_data = json.load(f)
                print(f"[INFO] Dimuat {len(teams_data)} data tim dari {TEAMS_FILE}")
        except Exception as e:
            print(f"[WARN] Gagal membaca data_teams.json: {e}")
            teams_data = []
    
    # Muat pengaturan
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                settings = json.load(f)
                view_mode = settings.get('view_mode', {"mode": "all"})
                competition_mode = settings.get('competition_mode', {"mode": "reguler"})
                print(f"[INFO] Pengaturan dimuat: view_mode={view_mode.get('mode')}, competition_mode={competition_mode.get('mode')}")
        except Exception as e:
            print(f"[WARN] Gagal membaca data_settings.json: {e}")

def save_teams_to_file():
    try:
        with open(TEAMS_FILE, 'w', encoding='utf-8') as f:
            json.dump(teams_data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"[ERROR] Gagal menyimpan data_teams.json: {e}")

def save_settings_to_file():
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump({
                "view_mode": view_mode,
                "competition_mode": competition_mode
            }, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"[ERROR] Gagal menyimpan data_settings.json: {e}")

class Handler(SimpleHTTPRequestHandler):
    def send_cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self):
        # Default route ke index.html
        if self.path == '/' or self.path == '':
            self.path = '/index.html'

        if self.path == '/api/teams':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps(teams_data).encode('utf-8'))
        elif self.path == '/api/view-mode':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps(view_mode).encode('utf-8'))
        elif self.path == '/api/competition-mode':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps(competition_mode).encode('utf-8'))
        elif self.path == '/api/system-info':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_cors_headers()
            self.end_headers()
            info = {
                "ip": get_ip_address(),
                "port": 8000,
                "teams_count": len(teams_data),
                "view_mode": view_mode.get('mode', 'all'),
                "competition_mode": competition_mode.get('mode', 'reguler'),
                "status": "online"
            }
            self.wfile.write(json.dumps(info).encode('utf-8'))
        else:
            super().do_GET()

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length) if content_length > 0 else b'{}'
        try:
            json_data = json.loads(post_data.decode('utf-8'))
        except Exception:
            json_data = {}

        if self.path == '/api/teams':
            global teams_data
            teams_data = json_data
            save_teams_to_file()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "count": len(teams_data)}).encode('utf-8'))
        elif self.path == '/api/view-mode':
            global view_mode
            view_mode = json_data
            save_settings_to_file()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "mode": view_mode}).encode('utf-8'))
        elif self.path == '/api/competition-mode':
            global competition_mode
            competition_mode = json_data
            save_settings_to_file()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "mode": competition_mode}).encode('utf-8'))
        elif self.path == '/api/reset':
            teams_data = []
            view_mode = {"mode": "all"}
            save_teams_to_file()
            save_settings_to_file()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({"status": "reset_success"}).encode('utf-8'))
        else:
            self.send_response(404)
            self.send_cors_headers()
            self.end_headers()

def get_ip_address():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0)
        s.connect(('10.255.255.255', 1))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            hostname = socket.gethostname()
            ip = socket.gethostbyname(hostname)
            if ip.startswith('127.'):
                import subprocess
                result = subprocess.run(['ipconfig'], capture_output=True, text=True, shell=True)
                lines = result.stdout.split('\n')
                for line in lines:
                    if 'IPv4' in line:
                        for prefix in ['192.168.', '10.', '172.']:
                            if prefix in line:
                                return line.split(':')[-1].strip()
            return ip
        except Exception:
            return '127.0.0.1'

if __name__ == '__main__':
    # Pastikan current working directory sesuai dengan lokasi server.py
    os.chdir(DATA_DIR)
    load_persisted_data()

    port = 8000
    local_ip = get_ip_address()
    
    print("=" * 55)
    print(" 🚀 SISTEM TERPADU SSC 2026 - SERVER AKTIF")
    print(" SMKS PLUS NURUL HAKIM KEDIRI")
    print("=" * 55)
    print(f" 🏠 Portal Utama  : http://localhost:{port}")
    print(f" 🌐 Akses Jaringan: http://{local_ip}:{port}")
    print(f" 🎛️ Admin Panel   : http://localhost:{port}/admin.html")
    print(f" 📊 Leaderboard   : http://localhost:{port}/leaderboard.html")
    print(f" ⏱️ Timer Lomba   : http://localhost:{port}/timer.html")
    print(f" 🎯 Lucky Number  : http://localhost:{port}/wordwall.html")
    print(f" 🏆 Panggung Juara: http://localhost:{port}/juara.html")
    print(f" 📺 Display Skor  : http://localhost:{port}/display.html")
    print("=" * 55)
    print(" Tekan Ctrl+C untuk menghentikan server.\n")
    
    server = HTTPServer(('0.0.0.0', port), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] Server dihentikan.")
        server.server_close()