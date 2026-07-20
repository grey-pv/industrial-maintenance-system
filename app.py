from flask import Flask
from extensions import db
from dotenv import load_dotenv
import os
from routes import equipment_bp, failure_bp, order_bp, indicator_bp


load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
db.init_app(app)

app.register_blueprint(equipment_bp)
app.register_blueprint(failure_bp)
app.register_blueprint(order_bp)
app.register_blueprint(indicator_bp)


if __name__ == '__main__':
    with app.app_context():
        from models import Equipment, Failure, Order
        db.create_all()
    app.run(debug=True)
    
