from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import os

# Simpan data di memori (akan hilang saat server mati)
teams_data = []

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/teams':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(teams_data).encode())
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == '/api/teams':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            global teams_data
            try:
                teams_data = json.loads(post_data.decode())
            except:
                pass
            self.send_response(200)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(b'OK')
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == '__main__':
    print("Server jalan di http://localhost:8000")
    print("Untuk akses dari perangkat lain, buka: http://192.168.10.178:8000")
    HTTPServer(('0.0.0.0', 8000), Handler).serve_forever()