from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required
from .models import User
from .db import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if User.query.filter_by(username=username).first() or User.query.filter_by(email=email).first():
        return jsonify({'message': 'User already exists'}), 400

    user = User(username=username, email=email, role='user')
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return jsonify({'message': 'User registered successfully'}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        # Removed login_user call to avoid Flask-Login errors
        additional_claims = {'role': user.role}
        access_token = create_access_token(identity=str(user.id), additional_claims=additional_claims)
        return jsonify({'access_token': access_token, 'role': user.role}), 200

    return jsonify({'message': 'Invalid credentials'}), 401

from flask_jwt_extended import jwt_required

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    # As JWTs are stateless, logout usually handled on client by deleting token storage
    # If token revocation is implemented, add logic here. For now, just return success
    return jsonify({'message': 'Logged out successfully'}), 200
