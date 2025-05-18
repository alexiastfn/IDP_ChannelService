from flask import Flask, request
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
import os
from config import Configuration
from db import db
from routes.channel_routes import channels_bp



app = Flask(__name__)
app.config.from_object(Configuration)

db.init_app(app)

app.register_blueprint(channels_bp)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))