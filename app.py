import os
from app import create_app, db
from app.models import User, Category, Product, Order, OrderItem

# Create Flask app
app = create_app(os.getenv('FLASK_ENV', 'development'))


# Create CLI command to initialize database
@app.cli.command()
def init_db():
    """Initialize the database."""
    with app.app_context():
        db.create_all()
    print('Database initialized!')


# Create CLI command to create admin user
@app.cli.command()
def create_admin():
    """Create an admin user."""
    username = input('Enter admin username: ')
    email = input('Enter admin email: ')
    password = input('Enter admin password: ')

    with app.app_context():
        if User.query.filter_by(username=username).first():
            print('User already exists!')
            return

        admin = User(username=username, email=email, is_admin=True)
        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

    print(f'Admin user {username} created successfully!')


# Create CLI command to seed sample data
@app.cli.command()
def seed_data():
    """Seed the database with sample data."""
    with app.app_context():
        # Create categories
        categories_data = [
            {'name': 'Electronics', 'description': 'Electronic devices and gadgets'},
            {'name': 'Clothing', 'description': 'Fashion and apparel'},
            {'name': 'Books', 'description': 'Books and literature'},
            {'name': 'Home & Garden', 'description': 'Home improvement and gardening'},
        ]

        for cat_data in categories_data:
            if not Category.query.filter_by(name=cat_data['name']).first():
                category = Category(**cat_data)
                db.session.add(category)

        db.session.commit()
        print('Categories created!')

        # Create sample products
        electronics = Category.query.filter_by(name='Electronics').first()
        clothing = Category.query.filter_by(name='Clothing').first()
        books = Category.query.filter_by(name='Books').first()

        products_data = [
            {
                'name': 'Wireless Headphones',
                'description': 'High-quality wireless headphones with noise cancellation',
                'price': 99.99,
                'stock': 50,
                'category_id': electronics.id,
                'image_url': 'https://via.placeholder.com/300x300?text=Headphones'
            },
            {
                'name': 'Smart Watch',
                'description': 'Feature-rich smartwatch with fitness tracking',
                'price': 199.99,
                'stock': 30,
                'category_id': electronics.id,
                'image_url': 'https://via.placeholder.com/300x300?text=Smart+Watch'
            },
            {
                'name': 'Cotton T-Shirt',
                'description': 'Comfortable 100% cotton t-shirt',
                'price': 19.99,
                'stock': 100,
                'category_id': clothing.id,
                'image_url': 'https://via.placeholder.com/300x300?text=T-Shirt'
            },
            {
                'name': 'Jeans',
                'description': 'Classic blue denim jeans',
                'price': 49.99,
                'stock': 75,
                'category_id': clothing.id,
                'image_url': 'https://via.placeholder.com/300x300?text=Jeans'
            },
            {
                'name': 'Python Programming Book',
                'description': 'Learn Python programming from scratch',
                'price': 29.99,
                'stock': 40,
                'category_id': books.id,
                'image_url': 'https://via.placeholder.com/300x300?text=Python+Book'
            },
        ]

        for prod_data in products_data:
            if not Product.query.filter_by(name=prod_data['name']).first():
                product = Product(**prod_data)
                db.session.add(product)

        db.session.commit()
        print('Sample products created!')

        # Create a test user
        if not User.query.filter_by(username='testuser').first():
            test_user = User(username='testuser', email='test@example.com', is_admin=False)
            test_user.set_password('password123')
            db.session.add(test_user)
            db.session.commit()
            print('Test user created! Username: testuser, Password: password123')


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)