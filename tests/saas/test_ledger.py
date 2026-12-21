import json
import tempfile
import threading
import unittest
from pathlib import Path
from http.client import HTTPConnection

import ledger


class LedgerTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "ledger.db"
        self.server = ledger.start(path, 0)
        self.addCleanup(self.server.server_close)
        threading.Thread(target=self.server.serve_forever, args=(0.02,), daemon=True).start()
        self.addCleanup(self.server.shutdown)
        self.a, self.b = self.server.sessions
        self.entry = dict(reference="March", cents=8000, key="task-001")

    def call(self, token, body=None, **extra):
        c = HTTPConnection(*self.server.server_address, timeout=3)
        self.addCleanup(c.close)
        headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json", **extra}
        c.request("GET" if body is None else "POST", "/entries", None if body is None else json.dumps(body), headers)
        response = c.getresponse()
        self.assertEqual(response.getheader("Cache-Control"), "no-store")
        return response.status, json.loads(response.read())

    def test_auth(self):
        for body in (None, self.entry):
            self.assertEqual(self.call("unknown", body)[0], 401)

    def test_workspace(self):
        self.assertEqual(self.call(self.a, self.entry)[0], 201)
        self.assertEqual(self.call(self.b)[1]["entries"], [])
        self.assertEqual(self.call(self.b, dict(self.entry, workspace="A"))[0], 400)
        self.assertEqual(self.call(self.b, dict(self.entry, cents=300))[0], 201)
        self.assertEqual(self.call(self.a)[1]["balance"], 8000)

    def test_refund(self):
        self.call(self.a, self.entry)
        self.call(self.a, dict(self.entry, key="task-002", cents=-2000))
        self.assertEqual(self.call(self.a)[1]["balance"], 6000)

    def test_retry(self):
        for expected in (201, 200):
            self.assertEqual(self.call(self.a, self.entry)[0], expected)
        self.assertEqual(self.call(self.a, dict(self.entry, cents=1))[0], 409)
        self.assertEqual(len(self.call(self.a)[1]["entries"]), 1)

    def test_validation(self):
        self.assertEqual(self.call(self.a, dict(self.entry, reference="a\nb"))[0], 400)
        for value in (True, 0, 0.2, None, 10**12):
            self.assertEqual(self.call(self.a, dict(self.entry, cents=value))[0], 400)
        self.assertEqual(self.call(self.a, dict(self.entry, reference="  "))[0], 400)
        self.assertEqual(self.call(self.a, self.entry, **{"Content-Type":"text/plain"})[0], 415)
        self.assertEqual(self.call(self.a, dict(self.entry, reference="x"*5000))[0], 413)

    def test_unknown_route_and_incomplete_request(self):
        for route, code in (("/not-found", 404), ("/entries", 400)):
            connection = HTTPConnection(*self.server.server_address, timeout=3)
            self.addCleanup(connection.close)
            connection.request("POST", route, "{" if code == 400 else None, {"Authorization": "Bearer " + self.a,
                                                     "Content-Type": "application/json"})
            response = connection.getresponse()
            self.assertEqual(response.status, code)
            self.assertEqual(json.loads(response.read()), {})

    def test_revocation(self):
        self.assertEqual(self.call(self.a)[0], 200)
        c = HTTPConnection(*self.server.server_address, timeout=3)
        self.addCleanup(c.close)
        c.request("POST", "/logout", headers={"Authorization":"Bearer "+self.a})
        self.assertEqual(c.getresponse().status, 200)
        self.assertEqual(self.call(self.a)[0], 401)
        self.assertEqual(self.call(self.b)[0], 200)

    def test_expiry(self):
        from unittest.mock import patch
        with patch("ledger.time.monotonic", return_value=10**15):
            self.assertEqual(self.call(self.a)[0], 401)

    def test_concurrent_retries(self):
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(4) as pool:
            statuses = list(pool.map(lambda _: self.call(self.a, self.entry)[0], range(4)))
        self.assertEqual(sorted(statuses), [200,200,200,201])
        self.assertEqual(self.call(self.a)[1]["balance"], 8000)

    def test_restart(self):
        self.call(self.a, self.entry)
        earlier = self.server
        self.server = ledger.start(earlier.path, 0)
        self.addCleanup(self.server.server_close)
        threading.Thread(target=self.server.serve_forever, args=(0.02,), daemon=True).start()
        self.addCleanup(self.server.shutdown)
        self.assertEqual(self.call(self.a)[0], 401)
        first = next(iter(self.server.sessions))
        self.assertEqual(self.call(first, self.entry)[0], 200)
        self.assertEqual(self.call(first)[1]["balance"], 8000)

    def test_recent_page_and_total(self):
        for i in range(26):
            self.call(self.a, dict(self.entry, key=f"order-{i:03}", cents=1))
        result = self.call(self.a)[1]
        self.assertEqual(len(result["entries"]), 25)
        self.assertEqual(result["balance"], 26)

    def test_headers(self):
        c = HTTPConnection(*self.server.server_address, timeout=3)
        self.addCleanup(c.close)
        c.request("GET", "/")
        response = c.getresponse()
        self.assertIn("frame-ancestors 'none'", response.getheader("Content-Security-Policy"))
        self.assertNotIn(self.a, response.read().decode())
