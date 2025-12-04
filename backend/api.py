
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from .models import ParkingLot, ParkingSpot, Reservation, User
from datetime import datetime
from .db import db

api_bp = Blueprint('api', __name__)

# Admin endpoints
@api_bp.route('/parking-lots', methods=['POST'])
@jwt_required()
def create_parking_lot():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if user.role != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    data = request.get_json()
    try:
        lot = ParkingLot(
            prime_location_name=data['prime_location_name'],
            price=data['price'],
            address=data['address'],
            pin_code=data['pin_code'],
            number_of_spots=data['number_of_spots']
        )
        db.session.add(lot)
        db.session.flush()  # Get the lot.id

        # Create parking spots
        for _ in range(data['number_of_spots']):
            spot = ParkingSpot(lot_id=lot.id)
            db.session.add(spot)
        db.session.commit()

        return jsonify({'message': 'Parking lot created successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Failed to create lot: {str(e)}'}), 500

@api_bp.route('/parking-lots', methods=['GET'])
@jwt_required()
def get_parking_lots():
    lots = ParkingLot.query.all()
    lots_data = [{
        'id': lot.id,
        'prime_location_name': lot.prime_location_name,
        'price': lot.price,
        'address': lot.address,
        'pin_code': lot.pin_code,
        'number_of_spots': lot.number_of_spots
    } for lot in lots]
    return jsonify(lots_data), 200

@api_bp.route('/parking-lots/<int:lot_id>', methods=['PUT'])
@jwt_required()
def update_parking_lot(lot_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if user.role != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    lot = ParkingLot.query.get_or_404(lot_id)
    data = request.get_json()
    lot.prime_location_name = data.get('prime_location_name', lot.prime_location_name)
    lot.price = data.get('price', lot.price)
    lot.address = data.get('address', lot.address)
    lot.pin_code = data.get('pin_code', lot.pin_code)
    lot.number_of_spots = data.get('number_of_spots', lot.number_of_spots)
    db.session.commit()
    return jsonify({'message': 'Parking lot updated successfully'}), 200

@api_bp.route('/parking-lots/<int:lot_id>', methods=['DELETE'])
@jwt_required()
def delete_parking_lot(lot_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if user.role != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    lot = ParkingLot.query.get_or_404(lot_id)
    # Delete associated spots and reservations
    for spot in lot.spots:
        for reservation in spot.reservations:
            db.session.delete(reservation)
        db.session.delete(spot)
    db.session.delete(lot)
    db.session.commit()
    return jsonify({'message': 'Parking lot deleted successfully'}), 200

# User endpoints
@api_bp.route('/available-spots/<int:lot_id>', methods=['GET'])
@jwt_required()
def get_available_spots(lot_id):
    spots = ParkingSpot.query.filter_by(lot_id=lot_id, status='A').all()
    resp = [{'id': spot.id} for spot in spots]
    return jsonify(resp), 200

@api_bp.route('/reserve-spot', methods=['POST'])
@jwt_required()
def reserve_spot():
    user_id = get_jwt_identity()
    data = request.get_json()
    spot_id = data['spot_id']

    spot = ParkingSpot.query.get(spot_id)
    if spot.status != 'A':
        return jsonify({'message': 'Spot not available'}), 400

    spot.status = 'O'
    reservation = Reservation(spot_id=spot_id, user_id=user_id)
    db.session.add(reservation)
    db.session.commit()
    return jsonify({'message': 'Spot reserved successfully'}), 200

@api_bp.route('/release-spot/<int:reservation_id>', methods=['POST'])
@jwt_required()
def release_spot(reservation_id):
    user_id = get_jwt_identity()
    reservation = Reservation.query.filter_by(id=reservation_id, user_id=user_id).first()
    if not reservation:
        return jsonify({'message': 'Reservation not found'}), 404

    reservation.spot.status = 'A'
    reservation.leaving_timestamp = datetime.utcnow()
    # Calculate cost based on time and lot price
    duration = (reservation.leaving_timestamp - reservation.parking_timestamp).total_seconds() / 3600
    reservation.parking_cost = duration * reservation.spot.lot.price
    db.session.commit()

    return jsonify({'message': 'Spot released successfully', 'cost': reservation.parking_cost}), 200

# Admin user management endpoints
@api_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if user.role != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    users = User.query.all()
    return jsonify([{
        'id': u.id,
        'username': u.username,
        'email': u.email,
        'role': u.role
    } for u in users]), 200

@api_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    admin_id = get_jwt_identity()
    admin = User.query.get(int(admin_id))
    if admin.role != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    if admin.id == user_id:
        return jsonify({'message': 'Cannot delete yourself'}), 400

    user = User.query.get_or_404(user_id)
    # Delete associated reservations
    for reservation in user.reservations:
        db.session.delete(reservation)
    db.session.delete(user)
    db.session.commit()

    return jsonify({'message': 'User deleted successfully'}), 200

@api_bp.route('/my-reservations', methods=['GET'])
@jwt_required()
def get_my_reservations():
    user_id = get_jwt_identity()
    reservations = Reservation.query.filter_by(user_id=user_id).order_by(Reservation.parking_timestamp.desc()).all()
    res = [{
        'id': r.id,
        'spot_id': r.spot_id,
        'lot_name': r.spot.lot.prime_location_name,
        'parking_timestamp': r.parking_timestamp.isoformat(),
        'leaving_timestamp': r.leaving_timestamp.isoformat() if r.leaving_timestamp else None,
        'parking_cost': r.parking_cost,
        'price_per_hour': r.spot.lot.price
    } for r in reservations]
    return jsonify(res), 200

@api_bp.route('/admin/stats', methods=['GET'])
@jwt_required()
def get_admin_stats():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if user.role != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    total_users = User.query.count()
    total_lots = ParkingLot.query.count()
    total_spots = ParkingSpot.query.count()
    total_reservations = Reservation.query.count()
    active_reservations = Reservation.query.filter(Reservation.leaving_timestamp.is_(None)).count()
    completed_reservations = Reservation.query.filter(Reservation.leaving_timestamp.isnot(None)).count()

    # Revenue calculation
    completed_res = Reservation.query.filter(Reservation.leaving_timestamp.isnot(None)).all()
    total_revenue = sum(r.parking_cost or 0 for r in completed_res)

    # Monthly reservations (simplified - last 30 days)
    from datetime import datetime, timedelta
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    monthly_reservations = Reservation.query.filter(Reservation.parking_timestamp >= thirty_days_ago).count()

    stats = {
        'total_users': total_users,
        'total_lots': total_lots,
        'total_spots': total_spots,
        'total_reservations': total_reservations,
        'active_reservations': active_reservations,
        'completed_reservations': completed_reservations,
        'total_revenue': total_revenue,
        'monthly_reservations': monthly_reservations
    }
    return jsonify(stats), 200

@api_bp.route('/admin/reservations', methods=['GET'])
@jwt_required()
def get_admin_reservations():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if user.role != 'admin':
        return jsonify({'message': 'Admin access required'}), 403

    # Fetch last 10 reservations with full details
    reservations = Reservation.query.order_by(Reservation.parking_timestamp.desc()).limit(10).all()
    return jsonify([{
        'id': r.id,
        'user_username': r.user.username,
        'lot_name': r.spot.lot.prime_location_name,
        'spot_id': r.spot_id,
        'parking_timestamp': r.parking_timestamp.isoformat(),
        'leaving_timestamp': r.leaving_timestamp.isoformat() if r.leaving_timestamp else None,
        'parking_cost': r.parking_cost,
        'status': 'Completed' if r.leaving_timestamp else 'Active'
    } for r in reservations]), 200




@api_bp.route('/user/notification-settings', methods=['GET', 'PUT'])
@jwt_required()
def user_notification_settings():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404

    if request.method == 'GET':
        # Return daily_reminder_time in HH:MM format (tests expect no seconds)
        return jsonify({
            'daily_reminder_time': user.daily_reminder_time.strftime('%H:%M') if user.daily_reminder_time else None,
            'notification_method': user.notification_method,
            'google_chat_webhook_url': user.google_chat_webhook_url,
            'phone_number': user.phone_number
        }), 200

    # update settings
    data = request.get_json() or {}
    if 'daily_reminder_time' in data:
        # accept "HH:MM" or null
        if data['daily_reminder_time'] is None:
            user.daily_reminder_time = None
        else:
            try:
                h, m = data['daily_reminder_time'].split(':')
                from datetime import time as dtime
                user.daily_reminder_time = dtime(hour=int(h), minute=int(m))
            except Exception:
                return jsonify({'message': 'daily_reminder_time should be in HH:MM format or null'}), 400

    if 'notification_method' in data:
        user.notification_method = data['notification_method']
    if 'google_chat_webhook_url' in data:
        user.google_chat_webhook_url = data['google_chat_webhook_url']
    if 'phone_number' in data:
        user.phone_number = data['phone_number']

    db.session.commit()
    return jsonify({'message': 'Notification settings updated'}), 200



