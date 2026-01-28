import os
import uuid

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt
from werkzeug.utils import secure_filename

from app import db
from app.models import Product, Category

product_bp = Blueprint('product', __name__)

ALLOWED_IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}


def admin_required():
    """Check if user is admin"""
    claims = get_jwt()
    if not claims.get('is_admin', False):
        return jsonify({'error': 'Admin access required'}), 403
    return None


def _save_uploaded_image(file_storage):
    """Save uploaded image into static/uploads and return public URL path."""
    if not file_storage or not getattr(file_storage, "filename", ""):
        return ""

    filename = secure_filename(file_storage.filename)
    _, ext = os.path.splitext(filename.lower())
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError(f"Invalid image type. Allowed: {', '.join(sorted(ALLOWED_IMAGE_EXTENSIONS))}")

    unique_name = f"{uuid.uuid4().hex}{ext}"
    upload_folder = current_app.config.get("UPLOAD_FOLDER")
    if not upload_folder:
        raise RuntimeError("UPLOAD_FOLDER is not configured")

    os.makedirs(upload_folder, exist_ok=True)
    file_storage.save(os.path.join(upload_folder, unique_name))
    return f"/static/uploads/{unique_name}"


@product_bp.route('/', methods=['GET'])
def get_products():
    """Get all products with optional filtering"""
    try:
        # Get query parameters
        category_id = request.args.get('category_id', type=int)
        search = request.args.get('search', type=str)
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 12, type=int)

        # Build query
        query = Product.query

        if category_id:
            query = query.filter_by(category_id=category_id)

        if search:
            query = query.filter(Product.name.ilike(f'%{search}%'))

        # Paginate results
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return jsonify({
            'products': [product.to_dict() for product in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@product_bp.route('/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get a single product by ID"""
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        return jsonify(product.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@product_bp.route('/', methods=['POST'])
@jwt_required()
def create_product():
    """Create a new product (Admin only)"""
    error = admin_required()
    if error:
        return error

    try:
        # Support both JSON and multipart/form-data (for image upload)
        if request.content_type and request.content_type.startswith("multipart/form-data"):
            form = request.form
            data = {
                "name": form.get("name"),
                "description": form.get("description", ""),
                "price": form.get("price"),
                "stock": form.get("stock", 0),
                "category_id": form.get("category_id"),
                "image_url": form.get("image_url", ""),
            }
            uploaded = request.files.get("image")
            if uploaded and uploaded.filename:
                data["image_url"] = _save_uploaded_image(uploaded)
        else:
            data = request.get_json() or {}

        # Validate required fields
        required_fields = ['name', 'price', 'category_id']
        if not all(field in data and data[field] not in (None, "") for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400

        try:
            category_id = int(data['category_id'])
        except Exception:
            return jsonify({'error': 'category_id must be an integer'}), 400

        try:
            price = float(data['price'])
        except Exception:
            return jsonify({'error': 'price must be a number'}), 400

        try:
            stock = int(data.get('stock', 0) or 0)
        except Exception:
            return jsonify({'error': 'stock must be an integer'}), 400

        # Verify category exists
        category = Category.query.get(category_id)
        if not category:
            return jsonify({'error': 'Category not found'}), 404

        product = Product(
            name=data['name'],
            description=data.get('description', ''),
            price=price,
            stock=stock,
            image_url=data.get('image_url', ''),
            category_id=category_id
        )

        db.session.add(product)
        db.session.commit()

        return jsonify({
            'message': 'Product created successfully',
            'product': product.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@product_bp.route('/<int:product_id>', methods=['PUT'])
@jwt_required()
def update_product(product_id):
    """Update a product (Admin only)"""
    error = admin_required()
    if error:
        return error

    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404

        # Support both JSON and multipart/form-data (for image upload)
        if request.content_type and request.content_type.startswith("multipart/form-data"):
            form = request.form
            data = dict(form)
            uploaded = request.files.get("image")
            if uploaded and uploaded.filename:
                data["image_url"] = _save_uploaded_image(uploaded)
        else:
            data = request.get_json() or {}

        # Update fields if provided
        if 'name' in data:
            product.name = data['name']
        if 'description' in data:
            product.description = data['description']
        if 'price' in data:
            try:
                product.price = float(data['price'])
            except Exception:
                return jsonify({'error': 'price must be a number'}), 400
        if 'stock' in data:
            try:
                product.stock = int(data['stock'])
            except Exception:
                return jsonify({'error': 'stock must be an integer'}), 400
        if 'image_url' in data:
            product.image_url = data['image_url']
        if 'category_id' in data:
            # Verify category exists
            try:
                category_id = int(data['category_id'])
            except Exception:
                return jsonify({'error': 'category_id must be an integer'}), 400

            category = Category.query.get(category_id)
            if not category:
                return jsonify({'error': 'Category not found'}), 404
            product.category_id = category_id

        db.session.commit()

        return jsonify({
            'message': 'Product updated successfully',
            'product': product.to_dict()
        }), 200

    except ValueError as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@product_bp.route('/<int:product_id>', methods=['DELETE'])
@jwt_required()
def delete_product(product_id):
    """Delete a product (Admin only)"""
    error = admin_required()
    if error:
        return error

    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404

        db.session.delete(product)
        db.session.commit()

        return jsonify({'message': 'Product deleted successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@product_bp.route('/category/<int:category_id>', methods=['GET'])
def get_products_by_category(category_id):
    """Get all products in a specific category"""
    try:
        category = Category.query.get(category_id)
        if not category:
            return jsonify({'error': 'Category not found'}), 404

        products = Product.query.filter_by(category_id=category_id).all()
        return jsonify({
            'category': category.to_dict(),
            'products': [product.to_dict() for product in products]
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500