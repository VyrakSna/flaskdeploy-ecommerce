// Admin dashboard functions

// Check if user is admin
function checkAdminAuth() {
    const user = localStorage.getItem('user');
    if (!user) {
        window.location.href = '/login?redirect=/admin';
        return false;
    }

    const userData = JSON.parse(user);
    if (!userData.is_admin) {
        alert('Access denied. Admin privileges required.');
        window.location.href = '/';
        return false;
    }

    return true;
}

// Tab management
function showTab(tabName) {
    const tabs = document.querySelectorAll('.tab-content');
    const buttons = document.querySelectorAll('.tab-btn');

    tabs.forEach(tab => tab.classList.remove('active'));
    buttons.forEach(btn => btn.classList.remove('active'));

    document.getElementById(`${tabName}-tab`).classList.add('active');
    event.target.classList.add('active');

    // Load data when switching tabs
    if (tabName === 'categories') loadCategories();
    if (tabName === 'products') {
        loadProducts();
        loadCategoriesForSelect();
    }
    if (tabName === 'orders') loadOrders();
}

// Categories Management
let categories = [];

async function readErrorMessage(response) {
    try {
        const data = await response.json();
        return data.error || data.msg || data.message || JSON.stringify(data);
    } catch (e) {
        try {
            const text = await response.text();
            return text || `${response.status} ${response.statusText}`;
        } catch (_) {
            return `${response.status} ${response.statusText}`;
        }
    }
}

async function loadCategories() {
    try {
        const response = await fetch('/api/categories/');
        categories = await response.json();
        renderCategories();
    } catch (error) {
        console.error('Error loading categories:', error);
    }
}

function renderCategories() {
    const container = document.getElementById('categories-list');

    if (categories.length === 0) {
        container.innerHTML = '<p>No categories found.</p>';
        return;
    }

    let html = '<table class="admin-table"><thead><tr><th>ID</th><th>Name</th><th>Description</th><th>Actions</th></tr></thead><tbody>';

    categories.forEach(cat => {
        html += `
            <tr>
                <td>${cat.id}</td>
                <td>${cat.name}</td>
                <td>${cat.description || 'N/A'}</td>
                <td>
                    <button class="btn btn-secondary" onclick="editCategory(${cat.id})">Edit</button>
                    <button class="btn btn-danger" onclick="deleteCategory(${cat.id})">Delete</button>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    container.innerHTML = html;
}

function showCategoryForm(categoryId = null) {
    const form = document.getElementById('category-form');
    const title = document.getElementById('category-form-title');

    if (categoryId) {
        const category = categories.find(c => c.id === categoryId);
        document.getElementById('category-id').value = category.id;
        document.getElementById('category-name').value = category.name;
        document.getElementById('category-description').value = category.description || '';
        title.textContent = 'Edit Category';
    } else {
        document.getElementById('category-id').value = '';
        document.getElementById('category-name').value = '';
        document.getElementById('category-description').value = '';
        title.textContent = 'Add Category';
    }

    form.style.display = 'block';
}

function hideCategoryForm() {
    document.getElementById('category-form').style.display = 'none';
}

function editCategory(id) {
    showCategoryForm(id);
}

async function deleteCategory(id) {
    if (!confirm('Are you sure you want to delete this category?')) return;

    try {
        const response = await authenticatedFetch(`/api/categories/${id}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            alert('Category deleted successfully');
            loadCategories();
        } else {
            alert('Error: ' + await readErrorMessage(response));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred');
    }
}

document.getElementById('category-form-element').addEventListener('submit', async function(e) {
    e.preventDefault();

    const categoryId = document.getElementById('category-id').value;
    const data = {
        name: document.getElementById('category-name').value,
        description: document.getElementById('category-description').value
    };

    try {
        const url = categoryId ? `/api/categories/${categoryId}` : '/api/categories/';
        const method = categoryId ? 'PUT' : 'POST';

        const response = await authenticatedFetch(url, {
            method: method,
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        });

        if (response.ok) {
            alert('Category saved successfully');
            hideCategoryForm();
            loadCategories();
        } else {
            alert('Error: ' + await readErrorMessage(response));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred');
    }
});

// Products Management
let products = [];

async function loadProducts() {
    try {
        const response = await fetch('/api/products/');
        const data = await response.json();
        products = data.products;
        renderProducts();
    } catch (error) {
        console.error('Error loading products:', error);
    }
}

function renderProducts() {
    const container = document.getElementById('products-list');

    if (products.length === 0) {
        container.innerHTML = '<p>No products found.</p>';
        return;
    }

    let html = '<table class="admin-table"><thead><tr><th>ID</th><th>Name</th><th>Price</th><th>Stock</th><th>Category</th><th>Actions</th></tr></thead><tbody>';

    products.forEach(prod => {
        html += `
            <tr>
                <td>${prod.id}</td>
                <td>${prod.name}</td>
                <td>$${prod.price.toFixed(2)}</td>
                <td>${prod.stock}</td>
                <td>${prod.category_name}</td>
                <td>
                    <button class="btn btn-secondary" onclick="editProduct(${prod.id})">Edit</button>
                    <button class="btn btn-danger" onclick="deleteProduct(${prod.id})">Delete</button>
                </td>
            </tr>
        `;
    });

    html += '</tbody></table>';
    container.innerHTML = html;
}

async function loadCategoriesForSelect() {
    try {
        const response = await fetch('/api/categories/');
        const cats = await response.json();

        const select = document.getElementById('product-category');
        select.innerHTML = '<option value="">Select Category</option>';

        cats.forEach(cat => {
            select.innerHTML += `<option value="${cat.id}">${cat.name}</option>`;
        });
    } catch (error) {
        console.error('Error loading categories:', error);
    }
}

function showProductForm(productId = null) {
    const form = document.getElementById('product-form');
    const title = document.getElementById('product-form-title');

    if (productId) {
        const product = products.find(p => p.id === productId);
        document.getElementById('product-id').value = product.id;
        document.getElementById('product-name').value = product.name;
        document.getElementById('product-description').value = product.description || '';
        document.getElementById('product-price').value = product.price;
        document.getElementById('product-stock').value = product.stock;
        document.getElementById('product-image-url').value = product.image_url || '';
        document.getElementById('product-image-file').value = '';
        document.getElementById('product-category').value = product.category_id;
        title.textContent = 'Edit Product';
    } else {
        document.getElementById('product-id').value = '';
        document.getElementById('product-name').value = '';
        document.getElementById('product-description').value = '';
        document.getElementById('product-price').value = '';
        document.getElementById('product-stock').value = '';
        document.getElementById('product-image-url').value = '';
        document.getElementById('product-image-file').value = '';
        document.getElementById('product-category').value = '';
        title.textContent = 'Add Product';
    }

    form.style.display = 'block';
}

function hideProductForm() {
    document.getElementById('product-form').style.display = 'none';
}

function editProduct(id) {
    showProductForm(id);
}

async function deleteProduct(id) {
    if (!confirm('Are you sure you want to delete this product?')) return;

    try {
        const response = await authenticatedFetch(`/api/products/${id}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            alert('Product deleted successfully');
            loadProducts();
        } else {
            const data = await response.json();
            alert('Error: ' + data.error);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred');
    }
}

document.getElementById('product-form-element').addEventListener('submit', async function(e) {
    e.preventDefault();

    const productId = document.getElementById('product-id').value;
    const formData = new FormData();
    formData.append('name', document.getElementById('product-name').value);
    formData.append('description', document.getElementById('product-description').value);
    formData.append('price', document.getElementById('product-price').value);
    formData.append('stock', document.getElementById('product-stock').value);
    formData.append('category_id', document.getElementById('product-category').value);

    const existingUrl = document.getElementById('product-image-url').value;
    if (existingUrl) formData.append('image_url', existingUrl);

    const fileInput = document.getElementById('product-image-file');
    if (fileInput && fileInput.files && fileInput.files[0]) {
        formData.append('image', fileInput.files[0]);
    }

    try {
        const url = productId ? `/api/products/${productId}` : '/api/products/';
        const method = productId ? 'PUT' : 'POST';

        const response = await authenticatedFetch(url, {
            method: method,
            body: formData
        });

        if (response.ok) {
            alert('Product saved successfully');
            hideProductForm();
            loadProducts();
        } else {
            alert('Error: ' + await readErrorMessage(response));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred');
    }
});

// Orders Management
let orders = [];

async function loadOrders() {
    try {
        const statusFilter = document.getElementById('order-status-filter').value;
        const url = statusFilter ? `/api/orders/?status=${statusFilter}` : '/api/orders/';

        const response = await authenticatedFetch(url);
        orders = await response.json();
        renderOrders();
    } catch (error) {
        console.error('Error loading orders:', error);
    }
}

function renderOrders() {
    const container = document.getElementById('orders-list');

    if (orders.length === 0) {
        container.innerHTML = '<p>No orders found.</p>';
        return;
    }

    let html = '';

    orders.forEach(order => {
        const statusClass = order.status;
        html += `
            <div class="order-card ${statusClass}">
                <div style="display: flex; justify-content: space-between; align-items: start;">
                    <div>
                        <h3>Order #${order.id}</h3>
                        <p><strong>Customer:</strong> ${order.username}</p>
                        <p><strong>Status:</strong> <span style="text-transform: capitalize;">${order.status}</span></p>
                        <p><strong>Total:</strong> $${order.total_amount.toFixed(2)}</p>
                        <p><strong>Date:</strong> ${new Date(order.created_at).toLocaleString()}</p>
                    </div>
                    <div>
                        ${order.status === 'pending' ? `
                            <button class="btn btn-primary" onclick="updateOrderStatus(${order.id}, 'approved')">Approve</button>
                            <button class="btn btn-danger" onclick="updateOrderStatus(${order.id}, 'rejected')">Reject</button>
                        ` : ''}
                        ${order.status === 'approved' ? `
                            <button class="btn btn-primary" onclick="updateOrderStatus(${order.id}, 'completed')">Mark Completed</button>
                        ` : ''}
                    </div>
                </div>
                <div style="margin-top: 1rem;">
                    <p><strong>Shipping Address:</strong></p>
                    <p>${order.shipping_name}</p>
                    <p>${order.shipping_address}</p>
                    <p>${order.shipping_city}, ${order.shipping_postal_code}</p>
                    <p>Phone: ${order.shipping_phone}</p>
                </div>
                <div class="order-items">
                    <strong>Items:</strong>
                    <ul>
                        ${order.items.map(item => `
                            <li>${item.product_name} x ${item.quantity} - $${item.subtotal.toFixed(2)}</li>
                        `).join('')}
                    </ul>
                </div>
            </div>
        `;
    });

    container.innerHTML = html;
}

async function updateOrderStatus(orderId, newStatus) {
    try {
        const response = await authenticatedFetch(`/api/orders/${orderId}/status`, {
            method: 'PUT',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ status: newStatus })
        });

        if (response.ok) {
            alert(`Order ${newStatus} successfully`);
            loadOrders();
        } else {
            alert('Error: ' + await readErrorMessage(response));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred');
    }
}

// Initialize admin dashboard
document.addEventListener('DOMContentLoaded', function() {
    if (!checkAdminAuth()) return;

    loadCategories();
});