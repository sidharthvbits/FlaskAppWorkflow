import os

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = False
    TESTING = False
    VERSION = os.environ.get('APP_VERSION', '0.0.0')
    BUILD_NUMBER = os.environ.get('BUILD_NUMBER', '0')

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    ENV = 'development'

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    ENV = 'testing'

class ProductionConfig(Config):
    """Production configuration"""
    ENV = 'production'
    # Add production-specific settings

config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
