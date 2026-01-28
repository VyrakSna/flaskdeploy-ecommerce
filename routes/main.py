from flask import Blueprint, render_template, request
from app.models import Product, Category

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Home page"""
    try:
        # Get featured products or latest products
        products = Product.query.order_by(Product.created_at.desc()).limit(8).all()
        categories = Category.query.all()
        return render_template('index.html', products=products, categories=categories)
    except Exception as e:
        return render_template('index.html', products=[], categories=[], error=str(e))


@main_bp.route('/products')
def products():
    """Products listing page"""
    try:
        category_id = request.args.get('category', type=int)
        search = request.args.get('search', type=str)

        query = Product.query

        if category_id:
            query = query.filter_by(category_id=category_id)

        if search:
            query = query.filter(Product.name.ilike(f'%{search}%'))

        products = query.all()
        categories = Category.query.all()

        return render_template('products.html', products=products, categories=categories,
                               selected_category=category_id, search_term=search)
    except Exception as e:
        return render_template('products.html', products=[], categories=[], error=str(e))


@main_bp.route('/product/<int:product_id>')
def product_detail(product_id):
    """Product detail page"""
    try:
        product = Product.query.get_or_404(product_id)
        related_products = Product.query.filter_by(category_id=product.category_id).filter(
            Product.id != product_id).limit(4).all()
        return render_template('product_detail.html', product=product, related_products=related_products)
    except Exception as e:
        return render_template('error.html', error='Product not found'), 404


@main_bp.route('/cart')
def cart():
    """Shopping cart page"""
    return render_template('cart.html')


@main_bp.route('/checkout')
def checkout():
    """Checkout page"""
    return render_template('checkout.html')


@main_bp.route('/login')
def login():
    """Login page"""
    return render_template('login.html')


@main_bp.route('/register')
def register():
    """Register page"""
    return render_template('register.html')


@main_bp.route('/admin')
def admin():
    """Admin dashboard"""
    return render_template('admin.html')