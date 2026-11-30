"""Minimal client for the DecaPlants hackathon API (stdlib only).

    from deca_client import Deca
    api = Deca.from_token_file("../YOUR_TOKEN.txt")
    print(api.status())
    r = api.lab(dict(T=80, eq_B=1.1, solvent=3.0, t_dose=1.0, cat=1.0), note="baseline replicate")
    job = api.pilot({...}, note="...")      # returns status 'running'
    api.wait(job["id"])                      # polls until done (pilot: ~90 min)
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request


class Deca:
    def __init__(self, base_url: str, token: str):
        self.base = base_url.rstrip("/")
        self.token = token

    @classmethod
    def from_token_file(cls, path: str) -> "Deca":
        kv = {}
        for line in open(path, encoding="utf-8"):
            if ":" in line:
                k, v = line.split(":", 1)
                kv[k.strip()] = v.strip()
        return cls(kv["api_url"], kv["token"])

    def _req(self, method: str, path: str, body: dict | None = None) -> dict:
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method, headers={
            "Authorization": f"Bearer {self.token}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"{e.code}: {e.read().decode()}") from None

    def status(self) -> dict:
        return self._req("GET", "/v1/status")

    def history(self) -> dict:
        return self._req("GET", "/v1/history")

    def lab(self, conditions: dict, note: str = "") -> dict:
        return self._req("POST", "/v1/lab", {"conditions": conditions, "note": note})

    def pilot(self, conditions: dict, note: str = "") -> dict:
        return self._req("POST", "/v1/pilot", {"conditions": conditions, "note": note})

    def get(self, exp_id: int) -> dict:
        return self._req("GET", f"/v1/experiments/{exp_id}")

    def wait(self, exp_id: int, poll_s: float = 60.0) -> dict:
        while True:
            r = self.get(exp_id)
            if r["status"] == "done":
                return r
            time.sleep(poll_s)
