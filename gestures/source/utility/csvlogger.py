#!/usr/bin/env python3
"""
Training CSV Logger for Mozart MLM
Logs training metrics to CSV file for analysis and visualization.
"""
import csv
import os
from typing import Dict, List, Optional
from datetime import datetime

class TrainingCSVLogger:
    """
    CSV logger for training metrics with automatic file management.
    """

    def __init__(self, log_dir: str, model_name: str):
        """
        Initialize CSV logger.
        Args:
            log_dir: Directory to save CSV files
            model_name: Name of the model for filename
        """
        self.log_dir = log_dir
        self.model_name = model_name
        # Create log directory if it doesn't exist
        os.makedirs(log_dir, exist_ok=True)
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.csv_path = os.path.join(log_dir, f"{model_name}_training_{timestamp}.csv")
        # Define column headers
        self.headers = [
            'epoch',
            'timestamp',
            'total_loss',
            'pitch_loss',
            'duration_loss',
            'clock_loss',
            'semitones_loss',
            'pitch_error_semitones',
            'duration_error_whole_notes',
            'clock_error_whole_notes',
            'semitones_error_semitones',
            'learning_rate',
            'mask_probability',
            'scheduler_status'
        ]
        # Initialize CSV file with headers
        self._initialize_csv()
        print(f"📊 Training CSV logger initialized: {self.csv_path}")

    def _initialize_csv(self):
        """Create CSV file and write headers."""
        with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(self.headers)

    def log_epoch(
            self,
            epoch: int,
            total_loss: float,
            pitch_loss: float,
            duration_loss: float,
            clock_loss: float,
            semitones_loss: float,
            errors: Dict[str, float],  # Changed from accuracies
            learning_rate: float,
            mask_probability: float,
            scheduler_status: str
    ):
        # Extract error metrics
        pitch_error = errors.get('pitch_error_semitones', 0.0)
        duration_error = errors.get('duration_error_whole_notes', 0.0)
        clock_error = errors.get('clock_error_whole_notes', 0.0)
        semitones_error = errors.get('semitones_error_semitones', 0.0)
        # Excel-friendly timestamp format: YYYY-MM-DD HH:MM:SS
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Prepare row data
        row = [
            epoch,
            timestamp,
            f"{total_loss:.6g}",
            f"{pitch_loss:.6g}",
            f"{duration_loss:.6g}",
            f"{clock_loss:.6g}",
            f"{semitones_loss:.6g}",
            f"{pitch_error:.3f}",
            f"{duration_error:.3f}",
            f"{clock_error:.3f}",
            f"{semitones_error:.3f}",
            f"{learning_rate:.2e}",
            f"{mask_probability:.3f}",
            scheduler_status.replace(',', ';')
        ]
        # Write to CSV
        with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row)

    def log_validation(
            self,
            epoch: int,
            val_metrics: Dict[str, float]
    ):
        """
        Log validation metrics (separate from training metrics).
        Args:
            epoch: Current epoch number
            val_metrics: Validation metrics dictionary
        """
        # Create validation CSV if it doesn't exist
        val_csv_path = self.csv_path.replace('_training_', '_validation_')
        val_headers = [
            'epoch',
            'timestamp',
            'val_loss',
            'val_pitch_accuracy',
            'val_duration_accuracy',
            'val_clock_accuracy',
            'val_exact_pitch_matches'
        ]
        # Initialize validation CSV if first time
        if not os.path.exists(val_csv_path):
            with open(val_csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(val_headers)
        # Log validation data
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        val_row = [
            epoch,
            timestamp,
            f"{val_metrics.get('val_loss', 0.0):.6g}",
            f"{val_metrics.get('val_pitch_accuracy', 0.0):.3f}",
            f"{val_metrics.get('val_duration_accuracy', 0.0):.3f}",
            f"{val_metrics.get('val_clock_accuracy', 0.0):.3f}",
            f"{val_metrics.get('val_exact_pitch_matches', 0.0):.3f}"
        ]
        with open(val_csv_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(val_row)

    def get_csv_path(self) -> str:
        """Return path to the training CSV file."""
        return self.csv_path
