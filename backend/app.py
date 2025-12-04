from flask import Flask
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from .db import db

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking.db'
app.config['JWT_SECRET_KEY'] = 'jwt-secret-key'
app.config['REDIS_URL'] = 'redis://localhost:6379/0'
app.config['CELERY_BROKER_URL'] = app.config['REDIS_URL']
app.config['CELERY_RESULT_BACKEND'] = app.config['REDIS_URL']

CORS(app)
jwt = JWTManager(app)

from .cache import init_cache
from .models import User, ParkingLot, ParkingSpot, Reservation
from .auth import auth_bp
from .api import api_bp

# Initialize caching
init_cache(app.config['REDIS_URL'])

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(api_bp, url_prefix='/api')


# When running tests the fixture calls db.init_app() repeatedly per-test.
# In a long-running process the app.extensions keeps the 'sqlalchemy' key
# between tests which causes db.init_app to raise.  During testing we
# remove the extension entry at teardown to allow re-initialization.
@app.teardown_appcontext
def _test_teardown_sqlalchemy(_exc=None):
    if app.config.get('TESTING'):
        # Remove registered SQLAlchemy extension and reset the flag that
        # indicates the app already handled the first request — this lets
        # tests call db.init_app() again when they reconfigure the app.
        app.extensions.pop('sqlalchemy', None)
        try:
            # internal flag used by Flask to block setup after first request
            app._got_first_request = False
        except Exception:
            pass

if __name__ == '__main__':
    # Only initialize the DB for the running application (not on import)
    # Tests expect to call db.init_app() themselves after configuring the app
    db.init_app(app)
    with app.app_context():
        db.create_all()
        # Create admin user if not exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(username='admin', email='admin@example.com', role='admin')
            admin.set_password('admin')
            db.session.add(admin)
            db.session.commit()
    app.run(debug=True, host='0.0.0.0', port=5000)
