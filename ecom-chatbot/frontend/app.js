// frontend/app.js
let token = localStorage.getItem('token');

const pages = ['home', 'products', 'cart', 'orders', 'login', 'register', 'chat'];

function showPage(pageId) {
  pages.forEach(p => {
    document.getElementById(p).classList.add('hidden');
  });
  document.getElementById(pageId).classList.remove('hidden');
}

document.getElementById('home-btn').onclick = () => showPage('home');
document.getElementById('products-btn').onclick = () => { showPage('products'); loadProducts(); };
document.getElementById('cart-btn').onclick = () => { showPage('cart'); loadCart(); };
document.getElementById('orders-btn').onclick = () => { showPage('orders'); loadOrders(); };
document.getElementById('login-btn').onclick = () => showPage('login');
document.getElementById('register-btn').onclick = () => showPage('register');
document.getElementById('logout-btn').onclick = () => {
  token = null;
  localStorage.removeItem('token');
  alert('Logged out successfully');
  showPage('home');
};
document.getElementById('chat-btn').onclick = () => showPage('chat');

// Auth functions
document.getElementById('login-form').onsubmit = async (e) => {
  e.preventDefault();
  const email = document.getElementById('login-email').value;
  const password = document.getElementById('login-password').value;
  try {
    const res = await fetch('/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ username: email, password })
    });
    const data = await res.json();
    if (res.ok) {
      token = data.access_token;
      localStorage.setItem('token', token);
      alert('Logged in successfully');
      showPage('home');
    } else {
      alert('Login failed');
    }
  } catch (e) {
    console.error(e);
    alert('Error logging in');
  }
};

document.getElementById('register-form').onsubmit = async (e) => {
  e.preventDefault();
  const name = document.getElementById('register-name').value;
  const email = document.getElementById('register-email').value;
  const password = document.getElementById('register-password').value;
  try {
    const res = await fetch('/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, email, password })
    });
    const data = await res.json();
    if (res.ok) {
      token = data.access_token;
      localStorage.setItem('token', token);
      alert('Registered and logged in successfully');
      showPage('home');
    } else {
      alert('Registration failed');
    }
  } catch (e) {
    console.error(e);
    alert('Error registering');
  }
};

// Products
async function loadProducts() {
  try {
    const res = await fetch('/products');
    const products = await res.json();
    const productList = document.getElementById('product-list');
    productList.innerHTML = '';
    products.forEach(p => {
      const div = document.createElement('div');
      div.className = 'product';
      div.innerHTML = `
        <h3>${p.name}</h3>
        <p>${p.description}</p>
        <p class="price">$${p.price.toFixed(2)}</p>
        <button onclick="addToCart(${p.product_id})">🛒 Add to Cart</button>
      `;
      productList.appendChild(div);
    });
  } catch (e) {
    console.error(e);
  }
}

async function addToCart(productId) {
  if (!token) {
    alert('Please login first');
    return;
  }
  try {
    const res = await fetch('/cart/add', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({ product_id: productId, quantity: 1 })
    });
    if (res.ok) {
      alert('Added to cart');
    } else {
      alert('Failed to add to cart');
    }
  } catch (e) {
    console.error(e);
  }
}

// Cart
async function loadCart() {
  if (!token) {
    alert('Please login first');
    return;
  }
  try {
    const res = await fetch('/cart', {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    const items = await res.json();
    const cartItems = document.getElementById('cart-items');
    cartItems.innerHTML = '';
    if (items.length === 0) {
      cartItems.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">Your cart is empty</p>';
      return;
    }
    items.forEach(async (i) => {
      const prodRes = await fetch(`/products/${i.product_id}`);
      const product = await prodRes.json();
      const div = document.createElement('div');
      div.className = 'cart-item';
      div.innerHTML = `
        <div>
          <h4>${product.name}</h4>
          <p>$${product.price.toFixed(2)} each</p>
        </div>
        <div class="quantity">
          <span>Qty: ${i.quantity}</span>
          <button onclick="removeFromCart(${i.product_id})">❌</button>
        </div>
      `;
      cartItems.appendChild(div);
    });
  } catch (e) {
    console.error(e);
  }
}

async function removeFromCart(productId) {
  if (!token) return;
  try {
    const res = await fetch(`/cart/remove/${productId}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${token}` }
    });
    if (res.ok) {
      loadCart(); // Refresh cart
    }
  } catch (e) {
    console.error(e);
  }
}

document.getElementById('checkout-btn').onclick = async () => {
  if (!token) {
    alert('Please login first');
    return;
  }
  try {
    // Get cart items
    const cartRes = await fetch('/cart', { headers: { 'Authorization': `Bearer ${token}` } });
    const cartItems = await cartRes.json();
    if (!cartItems.length) {
      alert('Cart is empty');
      return;
    }
    // Get product details for each item
    const items = [];
    for (const item of cartItems) {
      const prodRes = await fetch(`/products/${item.product_id}`);
      const product = await prodRes.json();
      items.push({ product_id: product.product_id, name: product.name, price: product.price, quantity: item.quantity });
    }
    // Checkout
    const paymentMethod = prompt('Enter payment method (e.g., credit_card):');
    if (!paymentMethod) return;
    const res = await fetch('/checkout', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({ items, payment_method: paymentMethod })
    });
    const data = await res.json();
    if (res.ok) {
      alert(`Order placed! Order ID: ${data.order_id}`);
      loadCart(); // Refresh cart
    } else {
      alert('Checkout failed');
    }
  } catch (e) {
    console.error(e);
    alert('Error during checkout');
  }
};

// Orders
async function loadOrders() {
  if (!token) {
    alert('Please login first');
    return;
  }
  try {
    const res = await fetch('/orders', { headers: { 'Authorization': `Bearer ${token}` } });
    const orders = await res.json();
    const orderList = document.getElementById('order-list');
    orderList.innerHTML = '';
    if (orders.length === 0) {
      orderList.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">No orders found</p>';
      return;
    }
    orders.forEach(o => {
      const div = document.createElement('div');
      div.className = 'order';
      div.innerHTML = `
        <h4>📦 Order ${o.order_id}</h4>
        <p class="status ${o.status.toLowerCase()}">${o.status}</p>
        <p><strong>Total:</strong> $${o.total_amount.toFixed(2)}</p>
        <p><strong>Items:</strong> ${o.items.map(i => `${i.name} x${i.quantity}`).join(', ')}</p>
      `;
      orderList.appendChild(div);
    });
  } catch (e) {
    console.error(e);
  }
}

// Chat
const chatDiv = document.getElementById("chat-messages");
const messageInput = document.getElementById("message");
const orderInput = document.getElementById("order_id");
const sendChatBtn = document.getElementById("send-chat");

function addMessage(text, cls="bot") {
  const el = document.createElement("div");
  el.className = `msg ${cls}`;
  el.innerText = text;
  chatDiv.appendChild(el);
  const br = document.createElement("div"); br.className = "clear";
  chatDiv.appendChild(br);
  chatDiv.scrollTop = chatDiv.scrollHeight;
}

sendChatBtn.onclick = async () => {
  const text = messageInput.value.trim();
  if (!text) return;
  addMessage(text, "user");
  messageInput.value = "";
  addMessage("Thinking...", "bot");
  const payload = { message: text };
  if (orderInput.value.trim()) payload.order_id = orderInput.value.trim();
  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    // remove last 'Thinking...' if present
    const bots = document.querySelectorAll(".msg.bot");
    if (bots && bots.length) {
      const lastBot = bots[bots.length - 1];
      if (lastBot && lastBot.innerText === "Thinking...") lastBot.remove();
    }
    addMessage(data.response || "No response from server.", "bot");
  } catch (e) {
    console.error(e);
    addMessage("Error contacting server.", "bot");
  }
};

// Initialize
showPage('home');
