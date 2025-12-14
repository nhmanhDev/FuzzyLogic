"""
Module XAI (Explainable AI) để giải thích kết quả của model
Sử dụng SHAP và LIME để giải thích predictions
"""
import numpy as np
import pandas as pd
import pickle
import warnings
warnings.filterwarnings('ignore')

try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False
    print("Warning: SHAP không được cài đặt. Một số tính năng sẽ bị hạn chế.")

try:
    from lime import lime_tabular
    LIME_AVAILABLE = True
except ImportError:
    LIME_AVAILABLE = False
    print("Warning: LIME không được cài đặt. Một số tính năng sẽ bị hạn chế.")

class XAIExplainer:
    """
    Class để giải thích kết quả model sử dụng SHAP và LIME
    """
    
    def __init__(self, model_path='credit_risk_model.pkl', X_train=None):
        """
        Khởi tạo explainer
        
        Parameters:
        -----------
        model_path: str - Đường dẫn đến file model đã lưu
        X_train: np.array - Training data để train explainer
        """
        self.model_path = model_path
        self.model = None
        self.feature_names = None
        self.shap_explainer = None
        self.lime_explainer = None
        self.X_train = X_train
        
        self.load_model()
        if X_train is not None:
            self.setup_explainers(X_train)
    
    def load_model(self):
        """Load model từ file"""
        try:
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
                self.model = model_data['model']
                self.feature_names = model_data.get('feature_names', None)
            print(f"Model loaded successfully from {self.model_path}")
        except FileNotFoundError:
            print(f"Model file not found: {self.model_path}")
            raise
        except Exception as e:
            print(f"Error loading model: {e}")
            raise
    
    def setup_explainers(self, X_train):
        """Thiết lập SHAP và LIME explainers"""
        self.X_train = X_train
        
        # Setup SHAP explainer
        if SHAP_AVAILABLE:
            try:
                # Sử dụng TreeExplainer cho Random Forest
                if hasattr(self.model, 'estimators_'):
                    self.shap_explainer = shap.TreeExplainer(self.model)
                else:
                    # Sử dụng KernelExplainer cho các model khác
                    self.shap_explainer = shap.KernelExplainer(
                        self.model.predict_proba, 
                        X_train[:100]  # Sample để tăng tốc
                    )
                print("SHAP explainer initialized successfully")
            except Exception as e:
                print(f"Error initializing SHAP explainer: {e}")
                self.shap_explainer = None
        
        # Setup LIME explainer
        if LIME_AVAILABLE:
            try:
                feature_names = self.feature_names if self.feature_names else [
                    f'Feature_{i}' for i in range(X_train.shape[1])
                ]
                
                self.lime_explainer = lime_tabular.LimeTabularExplainer(
                    X_train,
                    feature_names=feature_names,
                    class_names=['Good Risk', 'Bad Risk'],
                    mode='classification'
                )
                print("LIME explainer initialized successfully")
            except Exception as e:
                print(f"Error initializing LIME explainer: {e}")
                self.lime_explainer = None
    
    def explain_with_shap(self, X_instance, plot_type='bar'):
        """
        Giải thích prediction sử dụng SHAP
        
        Parameters:
        -----------
        X_instance: np.array - Instance cần giải thích (shape: (1, n_features) hoặc (n_features,))
        plot_type: str - Loại plot ('bar', 'waterfall', 'force')
        
        Returns:
        --------
        dict: SHAP values và explanation
        """
        if not SHAP_AVAILABLE or self.shap_explainer is None:
            return {
                'error': 'SHAP không khả dụng',
                'shap_values': None,
                'base_value': None,
                'prediction': None
            }
        
        try:
            # Đảm bảo X_instance là 2D array
            if X_instance.ndim == 1:
                X_instance = X_instance.reshape(1, -1)
            
            # Tính SHAP values
            shap_values = self.shap_explainer.shap_values(X_instance)
            
            # Xử lý kết quả SHAP
            # TreeExplainer cho binary classification trả về list [class_0, class_1]
            if isinstance(shap_values, list):
                # Binary classification - lấy values cho class 1 (bad risk)
                shap_values = shap_values[1] if len(shap_values) > 1 else shap_values[0]
            
            # Đảm bảo shap_values là numpy array
            if not isinstance(shap_values, np.ndarray):
                shap_values = np.array(shap_values)
            
            # Xử lý shape của shap_values
            # Shape có thể là: (n_samples, n_features) hoặc (n_features,)
            if shap_values.ndim == 2:
                # Nếu là 2D, lấy row đầu tiên (cho single instance)
                shap_values = shap_values[0]
            elif shap_values.ndim > 2:
                # Nếu là 3D hoặc cao hơn, flatten về 1D
                shap_values = shap_values.flatten()
            
            # Đảm bảo shap_values là 1D array với n_features elements
            if shap_values.ndim != 1:
                shap_values = shap_values.flatten()
            
            # Base value (expected value)
            base_value = None
            if hasattr(self.shap_explainer, 'expected_value'):
                base_value = self.shap_explainer.expected_value
                if isinstance(base_value, np.ndarray):
                    if len(base_value) > 1:
                        base_value = base_value[1]  # Class 1
                    else:
                        base_value = base_value[0]
                base_value = float(base_value) if base_value is not None else None
            
            # Prediction
            prediction = self.model.predict_proba(X_instance)[0]
            
            # Tạo feature importance dictionary
            feature_importance = {}
            num_features = len(shap_values)
            
            # Debug: Print shape info
            print(f"DEBUG SHAP: shape={shap_values.shape}, num_features={num_features}")
            if self.feature_names:
                print(f"DEBUG SHAP: feature_names count={len(self.feature_names)}")
            
            # Match features với feature names
            if self.feature_names and len(self.feature_names) == num_features:
                for i, feature in enumerate(self.feature_names):
                    if i < num_features:
                        feature_importance[feature] = float(shap_values[i])
            else:
                # Nếu không có feature names hoặc không khớp, dùng index
                for i in range(num_features):
                    feature_importance[f'Feature_{i}'] = float(shap_values[i])
            
            # Sắp xếp theo absolute value
            sorted_features = sorted(
                feature_importance.items(), 
                key=lambda x: abs(x[1]), 
                reverse=True
            )
            
            return {
                'shap_values': shap_values.tolist() if isinstance(shap_values, np.ndarray) else shap_values,
                'base_value': base_value,
                'prediction': {
                    'good_risk': float(prediction[0]),
                    'bad_risk': float(prediction[1])
                },
                'feature_importance': dict(sorted_features),
                'top_features': dict(sorted_features[:15])  # Top 15 features
            }
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"SHAP Error Details: {error_details}")
            return {
                'error': f'Error in SHAP explanation: {str(e)}',
                'shap_values': None,
                'base_value': None,
                'prediction': None
            }
    
    def explain_with_lime(self, X_instance, num_features=10):
        """
        Giải thích prediction sử dụng LIME
        
        Parameters:
        -----------
        X_instance: np.array - Instance cần giải thích
        num_features: int - Số features quan trọng nhất cần hiển thị
        
        Returns:
        --------
        dict: LIME explanation
        """
        if not LIME_AVAILABLE or self.lime_explainer is None:
            return {
                'error': 'LIME không khả dụng',
                'explanation': None
            }
        
        try:
            # Đảm bảo X_instance là 1D array
            if X_instance.ndim == 2:
                X_instance = X_instance[0]
            
            # Tạo explanation
            explanation = self.lime_explainer.explain_instance(
                X_instance,
                self.model.predict_proba,
                num_features=num_features
            )
            
            # Lấy feature importance
            feature_importance = {}
            for feature, importance in explanation.as_list():
                feature_importance[feature] = float(importance)
            
            # Prediction
            prediction = self.model.predict_proba(X_instance.reshape(1, -1))[0]
            
            return {
                'explanation': explanation.as_list(),
                'feature_importance': feature_importance,
                'prediction': {
                    'good_risk': float(prediction[0]),
                    'bad_risk': float(prediction[1])
                },
                'top_features': dict(list(feature_importance.items())[:num_features])
            }
        except Exception as e:
            return {
                'error': f'Error in LIME explanation: {str(e)}',
                'explanation': None
            }
    
    def explain_instance(self, X_instance, methods=['shap', 'lime']):
        """
        Giải thích một instance sử dụng nhiều phương pháp
        
        Parameters:
        -----------
        X_instance: np.array - Instance cần giải thích
        methods: list - Danh sách phương pháp ('shap', 'lime')
        
        Returns:
        --------
        dict: Tổng hợp các explanations
        """
        explanations = {}
        
        if 'shap' in methods:
            explanations['shap'] = self.explain_with_shap(X_instance)
        
        if 'lime' in methods:
            explanations['lime'] = self.explain_with_lime(X_instance)
        
        # Prediction từ model
        if X_instance.ndim == 1:
            X_instance = X_instance.reshape(1, -1)
        
        prediction = self.model.predict(X_instance)[0]
        prediction_proba = self.model.predict_proba(X_instance)[0]
        
        explanations['model_prediction'] = {
            'predicted_class': int(prediction),
            'predicted_label': 'Bad Risk' if prediction == 1 else 'Good Risk',
            'probabilities': {
                'good_risk': float(prediction_proba[0]),
                'bad_risk': float(prediction_proba[1])
            }
        }
        
        return explanations

