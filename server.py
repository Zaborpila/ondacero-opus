from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import subprocess
import os

STREAM_URL = "https://atres-live.ondacero.es/live/delegaciones/oc/sansebastian/master.m3u8"

PORT = int(os.environ.get("PORT", 10000))

class Handler(BaseHTTPRequestHandler):

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):

        # Health check para Render
        if self.path == "/":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")
            return

        # Stream de radio
        if self.path != "/radio":
            self.send_error(404)
            return

        self.send_response(200)
        self.send_header("Content-Type", "audio/ogg")
        self.end_headers()

        cmd = [
            "ffmpeg",
            "-reconnect", "1",
            "-reconnect_streamed", "1",
            "-reconnect_at_eof", "1",
            "-reconnect_delay_max", "5",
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

        print("Starting FFmpeg")

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=None
        )

        try:
            while True:
                data = process.stdout.read(4096)

                if not data:
                    break

                self.wfile.write(data)

        except Exception as e:
            print(f"Client disconnected: {e}")
            process.kill()

server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)

print(f"Listening on port {PORT}")

server.serve_forever()
