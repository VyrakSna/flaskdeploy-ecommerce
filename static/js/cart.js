// Simple cart stored in localStorage.
// Shape: [{ product_id, name, price, quantity, image_url }]

const CART_KEY = 'cart';

function readCart() {
  try {
    const raw = localStorage.getItem(CART_KEY);
    const data = raw ? JSON.parse(raw) : [];
    return Array.isArray(data) ? data : [];
  } catch {
    return [];
  }
}

function writeCart(items) {
  localStorage.setItem(CART_KEY, JSON.stringify(items));
  updateCartBadge();
}

function updateCartBadge() {
  // Optional: if you later add a badge element, hook it up here.
}

function addToCart(item) {
  const cart = readCart();
  const existing = cart.find(x => x.product_id === item.product_id);
  if (existing) {
    existing.quantity += item.quantity || 1;
  } else {
    cart.push({
      product_id: item.product_id,
      name: item.name,
      price: Number(item.price),
      quantity: item.quantity || 1,
      image_url: item.image_url || ''
    });
  }
  writeCart(cart);
}

function removeFromCart(productId) {
  const cart = readCart().filter(x => x.product_id !== productId);
  writeCart(cart);
}

function setCartQuantity(productId, qty) {
  const cart = readCart();
  const item = cart.find(x => x.product_id === productId);
  if (!item) return;
  item.quantity = Math.max(1, Number(qty) || 1);
  writeCart(cart);
}

function clearCart() {
  writeCart([]);
}

function cartTotal(cart) {
  return cart.reduce((sum, x) => sum + Number(x.price) * Number(x.quantity), 0);
}

// Expose helpers globally for inline onclick handlers
window.Cart = {
  readCart,
  addToCart,
  removeFromCart,
  setCartQuantity,
  clearCart,
  cartTotal,
};

