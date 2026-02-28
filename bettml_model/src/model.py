"""Neural network model for betting fixture prediction."""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models

from config import FEATURE_SIZE, NUM_CLASSES, LEARNING_RATE


def build_betting_model(feature_size=FEATURE_SIZE, num_outputs=NUM_CLASSES):
    """
    Build neural network for fixture outcome prediction.
    
    Input: Numeric features (teams, odds)
    Output: Probabilities for each prediction type
    
    Args:
        feature_size: Number of input features
        num_outputs: Number of prediction outputs
        
    Returns:
        Compiled Keras model
    """
    model = models.Sequential([
        # Input layer
        layers.Input(shape=(feature_size,)),
        
        # Dense block 1
        layers.Dense(128, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.3),
        
        # Dense block 2
        layers.Dense(64, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.3),
        
        # Dense block 3
        layers.Dense(32, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.2),
        
        # Dense block 4
        layers.Dense(16, activation='relu'),
        
        # Output layer - sigmoid for multi-label classification
        # Each output is independent probability
        layers.Dense(num_outputs, activation='sigmoid')
    ])
    
    return model


def compile_model(model, learning_rate=LEARNING_RATE):
    """
    Compile the model with optimizer and loss function.
    
    Uses binary crossentropy for multi-label prediction
    (each fixture can have multiple true predictions)
    """
    optimizer = keras.optimizers.Adam(learning_rate=learning_rate)
    model.compile(
        optimizer=optimizer,
        loss='binary_crossentropy',  # Multi-label classification
        metrics=[
            'accuracy',
            keras.metrics.Precision(),
            keras.metrics.Recall(),
            keras.metrics.AUC()
        ]
    )
    return model
