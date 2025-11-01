import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or '1234'  # Chave de segurança
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:1234@localhost/fintech_2025'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
