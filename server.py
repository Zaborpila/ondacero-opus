from http.server import BaseHTTPRequestHandler, HTTPServer
import subprocess
import os

STREAM_URL = "https://atres-live.ondacero.es/live/delegaciones/oc/sansebastian/master.m3u8"

PORT = int(os.environ.get("PORT", 10000))

class Handler(BaseHTTPRequestHandler):

    def do_GET(self):

        self.send_response(200)
        self.send_header("Content-Type", "audio/ogg")
        self.end_headers()

        cmd = [
            "ffmpeg",
            "-i", STREAM_URL,
            "-vn",
            "-ac", "1",
            "-c:a", "libopus",
            "-b:a", "16k",
            "-vbr", "on",
            "-compression_level", "10",
            "-application", "voip",
            "-f", "ogg",
            "-"
        ]

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL
        )

        try:
            while True:
                data = process.stdout.read(4096)

                if not data:
                    break

                self.wfile.write(data)

        except:
            process.kill()

server = HTTPServer(("0.0.0.0", PORT), Handler)

print(f"Listening on port {PORT}")

server.serve_forever()
