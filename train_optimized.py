"""
Standalone script to perform local GridSearch optimization.
Run this script once to train the best model and update fuzzy rules.
Usage: python train_optimized.py
"""
import os
import sys
import pickle
import pandas as pd
import numpy as np

# Add local path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'shared'))

from shared.model_trainer import CreditRiskModelTrainer
from shared.fuzzy_logic import FuzzyCreditRiskSystem

def run_local_optimization():
    print("🚀 Starting Local GridSearch Optimization...")
    
    # 1. Initialize trainer
    data_path = 'data/german_credit_data.csv'
    if not os.path.exists(data_path):
        data_path = 'german_credit_data.csv'
    
    if not os.path.exists(data_path):
        print(f"❌ Error: Dataset not found at {data_path}")
        return

    trainer = CreditRiskModelTrainer(data_path)
    
    # 2. Run GridSearch
    print("⏳ Running GridSearchCV (Smart Hardware Selection)...")
    model, X_train, X_test, y_train, y_test, grid_results = trainer.train_model_with_tuning(
        model_type='rf', 
        use_grid_search=True
    )
    
    print(f"✅ Best Params: {grid_results['best_params']}")
    print(f"✅ Best CV Score: {grid_results['best_score']:.4f}")
    
    # 3. Save optimized model
    model_data = {
        'model': model,
        'feature_names': trainer.feature_names,
        'X_train': X_train,
        'preprocessor': trainer.preprocessor,
        'grid_search_results': grid_results,
        'evaluation_metrics': getattr(trainer, 'evaluation_metrics', None)
    }
    
    model_path = 'data/credit_risk_model.pkl'
    os.makedirs('data', exist_ok=True)
    
    with open(model_path, 'wb') as f:
        pickle.dump(model_data, f)
    print(f"💾 Optimized model saved to {model_path}")
    
    # 4. Update Fuzzy Rules based on optimized logic
    print("🧠 Synchronizing Fuzzy Rules with optimized model logic...")
    fl = FuzzyCreditRiskSystem()
    
    # Load all data for y_train matching
    df = trainer.load_data()
    df_p = trainer.preprocess_data(df)
    y_full = df_p["Risk_bad"].values
    
    fl.update_rules_from_data(X_train, y_full[:len(X_train)], trainer.feature_names)
    print("✅ Fuzzy rules updated and report generated at 'data/extracted_rules_report.md'")
    
    print("\n✨ Done! You can now start the backend (python main.py) to use the optimized system.")

if __name__ == "__main__":
    run_local_optimization()
