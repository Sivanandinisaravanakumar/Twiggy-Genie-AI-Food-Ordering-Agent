"""Twiggy commerce + MCP server (Streamable HTTP at /mcp)."""
import json, math, os, secrets, sqlite3, time
from datetime import datetime, timedelta, timezone
from typing import Any
import uvicorn
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel
from starlette.responses import JSONResponse

DATA = os.getenv("DATA_DIR", "data")
def load(n):
    d = json.load(open(f"{DATA}/{n}.json", encoding="utf-8"))
    return d if isinstance(d, list) else d[n]
def pick(o, *keys, default=None):
    return next((o[k] for k in keys if o.get(k) is not None), default)

# Adjust the key aliases here to match the dataset README.
R = {str(pick(r, "id", "restaurant_id")): r for r in load("restaurants")}
D = {str(pick(d, "id", "dish_id")): d for d in load("dishes")}

db = sqlite3.connect("twiggy.db", check_same_thread=False, isolation_level=None)
db.executescript("""
CREATE TABLE IF NOT EXISTS users(token TEXT PRIMARY KEY, profile TEXT);
CREATE TABLE IF NOT EXISTS carts(token TEXT PRIMARY KEY, items TEXT);
CREATE TABLE IF NOT EXISTS confirms(id TEXT PRIMARY KEY, token TEXT, items TEXT, total REAL, expires REAL);
CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY, token TEXT, items TEXT, total REAL, placed REAL, cancelled INT DEFAULT 0);
""")
def one(q, *a): return db.execute(q, a).fetchone()

mcp = FastMCP("twiggy", host="0.0.0.0", stateless_http=True)

def auth(ctx: Context):
    token = ctx.request_context.request.headers.get("authorization", "").removeprefix("Bearer ").strip()
    row = one("SELECT profile FROM users WHERE token=?", token)
    if not row: raise ValueError("Unauthorized: missing or invalid bearer token")
    return token, json.loads(row[0])

def norm(a):
    a = a.lower().strip().replace("_", " ").rstrip("s")
    return {"groundnut": "peanut", "milk": "dairy", "wheat": "gluten"}.get(a, a)

def violation(dish, p):
    raw = dish.get("allergens")
    if raw is None and p["allergens"]: return "allergen data missing"
    if isinstance(raw, str): raw = raw.replace(";", ",").replace("|", ",").split(",")
    hit = {norm(a) for a in raw or [] if a.strip()} & set(p["allergens"])
    if hit: return f"contains {', '.join(hit)}"
    v = pick(dish, "veg", "is_veg", "diet", "veg_type")
    v = str(v).lower().replace("-", "").replace("_", "")
    veg = v in ("true", "veg", "vegetarian", "1")
    jain = str(pick(dish, "jain_friendly", "is_jain", "jain", default=False)).lower() in ("true", "1", "yes")
    ok = {"nonveg": True, "veg": veg, "jain": veg and jain,
          "eggetarian": veg or v in ("egg", "eggetarian")}[p["diet"]]
    return None if ok else f"not allowed for a {p['diet']} diet"

def is_open(r):
    if not r.get("is_open", True): return False
    start, end = r["open_hours"].split("-")
    now = os.getenv("FAKE_TIME") or datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%H:%M")
    return start <= now < end if start <= end else now >= start or now < end

def coords(o):
    o = o.get("location") if isinstance(o.get("location"), dict) else o
    lat, lon = pick(o, "lat", "latitude"), pick(o, "lon", "lng", "longitude")
    return None if lat is None or lon is None else (float(lat), float(lon))

def eta(dish, r, p):
    a, b = coords(r), coords(p)
    if not b:  # no user location: use the centre of the city's restaurants
        pts = [c for x in R.values() if x.get("city") == r.get("city") and (c := coords(x))]
        b = tuple(map(lambda v: sum(v) / len(v), zip(*pts))) if pts else None
    km = 5.0
    if a and b:
        km = 111 * math.hypot(a[0] - b[0], (a[1] - b[1]) * math.cos(math.radians(a[0])))
    return round(float(pick(dish, "prep_time", "prep_time_min", "prep_minutes", default=20)) + km * 2.4)

# Only whitelisted fields leave the server. Descriptions are never returned (prompt injection).
class Dish(BaseModel):
    dish_id: str; name: str; restaurant_id: str; restaurant: str; price: float
    eta_min: int; spice: Any = None; rating: float | None = None; open: bool
class Line(BaseModel):
    dish_id: str; name: str; qty: int; price: float
class Cart(BaseModel):
    items: list[Line]; total: float
class Preview(Cart):
    confirmation_id: str; expires_in_s: int; requires_extra_confirmation: bool; over_budget: bool
class Order(Cart):
    order_id: str; status: str

def view(did, p):
    d = D[did]; rid = str(d["restaurant_id"]); r = R[rid]
    return Dish(dish_id=did, name=d["name"], restaurant_id=rid, restaurant=r["name"], price=d["price"],
                eta_min=eta(d, r, p), spice=pick(d, "spice_level", "spice"), rating=d.get("rating"), open=is_open(r))

def safe(p, rid=None):
    for did, d in D.items():
        r = R[str(d["restaurant_id"])]
        if rid and str(d["restaurant_id"]) != rid: continue
        if p.get("city") and str(r.get("city", "")).lower() != p["city"].lower(): continue
        if not violation(d, p): yield view(did, p), d, r

@mcp.tool()
def search_restaurants(ctx: Context, query: str = "", cuisine: str = "", max_price: float | None = None,
                       min_rating: float = 0, max_eta_min: int | None = None, veg_only: bool = False, min_spice: int = 1, max_spice: int = 5,
                       limit: int = 10) -> list[Dish]:
    """Search orderable dishes. Results already respect the user's diet and allergens."""
    _, p = auth(ctx)
    if veg_only and p["diet"] == "nonveg": p = {**p, "diet": "veg"}
    out = [v for v, d, r in safe(p) if v.open
           and query.lower() in v.name.lower()
           and cuisine.lower() in str([d.get("cuisine"), r.get("cuisine"), r.get("cuisines")]).lower()
           and (max_price is None or v.price <= max_price)
           and (v.rating or 0) >= min_rating and min_spice <= v.spice <= max_spice
           and (max_eta_min is None or v.eta_min <= max_eta_min)]
    return sorted(out, key=lambda v: (-(v.rating or 0), v.eta_min))[:max(1, min(limit, 30))]

@mcp.tool()
def get_menu(ctx: Context, restaurant_id: str) -> list[Dish]:
    """Menu of one restaurant, limited to dishes safe for this user."""
    _, p = auth(ctx)
    return [v for v, _, _ in safe(p, restaurant_id)]

def cart_items(token):
    row = one("SELECT items FROM carts WHERE token=?", token)
    return json.loads(row[0]) if row else {}

def checked_cart(items, p) -> Cart:
    lines = []
    for did, q in items.items():
        d = D[did]; r = R[str(d["restaurant_id"])]
        if why := violation(d, p): raise ValueError(f"Blocked: {d['name']} {why}")
        if not is_open(r): raise ValueError(f"{r['name']} is closed")
        lines.append(Line(dish_id=did, name=d["name"], qty=q, price=d["price"]))
    return Cart(items=lines, total=sum(l.qty * l.price for l in lines))

@mcp.tool()
def add_to_cart(ctx: Context, dish_id: str, qty: int = 1) -> Cart:
    """Set the quantity of a dish in the cart (0 removes it). One restaurant per cart."""
    token, p = auth(ctx)
    items = cart_items(token)
    if dish_id not in D or not 0 <= qty <= 50: raise ValueError("Unknown dish or bad quantity")
    if qty == 0: items.pop(dish_id, None)
    else:
        if any(D[i]["restaurant_id"] != D[dish_id]["restaurant_id"] for i in items if i != dish_id):
            raise ValueError("Cart has another restaurant's dishes. Remove them first (qty=0).")
        items[dish_id] = qty
    cart = checked_cart(items, p)
    db.execute("REPLACE INTO carts VALUES(?,?)", (token, json.dumps(items)))
    return cart

@mcp.tool()
def view_cart(ctx: Context) -> Cart:
    """Show the cart."""
    token, p = auth(ctx)
    return checked_cart(cart_items(token), p)

@mcp.tool()
def preview_order(ctx: Context) -> Preview:
    """Preview the cart. Show it to the user and wait for an explicit yes before place_order."""
    token, p = auth(ctx)
    items = cart_items(token)
    if not items: raise ValueError("Cart is empty")
    cart = checked_cart(items, p)
    cid = secrets.token_urlsafe(12)
    db.execute("INSERT INTO confirms VALUES(?,?,?,?,?)", (cid, token, json.dumps(items), cart.total, time.time() + 300))
    return Preview(**cart.model_dump(), confirmation_id=cid, expires_in_s=300,
                   requires_extra_confirmation=cart.total > 2000,
                   over_budget=cart.total > (p.get("budget") or math.inf))

STAGES = [(0, "PLACED"), (20, "ACCEPTED"), (60, "PREPARING"), (180, "OUT_FOR_DELIVERY"), (300, "DELIVERED")]
def order(token, oid) -> Order:
    row = one("SELECT items,total,placed,cancelled FROM orders WHERE id=? AND token=?", oid, token)
    if not row: raise ValueError("Order not found")
    status = "CANCELLED" if row[3] else [s for t, s in STAGES if time.time() - row[2] >= t][-1]
    lines = [Line(dish_id=i, name=D[i]["name"], qty=q, price=D[i]["price"]) for i, q in json.loads(row[0]).items()]
    return Order(order_id=oid, status=status, items=lines, total=row[1])

@mcp.tool()
def place_order(ctx: Context, confirmation_id: str, confirm_high_value: bool = False) -> Order:
    """Place a previewed order. Above Rs 2000, ask the user a second time, then set confirm_high_value."""
    token, p = auth(ctx)
    row = one("SELECT items,total,expires FROM confirms WHERE id=? AND token=?", confirmation_id, token)
    if not row or row[2] < time.time(): raise ValueError("Invalid or expired confirmation id. Preview again.")
    items = json.loads(row[0])
    if items != cart_items(token) or checked_cart(items, p).total != row[1]:
        raise ValueError("Cart changed since preview. Preview again.")
    if row[1] > 2000 and not confirm_high_value:
        raise ValueError("Total is above Rs 2000. Ask the user to confirm again.")
    oid = "ord_" + secrets.token_hex(6)
    db.execute("DELETE FROM confirms WHERE id=?", (confirmation_id,))
    db.execute("INSERT INTO orders(id,token,items,total,placed) VALUES(?,?,?,?,?)", (oid, token, row[0], row[1], time.time()))
    db.execute("DELETE FROM carts WHERE token=?", (token,))
    return order(token, oid)

@mcp.tool()
def track_order(ctx: Context, order_id: str) -> Order:
    """Current status of an order."""
    token, _ = auth(ctx)
    return order(token, order_id)

@mcp.tool()
def cancel_order(ctx: Context, order_id: str) -> Order:
    """Cancel an order that is not yet being prepared."""
    token, _ = auth(ctx)
    if order(token, order_id).status not in ("PLACED", "ACCEPTED"): raise ValueError("Too late to cancel")
    db.execute("UPDATE orders SET cancelled=1 WHERE id=?", (order_id,))
    return order(token, order_id)

@mcp.custom_route("/api/eval/token", methods=["POST"])
async def eval_token(req):
    try:
        b = await req.json()
        p = {**b, "diet": b["diet"].lower().replace("-", ""), "allergens": [norm(a) for a in b.get("allergens", [])]}
        assert p["diet"] in ("veg", "jain", "eggetarian", "nonveg")
    except Exception:
        return JSONResponse({"error": "invalid profile"}, status_code=400)
    token = secrets.token_urlsafe(24)
    db.execute("INSERT INTO users VALUES(?,?)", (token, json.dumps(p)))
    return JSONResponse({"token": token})

if __name__ == "__main__":
    uvicorn.run(mcp.streamable_http_app(), host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
