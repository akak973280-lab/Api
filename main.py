import json
import urllib.parse
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Parse query string
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        json_data = params.get('JsonData', [''])[0]

        if not json_data:
            self._send_json(400, {"error": "JsonData required"})
            return

        try:
            data = json.loads(json_data)
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Invalid JsonData"})
            return

        if not isinstance(data, dict) or not data.get('MID') or not data.get('ORDERID'):
            self._send_json(400, {"error": "Invalid JsonData"})
            return

        payload = json.dumps({
            "MID": data['MID'],
            "ORDERID": data['ORDERID']
        })
        url = "https://securegw.paytm.in/order/status?JsonData=" + urllib.parse.quote(payload)

        req = urllib.request.Request(url, headers={"Accept": "application/json"})

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                status = resp.status
                body = resp.read().decode('utf-8')
                self._send_json(status or 200, body, raw=True)
        except urllib.error.HTTPError as e:
            body = e.read().decode('utf-8')
            self._send_json(e.code, body, raw=True)
        except Exception as e:
            self._send_json(502, {"error": str(e)})

    def _send_json(self, status, body, raw=False):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        if raw:
            self.wfile.write(body.encode('utf-8'))
        else:
            self.wfile.write(json.dumps(body).encode('utf-8'))

    def log_message(self, format, *args):
        pass  # silence logs


if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', 8000), Handler)
    print("Server running on port 8000")
    server.serve_forever()