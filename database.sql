-- ============================================================================
-- ECG Heart Disease Classifier - Database Schema
-- ============================================================================
-- This script creates the MySQL database and tables for storing ECG predictions
-- ============================================================================

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS ecg_classifier;
USE ecg_classifier;

-- ============================================================================
-- ECG RECORDS TABLE
-- ============================================================================
-- This table stores all ECG signal predictions and their results
CREATE TABLE IF NOT EXISTS ecg_records (
    -- Primary Key - Auto incrementing ID
    id INT PRIMARY KEY AUTO_INCREMENT,
    
    -- ECG Signal - Store as JSON/text format
    -- This is the raw ECG signal (array of 187 values)
    ecg_signal LONGTEXT NOT NULL COMMENT 'ECG signal as JSON array',
    
    -- Prediction Result - Either "Normal" or "Abnormal"
    prediction VARCHAR(20) NOT NULL COMMENT 'Prediction: Normal or Abnormal',
    
    -- Confidence Score - Percentage from 0 to 100
    confidence FLOAT NOT NULL COMMENT 'Confidence percentage (0-100)',
    
    -- Timestamp - When the prediction was made
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT 'Prediction timestamp',
    
    -- Indexes for better query performance
    INDEX idx_prediction (prediction),
    INDEX idx_timestamp (timestamp),
    INDEX idx_confidence (confidence)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Stores ECG signal predictions and results';

-- ============================================================================
-- CREATE ADDITIONAL STATISTICS TABLE (Optional)
-- ============================================================================
-- This table stores daily statistics for dashboard display
CREATE TABLE IF NOT EXISTS ecg_daily_stats (
    -- Primary Key
    id INT PRIMARY KEY AUTO_INCREMENT,
    
    -- Date of statistics
    stat_date DATE NOT NULL UNIQUE,
    
    -- Count of predictions made
    total_predictions INT DEFAULT 0,
    
    -- Count of normal predictions
    normal_count INT DEFAULT 0,
    
    -- Count of abnormal predictions
    abnormal_count INT DEFAULT 0,
    
    -- Average confidence
    avg_confidence FLOAT DEFAULT 0,
    
    -- Creation timestamp
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    -- Index
    INDEX idx_date (stat_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Daily ECG prediction statistics';

-- ============================================================================
-- CREATE MODEL VERSION TABLE (Optional)
-- ============================================================================
-- This table tracks different model versions used
CREATE TABLE IF NOT EXISTS model_versions (
    -- Primary Key
    id INT PRIMARY KEY AUTO_INCREMENT,
    
    -- Model version
    version VARCHAR(50) NOT NULL UNIQUE,
    
    -- Model accuracy on test set
    test_accuracy FLOAT NOT NULL,
    
    -- Model precision
    test_precision FLOAT,
    
    -- Model recall
    test_recall FLOAT,
    
    -- Creation date
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    -- Is this the active model?
    is_active BOOLEAN DEFAULT FALSE,
    
    -- Index
    INDEX idx_version (version),
    INDEX idx_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Model version tracking and metrics';

-- ============================================================================
-- SAMPLE DATA (Optional - for testing)
-- ============================================================================
-- Uncomment below to insert sample data for testing

/*
-- Insert sample records
INSERT INTO ecg_records (ecg_signal, prediction, confidence)
VALUES 
    ('[0.1, 0.2, 0.3, ..., 0.15]', 'Normal', 92.5),
    ('[0.05, 0.25, 0.35, ..., 0.25]', 'Abnormal', 85.3);

-- Insert sample model version
INSERT INTO model_versions (version, test_accuracy, test_precision, test_recall, is_active)
VALUES
    ('v1.0.0', 0.95, 0.94, 0.96, TRUE);
*/

-- ============================================================================
-- VIEWS (Optional - for dashboard reporting)
-- ============================================================================

-- View for recent predictions
CREATE OR REPLACE VIEW recent_predictions AS
SELECT 
    id,
    prediction,
    confidence,
    timestamp,
    DATE(timestamp) as prediction_date
FROM ecg_records
ORDER BY timestamp DESC
LIMIT 100;

-- View for prediction statistics
CREATE OR REPLACE VIEW prediction_stats AS
SELECT 
    DATE(timestamp) as date,
    COUNT(*) as total_count,
    SUM(CASE WHEN prediction = 'Normal' THEN 1 ELSE 0 END) as normal_count,
    SUM(CASE WHEN prediction = 'Abnormal' THEN 1 ELSE 0 END) as abnormal_count,
    ROUND(AVG(confidence), 2) as avg_confidence
FROM ecg_records
GROUP BY DATE(timestamp)
ORDER BY date DESC;

-- ============================================================================
-- TRIGGERS (Optional - for automatic statistics update)
-- ============================================================================

-- Trigger to update daily statistics on new prediction
/*
DELIMITER //

CREATE TRIGGER update_daily_stats_on_insert
AFTER INSERT ON ecg_records
FOR EACH ROW
BEGIN
    INSERT INTO ecg_daily_stats (stat_date, total_predictions, normal_count, abnormal_count, avg_confidence)
    VALUES (
        DATE(NEW.timestamp),
        1,
        IF(NEW.prediction = 'Normal', 1, 0),
        IF(NEW.prediction = 'Abnormal', 1, 0),
        NEW.confidence
    )
    ON DUPLICATE KEY UPDATE
        total_predictions = total_predictions + 1,
        normal_count = normal_count + IF(NEW.prediction = 'Normal', 1, 0),
        abnormal_count = abnormal_count + IF(NEW.prediction = 'Abnormal', 1, 0),
        avg_confidence = (avg_confidence * (total_predictions - 1) + NEW.confidence) / total_predictions;
END//

DELIMITER ;
*/

-- ============================================================================
-- PERMISSIONS (Optional - for production security)
-- ============================================================================

-- Create user for application (Uncomment for production)
/*
CREATE USER IF NOT EXISTS 'ecg_app'@'localhost' IDENTIFIED BY 'secure_password';
GRANT SELECT, INSERT, UPDATE, DELETE ON ecg_classifier.* TO 'ecg_app'@'localhost';
FLUSH PRIVILEGES;
*/

-- ============================================================================
-- END OF SCHEMA
-- ============================================================================
