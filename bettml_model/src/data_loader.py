"""Data loading and preprocessing utilities."""

import os
import cv2
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from PIL import Image
import tensorflow as tf

from config import (
    IMAGE_HEIGHT,
    IMAGE_WIDTH,
    IMAGE_CHANNELS,
    BATCH_SIZE,
    DATA_RAW_DIR,
    DATA_PROCESSED_DIR,
    RANDOM_SEED,
)


def load_image(image_path, target_size=(IMAGE_HEIGHT, IMAGE_WIDTH)):
    """Load and preprocess a single image."""
    try:
        img = Image.open(image_path).convert("RGB")
        img = img.resize(target_size, Image.Resampling.LANCZOS)
        img_array = np.array(img) / 255.0  # Normalize to [0, 1]
        return img_array
    except Exception as e:
        print(f"Error loading image {image_path}: {e}")
        return None


def load_dataset_from_folders(data_dir):
    """
    Load images from folder structure:
    data_dir/
        class_0/
            image1.jpg
            image2.jpg
        class_1/
            image1.jpg
    """
    images = []
    labels = []
    class_names = sorted([d for d in os.listdir(data_dir) 
                         if os.path.isdir(os.path.join(data_dir, d))])
    
    for label, class_name in enumerate(class_names):
        class_dir = os.path.join(data_dir, class_name)
        print(f"Loading class {label}: {class_name}")
        
        for image_name in os.listdir(class_dir):
            if image_name.endswith(('.jpg', '.jpeg', '.png')):
                image_path = os.path.join(class_dir, image_name)
                img = load_image(image_path)
                
                if img is not None:
                    images.append(img)
                    labels.append(label)
    
    return np.array(images), np.array(labels), class_names


def create_data_generators(train_images, train_labels, validation_split=0.2):
    """Create training and validation data generators with augmentation."""
    
    # Split data
    X_train, X_val, y_train, y_val = train_test_split(
        train_images,
        train_labels,
        test_size=validation_split,
        random_state=RANDOM_SEED,
        stratify=train_labels,
    )
    
    # Augmentation for training data
    train_datagen = tf.keras.preprocessing.image.ImageDataGenerator(
        rotation_range=20,
        width_shift_range=0.1,
        height_shift_range=0.1,
        shear_range=0.15,
        zoom_range=0.15,
        horizontal_flip=True,
        fill_mode="nearest",
    )
    
    # Validation data (no augmentation)
    val_datagen = tf.keras.preprocessing.image.ImageDataGenerator()
    
    train_generator = train_datagen.flow(X_train, y_train, batch_size=BATCH_SIZE)
    val_generator = val_datagen.flow(X_val, y_val, batch_size=BATCH_SIZE)
    
    return train_generator, val_generator, X_val, y_val


def prepare_single_image_for_prediction(image_path):
    """Prepare a single image for model prediction."""
    img = load_image(image_path)
    if img is not None:
        return np.expand_dims(img, axis=0)
    return None
