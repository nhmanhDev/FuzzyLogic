"""
Module để train và save model dự đoán rủi ro tín dụng
"""
import pandas as pd
import numpy as np
import pickle
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report, roc_auc_score, precision_recall_curve, roc_curve
from sklearn.preprocessing import LabelEncoder

try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

class CreditRiskModelTrainer:
    def __init__(self, data_path='./data/german_credit_data.csv'):
        self.data_path = data_path
        self.model = None
        self.preprocessor = {}
        self.feature_names = None
        
    def load_data(self):
        """Load và xử lý dữ liệu ban đầu"""
        df = pd.read_csv(self.data_path, index_col=0)
        return df
    
    def check_gpu_support(self):
        """Kiểm tra xem hệ thống có hỗ trợ GPU (CUDA) cho XGBoost không"""
        if not XGBOOST_AVAILABLE:
            return False
        try:
            # Thử tạo một model nhỏ với GPU để kiểm tra thật sự
            import numpy as np
            X_test = np.random.rand(10, 2)
            y_test = np.random.randint(0, 2, 10)
            
            # Ưu tiên device='cuda' (XGBoost 2.0+)
            try:
                model = xgb.XGBClassifier(device="cuda", n_estimators=1, verbosity=0)
                model.fit(X_test, y_test)
                return "cuda"
            except:
                # Fallback cho phiên bản cũ hơn
                model = xgb.XGBClassifier(tree_method="gpu_hist", n_estimators=1, verbosity=0)
                model.fit(X_test, y_test)
                return "gpu_hist"
        except Exception as e:
            # print(f"GPU check failed: {e}") # Debug
            return False
    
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
                random_state=2,
                n_jobs=-1
            )
        elif model_type == 'xgb_gpu' and XGBOOST_AVAILABLE:
            gpu_mode = self.check_gpu_support()
            if gpu_mode:
                print(f"🚀 Using GPU ({gpu_mode}) for Training...")
                self.model = xgb.XGBRFClassifier(
                    n_estimators=100,
                    max_depth=10,
                    random_state=42,
                    device="cuda" if gpu_mode == "cuda" else None,
                    tree_method="gpu_hist" if gpu_mode == "gpu_hist" else "auto"
                )
            else:
                print("⚠️ GPU not found, falling back to CPU (XGBoost).")
                self.model = xgb.XGBRFClassifier(n_estimators=100, max_depth=10, random_state=42)
        elif model_type == 'nb':
            self.model = GaussianNB()
        else:
            raise ValueError("Model type must be 'rf', 'xgb_gpu' or 'nb'")
        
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
    
    def train_model_with_tuning(self, model_type='rf', use_grid_search=True):
        """
        Train model với hyperparameter tuning sử dụng GridSearchCV
        
        Parameters:
        -----------
        model_type: str - Loại model ('rf' hoặc 'nb')
        use_grid_search: bool - Có dùng GridSearch không
        
        Returns:
        --------
        tuple: (model, X_train, X_test, y_train, y_test, grid_search_results)
        """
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
            X, y, test_size=0.25, random_state=42, stratify=y
        )
        
        grid_search_results = None
        
        if use_grid_search and model_type == 'rf':
            print("🔍 Starting Grid Search for Random Forest...")
            print(f"   Dataset: {len(X_train)} training samples, {len(X_test)} test samples")
            
            # Define parameter grid
            param_grid = {
                'n_estimators': [100, 200, 300],
                'max_depth': [10, 20, 30, None],
                'max_features': ['sqrt', 'log2', 10],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4]
            }
            
            print(f"   Parameter combinations: {len(param_grid['n_estimators']) * len(param_grid['max_depth']) * len(param_grid['max_features']) * len(param_grid['min_samples_split']) * len(param_grid['min_samples_leaf'])}")
            
            # Base model & Smart Hardware Selection
            gpu_mode = self.check_gpu_support()
            dataset_size = len(X_train)
            
            # Ngưỡng dữ liệu để dùng GPU (Overhead của GPU cho data nhỏ rất cao)
            # Với German Credit (1000 dòng), CPU Scikit-learn sẽ nhanh hơn nhiều
            GPU_THRESHOLD = 10000 
            
            if gpu_mode and dataset_size >= GPU_THRESHOLD:
                print(f"🚀 [SMART] Dataset lớn ({dataset_size} dòng). Sử dụng GPU ({gpu_mode}) với XGBoost RF.")
                rf_base = xgb.XGBRFClassifier(
                    random_state=42,
                    device="cuda" if gpu_mode == "cuda" else None,
                    tree_method="gpu_hist" if gpu_mode == "gpu_hist" else "auto",
                    n_jobs=-1,
                    scale_pos_weight=0.43 # Tương đương class_weight='balanced' cho 300/700 ratio
                )
                param_grid = {
                    'n_estimators': [100, 200, 300],
                    'max_depth': [10, 20, 30],
                    'learning_rate': [0.1, 1.0],
                    'subsample': [0.8, 1.0],
                    'colsample_bynode': [0.8, 1.0]
                }
                actual_n_jobs = 8 
                target_hardware = "GPU (XGBoost)"
            else:
                if gpu_mode:
                    print(f"ℹ️ [SMART] Dataset ({dataset_size} dòng) < {GPU_THRESHOLD}. CPU (Scikit-learn) được chọn vì ổn định và nhanh hơn cho dữ liệu nhỏ.")
                else:
                    print("ℹ️ Dùng CPU (Scikit-learn) do không có GPU tương thích.")
                
                # Thêm class_weight='balanced' để xử lý mất cân bằng dữ liệu (700 Good / 300 Bad)
                rf_base = RandomForestClassifier(
                    random_state=42, 
                    n_jobs=-1,
                    class_weight='balanced' 
                )
                param_grid = {
                    'n_estimators': [100, 200, 300],
                    'max_depth': [10, 20, 30, None],
                    'max_features': ['sqrt', 'log2', 10],
                    'min_samples_split': [2, 5, 10],
                    'min_samples_leaf': [1, 2, 4]
                }
                actual_n_jobs = -1 
                target_hardware = "CPU (Scikit-learn)"

            # Grid Search với Cross-Validation
            grid_search = GridSearchCV(
                estimator=rf_base,
                param_grid=param_grid,
                cv=5,                    # 5-fold cross-validation
                scoring='roc_auc',       # Optimize for AUC-ROC
                n_jobs=actual_n_jobs,    # Tự động chọn dựa theo phần cứng
                verbose=3,               # Hiển thị tiến độ chi tiết
                return_train_score=True
            )
            
            # Fit
            print(f"   Training started on {target_hardware}... Vui lòng đợi trong giây lát.")
            grid_search.fit(X_train, y_train)
            
            # Best model
            self.model = grid_search.best_estimator_
            
            print(f"\n✅ Grid Search Complete!")
            print(f"\n📊 Best Hyperparameters:")
            for param, value in grid_search.best_params_.items():
                print(f"   • {param}: {value}")
            print(f"\n🎯 Best Cross-Validation AUC-ROC: {grid_search.best_score_:.4f}")
            
            # Store grid search results
            grid_search_results = {
                'best_params': grid_search.best_params_,
                'best_score': float(grid_search.best_score_),
                'cv_results': {
                    'mean_test_score': grid_search.cv_results_['mean_test_score'].tolist(),
                    'std_test_score': grid_search.cv_results_['std_test_score'].tolist(),
                    'params': [str(p) for p in grid_search.cv_results_['params']]
                }
            }
            
        else:
            # Train without tuning
            if model_type == 'rf':
                print("Training Random Forest without hyperparameter tuning...")
                self.model = RandomForestClassifier(
                    max_depth=None,
                    max_features=10,
                    n_estimators=100,
                    random_state=42,
                    n_jobs=-1
                )
            elif model_type == 'nb':
                print("Training Gaussian Naive Bayes...")
                self.model = GaussianNB()
            else:
                raise ValueError("Model type must be 'rf' or 'nb'")
            
            self.model.fit(X_train, y_train)
        
        # Comprehensive Evaluation
        print("\n📈 Model Evaluation:")
        
        # Predictions
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        # Metrics
        accuracy = accuracy_score(y_test, y_pred)
        auc_score = roc_auc_score(y_test, y_pred_proba)
        
        print(f"\n🎯 Test Set Performance:")
        print(f"   • Accuracy: {accuracy:.4f}")
        print(f"   • AUC-ROC: {auc_score:.4f}")
        
        print(f"\n📊 Classification Report:")
        print(classification_report(y_test, y_pred, target_names=['Good Risk', 'Bad Risk']))
        
        print(f"\n🔢 Confusion Matrix:")
        cm = confusion_matrix(y_test, y_pred)
        print(f"   [[TN={cm[0][0]}, FP={cm[0][1]}],")
        print(f"    [FN={cm[1][0]}, TP={cm[1][1]}]]")
        
        # Feature importance (if Random Forest)
        if hasattr(self.model, 'feature_importances_'):
            feature_importance = sorted(
                zip(self.feature_names, self.model.feature_importances_),
                key=lambda x: x[1],
                reverse=True
            )
            print(f"\n🔝 Top 10 Important Features:")
            for i, (feature, importance) in enumerate(feature_importance[:10], 1):
                print(f"   {i}. {feature}: {importance:.4f}")
        
        # Lưu X_train
        self.X_train = X_train
        
        # Store evaluation metrics
        self.evaluation_metrics = {
            'accuracy': float(accuracy),
            'auc_roc': float(auc_score),
            'confusion_matrix': cm.tolist()
        }
        
        return self.model, X_train, X_test, y_train, y_test, grid_search_results
    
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

