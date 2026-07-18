from flask import Flask
from extensions import db
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
db.init_app(app)

if __name__ == '__main__':
    with app.app_context():
        from models import Equipment, Failure, Order
        db.create_all()
    app.run(debug=True)
    
