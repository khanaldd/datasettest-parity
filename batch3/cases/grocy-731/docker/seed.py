#!/usr/bin/env python3
"""Draft seed — NOT run. Verify Grocy 3.3.2 API field names first.
Env: GROCY_URL (e.g. http://127.0.0.1:9410), GROCY_API_KEY, GROCY_PASSWORD (account creation is manual/web; password only from env).
Seed needs: location Pantry, quantity unit Piece/Gram as applicable; create shopping_lists Weekend + default check; no product Parity Oats 731 (must not pre-exist).
"""
import os, json, urllib.request
base=os.environ["GROCY_URL"].rstrip("/"); key=os.environ["GROCY_API_KEY"]
def post(entity, payload):
    req=urllib.request.Request(f"{base}/api/objects/{entity}", data=json.dumps(payload).encode(),
        headers={"Content-Type":"application/json","GROCY-API-KEY":key}, method="POST")
    with urllib.request.urlopen(req) as r: return json.load(r)
# TODO at prove time: idempotent create-if-absent for the entities above; print created ids (incl. Weekend/default list ids for 731).
print("draft only")
