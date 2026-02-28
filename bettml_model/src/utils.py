"""Utility functions for the BetTML project."""

import matplotlib.pyplot as plt
import pickle
from pathlib import Path
import numpy as np
from config import HISTORY_PATH


def plot_training_history(history_path=HISTORY_PATH):
    """Plot training history."""
    if not Path(history_path).exists():
        print(f"History file not found: {history_path}")
        return
    
    with open(history_path, 'rb') as f:
        history = pickle.load(f)
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # Accuracy
    axes[0, 0].plot(history['accuracy'], label='Train')
    axes[0, 0].plot(history['val_accuracy'], label='Validation')
    axes[0, 0].set_title('Model Accuracy')
    axes[0, 0].set_xlabel('Epoch')
    axes[0, 0].set_ylabel('Accuracy')
    axes[0, 0].legend()
    axes[0, 0].grid(True)
    
    # Loss
    axes[0, 1].plot(history['loss'], label='Train')
    axes[0, 1].plot(history['val_loss'], label='Validation')
    axes[0, 1].set_title('Model Loss')
    axes[0, 1].set_xlabel('Epoch')
    axes[0, 1].set_ylabel('Loss')
    axes[0, 1].legend()
    axes[0, 1].grid(True)
    
    # Precision
    axes[1, 0].plot(history['precision'], label='Train')
    axes[1, 0].plot(history['val_precision'], label='Validation')
    axes[1, 0].set_title('Model Precision')
    axes[1, 0].set_xlabel('Epoch')
    axes[1, 0].set_ylabel('Precision')
    axes[1, 0].legend()
    axes[1, 0].grid(True)
    
    # Recall
    axes[1, 1].plot(history['recall'], label='Train')
    axes[1, 1].plot(history['val_recall'], label='Validation')
    axes[1, 1].set_title('Model Recall')
    axes[1, 1].set_xlabel('Epoch')
    axes[1, 1].set_ylabel('Recall')
    axes[1, 1].legend()
    axes[1, 1].grid(True)
    
    plt.tight_layout()
    plt.savefig('training_history.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("Training history plot saved to: training_history.png")


def display_sample_images(data_dir, samples_per_class=3):
    """Display sample images from the dataset."""
    import os
    from PIL import Image
    
    fig = plt.figure(figsize=(15, 12))
    plot_idx = 1
    
    for class_dir in sorted(os.listdir(data_dir)):
        class_path = os.path.join(data_dir, class_dir)
        if not os.path.isdir(class_path):
            continue
        
        images = [f for f in os.listdir(class_path) 
                  if f.endswith(('.jpg', '.jpeg', '.png'))]
        
        for i, img_name in enumerate(images[:samples_per_class]):
            img_path = os.path.join(class_path, img_name)
            img = Image.open(img_path)
            
            plt.subplot(len(os.listdir(data_dir)), samples_per_class, plot_idx)
            plt.imshow(img)
            plt.title(f"{class_dir}\n{img_name}")
            plt.axis('off')
            plot_idx += 1
    
    plt.tight_layout()
    plt.savefig('sample_images.png', dpi=100, bbox_inches='tight')
    plt.show()
    print("Sample images plot saved to: sample_images.png")


def calculate_class_distribution(labels):
    """Calculate class distribution in dataset."""
    unique, counts = np.unique(labels, return_counts=True)
    distribution = dict(zip(unique, counts))
    return distribution
