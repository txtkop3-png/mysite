<!DOCTYPE html>
<html lang="bn">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>ShoppingBD</title>
  <style>
    :root{--bg:#f6f7f9;--sand:#ffffff;--ink:#1f242d;--muted:#667085;--accent:#198754;--accent-h:#157347;--dark:#1f242d;--white:#fff;--line:#e4e7ec}
    *{margin:0;padding:0;box-sizing:border-box}
    html{scroll-behavior:smooth}
    body{font-family:system-ui,-apple-system,sans-serif;background:var(--bg);color:var(--ink);line-height:1.5}
    a{text-decoration:none;color:inherit}

    header{background:var(--dark);color:var(--white);position:sticky;top:0;z-index:100}
    .header-inner{max-width:1240px;margin:0 auto;padding:14px 24px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
    .logo{display:inline-flex;align-items:center;gap:8px;font-size:1.45rem;font-weight:800;letter-spacing:-0.02em}
    .logo-mark{display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:8px;background:var(--accent);color:var(--white)}
    .logo-bd{color:#90e0b8}
    nav.menu{display:flex;gap:16px;flex-wrap:wrap}
    nav.menu a{font-size:.9rem;font-weight:600;color:rgba(255,255,255,.88)}
    nav.menu a:hover{color:#90e0b8}
    .search-box{flex:1;min-width:200px;margin:0 16px 0 24px;display:flex;align-items:center;background:var(--white);border:1px solid var(--line);border-radius:12px;padding:3px 4px;overflow:hidden}
    .search-box input{flex:1;min-width:0;border:none;outline:none;padding:6px 10px;width:100%;color:var(--ink);background:transparent;border-radius:8px}
    .search-box button{background:var(--accent);border:none;padding:7px 14px;color:var(--white);border-radius:7px;font-weight:700;cursor:pointer}
    .search-box button:hover{background:var(--accent-h)}
    .cart-btn{flex-shrink:0;background:var(--white);color:var(--ink);padding:8px 16px;border-radius:9px;border:none;font-weight:700;cursor:pointer}

    /* ── Carousel ── */
    .carousel {
      position: relative;
      max-width: 1192px;
      width: calc(100% - 48px);
      height: 380px;
      overflow: hidden;
      background: transparent;
      margin: 14px auto 0 auto;
      border-radius: 14px;
    }
    .carousel .slides { position: relative; width: 100%; height: 100%; }
    .carousel .slide {
      position: absolute; inset: 0; opacity: 0;
      transition: opacity .6s ease; pointer-events: none; z-index: 1;
    }
    .carousel .slide.active { opacity: 1; pointer-events: auto; z-index: 2; }
    .carousel .slide img {
      width: 100%; height: 100%; object-fit: cover; object-position: center; display: block;
    }
    .carousel .arrow {
      position: absolute; top: 50%; transform: translateY(-50%);
      width: 42px; height: 42px; border-radius: 50%; border: none;
      background: rgba(15, 23, 42, 0.65); color: #fff; font-size: 26px; line-height: 1;
      cursor: pointer; z-index: 20; display: flex; align-items: center; justify-content: center;
      transition: background .2s;
    }
    .carousel .arrow:hover { background: rgba(15, 23, 42, 0.9); }
    .carousel .prev { left: 14px; }
    .carousel .next { right: 14px; }
    .carousel .dots {
      position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%);
      display: flex; align-items: center; gap: 8px; padding: 6px 12px;
      border-radius: 999px; background: rgba(15, 23, 42, 0.65); z-index: 20;
    }
    .carousel .dot {
      width: 10px; height: 10px; border-radius: 50%; border: none; padding: 0;
      cursor: pointer; background: rgba(255, 255, 255, 0.45);
      transition: transform .2s, background .2s;
    }
    .carousel .dot.active { background: #ffffff; transform: scale(1.3); }

    .title{text-align:center;margin:24px 0 14px;font-size:1.45rem;font-weight:800}
    .cat-bar{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-bottom:22px;padding:0 20px}
    .cat-btn{background:var(--white);border:1px solid var(--line);padding:8px 16px;border-radius:999px;font-weight:700;font-size:.88rem;color:var(--ink);cursor:pointer}
    .cat-btn.active,.cat-btn:hover{background:var(--accent);color:var(--white);border-color:var(--accent)}

    .wrap{max-width:1240px;margin:0 auto;padding:0 24px 20px}
    .toolbar{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;padding-bottom:8px;border-bottom:1.5px solid var(--line);font-weight:700}
    header + .wrap > .toolbar:first-child{margin-top:26px}
    .count{font-size:.85rem;color:var(--muted)}
    .grid{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
    .card{background:var(--white);border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column;transition:.2s;cursor:pointer}
    .card:hover{transform:translateY(-3px);box-shadow:0 8px 20px rgba(16,24,40,.08)}
    .thumb{height:165px;background:var(--sand);border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:center;overflow:hidden;padding:12px}
    .thumb img{width:100%;height:100%;object-fit:contain;border-radius:8px}
    .body{padding:14px;flex:1;display:flex;flex-direction:column}
    .cat{font-size:.72rem;font-weight:800;text-transform:uppercase;letter-spacing:.7px;color:var(--accent);margin-bottom:4px}
    .name{font-size:1rem;font-weight:700;margin-bottom:6px}
    .meta{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
    .price{font-size:1.12rem;font-weight:800;color:var(--accent)}
    .stock{font-size:.78rem;color:var(--muted);font-weight:600}
    .actions{display:flex;gap:8px;margin-top:auto}
    .btn-c,.btn-b{flex:1;padding:8px;border-radius:8px;font-size:.84rem;font-weight:700;cursor:pointer}
    .btn-c{background:#eef6f1;color:#157347;border:1px solid #c6e4d2}
    .btn-c:hover{background:#dff0e6}
    .btn-b{background:var(--accent);color:var(--white);border:none}
    .btn-b:hover{background:var(--accent-h)}

    .not-found{text-align:center;padding:60px 20px;color:var(--muted);grid-column:1/-1;background:var(--white);border:1px solid var(--line);border-radius:14px}
    .not-found h3{font-size:1.3rem;color:var(--ink);margin-bottom:8px}
    .not-found p{font-size:.92rem}

    /* ── Cart Sidebar ── */
    .cart-overlay{position:fixed;inset:0;background:rgba(15,23,42,.45);opacity:0;pointer-events:none;transition:.25s;z-index:150}
    .cart-overlay.open{opacity:1;pointer-events:auto}
    .cart-sidebar{position:fixed;top:0;right:-420px;width:380px;max-width:90vw;height:100vh;height:100dvh;background:var(--white);z-index:200;display:flex;flex-direction:column;transition:right .3s ease;box-shadow:-8px 0 30px rgba(0,0,0,.12);overflow:hidden}
    .cart-sidebar.open{right:0}
    .cart-header{display:flex;justify-content:space-between;align-items:center;padding:18px 20px;border-bottom:1px solid var(--line);flex-shrink:0}
    .cart-header h3{font-size:1.15rem;font-weight:800}
    .cart-close{background:none;border:none;font-size:1.6rem;line-height:1;cursor:pointer;color:var(--muted)}
    .cart-body{flex:1;overflow-y:auto;overflow-x:hidden;padding:16px 20px;scrollbar-width:none}
    .cart-body::-webkit-scrollbar{display:none}

    .mini-item{display:flex;gap:10px;padding:12px 0;border-bottom:1px solid var(--line);align-items:center;width:100%}
    .mini-item img{width:54px;height:54px;object-fit:contain;background:var(--bg);border-radius:8px;padding:6px;flex-shrink:0}
    .mini-item-info{flex:1;min-width:0}
    .mini-item-info .n{font-weight:700;font-size:.9rem;margin-bottom:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .mini-item-info a.n{display:block}
    .mini-item-info a.n:hover{color:var(--accent);text-decoration:underline}
    .mini-item-info .p{color:var(--accent);font-weight:800;font-size:.88rem}
    .mini-qty{display:flex;align-items:center;gap:5px;margin-top:5px}
    .mini-qty button{width:24px;height:24px;border-radius:6px;border:1px solid var(--line);background:var(--bg);cursor:pointer;font-weight:800;flex-shrink:0}
    .mini-qty span{font-size:.84rem;font-weight:700;min-width:18px;text-align:center}

    .mini-remove{
      background:#fee4e2;color:#b42318;border:none;cursor:pointer;
      font-size:.75rem;font-weight:700;padding:6px 8px;border-radius:7px;
      flex-shrink:0;align-self:center;
    }
    .mini-remove:hover{background:#fecdca}

    .cart-empty{text-align:center;color:var(--muted);padding:40px 0;font-size:.95rem}
    .cart-footer{padding:16px 20px;border-top:1px solid var(--line);background:var(--white);position:relative;z-index:10;flex-shrink:0;overflow:hidden}
    .cart-footer .total-row{display:flex;justify-content:space-between;font-weight:800;font-size:1.05rem;margin-bottom:12px}

    .cart-footer .go-cart,
    .cart-footer .go-checkout {
      display:flex;
      align-items:center;
      justify-content:center;
      width:100%;
      height:48px;
      box-sizing:border-box;
      text-align:center;
      border-radius:9px;
      font-size:1rem;
      font-weight:800;
      cursor:pointer;
      position:relative;
      z-index:11;
      pointer-events:auto;
      text-decoration:none;
      user-select:none;
      -webkit-tap-highlight-color:transparent;
    }
    .cart-footer .go-cart{
      background:var(--accent);
      color:#fff;
      margin-bottom:8px;
      border:none;
    }
    .cart-footer .go-cart:hover{background:var(--accent-h)}
    .cart-footer .go-checkout{
      background:#f6f7f9;
      color:var(--ink);
      border:1px solid var(--line);
      font-weight:700;
    }
    .cart-footer .go-checkout:hover{background:#eef1f5}

    @media (max-width:1024px){ .grid{grid-template-columns:repeat(3,1fr)} }

    @media (max-width:768px){
      .header-inner{padding:10px 12px;gap:8px;display:flex;flex-wrap:wrap;align-items:center}
      .logo{font-size:1.2rem;gap:6px;order:1;margin-right:auto}
      .logo-mark{width:28px;height:28px}
      nav.menu{order:2;gap:10px}
      nav.menu a{font-size:.8rem}
      .cart-btn{order:2;padding:6px 12px;font-size:.78rem;border-radius:8px;margin-left:0}
      .search-box{order:3;width:100%;margin:4px 0 0 0;flex:none;box-sizing:border-box}
      .search-box input{width:100%;padding:5px}

      .carousel {
        height: 140px;
        width: 100%;
        max-width: 100%;
        margin: 0;
        border-radius: 0;
        background: #0f172a;
      }
      .carousel .slide img {
        object-fit: cover;
        object-position: center;
        transform: scale(1.15);
      }
      .carousel .arrow {
        width: 26px;
        height: 26px;
        font-size: 16px;
      }
      .carousel .prev { left: 4px; }
      .carousel .next { right: 4px; }
      .carousel .dots {
        bottom: 5px;
        padding: 3px 8px;
      }

      .wrap{padding:0 12px 20px}
      .grid{grid-template-columns:repeat(2,1fr);gap:10px}
      .thumb{height:125px;padding:8px}
      .body{padding:10px}
      .name{font-size:.9rem}
      .price{font-size:1rem}
      .stock{font-size:.72rem}
      .actions{flex-direction:column;gap:6px}
      .btn-c,.btn-b{padding:7px 6px;font-size:.78rem}
    }

    footer{background:var(--dark);color:var(--white);padding:34px 24px 18px;margin-top:32px}
    .f-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:22px;max-width:1200px;margin:0 auto}
    .f-col h3{font-size:1rem;margin-bottom:8px;padding-bottom:5px;border-bottom:1px solid rgba(255,255,255,.15);color:#90e0b8}
    .f-col a,.f-col p{font-size:.88rem;display:block;margin-bottom:6px;color:rgba(255,255,255,.82)}
    .f-bottom{text-align:center;margin-top:22px;padding-top:12px;border-top:1px solid rgba(255,255,255,.14);font-size:.82rem;color:rgba(255,255,255,.65)}

    .toast{position:fixed;bottom:22px;right:22px;background:var(--dark);color:var(--white);padding:11px 18px;border-radius:10px;opacity:0;transform:translateY(14px);transition:.25s;z-index:300;font-weight:600;pointer-events:none}
    .toast.show{opacity:1;transform:translateY(0)}
  </style>
</head>
<body>
<header>
  <div class="header-inner">
    <a href="/" class="logo" aria-label="ShoppingBD Home">
      <span class="logo-mark" aria-hidden="true">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
          <path d="M6 7h12l-1 12H7L6 7Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
          <path d="M9.5 7V5.5a2.5 2.5 0 0 1 5 0V7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </span>
      <span class="logo-text">Shopping<span class="logo-bd">BD</span></span>
    </a>
    <nav class="menu">
      <a href="/">Home</a>
      <a href="#categories">Categories</a>
      <a href="/track">Track Order</a>
    </nav>
    <div class="search-box">
      <input type="text" id="q" placeholder="Search products..." value="{{ search_query or '' }}" onkeydown="if(event.key==='Enter'){goHomeSearch()}">
      <button type="button" onclick="goHomeSearch()">Search</button>
    </div>
    <button type="button" class="cart-btn" onclick="openCart()">Cart (<span id="cartCount">0</span>)</button>
  </div>
</header>

{% if not search_query %}
<section class="carousel" id="carousel">
  <div class="slides">
    <div class="slide active"><img src="{{ url_for('static', filename='images/carousel/slide1.jpg') }}" alt="Slide 1"></div>
    <div class="slide"><img src="{{ url_for('static', filename='images/carousel/slide2.jpg') }}" alt="Slide 2"></div>
    <div class="slide"><img src="{{ url_for('static', filename='images/carousel/slide3.jpg') }}" alt="Slide 3"></div>
  </div>
  <button type="button" class="arrow prev" id="carPrevBtn" aria-label="Previous slide">&#8249;</button>
  <button type="button" class="arrow next" id="carNextBtn" aria-label="Next slide">&#8250;</button>
  <div class="dots" id="carouselDots">
    <button type="button" class="dot active" data-idx="0" aria-label="Slide 1"></button>
    <button type="button" class="dot" data-idx="1" aria-label="Slide 2"></button>
    <button type="button" class="dot" data-idx="2" aria-label="Slide 3"></button>
  </div>
</section>

<h2 class="title" id="categories">Shop by Category</h2>
<div class="cat-bar" id="catBar">
  <button type="button" class="cat-btn active" data-cat="all">All Categories</button>
  <button type="button" class="cat-btn" data-cat="electronics">Electronics</button>
  <button type="button" class="cat-btn" data-cat="fashion">Fashion</button>
  <button type="button" class="cat-btn" data-cat="home">Home</button>
  <button type="button" class="cat-btn" data-cat="beauty">Beauty</button>
  <button type="button" class="cat-btn" data-cat="lifestyle">Lifestyle</button>
</div>
{% endif %}

<div class="wrap" id="products">
  <div class="toolbar" id="toolbar">
    <span id="heading">{% if search_query %}Search Results for "{{ search_query }}"{% else %}All Products{% endif %}</span>
    <span class="count" id="count">{{ products|length }} items</span>
  </div>
  <div class="grid" id="grid">
    {% for p in products %}
    <div class="card" data-id="{{ p.id }}" data-name="{{ p.name }}" data-price="{{ p.price }}" data-icon="{{ p.icon }}" data-cat="{{ p.category }}" onclick="location.href='/product/{{ p.id }}'">
      <div class="thumb">
        <img src="{{ url_for('static', filename=p.icon.replace('.png', '.webp').replace('.jpg', '.webp').replace('.jpeg', '.webp')) }}"
             alt="{{ p.name }}" loading="lazy"
             onerror="this.onerror=null; this.src='{{ url_for('static', filename=p.icon) }}'">
      </div>
      <div class="body">
        <div class="cat">{{ 'Lifestyle' if p.category == 'all' else p.category }}</div>
        <div class="name">{{ p.name }}</div>
        <div class="meta">
          <span class="price">৳{{ p.price }}</span>
          <span class="stock">Stock: {{ p.stock }}</span>
        </div>
        <div class="actions">
          <button type="button" class="btn-c" onclick="event.stopPropagation(); addCard(this,0)">Add to Cart</button>
          <button type="button" class="btn-b" onclick="event.stopPropagation(); addCard(this,1)">Buy Now</button>
        </div>
      </div>
    </div>
    {% endfor %}
    {% if not products %}
    <div class="not-found">
      <h3>😕 No products found</h3>
      <p>Try a different search term or browse categories.</p>
    </div>
    {% endif %}
  </div>
</div>

<footer>
  <div class="f-grid">
    <div class="f-col" id="about"><h3>About Us</h3><p>ShoppingBD is an online store offering everyday electronics, fashion, home, and beauty items at fair prices.</p></div>
    <div class="f-col" id="contact"><h3>Contact Us</h3><a href="tel:+8801700000000">Phone: +880 1700-000000</a><a href="mailto:support@shopbd.com">Email: support@shopbd.com</a><p>Location: Dhaka, Bangladesh</p></div>
    <div class="f-col" id="privacy"><h3>Privacy Policy</h3><p>We only collect your name, phone number, and delivery address to process and deliver your orders safely.</p></div>
    <div class="f-col" id="refund"><h3>Refund Policy</h3><p>Damaged, defective, or wrong items can be reported within 3 days of delivery for replacement or refund.</p></div>
  </div>
  <div class="f-bottom">© 2026 ShoppingBD. All rights reserved.</div>
</footer>

<!-- Cart Sidebar -->
<div class="cart-overlay" id="cartOverlay" onclick="closeCart()"></div>
<aside class="cart-sidebar" id="cartSidebar">
  <div class="cart-header">
    <h3>🛒 Your Cart</h3>
    <button class="cart-close" onclick="closeCart()">×</button>
  </div>
  <div class="cart-body" id="miniCartBody"></div>
  <div class="cart-footer" id="miniCartFooter" style="display:none;">
    <div class="total-row"><span>Total</span><span id="miniTotal">৳0</span></div>
    <a href="/cart" class="go-cart">View Full Cart</a>
    <a href="/checkout" class="go-checkout">Checkout →</a>
  </div>
</aside>

<div class="toast" id="toast">Added to cart!</div>

<script>
// ── Carousel ──
(function() {
  var carousel = document.getElementById("carousel");
  if (!carousel) return;
  var slides = carousel.querySelectorAll(".slide");
  var dots = carousel.querySelectorAll(".dot");
  var prevBtn = document.getElementById("carPrevBtn");
  var nextBtn = document.getElementById("carNextBtn");
  var idx = 0, timer = null;
  function goTo(n) {
    idx = ((n % slides.length) + slides.length) % slides.length;
    slides.forEach(function(slide, i) { slide.classList.toggle("active", i === idx); });
    dots.forEach(function(dot, i) { dot.classList.toggle("active", i === idx); });
  }
  function restart() { if (timer) clearInterval(timer); timer = setInterval(function() { goTo(idx + 1); }, 3000); }
  if (prevBtn) prevBtn.addEventListener("click", function() { goTo(idx - 1); restart(); });
  if (nextBtn) nextBtn.addEventListener("click", function() { goTo(idx + 1); restart(); });
  dots.forEach(function(dot, i) { dot.addEventListener("click", function() { goTo(i); restart(); }); });
  goTo(0); restart();
})();

function getCart(){ try{return JSON.parse(localStorage.getItem("cart")||"[]");}catch{return[];} }
function saveCart(c){ localStorage.setItem("cart", JSON.stringify(c)); updateHomeCartCount(); renderMiniCart(); }
function updateHomeCartCount(){
  var total = getCart().reduce((s,i)=>s+(i.qty||0), 0);
  var el = document.getElementById("cartCount");
  if (el) el.textContent = total;
}

// ── Cart Sidebar ──
function openCart(){
  document.getElementById("cartSidebar").classList.add("open");
  document.getElementById("cartOverlay").classList.add("open");
  renderMiniCart();
}
function closeCart(){
  document.getElementById("cartSidebar").classList.remove("open");
  document.getElementById("cartOverlay").classList.remove("open");
}
function renderMiniCart(){
  var cart = getCart();
  var body = document.getElementById("miniCartBody");
  var footer = document.getElementById("miniCartFooter");
  var totalEl = document.getElementById("miniTotal");

  if (!cart.length) {
    body.innerHTML = '<div class="cart-empty">Your cart is empty.</div>';
    footer.style.display = "none";
    return;
  }

  var html = "";
  var total = 0;
  cart.forEach(function(item, idx){
    var lineTotal = item.price * item.qty;
    total += lineTotal;
    var imgSrc = "/static/" + (item.icon || "").replace(".png", ".webp").replace(".jpg", ".webp").replace(".jpeg", ".webp");
    html += `<div class="mini-item">
      <a href="/product/${item.id}"><img src="${imgSrc}" alt="${item.name}" onerror="this.onerror=null;this.src='/static/${item.icon}'"></a>
      <div class="mini-item-info">
        <a class="n" href="/product/${item.id}">${item.name}</a>
        <div class="p">৳${item.price}</div>
        <div class="mini-qty">
          <button onclick="miniQty(${idx},-1)">−</button>
          <span>${item.qty}</span>
          <button onclick="miniQty(${idx},1)">+</button>
        </div>
      </div>
      <button class="mini-remove" onclick="miniRemove(${idx})">🗑 Remove</button>
    </div>`;
  });
  body.innerHTML = html;
  footer.style.display = "block";
  totalEl.textContent = "৳" + total;
}
function miniQty(idx, delta){
  var cart = getCart();
  if(!cart[idx]) return;
  cart[idx].qty += delta;
  if(cart[idx].qty < 1) cart[idx].qty = 1;
  saveCart(cart);
  renderMiniCart();
}
function miniRemove(idx){
  var cart = getCart();
  cart.splice(idx, 1);
  saveCart(cart);
  renderMiniCart();
}

function addCard(btn, goCheckout){
  var card = btn.closest(".card");
  var item = { id: Number(card.dataset.id), name: card.dataset.name, price: Number(card.dataset.price), icon: card.dataset.icon, qty: 1 };
  var cart = getCart();
  var found = cart.find(i=>i.id===item.id);
  if(found) found.qty += 1; else cart.push(item);
  saveCart(cart);

  if(goCheckout) {
    location.href = "/checkout";
  } else {
    var t = document.getElementById("toast");
    t.textContent = `"${item.name}" added to cart!`;
    t.classList.add("show");
    clearTimeout(t._timer);
    t._timer = setTimeout(()=>t.classList.remove("show"), 2000);
  }
}

function goHomeSearch() {
  var q = (document.getElementById("q").value || "").trim();
  if (!q) location.href = "/";
  else location.href = "/?q=" + encodeURIComponent(q);
}

document.querySelectorAll(".cat-btn").forEach(function(btn) {
  btn.addEventListener("click", function() {
    document.querySelectorAll(".cat-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    var cat = btn.dataset.cat;
    var cards = document.querySelectorAll("#grid .card");
    cards.forEach(function(card) {
      var own = (card.dataset.cat || "").toLowerCase();
      if (own === "all") own = "lifestyle";
      if (cat === "all" || own === cat) {
        card.style.display = "";
      } else {
        card.style.display = "none";
      }
    });
  });
});

updateHomeCartCount();
renderMiniCart();
window.addEventListener("storage", updateHomeCartCount);
</script>
</body>
</html>
