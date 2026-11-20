"""Application configuration. Never load a database shipped with the repository."""
import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(override=False)

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY') or secrets.token_hex(32)
    ADMIN_TOKEN = os.getenv('ADMIN_TOKEN', '')
    DEBUG = False
    DATABASE_URL = os.getenv('DATABASE_URL', '')
    SQLALCHEMY_DATABASE_URI = DATABASE_URL.replace('postgres://', 'postgresql://', 1) if DATABASE_URL else 'sqlite:///' + str(Path(__file__).parent / 'instance' / 'vaani.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = os.getenv('COOKIE_SECURE', 'false').lower() == 'true'
    PERMANENT_SESSION_LIFETIME = 3600
    MAX_CONTENT_LENGTH = 32 * 1024
    RATELIMIT_STORAGE_URI = os.getenv('RATELIMIT_STORAGE_URI', 'memory://')
    RATELIMIT_HEADERS_ENABLED = True
