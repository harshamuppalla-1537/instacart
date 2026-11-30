const $ = id => document.getElementById(id);
let cart = {}, productsById = {}, category = "", token = localStorage.token || "", isRegister = false;

async function api(path, opts = {}) {
  opts.headers = { "Content-Type": "application/json", ...(token ? { Authorization: "Bearer " + token } : {}) };
  if (opts.body) opts.body = JSON.stringify(opts.body);
  const r = await fetch("/api" + path, opts);
  const data = await r.json();
  if (!r.ok) throw new Error(data.error || "Error");
  return data;
}

async function loadCategories() {
  const cats = await api("/categories");
  $("cats").innerHTML = ["All", ...cats].map(c =>
    `<button class="${(c==='All'?'':c)===category?'active':''}" data-c="${c==='All'?'':c}">${c}</button>`).join("");
  $("cats").querySelectorAll("button").forEach(b => b.onclick = () => { category = b.dataset.c; loadCategories(); loadProducts(); });
}

async function loadProducts() {
  $("ordersView").classList.add("hidden"); $("products").classList.remove("hidden");
  const list = await api(`/products?category=${encodeURIComponent(category)}&q=${encodeURIComponent($("search").value)}`);
  list.forEach(p => productsById[p.id] = p);
  $("products").innerHTML = list.map(p => `<div class="card"><div class="e">${p.emoji}</div>
    <div>${p.name}</div><small>${p.unit}</small><div class="p">$${p.price.toFixed(2)}</div>
    <button onclick="addToCart(${p.id})">Add</button></div>`).join("") || "<p>No products found.</p>";
}

function addToCart(id) { cart[id] = (cart[id] || 0) + 1; renderCart(); }
function changeQty(id, d) { cart[id] += d; if (cart[id] <= 0) delete cart[id]; renderCart(); }

function renderCart() {
  let total = 0, count = 0;
  $("cartItems").innerHTML = Object.entries(cart).map(([id, q]) => {
    const p = productsById[id]; total += p.price * q; count += q;
    return `<div class="line"><span>${p.emoji} ${p.name}</span>
      <span><button onclick="changeQty(${id},-1)">−</button> ${q} <button onclick="changeQty(${id},1)">+</button></span></div>`;
  }).join("") || "<p>Cart is empty.</p>";
  $("cartTotal").textContent = total.toFixed(2); $("cartCount").textContent = count;
}

$("checkout").onclick = async () => {
  try {
    const items = Object.entries(cart).map(([id, q]) => ({ product_id: +id, quantity: q }));
    const r = await api("/orders", { method: "POST", body: { items, address: $("address").value } });
    cart = {}; renderCart(); $("cartMsg").style.color = "green";
    $("cartMsg").textContent = `Order #${r.order_id} placed! Total $${r.total}`;
  } catch (e) {
    $("cartMsg").style.color = "#c00"; $("cartMsg").textContent = e.message;
    if (e.message.includes("log in")) openModal();
  }
};

$("ordersBtn").onclick = async () => {
  if (!token) return openModal();
  const orders = await api("/orders");
  $("products").classList.add("hidden"); $("ordersView").classList.remove("hidden");
  $("ordersView").innerHTML = "<h2>My Orders</h2>" + (orders.map(o => `<div class="order">
    <b>Order #${o.id}</b> · ${o.status} · $${o.total.toFixed(2)} · ${o.created_at}<br><small>${o.address}</small>
    <div>${o.items.map(i => `${i.emoji} ${i.name} ×${i.quantity}`).join(", ")}</div></div>`).join("") || "<p>No orders yet.</p>");
};

function openModal() { $("modal").classList.remove("hidden"); }
function updateAuthBtn() { $("authBtn").textContent = token ? "Logout" : "Login"; }
$("authBtn").onclick = () => { if (token) { token = ""; localStorage.removeItem("token"); updateAuthBtn(); } else openModal(); };
$("closeModal").onclick = e => { e.preventDefault(); $("modal").classList.add("hidden"); };
$("toggleAuth").onclick = e => {
  e.preventDefault(); isRegister = !isRegister;
  $("name").classList.toggle("hidden", !isRegister);
  $("modalTitle").textContent = $("authSubmit").textContent = isRegister ? "Register" : "Login";
};
$("authSubmit").onclick = async () => {
  try {
    const r = await api(isRegister ? "/register" : "/login", { method: "POST",
      body: { name: $("name").value, email: $("email").value, password: $("password").value } });
    token = r.token; localStorage.token = token; updateAuthBtn(); $("modal").classList.add("hidden");
  } catch (e) { $("authMsg").textContent = e.message; }
};

$("cartBtn").onclick = () => $("cart").classList.remove("hidden");
$("closeCart").onclick = () => $("cart").classList.add("hidden");
$("search").oninput = loadProducts;

loadCategories(); loadProducts().then(renderCart); updateAuthBtn();
