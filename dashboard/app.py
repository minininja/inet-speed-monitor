from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import os
import ssl
import urllib.request

DATA_DIR = "/data"
RESULTS_FILE = os.path.join(DATA_DIR, "results.jsonl")

SA_TOKEN = "/var/run/secrets/kubernetes.io/serviceaccount/token"
SA_CA = "/var/run/secrets/kubernetes.io/serviceaccount/ca.crt"
SA_NS = "/var/run/secrets/kubernetes.io/serviceaccount/namespace"


class SpeedTestHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/results":
            self.send_results()
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == "/api/test":
            self.run_speedtest()
        else:
            self.send_error(404)

    def end_headers(self):
        if self.path in ("/", "/index.html"):
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
        super().end_headers()

    def _api(self, method, path, body=None):
        token = open(SA_TOKEN).read().strip()
        ctx = ssl.create_default_context(cafile=SA_CA)
        url = f"https://kubernetes.default.svc{path}"
        req = urllib.request.Request(url, data=body, method=method)
        req.add_header("Authorization", f"Bearer {token}")
        req.add_header("Content-Type", "application/json")
        resp = urllib.request.urlopen(req, context=ctx)
        return json.loads(resp.read())

    def run_speedtest(self):
        try:
            ns = open(SA_NS).read().strip()

            cronjob = self._api("GET", f"/apis/batch/v1/namespaces/{ns}/cronjobs/speedtest")
            job_template = cronjob["spec"]["jobTemplate"]["spec"]

            job_manifest = {
                "apiVersion": "batch/v1",
                "kind": "Job",
                "metadata": {
                    "generateName": "speedtest-manual-",
                    "namespace": ns,
                },
                "spec": job_template,
            }

            self._api("POST", f"/apis/batch/v1/namespaces/{ns}/jobs", json.dumps(job_manifest).encode())

            self.send_response(202)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "started"}).encode())
        except Exception as e:
            self.send_error(500, str(e))

    def send_results(self):
        results = []
        if os.path.exists(RESULTS_FILE):
            with open(RESULTS_FILE, "r") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            results.append(json.loads(line))
                        except json.JSONDecodeError:
                            continue

        results.sort(key=lambda x: x.get("timestamp", ""))

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(results).encode())

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8080), SpeedTestHandler)
    print("Dashboard serving on port 8080")
    server.serve_forever()
