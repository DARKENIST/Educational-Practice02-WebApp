import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'pizza-400-sira'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'postgresql://postgres:password@localhost/pizza-service'
    SQLALCHEMY_TRACK_MODIFICATIONS = False