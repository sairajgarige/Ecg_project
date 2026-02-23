"""
Configuration Module for ECG Heart Disease Classifier
Handles environment variables and application settings
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Base configuration class."""
    
    # Flask Configuration
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = True
    PROPAGATE_EXCEPTIONS = True
    
    # Database Configuration
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'password')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'ecg_classifier')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_CURSORCLASS = 'DictCursor'
    
    # Model Paths
    MODEL_PATH = os.environ.get('MODEL_PATH', './model.h5')
    SCALER_PATH = os.environ.get('SCALER_PATH', './scaler.pkl')
    
    # Dataset Path
    DATASET_PATH = os.environ.get('DATASET_PATH', './data/mitbih_train.csv')
    
    # API Configuration
    API_HOST = os.environ.get('API_HOST', '0.0.0.0')
    API_PORT = int(os.environ.get('API_PORT', 5000))
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')
    
    # Logging Configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'app.log')
    
    # Model Configuration
    ECG_SIGNAL_LENGTH = 187
    CONFIDENCE_THRESHOLD = 0.5
    MAX_ECG_SIGNAL_SIZE = 1000
    
    # Training Configuration
    BATCH_SIZE = 32
    EPOCHS = 100
    VALIDATION_SPLIT = 0.2
    RANDOM_STATE = 42
    VERBOSITY = 1
    
    # Pagination
    RECORDS_PER_PAGE = 10
    MAX_HISTORY_LIMIT = 100

class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    TESTING = False
    MYSQL_DB = os.environ.get('MYSQL_DB', 'ecg_classifier_dev')
    
class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    TESTING = False
    MYSQL_DB = os.environ.get('MYSQL_DB', 'ecg_classifier')
    
    # Security settings
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        raise ValueError("SECRET_KEY environment variable must be set in production")

class TestingConfig(Config):
    """Testing configuration."""
    DEBUG = True
    TESTING = True
    MYSQL_DB = 'ecg_classifier_test'
    
    # Use in-memory database for testing if available
    # or a separate test database

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config(env=None):
    """
    Get configuration class based on environment.
    
    Args:
        env (str): Environment name ('development', 'production', 'testing')
        
    Returns:
        Config: Configuration class
    """
    if env is None:
        env = os.environ.get('FLASK_ENV', 'development')
    
    return config.get(env, config['default'])

# Export for easy importing
current_config = get_config()
