from http.server import HTTPServer, SimpleHTTPRequestHandler
import json

# Data disimpan di memori
teams_data = []
view_mode = {"mode": "all"}

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/teams':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(teams_data).encode())
        elif self.path == '/api/view-mode':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(view_mode).encode())
        else:
            super().do_GET()

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        try:
            json_data = json.loads(post_data.decode())
        except:
            json_data = {}

        if self.path == '/api/teams':
            global teams_data
            teams_data = json_data
            self.send_response(200)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(b'OK')
        elif self.path == '/api/view-mode':
            global view_mode
            view_mode = json_data
            self.send_response(200)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(b'OK')
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == '__main__':
    print("🚀 Server berjalan di http://localhost:8000")
    print("➡️ Buka http://192.168.10.133:8000/admin.html untuk mulai")
    HTTPServer(('0.0.0.0', 8000), Handler).serve_forever()