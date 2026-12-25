"""WooCommerce 12138 shared seed/API. Made-up disposable account only.
Seed (docker/setup.sh): WP 6.8.1 + Woo 9.9.5, prices incl tax, 10% US:CA
standard rate (report omits rate), $16 product. Readback: WC REST orders."""
import base64, json, time, urllib.request, urllib.error
PORT = 12938
BASE = f"http://127.0.0.1:{PORT}"
APP_URL = f"http://10.0.2.2:{PORT}"
USER, PASS = "parity", "parity-madeup-pass-123"
_seed = None

def _req(method, path, body=None, auth=True):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method,
        headers={"Content-Type": "application/json"})
    if auth and _seed:
        tok = base64.b64encode(f"{USER}:{_seed['app_password']}".encode()).decode()
        r.add_header("Authorization", f"Basic {tok}")
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            raw = resp.read().decode()
            return resp.status, json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        try: return e.code, json.loads(raw)
        except Exception: return e.code, {"raw": raw[:500]}

def seed():
    """Wait for init container seed, then delete all orders (reset per arm)."""
    global _seed
    t = time.time()
    while time.time() - t < 900:
        try:
            with urllib.request.urlopen(BASE + "/parity-seed.json", timeout=10) as r:
                _seed = json.loads(r.read().decode())
            break
        except Exception as e:
            print("waiting seed", e, flush=True); time.sleep(5)
    if not _seed:
        raise RuntimeError("seed file never appeared (init container failed?)")
    print("seed product", _seed["product_id"], flush=True)
    st, prod = _req("GET", f"/wp-json/wc/v3/products/{_seed['product_id']}")
    print("product check", st, json.dumps(prod)[:600], flush=True)
    if st != 200:
        raise RuntimeError(f"product readback failed {st} {prod}")
    # reset: delete every existing order
    st, orders = _req("GET", "/wp-json/wc/v3/orders?per_page=100&status=any")
    print("orders before reset", st, len(orders) if isinstance(orders, list) else orders, flush=True)
    if isinstance(orders, list):
        for o in orders:
            print("delete order", o["id"], _req("DELETE", f"/wp-json/wc/v3/orders/{o['id']}?force=true")[0], flush=True)
    return get()

def get():
    st, orders = _req("GET", "/wp-json/wc/v3/orders?per_page=100&status=any&orderby=date&order=desc")
    print("orders readback", st, flush=True)
    if not isinstance(orders, list) or not orders:
        return {"total": None}
    for o in orders:
        print("order", o["id"], "status", o.get("status"), "total", o.get("total"),
              "total_tax", o.get("total_tax"), "created_via", o.get("created_via"),
              "line_items", [(li.get("product_id"), li.get("quantity"), li.get("subtotal"), li.get("total"), li.get("total_tax")) for li in o.get("line_items", [])],
              flush=True)
    return {"total": str(orders[0].get("total"))}

def probe():
    """Diagnostic only (website kill-check run): REST order variants to learn
    server math. Not proof. Orders deleted by next seed() reset."""
    pid = _seed["product_id"]
    variants = [
        ("qty2-one-line", {"line_items": [{"product_id": pid, "quantity": 2}]}),
        ("two-lines-qty1", {"line_items": [{"product_id": pid, "quantity": 1},
                                           {"product_id": pid, "quantity": 1}]}),
        ("qty2-dp8", {"dp": 8, "line_items": [{"product_id": pid, "quantity": 2}]}),
        ("qty2-billing-ca", {"billing": {"country": "US", "state": "CA", "postcode": "90001"},
                             "line_items": [{"product_id": pid, "quantity": 2}]}),
        ("two-lines-billing-ca", {"billing": {"country": "US", "state": "CA", "postcode": "90001"},
                                  "line_items": [{"product_id": pid, "quantity": 1},
                                                 {"product_id": pid, "quantity": 1}]}),
    ]
    out = {}
    for name, body in variants:
        body = dict(body, status="pending", customer_note=f"probe-{name}")
        st, o = _req("POST", "/wp-json/wc/v3/orders", body)
        print("PROBE", name, st, o.get("id"), "total", o.get("total"),
              "total_tax", o.get("total_tax"),
              "lines", [(li.get("quantity"), li.get("subtotal"), li.get("total"), li.get("total_tax")) for li in o.get("line_items", [])] if isinstance(o, dict) else o,
              flush=True)
        out[name] = o.get("total") if isinstance(o, dict) else None
    return out
