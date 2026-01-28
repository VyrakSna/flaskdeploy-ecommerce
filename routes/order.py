from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app import db
from app.models import Order, OrderItem, Product, User

order_bp = Blueprint('order', __name__)


def admin_required():
    """Check if user is admin"""
    claims = get_jwt()
    if not claims.get('is_admin', False):
        return jsonify({'error': 'Admin access required'}), 403
    return None


@order_bp.route('/', methods=['POST'])
@jwt_required()
def create_order():
    """Create a new order"""
    try:
        current_user_id = int(get_jwt_identity())
        data = request.get_json()

        # Validate required fields
        required_fields = ['items', 'shipping_name', 'shipping_address', 'shipping_city',
                           'shipping_postal_code', 'shipping_phone']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400

        if not data['items']:
            return jsonify({'error': 'Order must contain at least one item'}), 400

        # Calculate total and validate products
        total_amount = 0
        order_items_data = []

        for item in data['items']:
            if not all(key in item for key in ['product_id', 'quantity']):
                return jsonify({'error': 'Invalid item data'}), 400

            product = Product.query.get(item['product_id'])
            if not product:
                return jsonify({'error': f'Product {item["product_id"]} not found'}), 404

            if product.stock < item['quantity']:
                return jsonify({'error': f'Insufficient stock for {product.name}'}), 400

            subtotal = product.price * item['quantity']
            total_amount += subtotal

            order_items_data.append({
                'product': product,
                'quantity': item['quantity'],
                'price': product.price
            })

        # Create order
        order = Order(
            user_id=current_user_id,
            total_amount=total_amount,
            shipping_name=data['shipping_name'],
            shipping_address=data['shipping_address'],
            shipping_city=data['shipping_city'],
            shipping_postal_code=data['shipping_postal_code'],
            shipping_phone=data['shipping_phone'],
            status='pending'
        )

        db.session.add(order)
        db.session.flush()  # Get order ID

        # Create order items and update stock
        for item_data in order_items_data:
            order_item = OrderItem(
                order_id=order.id,
                product_id=item_data['product'].id,
                quantity=item_data['quantity'],
                price=item_data['price']
            )
            db.session.add(order_item)

            # Update product stock
            item_data['product'].stock -= item_data['quantity']

        db.session.commit()

        return jsonify({
            'message': 'Order created successfully',
            'order': order.to_dict(include_items=True)
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@order_bp.route('/', methods=['GET'])
@jwt_required()
def get_orders():
    """Get orders (all for admin, user's own for regular users)"""
    try:
        current_user_id = int(get_jwt_identity())
        claims = get_jwt()
        is_admin = claims.get('is_admin', False)

        if is_admin:
            # Admin can see all orders
            status = request.args.get('status')
            query = Order.query

            if status:
                query = query.filter_by(status=status)

            orders = query.order_by(Order.created_at.desc()).all()
        else:
            # Regular users see only their orders
            orders = Order.query.filter_by(user_id=current_user_id).order_by(Order.created_at.desc()).all()

        return jsonify([order.to_dict(include_items=True) for order in orders]), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@order_bp.route('/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    """Get a specific order"""
    try:
        current_user_id = int(get_jwt_identity())
        claims = get_jwt()
        is_admin = claims.get('is_admin', False)

        order = Order.query.get(order_id)
        if not order:
            return jsonify({'error': 'Order not found'}), 404

        # Check authorization
        if not is_admin and order.user_id != current_user_id:
            return jsonify({'error': 'Unauthorized access'}), 403

        return jsonify(order.to_dict(include_items=True)), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@order_bp.route('/<int:order_id>/status', methods=['PUT'])
@jwt_required()
def update_order_status(order_id):
    """Update order status (Admin only)"""
    error = admin_required()
    if error:
        return error

    try:
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'error': 'Order not found'}), 404

        data = request.get_json()
        new_status = data.get('status')

        if not new_status:
            return jsonify({'error': 'Status is required'}), 400

        valid_statuses = ['pending', 'approved', 'rejected', 'completed']
        if new_status not in valid_statuses:
            return jsonify({'error': f'Invalid status. Must be one of: {", ".join(valid_statuses)}'}), 400

        # If rejecting order, restore product stock
        if new_status == 'rejected' and order.status != 'rejected':
            for item in order.order_items:
                product = Product.query.get(item.product_id)
                if product:
                    product.stock += item.quantity

        order.status = new_status
        db.session.commit()

        return jsonify({
            'message': 'Order status updated successfully',
            'order': order.to_dict(include_items=True)
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@order_bp.route('/<int:order_id>', methods=['DELETE'])
@jwt_required()
def delete_order(order_id):
    """Delete an order (Admin only)"""
    error = admin_required()
    if error:
        return error

    try:
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'error': 'Order not found'}), 404

        # Restore product stock if order was not rejected
        if order.status != 'rejected':
            for item in order.order_items:
                product = Product.query.get(item.product_id)
                if product:
                    product.stock += item.quantity

        db.session.delete(order)
        db.session.commit()

        return jsonify({'message': 'Order deleted successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@order_bp.route('/pending', methods=['GET'])
@jwt_required()
def get_pending_orders():
    """Get all pending orders (Admin only)"""
    error = admin_required()
    if error:
        return error

    try:
        orders = Order.query.filter_by(status='pending').order_by(Order.created_at.desc()).all()
        return jsonify([order.to_dict(include_items=True) for order in orders]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500