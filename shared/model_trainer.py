"""
Module để train và save model dự đoán rủi ro tín dụng
"""
import pandas as pd
import numpy as np
import pickle
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.preprocessing import LabelEncoder

class CreditRiskModelTrainer:
    def __init__(self, data_path='german_credit_data.csv'):
        self.data_path = data_path
        self.model = None
        self.preprocessor = {}
        self.feature_names = None
        
    def load_data(self):
        """Load và xử lý dữ liệu ban đầu"""
        df = pd.read_csv(self.data_path, index_col=0)
        return df
    
    def preprocess_data(self, df):
        """Tiền xử lý dữ liệu"""
        # Tạo bản sao để không ảnh hưởng đến dữ liệu gốc
        df_processed = df.copy()
        
        # Xử lý missing values
        df_processed['Saving accounts'] = df_processed['Saving accounts'].fillna('no_inf')
        df_processed['Checking account'] = df_processed['Checking account'].fillna('no_inf')
        
        # Tạo Age categories
        interval = (18, 25, 35, 60, 120)
        cats = ['Student', 'Young', 'Adult', 'Senior']
        df_processed["Age_cat"] = pd.cut(df_processed.Age, interval, labels=cats)
        
        # One-hot encoding cho các biến categorical
        # Purpose
        df_processed = df_processed.merge(
            pd.get_dummies(df_processed.Purpose, drop_first=True, prefix='Purpose'), 
            left_index=True, right_index=True
        )
        
        # Sex
        df_processed = df_processed.merge(
            pd.get_dummies(df_processed.Sex, drop_first=True, prefix='Sex'), 
            left_index=True, right_index=True
        )
        
        # Housing
        df_processed = df_processed.merge(
            pd.get_dummies(df_processed.Housing, drop_first=True, prefix='Housing'), 
            left_index=True, right_index=True
        )
        
        # Saving accounts
        df_processed = df_processed.merge(
            pd.get_dummies(df_processed["Saving accounts"], drop_first=True, prefix='Savings'), 
            left_index=True, right_index=True
        )
        
        # Checking account
        df_processed = df_processed.merge(
            pd.get_dummies(df_processed["Checking account"], drop_first=True, prefix='Check'), 
            left_index=True, right_index=True
        )
        
        # Age categorical
        df_processed = df_processed.merge(
            pd.get_dummies(df_processed["Age_cat"], drop_first=True, prefix='Age_cat'), 
            left_index=True, right_index=True
        )
        
        # Risk
        df_processed = df_processed.merge(
            pd.get_dummies(df_processed.Risk, prefix='Risk'), 
            left_index=True, right_index=True
        )
        
        # Xóa các cột cũ
        columns_to_drop = [
            "Saving accounts", "Checking account", "Purpose", "Sex", 
            "Housing", "Age_cat", "Risk", 'Risk_good'
        ]
        for col in columns_to_drop:
            if col in df_processed.columns:
                del df_processed[col]
        
        # Log transform Credit amount
        df_processed['Credit amount'] = np.log(df_processed['Credit amount'])
        
        return df_processed
    
    def train_model(self, model_type='rf'):
        """Train model"""
        # Load và preprocess data
        df = self.load_data()
        df_processed = self.preprocess_data(df)
        
        # Tách X và y
        X = df_processed.drop('Risk_bad', axis=1).values
        y = df_processed["Risk_bad"].values
        
        # Lưu feature names
        self.feature_names = df_processed.drop('Risk_bad', axis=1).columns.tolist()
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.25, random_state=42
        )
        
        # Train model
        if model_type == 'rf':
            self.model = RandomForestClassifier(
                max_depth=None, 
                max_features=10, 
                n_estimators=100, 
                random_state=2
            )
        elif model_type == 'nb':
            self.model = GaussianNB()
        else:
            raise ValueError("Model type must be 'rf' or 'nb'")
        
        self.model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"Model trained successfully!")
        print(f"Accuracy: {accuracy:.4f}")
        print(f"\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        # Lưu X_train để dùng cho XAI
        self.X_train = X_train
        
        return self.model, X_train, X_test, y_train, y_test
    
    def save_model(self, model_path='credit_risk_model.pkl', X_train=None):
        """Save model và preprocessor"""
        if self.model is None:
            raise ValueError("Model chưa được train. Hãy gọi train_model() trước.")
        
        model_data = {
            'model': self.model,
            'feature_names': self.feature_names,
            'preprocessor': self.preprocessor
        }
        
        # Lưu X_train nếu có (cần cho XAI)
        if X_train is not None:
            model_data['X_train'] = X_train
        
        with open(model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"Model đã được lưu tại: {model_path}")
        return model_path

if __name__ == "__main__":
    trainer = CreditRiskModelTrainer()
    model, X_train, X_test, y_train, y_test = trainer.train_model(model_type='rf')
    trainer.save_model('credit_risk_model.pkl', X_train=X_train)

