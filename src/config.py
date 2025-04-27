import os
from dotenv import load_dotenv


load_dotenv()

class Configuration:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost/notnotdbname')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'pretty_secret_key')
    JWT_ACCESS_TOKEN_EXPIRES = 604800  # 7 days
    PORT = int(os.getenv('PORT', 5000))