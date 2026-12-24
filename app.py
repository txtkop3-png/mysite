import gzip
import hashlib
import json
import os
import re
import secrets
import sqlite3
from datetime import datetime
from markupsafe import Markup
from werkzeug.security import check_password_hash, generate_password_hash
from flask import Flask, jsonify, render_template, request, session, redirect, url_for
app = Flask(__name__)


@app.after_request
def compress_text(response):
    # page, CSS and sitemap files are sent compressed (about 4x smaller)
    if (response.direct_passthrough or response.status_code != 200 or "Content-Encoding" in response.headers
            or "gzip" not in request.headers.get("Accept-Encoding", "")
            or response.mimetype not in ("text/html", "text/css", "application/xml", "text/plain", "application/json")):
        return response
    data = response.get_data()
    if len(data) < 600:
        return response
    response.set_data(gzip.compress(data, compresslevel=6))
    response.headers["Content-Encoding"] = "gzip"
    response.headers["Vary"] = "Accept-Encoding"
    return response
app.secret_key = os.environ.get("SECRET_KEY", "shoppingbd-secret-key-2026")
DB = "database.db"
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")


def desc(name, cat, l1, l2, l3, l4):
    return "\n".join([
            f"Explore {name} under {cat} for reliable everyday use and practical value.",
            l1,
            l2,
            l3,
            l4,
            "Carefully selected for consistent quality, clean finish, and daily comfort.",
            "Lightweight, practical design makes handling, storage, and routines easy.",
            "Suitable for home, work, study, travel, or gifting as needed.",
            "Built for steady everyday durability with regular use.",
            "Available with ShoppingBD nationwide delivery and 3-day replacement/refund support.",
            f"A dependable addition to your {cat.lower()} collection.",
        ])


def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "CREATE TABLE IF NOT EXISTS products ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, price INTEGER, "
        "category TEXT, icon TEXT, description TEXT, stock INTEGER)"
    )
    c.execute(
        "CREATE TABLE IF NOT EXISTS orders ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, customer_name TEXT, phone TEXT, "
        "address TEXT, total INTEGER, items TEXT, payment_method TEXT, "
        "status TEXT DEFAULT 'Received', tracking_number TEXT, "
        "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"
    )
    c.execute(
        "CREATE TABLE IF NOT EXISTS order_status_history ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER, "
        "status TEXT, changed_at TEXT)"
    )
    for col_sql in [
        "ALTER TABLE orders ADD COLUMN payment_method TEXT DEFAULT 'Cash on Delivery'",
        "ALTER TABLE orders ADD COLUMN status TEXT DEFAULT 'Received'",
        "ALTER TABLE orders ADD COLUMN tracking_number TEXT",
    ]:
        try:
            c.execute(col_sql)
        except Exception:
            pass
    items = [
        ("Wireless Headphones", 2500, "electronics", "images/products/wireless-headphones.png", desc("Wireless Headphones", "Electronics", "40mm drivers deliver rich bass with clear vocals and crisp treble.", "Up to 20 hours playback per charge with fast USB-C charging.", "Soft memory-foam cushions and adjustable headband for long comfort.", "Built-in controls and mic for easy music and calls."), 15),
        ("Smart Watch", 3200, "electronics", "images/products/smart-watch.png", desc("Smart Watch", "Electronics", "Bright display keeps time, alerts, and stats easy to read.", "Tracks heart rate, steps, distance, calories, and sleep.", "Instant call, message, and app notifications on your wrist.", "Skin-friendly strap and multi-day battery for daily routines."), 10),
        ("Bluetooth Speaker", 1500, "electronics", "images/products/bluetooth-speaker.png", desc("Bluetooth Speaker", "Electronics", "Punchy bass and clear mids for rooms, desks, or hangouts.", "Water-resistant body handles splashes and outdoor spots.", "Compact portable build fits backpacks and travel bags easily.", "Quick wireless pairing and top buttons for simple control."), 20),
        ("Power Bank 20000mAh", 2100, "electronics", "images/products/power-bank-20000mah.png", desc("Power Bank 20000mAh", "Electronics", "High-capacity 20000mAh battery keeps devices charged on the go.", "Multi-port output charges compatible devices conveniently.", "Built-in protection against overcharge, heat, and short circuit.", "LED indicator shows remaining battery power clearly."), 18),
        ("Mechanical Keyboard", 2800, "electronics", "images/products/mechanical-keyboard.png", desc("Mechanical Keyboard", "Electronics", "Tactile switches give responsive typing for work and coding.", "Sturdy keycaps and solid frame handle daily typing.", "Ergonomic layout helps reduce wrist strain at the desk.", "Plug-and-play connection works smoothly with PCs and laptops."), 14),
        ("Men's T-Shirt", 650, "fashion", "images/products/mens-t-shirt.png", desc("Men's T-Shirt", "Fashion", "100% breathable cotton feels soft and gentle on skin.", "Relaxed yet neat fit for comfortable movement all day.", "Reinforced collar helps neckline keep its shape after washing.", "Easy to pair with jeans, chinos, joggers, or layers."), 50),
        ("Women's Handbag", 1800, "fashion", "images/products/womens-handbag.png", desc("Women's Handbag", "Fashion", "Smooth faux-leather finish gives a clean everyday look.", "Spacious main compartment fits wallet, phone, and daily items.", "Inner pockets keep small essentials neat and easy to find.", "Sturdy handles and secure closure for daily outings."), 25),
        ("Sneakers", 2200, "fashion", "images/products/sneakers.png", desc("Sneakers", "Fashion", "Breathable mesh upper keeps feet cool during walks.", "Cushioned midsole softens steps for all-day wear.", "Flexible traction sole supports grip on daily surfaces.", "Padded collar and lace-up fit pair easily with casual wear."), 30),
        ("Classic Denim Jacket", 2400, "fashion", "images/products/classic-denim-jacket.png", desc("Classic Denim Jacket", "Fashion", "Durable denim fabric adds timeless everyday style.", "Comfortable cut layers easily over tees, shirts, or hoodies.", "Button front and chest pockets add practical utility.", "Great for breezy evenings, campus, and casual wear."), 16),
        ("Leather Belt", 750, "fashion", "images/products/leather-belt.png", desc("Leather Belt", "Fashion", "Clean strap pairs easily with formal and casual pants.", "Sturdy buckle gives a secure, adjustable waist fit.", "Neat stitching adds strength for regular daily wear.", "A dependable everyday accessory for office or events."), 40),
        ("Table Lamp", 900, "home", "images/products/table-lamp.png", desc("Table Lamp", "Home & Living", "Warm LED light creates a calm mood on desks or tables.", "Glare-free glow helps reduce eye strain while reading.", "Compact base fits desks, shelves, and bedside tables.", "Low-heat LED stays cool and energy-efficient for hours."), 40),
        ("Coffee Mug Set", 550, "home", "images/products/coffee-mug-set.png", desc("Coffee Mug Set", "Home & Living", "Set of 4 ceramic mugs for morning coffee, tea, or cocoa.", "Quality ceramic retains drink warmth nicely.", "Smooth glazed interior resists stains and cleans easily.", "Comfortable handle and matching look for home or office."), 60),
        ("Cotton Cushion Cover", 480, "home", "images/products/cotton-cushion-cover.png", desc("Cotton Cushion Cover", "Home & Living", "Soft cotton adds warmth and texture to sofas or beds.", "Neat closure makes inserting and removing cushions simple.", "Fade-resistant fabric keeps rooms looking fresh.", "Easy to wash and care for everyday home comfort."), 45),
        ("Stainless Water Bottle", 850, "home", "images/products/stainless-water-bottle.png", desc("Stainless Water Bottle", "Home & Living", "Reusable steel bottle for water at home, gym, or work.", "Leak-resistant lid helps prevent spills in bags.", "Odor-resistant interior keeps water tasting clean.", "Slim shape fits cup holders and bag pockets easily."), 38),
        ("Aroma Diffuser", 1350, "home", "images/products/aroma-diffuser.png", desc("Aroma Diffuser", "Home & Living", "Releases gentle scent mist for bedrooms or study spaces.", "Quiet operation keeps calm rooms peaceful.", "Compact modern look blends with warm home decor.", "Simple setup makes daily relaxation easy."), 24),
        ("Face Cream", 750, "beauty", "images/products/face-cream.png", desc("Face Cream", "Beauty", "Gentle moisturizer hydrates skin for a soft, smooth feel.", "Lightweight formula absorbs fast without heavy greasiness.", "Helps comfort dry skin from sun or air conditioning.", "Fits morning and evening routines under sunscreen or makeup."), 35),
        ("Perfume Spray", 1200, "beauty", "images/products/perfume-spray.png", desc("Perfume Spray", "Beauty", "Floral-inspired scent opens fresh with a soft trail.", "Fine mist sprays evenly across wrists and neck.", "Balanced fragrance suits work, classes, and outings.", "Sturdy bottle is easy to keep on a table or carry."), 22),
        ("Gentle Face Wash", 520, "beauty", "images/products/gentle-face-wash.png", desc("Gentle Face Wash", "Beauty", "Cleanses daily dirt and oil without harsh tightness.", "Soft lather rinses clean for a fresh feeling.", "Suitable for everyday morning and night cleansing.", "Convenient bottle fits bathroom shelves or travel bags."), 42),
        ("Lip Balm Care", 320, "beauty", "images/products/lip-balm-care.png", desc("Lip Balm Care", "Beauty", "Nourishes dry lips to keep them soft and comfortable.", "Smooth, non-sticky texture for quick daily use.", "Helps protect lips against dry air or cool weather.", "Pocket-size tube fits pouches, pockets, or bags."), 55),
        ("Hair Serum", 950, "beauty", "images/products/hair-serum.png", desc("Hair Serum", "Beauty", "Smooths frizz and adds natural shine to hair.", "Lightweight drops spread easily without weighing hair down.", "Helps make combing and daily styling smoother.", "Great for quick finishing touches after washing."), 28),
        ("Travel Organizer Pouch", 600, "all", "images/products/travel-organizer-pouch.png", desc("Travel Organizer Pouch", "General Essentials", "Keeps cables, chargers, and small items neatly sorted.", "Multiple compartments prevent tangles inside bags.", "Lightweight, durable material for trips and daily use.", "Compact shape packs easily into backpacks or luggage."), 32),
        ("Desk Cable Clips Set", 350, "all", "images/products/desk-cable-clips-set.png", desc("Desk Cable Clips Set", "General Essentials", "Holds charging cables and wires neatly on desks.", "Keeps cords from sliding off tables or tangling.", "Clean minimal look keeps workspaces tidy.", "Easy to place near study desks or bedside tables."), 50),
        ("Reusable Shopping Tote", 450, "all", "images/products/reusable-shopping-tote.png", desc("Reusable Shopping Tote", "General Essentials", "Sturdy tote bag for groceries, market, and errands.", "Generous space carries multiple items in one trip.", "Foldable design stores away neatly when unused.", "Comfortable straps make carrying easier."), 48),
        ("Mini Digital Clock", 780, "all", "images/products/mini-digital-clock.png", desc("Mini Digital Clock", "General Essentials", "Clear digital display shows time quickly on desks.", "Compact size fits tight spaces without clutter.", "Simple buttons make setting time and alarms easy.", "Helpful for study schedules and waking up on time."), 26),
        ("Everyday Gift Box", 1450, "all", "images/products/everyday-gift-box.png", desc("Everyday Gift Box", "General Essentials", "Neat gift set suited for birthdays and special occasions.", "Clean presentation makes gifting ready with less hassle.", "Useful everyday items inside for practical value.", "A convenient ready-to-give present option."), 20),
    ]
    c.execute("SELECT COUNT(*) FROM products")
    if c.fetchone()[0] == 0:
        c.executemany(
            "INSERT INTO products (name, price, category, icon, description, stock) VALUES (?, ?, ?, ?, ?, ?)",
            items,
        )
    conn.commit()
    conn.close()


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def home():
    q = (request.args.get("q") or "").strip().lower()
    conn = get_db()
    all_products = [dict(r) for r in conn.execute("SELECT * FROM products").fetchall()]
    conn.close()
    if q:
        filtered = [p for p in all_products if q in (p["name"] or "").lower() or q in (p["category"] or "").lower()]
    else:
        filtered = all_products
    return render_template("index.html", products=filtered, search_query=q, total_products=len(all_products))


@app.route("/product/<int:pid>")
def product_detail(pid):
    conn = get_db()
    row = conn.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
    if not row:
        conn.close()
        return "Product not found", 404
    prod = dict(row)
    related = [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM products WHERE category=? AND id!=? LIMIT 4",
            (prod["category"], pid),
        ).fetchall()
    ]
    if len(related) < 4:
        ids = [pid] + [x["id"] for x in related]
        ph = ",".join("?" for _ in ids)
        extra = conn.execute(
            f"SELECT * FROM products WHERE id NOT IN ({ph}) LIMIT ?",
            (*ids, 4 - len(related)),
        ).fetchall()
        related.extend(dict(r) for r in extra)
    conn.close()
    return render_template("product.html", p=prod, related=related)


@app.route("/cart")
def cart():
    return render_template("cart.html")


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if request.method == "POST":
        data = request.get_json() or {}
        items_raw = data.get("items", "[]")
        try:
            cart_items = json.loads(items_raw)
        except Exception:
            return jsonify({"ok": False, "error": "Invalid items"}), 400
        if not cart_items:
            return jsonify({"ok": False, "error": "Cart is empty"}), 400
        conn = get_db()
        try:
            for item in cart_items:
                row = conn.execute(
                    "SELECT name, stock FROM products WHERE id=?", (item.get("id"),)
                ).fetchone()
                if not row:
                    conn.close()
                    return jsonify({"ok": False, "error": "Product not found"}), 400
                if row["stock"] < item.get("qty", 0):
                    conn.close()
                    return jsonify({"ok": False, "error": f"'{row['name']}' এর স্টক শেষ!"}), 400
            for item in cart_items:
                conn.execute(
                    "UPDATE products SET stock = stock - ? WHERE id = ?",
                    (item.get("qty", 0), item.get("id")),
                )
            cur = conn.execute(
                "INSERT INTO orders (customer_name, phone, address, total, items, payment_method, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    data.get("name"),
                    data.get("phone"),
                    data.get("address"),
                    data.get("total"),
                    items_raw,
                    data.get("payment_method", "Cash on Delivery"),
                    "Received",
                ),
            )
            order_id = cur.lastrowid
            tracking_number = "SBD-" + str(1000 + order_id)
            conn.execute("UPDATE orders SET tracking_number=? WHERE id=?", (tracking_number, order_id))
            try:
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                conn.execute(
                    "INSERT INTO order_status_history (order_id, status, changed_at) VALUES (?, ?, ?)",
                    (order_id, "Received", now_str),
                )
            except Exception:
                pass
            conn.commit()
        except Exception as e:
            conn.rollback()
            conn.close()
            return jsonify({"ok": False, "error": str(e)}), 500
        conn.close()
        return jsonify({"ok": True, "tracking_number": tracking_number})
    return render_template("checkout.html")


@app.route("/order-success")
def order_success():
    return render_template("order_success.html")


@app.route("/track", methods=["GET", "POST"])
def track_order():
    order = None
    not_found = False
    query = ""
    phone_query = ""
    if request.method == "POST":
        query = (request.form.get("tracking") or "").strip()
        phone_query = (request.form.get("phone") or "").strip()
        if query and phone_query:
            conn = get_db()
            row = conn.execute(
                "SELECT * FROM orders WHERE (tracking_number=? OR id=?) AND phone=?",
                (query, query if query.isdigit() else -1, phone_query),
            ).fetchone()
            if row:
                order = dict(row)
                try:
                    order["order_items"] = json.loads(order["items"] or "[]")
                except Exception:
                    order["order_items"] = []
                try:
                    hist_rows = conn.execute(
                        "SELECT status, changed_at FROM order_status_history WHERE order_id=? ORDER BY id ASC",
                        (row["id"],),
                    ).fetchall()
                    order["status_history"] = [dict(h) for h in hist_rows]
                except Exception:
                    order["status_history"] = []
            else:
                not_found = True
            conn.close()
        else:
            not_found = True
    return render_template("track_order.html", order=order, not_found=not_found, query=query, phone_query=phone_query)


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = None
    if request.method == "POST":
        pw = request.form.get("password", "")
        if admin_password_ok(pw):
            session["admin"] = True
            return redirect(url_for("admin_orders"))
        else:
            error = "Wrong password!"
    return render_template("admin_login.html", error=error)


def admin_password_ok(pw):
    # a password changed in the admin panel wins; otherwise the default one is used
    conn = get_db()
    conn.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)")
    row = conn.execute("SELECT value FROM settings WHERE key='admin_password_hash'").fetchone()
    conn.close()
    if row:
        return check_password_hash(row["value"], pw)
    return secrets.compare_digest(pw.encode(), ADMIN_PASSWORD.encode())


@app.route("/admin/password", methods=["GET", "POST"])
def admin_password():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    token = session.setdefault("csrf", secrets.token_hex(16))
    message, ok = "", False
    if request.method == "POST":
        f = request.form
        new = f.get("new", "")
        if f.get("csrf") != token:
            message = "Please try again."
        elif len(new) < 8:
            message = "New password must be at least 8 characters."
        else:
            conn = get_db()
            conn.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)")
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('admin_password_hash', ?)", (generate_password_hash(new),))
            conn.commit()
            conn.close()
            message, ok = "Password changed ✅", True
    return render_template("admin_password.html", message=message, ok=ok, csrf=token)


@app.route("/admin/orders", methods=["GET", "POST"])
def admin_orders():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    conn = get_db()
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS order_status_history ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER, "
            "status TEXT, changed_at TEXT)"
        )
    except Exception:
        pass
    if request.method == "POST":
        order_id = request.form.get("order_id")
        new_status = (request.form.get("status") or "").strip()
        if order_id and new_status:
            try:
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                conn.execute(
                    "UPDATE orders SET status=? WHERE id=?",
                    (new_status, order_id),
                )
                conn.execute(
                    "INSERT INTO order_status_history (order_id, status, changed_at) VALUES (?, ?, ?)",
                    (order_id, new_status, now_str),
                )
                conn.commit()
            except Exception as e:
                conn.rollback()
                print("Status update error:", e)
    rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    history_map = {}
    try:
        hist_rows = conn.execute(
            "SELECT order_id, status, changed_at FROM order_status_history ORDER BY id ASC"
        ).fetchall()
        for h in hist_rows:
            history_map.setdefault(h["order_id"], []).append({
                    "status": h["status"],
                    "changed_at": h["changed_at"],
                })
    except Exception:
        history_map = {}
    conn.close()
    orders = []
    for r in rows:
        parsed_items = []
        try:
            parsed_items = json.loads(r["items"] or "[]")
        except Exception:
            parsed_items = []
        pm = "Cash on Delivery"
        try:
            if "payment_method" in r.keys() and r["payment_method"]:
                pm = r["payment_method"]
        except Exception:
            pm = "Cash on Delivery"
        st = "Received"
        try:
            if "status" in r.keys() and r["status"]:
                st = r["status"]
        except Exception:
            st = "Received"
        tn = ""
        try:
            if "tracking_number" in r.keys() and r["tracking_number"]:
                tn = r["tracking_number"]
        except Exception:
            tn = ""
        orders.append({
                "id": r["id"],
                "customer_name": r["customer_name"],
                "phone": r["phone"],
                "address": r["address"],
                "total": r["total"],
                "order_items": parsed_items,
                "payment_method": pm,
                "status": st,
                "tracking_number": tn,
                "created_at": r["created_at"],
                "status_history": history_map.get(r["id"], []),
            })
    return render_template("admin_orders.html", orders=orders)


@app.route("/admin/add-product", methods=["GET", "POST"])
def admin_add_product():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        price = request.form.get("price") or 0
        category = (request.form.get("category") or "all").strip()
        icon = (request.form.get("icon") or "").strip()
        if icon and not icon.startswith("images/products/"):
            icon = "images/products/" + icon
        description = (request.form.get("description") or "").strip()
        stock = request.form.get("stock") or 0
        try:
            price = int(price)
        except Exception:
            price = 0
        try:
            stock = int(stock)
        except Exception:
            stock = 0
        if name and icon:
            conn = get_db()
            conn.execute(
                "INSERT INTO products (name, price, category, icon, description, stock) VALUES (?, ?, ?, ?, ?, ?)",
                (name, price, category, icon, description, stock),
            )
            conn.commit()
            conn.close()
            return redirect(url_for("admin_orders"))
    return render_template("admin_add_product.html")


@app.route("/admin/products", methods=["GET", "POST"])
def admin_products():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    token = session.setdefault("csrf", secrets.token_hex(16))
    conn = get_db()
    if request.method == "POST":
        f = request.form
        if f.get("csrf") != token:
            conn.close()
            return "Invalid request", 400
        name = (f.get("name") or "").strip()
        icon = (f.get("icon") or "").strip()
        if icon and not icon.startswith("images/products/"):
            icon = "images/products/" + icon
        try:
            price = int(f.get("price"))
            stock = int(f.get("stock"))
        except (TypeError, ValueError):
            conn.close()
            return "Price and stock must be numbers", 400
        if name and icon:
            conn.execute(
                "UPDATE products SET name=?, price=?, category=?, icon=?, description=?, stock=? WHERE id=?",
                (name, price, f.get("category"), icon, f.get("description", ""), stock, f.get("id")),
            )
            conn.commit()
        conn.close()
        return redirect(url_for("admin_products", saved=1))
    products = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("admin_products.html", products=products, csrf=token)


ADMIN_HEADER_CSS = """<style>
html{overflow-y:scroll;scrollbar-gutter:stable}
body{margin:0!important}
header.adm{display:block!important;position:sticky;top:0;z-index:100;background:#1f242d!important;margin:0!important;padding:0!important;border:0!important;font-family:system-ui,-apple-system,sans-serif;line-height:1.5}
header.adm *{box-sizing:border-box;margin:0;padding:0}
header.adm a{text-decoration:none;color:#fff}
header.adm .adm-in{max-width:1240px;margin:0 auto;padding:0 24px;height:68px;display:flex;align-items:center;gap:16px;overflow:hidden}
header.adm .adm-logo{display:inline-flex;align-items:center;gap:8px;font-size:1.45rem;font-weight:800;letter-spacing:-.02em;margin-right:auto;white-space:nowrap}
header.adm .adm-mark{display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:8px;background:#198754;flex-shrink:0}
header.adm .adm-logo b{color:#90e0b8;font-weight:800}
header.adm nav{display:flex;align-items:center;gap:26px;white-space:nowrap}
header.adm nav a{font-size:1rem;font-weight:600;color:rgba(255,255,255,.88)}
header.adm nav a:hover,header.adm nav a.on{color:#90e0b8}
@media (max-width:760px){
header.adm .adm-in{padding:0 12px;gap:10px;overflow-x:auto}
header.adm .adm-logo{font-size:1.15rem}
header.adm nav{gap:14px}
header.adm nav a{font-size:.88rem}
}
</style></head>"""

ADMIN_HEADER = """<header class="adm"><div class="adm-in">
<a href="/" class="adm-logo"><span class="adm-mark"><svg width="20" height="20" viewBox="0 0 24 24" fill="none"><path d="M6 7h12l-1 12H7L6 7Z" stroke="#fff" stroke-width="2" stroke-linejoin="round"/><path d="M9.5 7V5.5a2.5 2.5 0 0 1 5 0V7" stroke="#fff" stroke-width="2" stroke-linecap="round"/></svg></span><span>Shopping<b>BD</b></span></a>
<nav><a href="/">Home</a><a href="/admin/orders">Orders</a><a href="/admin/products">Products</a><a href="/admin/add-product">Add Product</a><a href="/admin/password">Password</a><a href="/admin/logout">Logout</a></nav>
</div></header>"""


@app.after_request
def admin_menu_links(response):
    # every admin page gets the full menu: Orders, Add Product, Products, Password, Logout
    if request.path.startswith("/admin") and request.path != "/admin/login" and response.status_code == 200 and response.mimetype == "text/html":
        html = response.get_data(as_text=True)
        if 'href="/admin/products"' not in html:
            html = html.replace(">Add Product</a>", '>Add Product</a> <a href="/admin/products">Products</a>', 1)
        if 'href="/admin/password"' not in html:
            html = re.sub(r'(<a [^>]*href="/admin/logout"[^>]*>)', r'<a href="/admin/password">Password</a> \1', html, count=1)
        response.set_data(html)
    return response


@app.after_request
def style_admin_header(response):
    # one identical header on every admin page (the login page is left alone)
    if not request.path.startswith("/admin") or request.path == "/admin/login":
        return response
    if response.status_code != 200 or response.mimetype != "text/html":
        return response
    html = response.get_data(as_text=True)
    header = ADMIN_HEADER.replace('href="%s"' % request.path, 'href="%s" class="on"' % request.path, 1)
    html, found = re.subn(r"<header\b.*?</header>", lambda m: header, html, count=1, flags=re.S)
    if not found:
        html = re.sub(r"<body[^>]*>", lambda m: m.group(0) + header, html, count=1)
    response.set_data(html.replace("</head>", ADMIN_HEADER_CSS, 1))
    return response

CART_LINK_JS = """<style>.mini-item img,.mini-item .n,.cart-card img,.cart-card .name{cursor:pointer}
.cart-card .name:hover{text-decoration:underline}</style>
<script>
document.addEventListener("click", function (e) {
  var hit = e.target.closest(".mini-item img, .mini-item .n, .cart-card img, .cart-card .name");
  if (!hit) return;
  var row = hit.closest(".mini-item, .cart-card");
  var rows = Array.from(document.querySelectorAll(row.classList.contains("mini-item") ? ".mini-item" : ".cart-card"));
  var cart = JSON.parse(localStorage.getItem("cart") || "[]");
  var item = cart[rows.indexOf(row)];
  if (item) location.href = "/product/" + item.id;
});
</script></body>"""


@app.after_request
def clickable_cart_items(response):
    if (request.path == "/cart" or request.path.startswith("/product/")) and response.status_code == 200 and response.mimetype == "text/html":
        html = response.get_data(as_text=True)
        response.set_data(html.replace("</body>", CART_LINK_JS, 1))
    return response


ZOOM_JS = """<style>
.zlens,.zpane{position:fixed;z-index:1000;border:1px solid #888}
.zlens{pointer-events:none;background:radial-gradient(#fff 30%,transparent 35%) 0 0/4px 4px;opacity:.45}
.zpane{background:#fff no-repeat;border-radius:8px;box-shadow:0 8px 30px rgba(0,0,0,.35);pointer-events:none}
.zfull{position:fixed;inset:0;z-index:1001;background:rgba(0,0,0,.92);display:flex;align-items:center;justify-content:center;cursor:pointer}
.zfull img{width:min(520px,90vw);height:min(520px,70vh);object-fit:contain;background:#fff;border-radius:14px;padding:18px;box-sizing:border-box}
.zfull::after{content:"\\00d7";position:absolute;top:12px;right:22px;color:#fff;font-size:40px;line-height:1}
</style>
<script>
(function () {
  var img, lens, pane;
  function big(t) {
    return t.tagName === "IMG" && t.offsetWidth >= 250 && !t.closest("a, [onclick], .mini-item, .cart-sidebar, .zfull");
  }
  function close() {
    if (lens) { lens.remove(); pane.remove(); lens = pane = img = null; }
  }
  function move(e) {
    if (!img) return;
    var r = img.getBoundingClientRect();
    // area the picture really covers inside its box (object-fit: contain)
    var k = Math.min(r.width / img.naturalWidth, r.height / img.naturalHeight);
    var w = img.naturalWidth * k, h = img.naturalHeight * k;
    var x0 = r.left + (r.width - w) / 2, y0 = r.top + (r.height - h) / 2;
    if (e.clientX < x0 || e.clientX > x0 + w || e.clientY < y0 || e.clientY > y0 + h) return close();
    var size = pane.offsetWidth, zoom = 2.5, l = size / zoom;
    var lx = Math.max(0, Math.min(e.clientX - x0 - l / 2, w - l));
    var ly = Math.max(0, Math.min(e.clientY - y0 - l / 2, h - l));
    lens.style.cssText = "left:" + (x0 + lx) + "px;top:" + (y0 + ly) + "px;width:" + Math.min(l, w) + "px;height:" + Math.min(l, h) + "px";
    pane.style.backgroundSize = (w * zoom) + "px " + (h * zoom) + "px";
    pane.style.backgroundPosition = (-lx * zoom) + "px " + (-ly * zoom) + "px";
  }
  function open(e) {
    var t = e.target;
    if ((img && e.type !== "click") || !big(t)) return;
    var r = t.getBoundingClientRect();
    var size = Math.min(window.innerWidth - r.right - 24, window.innerHeight - 24, 520);
    if (e.type === "click") {
      close();
      var box = document.createElement("div");
      box.className = "zfull";
      var copy = document.createElement("img");
      copy.src = t.currentSrc || t.src;
      box.appendChild(copy);
      document.body.appendChild(box);
      return;
    }
    if (size < 220) return;
    img = t;
    lens = document.createElement("div"); lens.className = "zlens";
    pane = document.createElement("div"); pane.className = "zpane";
    pane.style.cssText = "width:" + size + "px;height:" + size + "px;left:" + (r.right + 12) + "px;top:" + Math.max(12, Math.min(r.top, window.innerHeight - size - 12)) + "px";
    pane.style.backgroundImage = "url('" + (t.currentSrc || t.src) + "')";
    document.body.append(lens, pane);
    move(e);
  }
  document.addEventListener("mousemove", function (e) {
    // computer: resting the mouse on the picture is enough
    if (window.matchMedia("(hover: hover)").matches) if (!document.querySelector(".zfull")) img ? move(e) : open(e);
  });
  document.addEventListener("click", function (e) {
    var full = e.target.closest(".zfull");
    if (full) return full.remove();
    open(e);
  });
  window.addEventListener("scroll", close);
})();
</script></body>"""


@app.after_request
def product_image_zoom(response):
    if request.path.startswith("/product/") and response.status_code == 200 and response.mimetype == "text/html":
        response.set_data(response.get_data(as_text=True).replace("</body>", ZOOM_JS, 1))
    return response


CAT_MENU_JS = """<style>
.catdrop{position:fixed;z-index:1100;background:#fff;border:1px solid #e4e7ec;border-radius:12px;padding:6px;min-width:190px;box-shadow:0 10px 30px rgba(0,0,0,.25)}
.catdrop a{display:block;padding:9px 14px;border-radius:8px;color:#1f242d;text-decoration:none;font:600 .92rem system-ui,sans-serif}
.catdrop a:hover{background:#198754;color:#fff}
.catdrop[hidden]{display:none}
</style>
<script>
(function () {
  var nav = document.querySelector("header nav");
  if (!nav) return;
  var link = Array.from(nav.querySelectorAll("a")).find(function (a) { return a.textContent.indexOf("Categories") > -1; });
  if (!link) {   // pages without the link get one
    link = document.createElement("a");
    link.textContent = "Categories";
    nav.insertBefore(link, nav.children[1] || null);
  }
  var menu = document.createElement("div");
  menu.className = "catdrop";
  menu.hidden = true;
  var built = false;
  function build() {
  if (built) return;
  built = true;
  [["all", "All Categories"], ["electronics", "Electronics"], ["fashion", "Fashion"], ["home", "Home & Living"], ["beauty", "Beauty"], ["lifestyle", "Lifestyle"]].forEach(function (c) {
    var a = document.createElement("a");
    a.href = c[0] === "all" ? "/categories" : "/category/" + c[0];
    a.textContent = c[1];
    menu.appendChild(a);
  });
  document.body.appendChild(menu);
  }
  var timer;
  function show() {
    build();
    clearTimeout(timer);
    var r = link.getBoundingClientRect();
    menu.hidden = false;
      menu.style.top = (r.bottom + 6) + "px";
    menu.style.left = Math.max(8, Math.min(r.left, window.innerWidth - 205)) + "px";
  }
  function hideSoon() {   // short delay so the mouse can travel down to the list
    timer = setTimeout(function () { menu.hidden = true; }, 250);
  }
  [link, menu].forEach(function (el) {
    el.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") show(); });
    el.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse") hideSoon(); });
  });
  var pointer = "mouse";
  link.addEventListener("pointerdown", function (e) { pointer = e.pointerType; });
  document.addEventListener("click", function (e) {
    if (link.contains(e.target)) {
      if (pointer === "mouse") return;   // computer: open the Categories page
      e.preventDefault();                // phone: a tap opens the list
      show();
    } else if (!menu.contains(e.target)) {
      menu.hidden = true;
    }
  });
  window.addEventListener("scroll", function () { menu.hidden = true; });
})();
</script></body>"""


@app.after_request
def category_dropdown(response):
    if not request.path.startswith("/admin") and response.status_code == 200 and response.mimetype == "text/html":
        response.set_data(response.get_data(as_text=True).replace("</body>", CAT_MENU_JS, 1))
    return response


CRUMB_CSS = """<style>
.crumbs{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:22px 0 18px;padding:12px 18px;background:#fff;border:1px solid #e4e7ec;border-radius:12px;font-size:.95rem;font-weight:600}
.crumbs a{color:#198754;text-decoration:none}
.crumbs a:hover{text-decoration:underline}
.crumbs i{color:#98a2b3;font-style:normal}
.crumbs span{color:#667085}
</style></head>"""


def breadcrumb(*parts):
    # parts are (text, link) pairs; the last one is the current page
    out = []
    for text, link in parts:
        if link:
            out.append(Markup('<a href="{}">{}</a>').format(link, text))
        else:
            out.append(Markup('<span aria-current="page">{}</span>').format(text))
    return '<nav class="crumbs" aria-label="Breadcrumb">' + "<i>/</i>".join(out) + "</nav>"


@app.after_request
def product_breadcrumb(response):
    if request.endpoint != "product_detail" or response.status_code != 200:
        return response
    conn = get_db()
    row = conn.execute("SELECT name, category FROM products WHERE id=?", (request.view_args["pid"],)).fetchone()
    conn.close()
    cat = row["category"]
    if cat in ("electronics", "fashion", "home", "beauty"):
        middle = ("Home & Living" if cat == "home" else cat.title(), "/category/" + cat)
    else:
        middle = ("Lifestyle", "/category/lifestyle")
    crumbs = breadcrumb(("Home", "/"), middle, (row["name"], None))
    # takes the place of the old "Back to All Products" link
    move = """<script>
(function () {
  var nav = document.querySelector(".crumbs");
  var back = Array.from(document.querySelectorAll("a")).find(function (a) { return a.textContent.indexOf("Back to All Products") > -1; });
  if (back) back.replaceWith(nav);
  // header edges follow the content below it
  function align() {
    var bar = document.querySelector("header .sbd-in");
    if (!bar || !nav) return;
    bar.style.cssText = "";
    if (window.innerWidth <= 768) return;
    var r = nav.getBoundingClientRect();
    bar.style.maxWidth = "none";
    bar.style.paddingLeft = r.left + "px";
    bar.style.paddingRight = (document.documentElement.clientWidth - r.right) + "px";
  }
  window.addEventListener("load", align);
  window.addEventListener("resize", align);
  align();
})();
</script></body>"""
    html = response.get_data(as_text=True).replace("</head>", CRUMB_CSS, 1)
    html = html.replace("</header>", "</header>" + crumbs, 1).replace("</body>", move, 1)
    response.set_data(html)
    return response


@app.route("/categories", defaults={"cat": "all"})
@app.route("/category/<cat>")
def category_page(cat):
    labels = {"all": "All Categories", "electronics": "Electronics", "fashion": "Fashion", "home": "Home & Living", "beauty": "Beauty", "lifestyle": "Lifestyle"}
    if cat not in labels:
        return redirect(url_for("home"))
    conn = get_db()
    products = [dict(r) for r in conn.execute("SELECT * FROM products WHERE category=? OR ?='all'", ("all" if cat == "lifestyle" else cat, cat)).fetchall()]
    conn.close()
    label = labels[cat]
    # search_query hides the carousel and category buttons on the home template
    html = render_template("index.html", products=products, search_query=label)
    html = html.replace('Search Results for "' + label + '"', label)
    html = html.replace('value="' + label + '"', 'value=""')
    wrap = '<div class="wrap" id="products">'
    html = html.replace(wrap, wrap + breadcrumb(("Home", "/"), (label, None)), 1)
    html = html.replace("</head>", CRUMB_CSS, 1)
    return html.replace("<title>ShoppingBD</title>", "<title>" + label + " — ShoppingBD</title>")


@app.after_request
def lifestyle_name(response):
    # products saved as "all" are shown to people as "Lifestyle"
    if response.status_code != 200 or response.mimetype != "text/html":
        return response
    html = response.get_data(as_text=True).replace("General Essentials", "Lifestyle")
    html = re.sub(r'(Category:\s*(?:<[^>]+>\s*)*|class="cat">\s*)all\b', r"\1Lifestyle", html, flags=re.I)
    response.set_data(html)
    return response


SITE_URL = os.environ.get("SITE_URL", "https://shoppingbd.tech").rstrip("/")
GOOGLE_VERIFICATION = os.environ.get("GOOGLE_VERIFICATION", "")   # only needed for the "HTML tag" way of verifying
CATEGORY_NAMES = {"electronics": "Electronics", "fashion": "Fashion", "home": "Home & Living", "beauty": "Beauty", "lifestyle": "Lifestyle"}
HOME_DESCRIPTION = ("ShoppingBD is an online store in Bangladesh for electronics, fashion, home & living, beauty and lifestyle "
                    "products, with Home Delivery via Steadfast Courier and Cash on Delivery.")


@app.route("/robots.txt")
def robots_txt():
    body = "User-agent: *\nAllow: /\nDisallow: /admin\nDisallow: /cart\nDisallow: /checkout\nDisallow: /track\nDisallow: /*?q=\n\nSitemap: %s/sitemap.xml\n" % SITE_URL
    return app.response_class(body, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap_xml():
    urls = [SITE_URL + "/", SITE_URL + "/categories"] + [SITE_URL + "/category/" + c for c in CATEGORY_NAMES]
    urls += [SITE_URL + "/product/" + slug for slug in product_slugs().values()]
    rows = "".join("<url><loc>%s</loc></url>" % u for u in urls)
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>' % rows
    return app.response_class(xml, mimetype="application/xml")


@app.after_request
def seo_tags(response):
    if request.path.startswith("/admin"):
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
        return response
    if response.status_code != 200 or response.mimetype != "text/html" or request.endpoint in ("robots_txt", "sitemap_xml"):
        return response
    html = response.get_data(as_text=True)
    tags = []
    private = request.path in ("/cart", "/checkout", "/track") or bool(request.args.get("q"))
    if private:
        tags.append('<meta name="robots" content="noindex, follow">')
    title = re.search(r"<title>(.*?)</title>", html, re.S)
    title = title.group(1).strip() if title else "ShoppingBD"
    desc, image, jsonld = HOME_DESCRIPTION, "", None
    if request.endpoint == "product_detail" and request.view_args.get("pid"):
        conn = get_db()
        p = conn.execute("SELECT * FROM products WHERE id=?", (request.view_args["pid"],)).fetchone()
        conn.close()
        if p:
            desc = ((p["description"] or "").splitlines() or [""])[0].strip()[:155] or ("Buy %s online in Bangladesh from ShoppingBD." % p["name"])
            icon = p["icon"] or ""
            webp = re.sub(r"\.(png|jpe?g)$", ".webp", icon)
            image = SITE_URL + "/static/" + (webp if os.path.exists(os.path.join(app.static_folder, webp)) else icon)
            jsonld = {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "image": [image], "description": desc,
                      "sku": str(p["id"]), "category": CATEGORY_NAMES.get(p["category"], "Lifestyle"),
                      "offers": {"@type": "Offer", "url": SITE_URL + request.path, "priceCurrency": "BDT", "price": str(p["price"]),
                                 "availability": "https://schema.org/InStock" if (p["stock"] or 0) > 0 else "https://schema.org/OutOfStock"}}
    elif request.path.startswith("/category/") and request.view_args and request.view_args.get("cat") in CATEGORY_NAMES:
        name = CATEGORY_NAMES[request.view_args["cat"]]
        desc = "Shop %s products online in Bangladesh at ShoppingBD. Home Delivery via Steadfast Courier." % name
    if not re.search(r'<meta name="description"', html):
        tags.append('<meta name="description" content="%s">' % Markup.escape(desc))
    if not private:
        tags.append('<link rel="canonical" href="%s">' % Markup.escape(SITE_URL + request.path))
    tags.append('<meta property="og:site_name" content="ShoppingBD"><meta property="og:type" content="%s"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">'
                % ("product" if jsonld else "website", Markup.escape(title), Markup.escape(desc), Markup.escape(SITE_URL + request.path)))
    if image:
        tags.append('<meta property="og:image" content="%s"><meta name="twitter:card" content="summary_large_image">' % Markup.escape(image))
    if GOOGLE_VERIFICATION:
        tags.append('<meta name="google-site-verification" content="%s">' % Markup.escape(GOOGLE_VERIFICATION))
    if jsonld:
        tags.append('<script type="application/ld+json">%s</script>' % json.dumps(jsonld, ensure_ascii=False).replace("</", "<\\/"))
    response.set_data(html.replace("</head>", "".join(tags) + "</head>", 1))
    return response


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("admin_login"))

def slugify(name):
    text = name.lower().replace("'", "")
    text = re.sub(r"""[\s/\\?#%&.,"()\[\]+:;!|<>]+""", "-", text).strip("-")
    return text + "-item" if not text or text.isdigit() else text


def product_slugs():
    # {id: slug}; a repeated name gets the id added so every link stays unique
    conn = get_db()
    rows = conn.execute("SELECT id, name FROM products ORDER BY id").fetchall()
    conn.close()
    slugs, used = {}, set()
    for row in rows:
        slug = slugify(row["name"])
        if slug in used:
            slug = slug + "-" + str(row["id"])
        used.add(slug)
        slugs[row["id"]] = slug
    return slugs


app.add_url_rule("/product/<slug>", endpoint="product_detail")


@app.url_value_preprocessor
def slug_to_id(endpoint, values):
    # lets the product page keep working with the id behind the scenes
    if endpoint == "product_detail" and values and "slug" in values:
        slug = values.pop("slug")
        values["pid"] = next((i for i, s in product_slugs().items() if s == slug), 0)


@app.before_request
def number_to_name():
    # old links such as /product/6 move on to the name link
    last = request.path.rsplit("/", 1)[-1]
    if request.endpoint == "product_detail" and request.method == "GET" and last.isdigit():
        slug = product_slugs().get(int(last))
        if slug:
            return redirect(url_for("product_detail", slug=slug))


SEARCH_CSS = """<style>
header .search-box{background:var(--white,#fff)!important;border:1px solid var(--line,#e4e7ec)!important;border-radius:12px!important;padding:3px 4px!important;overflow:hidden;display:flex;align-items:center}
header .search-box input{background:transparent!important;border:none!important;outline:none;border-radius:8px!important;padding:6px 10px!important;color:var(--ink,#1f242d)}
header .search-box button{border-radius:7px!important}
</style></head>"""


@app.after_request
def same_search_box(response):
    # every page gets the rounded search box of the home page
    if response.status_code == 200 and response.mimetype == "text/html":
        response.set_data(response.get_data(as_text=True).replace("</head>", SEARCH_CSS, 1))
    return response


SITE_CSS = """<style>
html{overflow-y:scroll;scrollbar-gutter:stable}
header.sbd{display:block!important;background:#1f242d!important;color:#fff;position:sticky;top:0;z-index:100;padding:0!important;margin:0!important;border:0;font-family:system-ui,-apple-system,sans-serif;line-height:1.5}
header.sbd *,footer.sbd *{box-sizing:border-box;margin:0;padding:0}
header.sbd a,footer.sbd a{text-decoration:none;color:inherit}
header.sbd .sbd-in{max-width:1240px;margin:0 auto;padding:14px 24px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
header.sbd .sbd-logo{display:inline-flex;align-items:center;gap:8px;font-size:1.45rem;font-weight:800;letter-spacing:-.02em;color:#fff}
header.sbd .logo-mark{display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:8px;background:#198754}
header.sbd .logo-bd{color:#90e0b8}
header.sbd nav.menu{display:flex;gap:16px;flex-wrap:wrap}
header.sbd nav.menu a{font-size:.9rem;font-weight:600;color:rgba(255,255,255,.88)}
header.sbd nav.menu a:hover{color:#90e0b8}
header.sbd form{flex:1;min-width:200px;margin:0 16px 0 24px;display:flex;align-items:center;background:#fff;border:1px solid #e4e7ec;border-radius:12px;padding:3px 4px}
header.sbd form input{flex:1;min-width:0;border:0;outline:0;background:transparent;padding:6px 10px;font:inherit;font-size:.85rem;color:#1f242d}
header.sbd form button{background:#198754;color:#fff;border:0;border-radius:7px;padding:7px 14px;font-weight:700;cursor:pointer}
header.sbd .sbd-cart{background:#fff;color:#1f242d;border:0;border-radius:9px;padding:8px 16px;font-weight:700;cursor:pointer}
footer.sbd{display:block;background:#1f242d!important;color:#fff;padding:34px 24px 18px!important;margin:32px 0 0!important;font-family:system-ui,-apple-system,sans-serif;line-height:1.5;text-align:left}
footer.sbd .f-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:22px;max-width:1200px;margin:0 auto}
footer.sbd .f-col h3{font-size:1rem;margin-bottom:8px;padding-bottom:5px;border-bottom:1px solid rgba(255,255,255,.15);color:#90e0b8}
footer.sbd .f-col a,footer.sbd .f-col p{font-size:.88rem;display:block;margin-bottom:6px;color:rgba(255,255,255,.82)}
footer.sbd .f-bottom{text-align:center;margin-top:22px;padding-top:12px;border-top:1px solid rgba(255,255,255,.14);font-size:.82rem;color:rgba(255,255,255,.65)}
body > .wrap,body > .container,body > .cart-wrap,body > main{box-sizing:border-box!important;width:100%!important;max-width:1240px!important;margin-left:auto!important;margin-right:auto!important;padding-left:24px!important;padding-right:24px!important}
footer.sbd .f-grid{max-width:1192px}
button,[role="button"]{min-height:24px;min-width:24px}
header.sbd nav.menu{gap:8px}
header.sbd nav.menu a{padding:6px 8px;display:inline-block}
footer.sbd .f-col a{display:block;padding:5px 0;margin-bottom:4px}
.crumbs a{display:inline-block;padding:4px 2px}
.mini-qty button{width:32px!important;height:32px!important}
.mini-remove{min-height:32px}
.carousel .dots{gap:2px!important}
.carousel .dot{width:24px!important;height:24px!important;background:transparent!important;transform:none!important;position:relative}
.carousel .dot::before{content:"";position:absolute;inset:7px;border-radius:50%;background:rgba(255,255,255,.45);transition:transform .2s,background .2s}
.carousel .dot.active::before{background:#fff;transform:scale(1.3)}
.track-card{padding:48px 40px!important;min-height:520px;display:flex;flex-direction:column;justify-content:center;border-radius:16px!important;box-shadow:0 8px 28px rgba(16,24,40,.07)}
.track-card h1{font-size:2rem;margin-bottom:12px}
.track-card p.sub{font-size:.98rem!important;margin-bottom:36px!important}
.track-form{gap:20px!important}
.track-form input{height:56px;font-size:1.02rem}
.track-form button{height:56px;font-size:1.05rem;margin-top:10px}
@media (max-width:768px){.track-card{padding:28px 18px!important;min-height:0}}
html,body{min-height:100%}
body{min-height:100vh;min-height:100dvh;display:flex!important;flex-direction:column}
body > .wrap,body > .container,body > .cart-wrap,body > main{flex:1 0 auto}
body > footer.sbd{margin-top:auto!important;flex-shrink:0}
@media (max-width:768px){
body > .wrap,body > .container,body > .cart-wrap,body > main{padding-left:12px!important;padding-right:12px!important}
header.sbd .sbd-in{padding:10px 12px;gap:8px}
header.sbd .sbd-logo{font-size:1.2rem;margin-right:auto}
header.sbd nav.menu{order:2;gap:10px}
header.sbd .sbd-cart{order:2;padding:6px 12px;font-size:.78rem}
header.sbd form{order:3;flex:none;width:100%;margin:4px 0 0}
}
</style>"""
SITE_HEADER = """<header class="sbd">
  <div class="sbd-in">
    <a href="/" class="logo sbd-logo" aria-label="ShoppingBD Home">
      <span class="logo-mark" aria-hidden="true">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
          <path d="M6 7h12l-1 12H7L6 7Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
          <path d="M9.5 7V5.5a2.5 2.5 0 0 1 5 0V7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </span>
      <span class="logo-text">Shopping<span class="logo-bd">BD</span></span>
    </a>
    <nav class="menu"><a href="/">Home</a><a href="/categories">Categories \u25BE</a><a href="/track">Track Order</a></nav>
    <form action="/" method="get">
      <input type="text" id="q" name="q" placeholder="Search products...">
      <button type="submit">Search</button>
    </form>
    <button type="button" class="sbd-cart" onclick="typeof openCart === 'function' ? openCart() : location.href = '/cart'">Cart (<span id="cartCount">0</span>)</button>
  </div>
</header>
<script>
try {
  document.getElementById("cartCount").textContent = JSON.parse(localStorage.getItem("cart") || "[]").reduce(function (s, i) { return s + (i.qty || 0); }, 0);
  document.getElementById("q").value = new URLSearchParams(location.search).get("q") || "";
} catch (e) {}
</script>"""
SITE_FOOTER = """<footer class="sbd">
  <div class="f-grid">
    <div class="f-col" id="about"><h3>About Us</h3><p>ShoppingBD is an online store offering everyday electronics, fashion, home, and beauty items at fair prices.</p></div>
    <div class="f-col" id="contact"><h3>Contact Us</h3><a href="tel:+8801700000000">Phone: +880 1700-000000</a><a href="mailto:support@shopbd.com">Email: support@shopbd.com</a><p>Location: Dhaka, Bangladesh</p></div>
    <div class="f-col" id="privacy"><h3>Privacy Policy</h3><p>We only collect your name, phone number, and delivery address to process and deliver your orders safely.</p></div>
    <div class="f-col" id="refund"><h3>Refund Policy</h3><p>Damaged, defective, or wrong items can be reported within 3 days of delivery for replacement or refund.</p></div>
  </div>
  <div class="f-bottom">© 2026 ShoppingBD. All rights reserved.</div>
</footer>"""


SITE_CSS_TEXT = re.sub(r"</?style>", "", SITE_CSS)
SITE_CSS_VERSION = hashlib.md5(SITE_CSS_TEXT.encode()).hexdigest()[:8]


@app.route("/sbd.css")
def site_stylesheet():
    resp = app.response_class(SITE_CSS_TEXT, mimetype="text/css")
    resp.headers["Cache-Control"] = "public, max-age=2592000"   # the link has ?v=..., so a change loads at once
    return resp


@app.after_request
def same_header_footer(response):
    # every page except the admin panel shows the home page header and footer
    if request.path.startswith("/admin") or response.status_code != 200 or response.mimetype != "text/html":
        return response
    html = response.get_data(as_text=True)
    html = html.replace("<span>Delivery</span>", "<span>Delivery (Steadfast)</span>")
    # tracking result: courier line under the payment line
    html = re.sub(r'(<div class="order-meta">Payment:[^<]*</div>)', r'\1\n<div class="order-meta">Delivery: Home Delivery via Steadfast Courier</div>', html)
    # pages load in the background as soon as the mouse is over a link (Chrome / Edge)
    if request.path == "/" and 'class="thumb"' in html:
        seen = [0]
        def first_cards(m):
            seen[0] += 1
            return m.group(0).replace('loading="lazy"', 'loading="eager"') if seen[0] <= 2 else m.group(0)
        html = re.sub(r'<div class="thumb">\s*<img[^>]*>', first_cards, html)
    if request.path == "/":
        # banner pictures: use slideN.webp when that file has been uploaded, otherwise the .jpg
        def banner(m):
            webp = "/static/images/carousel/" + m.group(1) + ".webp"
            return 'src="' + (webp if os.path.exists(os.path.join(app.static_folder, "images", "carousel", m.group(1) + ".webp")) else m.group(0)[5:-1]) + '"'
        html = re.sub(r'src="/static/images/carousel/([A-Za-z0-9_-]+)\.(?:jpg|jpeg|png)"', banner, html)
    if request.path == "/" and not request.args.get("q"):
        first = re.search(r'<div class="slide active"><img src="([^"]+)"', html)
        if first:
            html = html.replace('<div class="slide active"><img ', '<div class="slide active"><img fetchpriority="high" decoding="async" ', 1)
            html = html.replace('<div class="slide"><img ', '<div class="slide"><img loading="lazy" decoding="async" ')
            html = html.replace("</head>", '<link rel="preload" as="image" href="' + first.group(1) + '" fetchpriority="high"></head>', 1)
    extra = '<link rel="stylesheet" href="/sbd.css?v=%s">' % SITE_CSS_VERSION
    if not (request.path in ("/", "/categories") or request.path.startswith(("/category/", "/product/"))):
        # form pages (cart, checkout, tracking): narrower content, kept in the middle
        extra += "<style>body > .wrap,body > .container,body > .cart-wrap,body > main{max-width:800px!important}</style>"
    css_link = re.search(r'<link rel="stylesheet" href="/sbd\.css[^>]*>', extra).group(0)
    extra = extra.replace(css_link, "")
    html = re.sub(r"<head[^>]*>", lambda m: m.group(0) + css_link, html, count=1)
    html = html.replace("</head>", extra + "</head>", 1)
    html, found = re.subn(r"<header\b.*?</header>", lambda m: SITE_HEADER, html, count=1, flags=re.S)
    if not found:
        html = re.sub(r"<body[^>]*>", lambda m: m.group(0) + SITE_HEADER, html, count=1)
    if 'role="main"' not in html and "<main" not in html:
        html = re.sub(r'<div class="(wrap|container|cart-wrap)"', lambda m: '<div role="main" class="' + m.group(1) + '"', html, count=1)
    html, found = re.subn(r"<footer\b.*?</footer>", lambda m: SITE_FOOTER, html, count=1, flags=re.S)
    if not found:
        html = html.replace("</body>", SITE_FOOTER + "</body>", 1)
    response.set_data(html)
    return response


SEARCH_TITLE_CSS = """<style>
#toolbar{margin-top:34px!important}
#heading{font-size:1.3rem;font-weight:800}
</style></head>"""


@app.after_request
def search_title(response):
    if not (request.path == "/" and request.args.get("q") and response.status_code == 200):
        return response
    html = response.get_data(as_text=True)
    html = re.sub(r'(id="count">)1 items<', r"\g<1>1 item<", html, count=1)
    response.set_data(html.replace("</head>", SEARCH_TITLE_CSS, 1))
    return response


if __name__ == "__main__":
    os.makedirs("static/images/products", exist_ok=True)
    init_db()
    print("ShoppingBD running at http://127.0.0.1:5000")
    app.run(debug=True)
