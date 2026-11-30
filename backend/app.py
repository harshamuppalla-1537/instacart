import os, sqlite3, secrets
from flask import Flask, request, jsonify, g, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "instacart.db")
app = Flask(__name__, static_folder=os.path.join(BASE, "..", "frontend"), static_url_path="")

SEED = [
 ("Banana","Fruits",0.59,"1 lb","🍌"),("Apple","Fruits",1.20,"1 lb","🍎"),
 ("Strawberries","Fruits",3.99,"1 box","🍓"),("Carrot","Vegetables",0.99,"1 lb","🥕"),
 ("Broccoli","Vegetables",1.79,"1 head","🥦"),("Tomato","Vegetables",1.49,"1 lb","🍅"),
 ("Milk","Dairy",2.89,"1 gal","🥛"),("Cheese","Dairy",3.49,"8 oz","🧀"),
 ("Eggs","Dairy",3.19,"12 ct","🥚"),("Bread","Bakery",2.49,"1 loaf","🍞"),
 ("Croissant","Bakery",1.99,"1 pc","🥐"),("Chicken","Meat",5.99,"1 lb","🍗"),
 ("Salmon","Meat",9.99,"1 lb","🐟"),("Orange Juice","Beverages",3.99,"52 oz","🧃"),
 ("Cola","Beverages",1.99,"2 L","🥤"),("Chips","Snacks",2.79,"1 bag","🍟"),
 ("Chocolate","Snacks",1.89,"1 bar","🍫"),("Rice","Pantry",4.49,"2 lb","🍚"),
]

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close(_):
    d = g.pop("db", None)
    if d: d.close()

def init_db():
    c = sqlite3.connect(DB)
    c.executescript(open(os.path.join(BASE, "schema.sql")).read())
    if c.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
        c.executemany("INSERT INTO products(name,category,price,unit,emoji) VALUES(?,?,?,?,?)", SEED)
    c.commit(); c.close()

def current_user():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    return db().execute("SELECT u.* FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token=?", (token,)).fetchone()

@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")

@app.get("/api/categories")
def categories():
    rows = db().execute("SELECT DISTINCT category FROM products ORDER BY category").fetchall()
    return jsonify([r["category"] for r in rows])

@app.get("/api/products")
def products():
    cat, q = request.args.get("category", ""), request.args.get("q", "")
    sql, args = "SELECT * FROM products WHERE name LIKE ?", [f"%{q}%"]
    if cat:
        sql += " AND category=?"; args.append(cat)
    return jsonify([dict(r) for r in db().execute(sql, args).fetchall()])

@app.post("/api/register")
def register():
    d = request.get_json() or {}
    if not all(d.get(k) for k in ("name", "email", "password")):
        return jsonify(error="All fields required"), 400
    try:
        cur = db().execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
            (d["name"], d["email"].lower(), generate_password_hash(d["password"])))
        db().commit()
    except sqlite3.IntegrityError:
        return jsonify(error="Email already registered"), 409
    return login_user(cur.lastrowid, d["name"])

def login_user(uid, name):
    token = secrets.token_hex(24)
    db().execute("INSERT INTO sessions(token,user_id) VALUES(?,?)", (token, uid)); db().commit()
    return jsonify(token=token, name=name)

@app.post("/api/login")
def login():
    d = request.get_json() or {}
    u = db().execute("SELECT * FROM users WHERE email=?", (d.get("email", "").lower(),)).fetchone()
    if not u or not check_password_hash(u["password_hash"], d.get("password", "")):
        return jsonify(error="Invalid email or password"), 401
    return login_user(u["id"], u["name"])

@app.post("/api/orders")
def place_order():
    u = current_user()
    if not u: return jsonify(error="Please log in"), 401
    d = request.get_json() or {}
    items, address = d.get("items", []), d.get("address", "").strip()
    if not items or not address: return jsonify(error="Cart and address required"), 400
    total, lines = 0, []
    for it in items:
        p = db().execute("SELECT * FROM products WHERE id=?", (it["product_id"],)).fetchone()
        if not p or int(it["quantity"]) < 1: return jsonify(error="Invalid item"), 400
        total += p["price"] * int(it["quantity"]); lines.append((p["id"], int(it["quantity"]), p["price"]))
    cur = db().execute("INSERT INTO orders(user_id,address,total) VALUES(?,?,?)", (u["id"], address, round(total, 2)))
    db().executemany("INSERT INTO order_items(order_id,product_id,quantity,price) VALUES(?,?,?,?)",
                     [(cur.lastrowid, *l) for l in lines])
    db().commit()
    return jsonify(order_id=cur.lastrowid, total=round(total, 2))

@app.get("/api/orders")
def my_orders():
    u = current_user()
    if not u: return jsonify(error="Please log in"), 401
    out = []
    for o in db().execute("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC", (u["id"],)).fetchall():
        items = db().execute("""SELECT p.name,p.emoji,oi.quantity,oi.price FROM order_items oi
                                JOIN products p ON p.id=oi.product_id WHERE oi.order_id=?""", (o["id"],)).fetchall()
        out.append({**dict(o), "items": [dict(i) for i in items]})
    return jsonify(out)

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
