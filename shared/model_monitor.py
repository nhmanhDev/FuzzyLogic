"""
Module để monitor performance của model trong production
"""
import json
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, Optional, List
import numpy as np

class ModelPerformanceMonitor:
    """Monitor model performance over time"""
    
    def __init__(self, log_file='./data/model_performance.json'):
        """
        Initialize monitor
        
        Parameters:
        -----------
        log_file: str - Đường dẫn đến file log
        """
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(exist_ok=True, parents=True)
        
        # Load existing logs
        if self.log_file.exists():
            try:
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    self.logs = json.load(f)
            except json.JSONDecodeError:
                print("⚠️ Warning: Corrupted log file. Starting fresh.")
                self.logs = []
        else:
            self.logs = []
    
    def log_prediction(self, 
                      input_data: Dict[str, Any], 
                      prediction: Dict[str, Any],
                      prediction_id: Optional[str] = None,
                      ground_truth: Optional[int] = None) -> str:
        """
        Log một prediction
        
        Parameters:
        -----------
        input_data: dict - Input data
        prediction: dict - Prediction results
        prediction_id: str - Unique ID cho prediction
        ground_truth: int - Actual result (0 or 1) if available
        
        Returns:
        --------
        str: prediction_id
        """
        if prediction_id is None:
            prediction_id = f"pred_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        
        log_entry = {
            'prediction_id': prediction_id,
            'timestamp': datetime.now().isoformat(),
            'input': input_data,
            'prediction': prediction,
            'ground_truth': ground_truth,
            'model_version': '1.0'
        }
        
        self.logs.append(log_entry)
        
        # Save every 10 predictions to reduce I/O
        if len(self.logs) % 10 == 0:
            self._save_logs()
        
        return prediction_id
    
    def update_ground_truth(self, prediction_id: str, ground_truth: int) -> bool:
        """
        Update ground truth cho một prediction
        
        Parameters:
        -----------
        prediction_id: str - ID của prediction
        ground_truth: int - Actual result (0 or 1)
        
        Returns:
        --------
        bool: Success or not
        """
        for log in self.logs:
            if log.get('prediction_id') == prediction_id:
                log['ground_truth'] = ground_truth
                log['ground_truth_timestamp'] = datetime.now().isoformat()
                self._save_logs()
                return True
        return False
    
    def log_training(self, 
                    metrics: Dict[str, float],
                    hyperparams: Dict[str, Any],
                    model_version: str = '1.0') -> None:
        """
        Log training metrics
        
        Parameters:
        -----------
        metrics: dict - Training metrics (accuracy, auc, etc.)
        hyperparams: dict - Hyperparameters used
        model_version: str - Model version
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': 'training',
            'metrics': metrics,
            'hyperparams': hyperparams,
            'model_version': model_version
        }
        
        self.logs.append(log_entry)
        self._save_logs()
    
    def get_performance_metrics(self, window_days: int = 7) -> Optional[Dict[str, Any]]:
        """
        Tính metrics cho predictions trong time window
        
        Parameters:
        -----------
        window_days: int - Number of days to look back
        
        Returns:
        --------
        dict: Performance metrics hoặc None nếu không có data
        """
        cutoff = datetime.now() - timedelta(days=window_days)
        
        # Filter logs với ground truth trong time window
        recent_logs = [
            log for log in self.logs
            if log.get('ground_truth') is not None
            and datetime.fromisoformat(log['timestamp']) > cutoff
        ]
        
        if not recent_logs:
            return None
        
        # Calculate metrics
        y_true = [log['ground_truth'] for log in recent_logs]
        y_pred = [log['prediction']['predicted_class'] for log in recent_logs]
        y_proba = [log['prediction']['probabilities']['bad_risk'] for log in recent_logs]
        
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
        
        accuracy = accuracy_score(y_true, y_pred)
        precision = precision_score(y_true, y_pred, zero_division=0)
        recall = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        
        try:
            auc = roc_auc_score(y_true, y_proba)
        except ValueError:
            auc = None  # Not enough samples or only one class
        
        return {
            'window_days': window_days,
            'n_predictions': len(recent_logs),
            'accuracy': float(accuracy),
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1),
            'auc_roc': float(auc) if auc is not None else None,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_performance_history(self) -> pd.DataFrame:
        """
        Lấy lịch sử performance từ training logs
        
        Returns:
        --------
        pd.DataFrame: Performance history
        """
        training_logs = [
            log for log in self.logs
            if log.get('event_type') == 'training'
        ]
        
        if not training_logs:
            return pd.DataFrame()
        
        history = []
        for log in training_logs:
            entry = {
                'timestamp': log['timestamp'],
                'model_version': log.get('model_version', 'unknown')
            }
            entry.update(log.get('metrics', {}))
            history.append(entry)
        
        return pd.DataFrame(history)
    
    def get_prediction_stats(self) -> Dict[str, Any]:
        """
        Lấy thống kê tổng quan về predictions
        
        Returns:
        --------
        dict: Statistics
        """
        prediction_logs = [
            log for log in self.logs
            if 'prediction' in log
        ]
        
        if not prediction_logs:
            return {
                'total_predictions': 0,
                'predictions_with_ground_truth': 0,
                'average_confidence': None
            }
        
        total = len(prediction_logs)
        with_gt = len([log for log in prediction_logs if log.get('ground_truth') is not None])
        
        # Calculate average confidence
        confidences = [
            max(log['prediction']['probabilities'].values())
            for log in prediction_logs
        ]
        avg_confidence = np.mean(confidences) if confidences else None
        
        # Distribution of predictions
        pred_classes = [log['prediction']['predicted_class'] for log in prediction_logs]
        good_risk = pred_classes.count(0)
        bad_risk = pred_classes.count(1)
        
        return {
            'total_predictions': total,
            'predictions_with_ground_truth': with_gt,
            'average_confidence': float(avg_confidence) if avg_confidence else None,
            'prediction_distribution': {
                'good_risk': good_risk,
                'bad_risk': bad_risk
            }
        }
    
    def _save_logs(self) -> None:
        """Save logs to file"""
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(self.logs, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ Error saving logs: {e}")
    
    def export_logs(self, export_path: str) -> None:
        """
        Export logs to file
        
        Parameters:
        -----------
        export_path: str - Path to export file
        """
        with open(export_path, 'w', encoding='utf-8') as f:
            json.dump(self.logs, f, indent=2, ensure_ascii=False)
        print(f"✅ Logs exported to {export_path}")

if __name__ == "__main__":
    # Test
    monitor = ModelPerformanceMonitor('./data/model_performance_test.json')
    
    # Log a sample prediction
    pred_id = monitor.log_prediction(
        input_data={'Age': 30, 'Credit_amount': 5000},
        prediction={
            'predicted_class': 1,
            'probabilities': {'good_risk': 0.3, 'bad_risk': 0.7}
        }
    )
    
    print(f"Logged prediction: {pred_id}")
    
    # Update ground truth
    monitor.update_ground_truth(pred_id, ground_truth=1)
    print("Updated ground truth")
    
    # Get stats
    stats = monitor.get_prediction_stats()
    print(f"Stats: {stats}")
