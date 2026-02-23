"""
ECG Heart Disease Classification Model Training Script
Author: AI Project
Description: Train a 1D CNN model on MIT-BIH Arrhythmia Database for binary ECG classification
"""

import os
import pandas as pd
import numpy as np
import logging
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import confusion_matrix, classification_report, accuracy_score, roc_curve, auc
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
import warnings

warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================
DATASET_PATH = './data/mitbih_train_reduced.csv'  # Using reduced dataset
MODEL_OUTPUT_PATH = './model.h5'
MODEL_WEIGHTS_PATH = './model_weights.h5'
SCALER_PATH = './scaler.pkl'
BATCH_SIZE = 16  # Smaller batch size for tiny dataset
EPOCHS = 2  # Very fast training with tiny dataset
VALIDATION_SPLIT = 0.2
RANDOM_STATE = 42
VERBOSITY = 1
ECG_SIGNAL_LENGTH = 187  # MIT-BIH dataset has 187 features
CONFIDENCE_THRESHOLD = 0.5

# ============================================================================
# LOGGING SETUP
# ============================================================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('training.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============================================================================
# DATA LOADING AND PREPROCESSING
# ============================================================================
def load_data(dataset_path):
    """
    Load ECG dataset from CSV file.
    
    Args:
        dataset_path (str): Path to the CSV dataset file
        
    Returns:
        tuple: (X, y) where X is features and y is labels
        
    Raises:
        FileNotFoundError: If dataset file doesn't exist
        ValueError: If dataset format is invalid
    """
    try:
        logger.info(f"Loading dataset from {dataset_path}")
        
        if not os.path.exists(dataset_path):
            raise FileNotFoundError(f"Dataset not found at {dataset_path}")
        
        df = pd.read_csv(dataset_path)
        logger.info(f"Dataset shape: {df.shape}")
        
        # Validate dataset
        if df.empty:
            raise ValueError("Dataset is empty")
        
        # Extract features and labels (last column is label)
        X = df.iloc[:, :-1].values
        y = df.iloc[:, -1].values
        
        logger.info(f"Features shape: {X.shape}")
        logger.info(f"Labels shape: {y.shape}")
        
        return X, y
        
    except Exception as e:
        logger.error(f"Error loading dataset: {str(e)}")
        raise

def convert_to_binary_classification(y):
    """
    Convert multi-class labels to binary classification.
    
    Args:
        y (np.array): Original labels
        
    Returns:
        np.array: Binary labels (0 = Normal, 1 = Abnormal)
    """
    try:
        logger.info(f"Converting to binary classification. Unique classes: {np.unique(y)}")
        
        # Assuming class 0 is Normal, all others are Abnormal
        y_binary = np.where(y == 0, 0, 1)
        
        logger.info(f"Binary distribution - Normal: {(y_binary == 0).sum()}, Abnormal: {(y_binary == 1).sum()}")
        
        return y_binary
        
    except Exception as e:
        logger.error(f"Error converting to binary classification: {str(e)}")
        raise

def preprocess_data(X, y):
    """
    Standardize features and reshape for CNN input.
    
    Args:
        X (np.array): Feature matrix
        y (np.array): Label vector
        
    Returns:
        tuple: (X_scaled, y, scaler) - scaled features, labels, and fitted scaler
    """
    try:
        logger.info("Preprocessing data...")
        
        # Standardize features using StandardScaler
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        logger.info(f"Data standardized - Mean: {X_scaled.mean():.4f}, Std: {X_scaled.std():.4f}")
        
        # Reshape for 1D CNN: (samples, timesteps, 1)
        X_reshaped = X_scaled.reshape(X_scaled.shape[0], X_scaled.shape[1], 1)
        logger.info(f"Data reshaped to: {X_reshaped.shape}")
        
        return X_reshaped, y, scaler
        
    except Exception as e:
        logger.error(f"Error preprocessing data: {str(e)}")
        raise

# ============================================================================
# MODEL ARCHITECTURE
# ============================================================================
def build_cnn_model(input_shape):
    """
    Build a 1D CNN model for ECG classification.
    
    Args:
        input_shape (tuple): Input shape (timesteps, 1)
        
    Returns:
        keras.Model: Compiled CNN model
    """
    try:
        logger.info(f"Building 1D CNN model with input shape: {input_shape}")
        
        model = models.Sequential([
            # First Conv block
            layers.Conv1D(
                filters=32,
                kernel_size=5,
                activation='relu',
                input_shape=input_shape,
                padding='same',
                name='conv1d_1'
            ),
            layers.BatchNormalization(name='batch_norm_1'),
            layers.MaxPooling1D(pool_size=2, name='maxpool_1'),
            layers.Dropout(0.2, name='dropout_1'),
            
            # Second Conv block
            layers.Conv1D(
                filters=64,
                kernel_size=5,
                activation='relu',
                padding='same',
                name='conv1d_2'
            ),
            layers.BatchNormalization(name='batch_norm_2'),
            layers.MaxPooling1D(pool_size=2, name='maxpool_2'),
            layers.Dropout(0.2, name='dropout_2'),
            
            # Third Conv block
            layers.Conv1D(
                filters=128,
                kernel_size=5,
                activation='relu',
                padding='same',
                name='conv1d_3'
            ),
            layers.BatchNormalization(name='batch_norm_3'),
            layers.MaxPooling1D(pool_size=2, name='maxpool_3'),
            layers.Dropout(0.2, name='dropout_3'),
            
            # Flatten and Dense layers
            layers.Flatten(name='flatten'),
            
            layers.Dense(128, activation='relu', name='dense_1'),
            layers.BatchNormalization(name='batch_norm_4'),
            layers.Dropout(0.3, name='dropout_4'),
            
            layers.Dense(64, activation='relu', name='dense_2'),
            layers.BatchNormalization(name='batch_norm_5'),
            layers.Dropout(0.3, name='dropout_5'),
            
            # Output layer with sigmoid for binary classification
            layers.Dense(1, activation='sigmoid', name='output')
        ])
        
        # Compile model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='binary_crossentropy',
            metrics=['accuracy', keras.metrics.Precision(), keras.metrics.Recall()]
        )
        
        logger.info("Model compiled successfully")
        logger.info(f"Total parameters: {model.count_params():,}")
        
        return model
        
    except Exception as e:
        logger.error(f"Error building model: {str(e)}")
        raise

# ============================================================================
# TRAINING
# ============================================================================
def train_model(model, X_train, y_train, X_test, y_test):
    """
    Train the CNN model with callbacks.
    
    Args:
        model (keras.Model): Compiled model
        X_train (np.array): Training features
        y_train (np.array): Training labels
        X_test (np.array): Test features
        y_test (np.array): Test labels
        
    Returns:
        keras.callbacks.History: Training history
    """
    try:
        logger.info("Starting model training...")
        
        # Define callbacks
        callbacks = [
            EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True,
                verbose=1,
                mode='min'
            ),
            ModelCheckpoint(
                filepath=MODEL_WEIGHTS_PATH,
                monitor='val_accuracy',
                save_best_only=True,
                verbose=1,
                mode='max'
            )
        ]
        
        # Train model
        history = model.fit(
            X_train, y_train,
            batch_size=BATCH_SIZE,
            epochs=EPOCHS,
            validation_data=(X_test, y_test),
            callbacks=callbacks,
            verbose=VERBOSITY
        )
        
        logger.info("Training completed successfully")
        
        return history
        
    except Exception as e:
        logger.error(f"Error during training: {str(e)}")
        raise

# ============================================================================
# EVALUATION
# ============================================================================
def evaluate_model(model, X_test, y_test):
    """
    Evaluate model performance on test data.
    
    Args:
        model (keras.Model): Trained model
        X_test (np.array): Test features
        y_test (np.array): Test labels
        
    Returns:
        dict: Evaluation metrics
    """
    try:
        logger.info("Evaluating model on test data...")
        
        # Get predictions
        y_pred_proba = model.predict(X_test, verbose=0)
        y_pred = (y_pred_proba >= CONFIDENCE_THRESHOLD).astype(int).flatten()
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        confusion_mat = confusion_matrix(y_test, y_pred)
        class_report = classification_report(
            y_test, y_pred,
            target_names=['Normal', 'Abnormal'],
            output_dict=True
        )
        
        logger.info(f"Test Accuracy: {accuracy:.4f}")
        logger.info(f"Confusion Matrix:\n{confusion_mat}")
        logger.info(f"Classification Report:\n{classification_report(y_test, y_pred, target_names=['Normal', 'Abnormal'])}")
        
        metrics = {
            'accuracy': accuracy,
            'confusion_matrix': confusion_mat,
            'classification_report': class_report,
            'y_pred': y_pred,
            'y_pred_proba': y_pred_proba.flatten()
        }
        
        return metrics
        
    except Exception as e:
        logger.error(f"Error during evaluation: {str(e)}")
        raise

def plot_training_history(history):
    """
    Plot training and validation metrics.
    
    Args:
        history (keras.callbacks.History): Training history
    """
    try:
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Accuracy plot
        axes[0].plot(history.history['accuracy'], label='Train Accuracy')
        axes[0].plot(history.history['val_accuracy'], label='Val Accuracy')
        axes[0].set_title('Model Accuracy', fontsize=12, fontweight='bold')
        axes[0].set_xlabel('Epoch')
        axes[0].set_ylabel('Accuracy')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # Loss plot
        axes[1].plot(history.history['loss'], label='Train Loss')
        axes[1].plot(history.history['val_loss'], label='Val Loss')
        axes[1].set_title('Model Loss', fontsize=12, fontweight='bold')
        axes[1].set_xlabel('Epoch')
        axes[1].set_ylabel('Loss')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('training_history.png', dpi=300, bbox_inches='tight')
        logger.info("Training history plot saved as training_history.png")
        plt.close()
        
    except Exception as e:
        logger.warning(f"Error plotting training history: {str(e)}")

def plot_confusion_matrix(cm):
    """
    Plot confusion matrix.
    
    Args:
        cm (np.array): Confusion matrix
    """
    try:
        plt.figure(figsize=(8, 6))
        sns.heatmap(
            cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=['Normal', 'Abnormal'],
            yticklabels=['Normal', 'Abnormal'],
            cbar_kws={'label': 'Count'}
        )
        plt.title('Confusion Matrix', fontsize=14, fontweight='bold')
        plt.ylabel('Actual')
        plt.xlabel('Predicted')
        plt.tight_layout()
        plt.savefig('confusion_matrix.png', dpi=300, bbox_inches='tight')
        logger.info("Confusion matrix plot saved as confusion_matrix.png")
        plt.close()
        
    except Exception as e:
        logger.warning(f"Error plotting confusion matrix: {str(e)}")

def plot_roc_curve(y_test, y_pred_proba):
    """
    Plot ROC curve.
    
    Args:
        y_test (np.array): True labels
        y_pred_proba (np.array): Predicted probabilities
    """
    try:
        fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
        roc_auc = auc(fpr, tpr)
        
        plt.figure(figsize=(8, 6))
        plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.2f})')
        plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random Classifier')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('ROC Curve - ECG Classification', fontsize=14, fontweight='bold')
        plt.legend(loc="lower right")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('roc_curve.png', dpi=300, bbox_inches='tight')
        logger.info("ROC curve plot saved as roc_curve.png")
        plt.close()
        
    except Exception as e:
        logger.warning(f"Error plotting ROC curve: {str(e)}")

# ============================================================================
# SAVE MODEL AND SCALER
# ============================================================================
def save_model_and_scaler(model, scaler):
    """
    Save trained model and scaler for inference.
    
    Args:
        model (keras.Model): Trained model
        scaler (StandardScaler): Fitted scaler
    """
    try:
        # Create model directory if not exists
        model_dir = os.path.dirname(MODEL_OUTPUT_PATH) or '.'
        os.makedirs(model_dir, exist_ok=True)
        
        # Save model
        model.save(MODEL_OUTPUT_PATH)
        logger.info(f"Model saved to {MODEL_OUTPUT_PATH}")
        
        # Save scaler using joblib
        import joblib
        joblib.dump(scaler, SCALER_PATH)
        logger.info(f"Scaler saved to {SCALER_PATH}")
        
    except Exception as e:
        logger.error(f"Error saving model and scaler: {str(e)}")
        raise

# ============================================================================
# MAIN EXECUTION
# ============================================================================
def main():
    """
    Main training pipeline.
    """
    try:
        logger.info("="*60)
        logger.info("ECG HEART DISEASE CLASSIFIER - TRAINING STARTED")
        logger.info(f"Timestamp: {datetime.now()}")
        logger.info("="*60)
        
        # Step 1: Load data
        X, y = load_data(DATASET_PATH)
        
        # Step 2: Convert to binary classification
        y = convert_to_binary_classification(y)
        
        # Step 3: Preprocess data
        X_processed, y, scaler = preprocess_data(X, y)
        
        # Step 4: Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X_processed, y,
            test_size=0.2,
            random_state=RANDOM_STATE,
            stratify=y
        )
        logger.info(f"Train set: {X_train.shape}, Test set: {X_test.shape}")
        
        # Step 5: Build model
        input_shape = (X_train.shape[1], 1)
        model = build_cnn_model(input_shape)
        
        # Step 6: Train model
        history = train_model(model, X_train, y_train, X_test, y_test)
        
        # Step 7: Evaluate model
        metrics = evaluate_model(model, X_test, y_test)
        
        # Step 8: Save model and scaler
        save_model_and_scaler(model, scaler)
        
        # Step 9: Generate plots
        plot_training_history(history)
        plot_confusion_matrix(metrics['confusion_matrix'])
        plot_roc_curve(y_test, metrics['y_pred_proba'])
        
        # Step 10: Summary
        logger.info("="*60)
        logger.info("TRAINING COMPLETED SUCCESSFULLY")
        logger.info(f"Final Test Accuracy: {metrics['accuracy']:.4f}")
        logger.info(f"Model saved at: {MODEL_OUTPUT_PATH}")
        logger.info(f"Scaler saved at: {SCALER_PATH}")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"Fatal error in training pipeline: {str(e)}")
        raise

if __name__ == "__main__":
    main()
