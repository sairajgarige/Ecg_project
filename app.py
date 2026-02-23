"""
ECG Heart Disease Classifier - Flask Backend API
Author: AI Project
Description: RESTful API for ECG classification predictions with MySQL integration
"""

import os
import json
import logging
from datetime import datetime
from functools import wraps
import traceback
import numpy as np
import joblib
import tensorflow as tf
from tensorflow import keras
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_mysqldb import MySQL
import MySQLdb.cursors
import warnings

warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================
class Config:
    """Application configuration."""
    
    # Flask
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = True
    
    # MySQL
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'password')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'ecg_classifier')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_CURSORCLASS = 'DictCursor'
    
    # Model paths
    MODEL_PATH = os.environ.get('MODEL_PATH', './model.h5')
    SCALER_PATH = os.environ.get('SCALER_PATH', './scaler.pkl')
    
    # Constants
    ECG_SIGNAL_LENGTH = 187
    CONFIDENCE_THRESHOLD = 0.5
    MAX_ECG_SIGNAL_SIZE = 1000  # Max size of incoming ECG signal
    
# ============================================================================
# FLASK APP INITIALIZATION
# ============================================================================
app = Flask(__name__, template_folder='templates', static_folder='static')
app.config.from_object(Config)
CORS(app)  # Enable CORS for all routes

# MySQL initialization
mysql = MySQL(app)

# ============================================================================
# LOGGING SETUP
# ============================================================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============================================================================
# GLOBAL VARIABLES FOR MODEL AND SCALER
# ============================================================================
model = None
scaler = None
db_available = False  # Track if database is available

# ============================================================================
# ERROR HANDLING
# ============================================================================
class ECGClassifierException(Exception):
    """Custom exception for ECG classifier errors."""
    pass

@app.errorhandler(400)
def bad_request(error):
    """Handle bad request errors."""
    logger.warning(f"Bad request: {error}")
    return jsonify({
        'status': 'error',
        'message': 'Bad request. Please check your input.',
        'code': 400
    }), 400

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    logger.warning(f"Resource not found: {request.path}")
    return jsonify({
        'status': 'error',
        'message': 'Resource not found.',
        'code': 404
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {error}")
    return jsonify({
        'status': 'error',
        'message': 'Internal server error. Please try again later.',
        'code': 500
    }), 500

def handle_exceptions(f):
    """Decorator to handle exceptions in routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except ECGClassifierException as e:
            logger.error(f"ECG Classifier Error: {str(e)}")
            return jsonify({
                'status': 'error',
                'message': str(e),
                'code': 400
            }), 400
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}\n{traceback.format_exc()}")
            return jsonify({
                'status': 'error',
                'message': 'An unexpected error occurred.',
                'code': 500
            }), 500
    return decorated_function

# ============================================================================
# MODEL LOADING
# ============================================================================
def load_model_and_scaler():
    """
    Load pre-trained model and scaler from disk.
    
    Returns:
        tuple: (model, scaler)
        
    Raises:
        ECGClassifierException: If model or scaler files not found
    """
    global model, scaler
    
    try:
        # Check if model file exists
        if not os.path.exists(Config.MODEL_PATH):
            raise ECGClassifierException(
                f"Model file not found at {Config.MODEL_PATH}. "
                "Please train the model first using train_model.py"
            )
        
        # Check if scaler file exists
        if not os.path.exists(Config.SCALER_PATH):
            raise ECGClassifierException(
                f"Scaler file not found at {Config.SCALER_PATH}. "
                "Please train the model first using train_model.py"
            )
        
        logger.info(f"Loading model from {Config.MODEL_PATH}")
        model = keras.models.load_model(Config.MODEL_PATH)
        
        logger.info(f"Loading scaler from {Config.SCALER_PATH}")
        scaler = joblib.load(Config.SCALER_PATH)
        
        logger.info("Model and scaler loaded successfully")
        return model, scaler
        
    except Exception as e:
        logger.error(f"Error loading model and scaler: {str(e)}")
        raise

# ============================================================================
# DATABASE OPERATIONS
# ============================================================================
def init_database():
    """
    Initialize database and create table if it doesn't exist.
    Sets db_available flag to True if successful.
    """
    global db_available
    logger.info("init_database called")
    try:
        cursor = mysql.connection.cursor()
        
        # Create database if it doesn't exist
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.MYSQL_DB}")
        cursor.execute(f"USE {Config.MYSQL_DB}")
        
        # Create tables
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ecg_records (
                id INT PRIMARY KEY AUTO_INCREMENT,
                ecg_signal LONGTEXT NOT NULL,
                prediction VARCHAR(20) NOT NULL,
                confidence FLOAT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_prediction (prediction),
                INDEX idx_timestamp (timestamp)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        
        mysql.connection.commit()
        cursor.close()
        
        db_available = True
        logger.info(f"Database {Config.MYSQL_DB} initialized successfully. db_available = {db_available}")
        
    except Exception as e:
        db_available = False
        logger.warning(f"Database not available: {str(e)}. db_available = {db_available}")
        
        # Use the database
        cursor.execute(f"USE {Config.MYSQL_DB}")
        
        # Create table if it doesn't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ecg_records (
                id INT PRIMARY KEY AUTO_INCREMENT,
                ecg_signal LONGTEXT NOT NULL,
                prediction VARCHAR(20) NOT NULL,
                confidence FLOAT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        mysql.connection.commit()
        logger.info("Database table 'ecg_records' ready")
        
    except MySQLdb.Error as e:
        logger.error(f"Database error: {str(e)}")
        raise ECGClassifierException(f"Database initialization failed: {str(e)}")
    finally:
        if cursor:
            cursor.close()

def save_prediction_to_db(ecg_signal, prediction, confidence):
    """
    Save prediction result to MySQL database (if available).
    
    Args:
        ecg_signal (list): ECG signal array
        prediction (str): Prediction result ('Normal' or 'Abnormal')
        confidence (float): Confidence percentage
    """
    global db_available
    
    if not db_available:
        logger.info(f"Database not available. Skipping save: {prediction} ({confidence:.2f}%)")
        return
        
    try:
        cursor = mysql.connection.cursor()
        
        # Convert signal to JSON string for storage
        signal_json = json.dumps(ecg_signal)
        
        insert_query = """
            INSERT INTO ecg_records (ecg_signal, prediction, confidence, timestamp)
            VALUES (%s, %s, %s, %s)
        """
        
        cursor.execute(insert_query, (signal_json, prediction, confidence, datetime.now()))
        mysql.connection.commit()
        
        logger.info(f"Prediction saved to database: {prediction} ({confidence:.2f}%)")
        
    except Exception as e:
        logger.warning(f"Failed to save prediction to database: {str(e)}. Continuing without database.")
    finally:
        try:
            cursor.close()
        except:
            pass
        if cursor:
            cursor.close()

def get_recent_predictions(limit=10):
    """
    Fetch recent prediction records from database (if available).
    
    Args:
        limit (int): Number of recent records to fetch
        
    Returns:
        list: List of prediction records (empty list if DB not available)
    """
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        query = f"""
            SELECT id, prediction, confidence, timestamp
            FROM ecg_records
            ORDER BY timestamp DESC
            LIMIT {limit}
        """
        
        cursor.execute(query)
        results = cursor.fetchall()
        
        return results
        
    except Exception as e:
        logger.warning(f"Database not available for prediction history: {str(e)}. Returning empty list.")
        return []
    finally:
        try:
            if 'cursor' in locals():
                cursor.close()
        except:
            pass

# ============================================================================
# PREDICTION LOGIC
# ============================================================================
def validate_ecg_signal(signal):
    """
    Validate ECG signal input.
    
    Args:
        signal (list): ECG signal values
        
    Raises:
        ECGClassifierException: If validation fails
    """
    if not isinstance(signal, (list, np.ndarray)):
        raise ECGClassifierException("ECG signal must be a list or array")
    
    if len(signal) == 0:
        raise ECGClassifierException("ECG signal cannot be empty")
    
    if len(signal) > Config.MAX_ECG_SIGNAL_SIZE:
        raise ECGClassifierException(
            f"ECG signal length exceeds maximum size of {Config.MAX_ECG_SIGNAL_SIZE}"
        )
    
    try:
        signal_array = np.array(signal, dtype=np.float32)
        if np.any(np.isnan(signal_array)) or np.any(np.isinf(signal_array)):
            raise ECGClassifierException("ECG signal contains NaN or infinite values")
    except (ValueError, TypeError):
        raise ECGClassifierException("ECG signal values must be numeric")

def preprocess_ecg_signal(signal):
    """
    Preprocess ECG signal for model input.
    
    Args:
        signal (list): Raw ECG signal
        
    Returns:
        np.array: Preprocessed signal with shape (1, 187, 1)
        
    Raises:
        ECGClassifierException: If preprocessing fails
    """
    try:
        signal_array = np.array(signal, dtype=np.float32)
        
        # Pad or trim to expected length
        if len(signal_array) < Config.ECG_SIGNAL_LENGTH:
            # Pad with zeros if signal is shorter
            signal_array = np.pad(
                signal_array,
                (0, Config.ECG_SIGNAL_LENGTH - len(signal_array)),
                mode='constant'
            )
        elif len(signal_array) > Config.ECG_SIGNAL_LENGTH:
            # Trim if signal is longer (take first 187 samples)
            signal_array = signal_array[:Config.ECG_SIGNAL_LENGTH]
        
        # Standardize using loaded scaler
        signal_scaled = scaler.transform(signal_array.reshape(1, -1))
        
        # Reshape for CNN: (samples, timesteps, 1)
        signal_reshaped = signal_scaled.reshape(1, Config.ECG_SIGNAL_LENGTH, 1)
        
        return signal_reshaped
        
    except Exception as e:
        raise ECGClassifierException(f"Error preprocessing ECG signal: {str(e)}")

def predict_heartbeat(signal):
    """
    Make prediction on ECG signal.
    
    Args:
        signal (list): ECG signal
        
    Returns:
        dict: Prediction result with confidence
        
    Raises:
        ECGClassifierException: If prediction fails
    """
    try:
        # Validate input
        validate_ecg_signal(signal)
        
        # Preprocess signal
        processed_signal = preprocess_ecg_signal(signal)
        
        # Make prediction
        prediction_prob = model.predict(processed_signal, verbose=0)[0][0]
        
        # Convert to class and percentage
        if prediction_prob >= Config.CONFIDENCE_THRESHOLD:
            prediction_class = 1
            label = 'Abnormal'
        else:
            prediction_class = 0
            label = 'Normal'
        
        confidence = abs(prediction_prob * 100) if prediction_class == 1 else (1 - prediction_prob) * 100
        
        result = {
            'prediction': label,
            'confidence': float(confidence),
            'prediction_prob': float(prediction_prob)
        }
        
        logger.info(f"Prediction: {label} ({confidence:.2f}%)")
        
        return result
        
    except ECGClassifierException:
        raise
    except Exception as e:
        raise ECGClassifierException(f"Error making prediction: {str(e)}")

# ============================================================================
# ROUTES
# ============================================================================

@app.route('/')
def index():
    """Serve the main dashboard page."""
    try:
        return render_template('index.html')
    except Exception as e:
        logger.error(f"Error serving index page: {str(e)}")
        return jsonify({'error': 'Failed to load dashboard'}), 500

@app.route('/api/health', methods=['GET'])
@handle_exceptions
def health_check():
    """
    Health check endpoint to verify API and model are loaded.
    
    Returns:
        JSON: Status of API and model
    """
    global model, scaler
    
    try:
        model_loaded = model is not None
        scaler_loaded = scaler is not None
        
        status = 'healthy' if (model_loaded and scaler_loaded) else 'degraded'
        
        return jsonify({
            'status': status,
            'timestamp': datetime.now().isoformat(),
            'model_loaded': model_loaded,
            'scaler_loaded': scaler_loaded
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/predict', methods=['POST', 'OPTIONS'])
@handle_exceptions
def predict():
    """
    Predict ECG signal classification.
    
    Expected JSON:
    {
        "ecg_signal": [float, float, ..., float]
    }
    
    Returns:
        JSON: Prediction result and confidence
    """
    if request.method == 'OPTIONS':
        # Handle preflight request
        response = jsonify({'status': 'ok'})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Methods', 'POST, OPTIONS')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        return response
    
    logger.info("Predict endpoint called")
    try:
        logger.info("Predict endpoint called")
        # Check if model and scaler are loaded
        if model is None or scaler is None:
            raise ECGClassifierException("Model or scaler not loaded. Please restart the application.")
        
        # Validate request
        if not request.is_json:
            logger.error("Request is not JSON")
            raise ECGClassifierException("Request must be JSON")
        
        data = request.get_json()
        logger.info(f"Received data keys: {list(data.keys()) if data else 'None'}")
        
        # Extract ECG signal
        if 'ecg_signal' not in data:
            logger.error("Missing 'ecg_signal' in request body")
            raise ECGClassifierException("Missing 'ecg_signal' in request body")
        
        ecg_signal = data['ecg_signal']
        logger.info(f"ECG signal length: {len(ecg_signal) if ecg_signal else 0}")
        
        # Make prediction
        prediction_result = predict_heartbeat(ecg_signal)
        
        # Save to database
        save_prediction_to_db(
            ecg_signal,
            prediction_result['prediction'],
            prediction_result['confidence']
        )
        
        return jsonify({
            'status': 'success',
            'prediction': prediction_result['prediction'],
            'confidence': prediction_result['confidence'],
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except ECGClassifierException as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

@app.route('/api/history', methods=['GET'])
@handle_exceptions
def get_prediction_history():
    """
    Get recent prediction history.
    
    Query parameters:
        limit (int): Number of records to fetch (default: 10)
    
    Returns:
        JSON: List of recent predictions
    """
    try:
        limit = request.args.get('limit', 10, type=int)
        
        # Validate limit
        if limit < 1 or limit > 100:
            limit = 10
        
        history = get_recent_predictions(limit)
        
        return jsonify({
            'status': 'success',
            'count': len(history),
            'records': history
        }), 200
        
    except ECGClassifierException as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

@app.route('/api/stats', methods=['GET'])
@handle_exceptions
def get_statistics():
    """
    Get prediction statistics (if database available).
    
    Returns:
        JSON: Statistics of predictions
    """
    try:
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Get total predictions
        cursor.execute("SELECT COUNT(*) as total FROM ecg_records")
        total = cursor.fetchone()['total']
        
        # Get normal predictions count
        cursor.execute("SELECT COUNT(*) as count FROM ecg_records WHERE prediction='Normal'")
        normal_count = cursor.fetchone()['count']
        
        # Get abnormal predictions count
        cursor.execute("SELECT COUNT(*) as count FROM ecg_records WHERE prediction='Abnormal'")
        abnormal_count = cursor.fetchone()['count']
        
        # Get average confidence
        cursor.execute("SELECT AVG(confidence) as avg_confidence FROM ecg_records")
        avg_confidence = cursor.fetchone()['avg_confidence'] or 0
        
        return jsonify({
            'status': 'success',
            'total_predictions': total,
            'normal_count': normal_count,
            'abnormal_count': abnormal_count,
            'average_confidence': float(avg_confidence)
        }), 200
        
    except Exception as e:
        logger.warning(f"Database not available for statistics: {str(e)}. Returning default stats.")
        return jsonify({
            'status': 'success',
            'total_predictions': 0,
            'normal_count': 0,
            'abnormal_count': 0,
            'average_confidence': 0.0,
            'message': 'Database not available - statistics not tracked'
        }), 200
    finally:
        try:
            if 'cursor' in locals():
                cursor.close()
        except:
            pass
        if cursor:
            cursor.close()

@app.route('/api/clear-history', methods=['POST'])
@handle_exceptions
def clear_history():
    """
    Clear all prediction records from database.
    
    Returns:
        JSON: Status of operation
    """
    try:
        cursor = mysql.connection.cursor()
        cursor.execute("DELETE FROM ecg_records")
        mysql.connection.commit()
        
        logger.info("Prediction history cleared")
        
        return jsonify({
            'status': 'success',
            'message': 'Prediction history cleared'
        }), 200
        
    except MySQLdb.Error as e:
        logger.error(f"Database error: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': 'Failed to clear history'
        }), 500
    finally:
        if cursor:
            cursor.close()

# ============================================================================
# APPLICATION STARTUP
# ============================================================================
@app.before_request
def startup():
    """Initialize application before first request."""
    global model, scaler
    
    if model is None or scaler is None:
        try:
            logger.info("Loading model and scaler for the first time...")
            model, scaler = load_model_and_scaler()
            
            logger.info("Initializing database...")
            init_database()
            
            logger.info("Application startup completed successfully")
        except ECGClassifierException as e:
            logger.error(f"Startup error: {str(e)}")

# ============================================================================
# MAIN EXECUTION
# ============================================================================
if __name__ == '__main__':
    try:
        logger.info("="*60)
        logger.info("ECG HEART DISEASE CLASSIFIER - FLASK API STARTING")
        logger.info(f"Environment: Development")
        logger.info(f"Debug Mode: {Config.DEBUG}")
        logger.info("="*60)
        
        # Run Flask app
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=Config.DEBUG,
            use_reloader=False
        )
        
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        raise
