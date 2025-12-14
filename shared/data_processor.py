"""
Module xử lý dữ liệu đầu vào cho prediction
"""
import pandas as pd
import numpy as np
import pickle

class DataProcessor:
    """Class để xử lý và chuẩn hóa dữ liệu đầu vào"""
    
    def __init__(self, model_path='credit_risk_model.pkl'):
        self.model_path = model_path
        self.feature_names = None
        self.load_model_info()
    
    def load_model_info(self):
        """Load thông tin về model để biết feature names"""
        try:
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
                self.feature_names = model_data.get('feature_names', None)
        except:
            pass
    
    def process_input(self, input_dict):
        """
        Xử lý input dictionary thành feature vector
        
        Parameters:
        -----------
        input_dict: dict - Dictionary chứa thông tin đầu vào
            {
                'Age': int,
                'Sex': str ('male' or 'female'),
                'Job': int (0-3),
                'Housing': str ('own', 'rent', 'free'),
                'Saving accounts': str ('little', 'moderate', 'quite rich', 'rich', 'no_inf'),
                'Checking account': str ('little', 'moderate', 'rich', 'no_inf'),
                'Credit amount': float,
                'Duration': int,
                'Purpose': str
            }
        
        Returns:
        --------
        np.array: Feature vector đã được xử lý
        """
        # Tạo DataFrame từ input
        df = pd.DataFrame([input_dict])
        
        # Xử lý missing values
        df['Saving accounts'] = df['Saving accounts'].fillna('no_inf')
        df['Checking account'] = df['Checking account'].fillna('no_inf')
        
        # Tạo Age categories
        interval = (18, 25, 35, 60, 120)
        cats = ['Student', 'Young', 'Adult', 'Senior']
        df["Age_cat"] = pd.cut(df.Age, interval, labels=cats)
        
        # One-hot encoding
        # Purpose
        purpose_dummies = pd.get_dummies(df.Purpose, drop_first=True, prefix='Purpose')
        df = df.merge(purpose_dummies, left_index=True, right_index=True)
        
        # Sex
        sex_dummies = pd.get_dummies(df.Sex, drop_first=True, prefix='Sex')
        df = df.merge(sex_dummies, left_index=True, right_index=True)
        
        # Housing
        housing_dummies = pd.get_dummies(df.Housing, drop_first=True, prefix='Housing')
        df = df.merge(housing_dummies, left_index=True, right_index=True)
        
        # Saving accounts
        savings_dummies = pd.get_dummies(df["Saving accounts"], drop_first=True, prefix='Savings')
        df = df.merge(savings_dummies, left_index=True, right_index=True)
        
        # Checking account
        check_dummies = pd.get_dummies(df["Checking account"], drop_first=True, prefix='Check')
        df = df.merge(check_dummies, left_index=True, right_index=True)
        
        # Age categorical
        age_cat_dummies = pd.get_dummies(df["Age_cat"], drop_first=True, prefix='Age_cat')
        df = df.merge(age_cat_dummies, left_index=True, right_index=True)
        
        # Xóa các cột cũ
        columns_to_drop = [
            "Saving accounts", "Checking account", "Purpose", "Sex", 
            "Housing", "Age_cat"
        ]
        for col in columns_to_drop:
            if col in df.columns:
                df = df.drop(col, axis=1)
        
        # Log transform Credit amount
        df['Credit amount'] = np.log(df['Credit amount'])
        
        # Đảm bảo có đủ các features như model mong đợi
        if self.feature_names:
            # Thêm các features thiếu với giá trị 0
            for feature in self.feature_names:
                if feature not in df.columns:
                    df[feature] = 0
            
            # Sắp xếp theo thứ tự của model
            df = df[self.feature_names]
        
        return df.values[0]
    
    def get_feature_info(self):
        """Trả về thông tin về các features"""
        return {
            'feature_names': self.feature_names,
            'num_features': len(self.feature_names) if self.feature_names else 0
        }

