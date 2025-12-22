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
    
    def _clean_feature_name(self, feature):
        """Làm sạch tên feature cho đồng nhất giữa SHAP và LIME"""
        if not feature:
            return "Unknown"
        # Xử lý các quy tắc đặc biệt của LIME (ví dụ: "Age > 30" -> "Age")
        import re
        # Tìm phần tên feature trước các toán tử >=, <=, >, <, =
        feature_match = re.split(r'[<>=!]', feature)
        clean_name = feature_match[0].strip()
        
        # Xử lý các tiền tố/hậu tố của pd.get_dummies
        clean_name = clean_name.replace('_', ' ').replace('cat', '').strip()
        return clean_name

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
            # TreeExplainer cho binary classification có thể trả về:
            # 1. List: [class_0_values, class_1_values]
            # 2. Array: (n_samples, n_features, n_classes) hoặc (n_features, n_classes)
            
            if isinstance(shap_values, list):
                # Lấy values cho class 1 (bad risk)
                shap_values = shap_values[1] if len(shap_values) > 1 else shap_values[0]
            
            # Chuyển về numpy array để xử lý shape
            shap_values = np.array(shap_values)
            
            # Debug: In shape gốc
            print(f"DEBUG SHAP: original_shape={shap_values.shape}")
            
            # Xử lý đa chiều (n_samples, n_features, n_classes) -> (n_features,)
            if shap_values.ndim == 3:
                # Lấy instance đầu tiên [0] và class 1 [1] (bad risk)
                shap_values = shap_values[0, :, 1]
            elif shap_values.ndim == 2:
                # Có thể là (n_samples, n_features) hoặc (n_features, n_classes)
                if shap_values.shape[0] == 1: # Single sample, no class dim or class dim is list
                    shap_values = shap_values[0]
                elif shap_values.shape[1] == 2: # Class dim ở cuối (n_features, n_classes)
                    shap_values = shap_values[:, 1]
                else: # Mặc định lấy row đầu
                    shap_values = shap_values[0]
            
            # Đảm bảo shap_values là 1D
            shap_values = shap_values.flatten()
            num_features = len(shap_values)
            
            # TRƯỜNG HỢP ĐẶC BIỆT: SHAP trả về values của cả 2 lớp (ví dụ 48 thay vì 24)
            if self.feature_names and num_features == 2 * len(self.feature_names):
                print(f"💡 Detected 2-class output ({num_features}). Reshaping to match {len(self.feature_names)} features.")
                # Reshape thành (2, n_features) và lấy row 1 (class 1 - Bad Risk)
                shap_values = shap_values.reshape(2, -1)[1]
                num_features = len(shap_values)

            # Cắt bớt hoặc pad nếu vẫn lệch (phòng trường hợp hiếm)
            if self.feature_names and len(self.feature_names) != num_features:
                print(f"⚠️ Warning: SHAP values length ({num_features}) != expected ({len(self.feature_names)}). Adjusting...")
                if num_features > len(self.feature_names):
                    shap_values = shap_values[:len(self.feature_names)]
                else:
                    new_vals = np.zeros(len(self.feature_names))
                    new_vals[:num_features] = shap_values
                    shap_values = new_vals
                num_features = len(shap_values)

            # Base value (expected value)
            base_value = 0
            if hasattr(self.shap_explainer, 'expected_value'):
                base_value = self.shap_explainer.expected_value
                if isinstance(base_value, (list, np.ndarray)):
                    if len(base_value) > 1:
                        base_value = base_value[1]  # Class 1
                    else:
                        base_value = base_value[0]
                base_value = float(base_value)
            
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
                    clean_name = self._clean_feature_name(feature)
                    feature_importance[clean_name] = float(shap_values[i])
            else:
                # Nếu không có feature names hoặc không khớp, dùng index
                print(f"⚠️ Warning: Feature names mismatch. Names={len(self.feature_names) if self.feature_names else 0}, Values={num_features}")
                for i in range(num_features):
                    feature_importance[f'Feature_{i+1}'] = float(shap_values[i])
            
            # Sắp xếp theo absolute value
            sorted_features = sorted(
                feature_importance.items(), 
                key=lambda x: abs(x[1]), 
                reverse=True
            )
            
            # Đảm bảo top_features có tên dễ đọc
            readable_top_features = dict(sorted_features[:15])
            
            return {
                'shap_values': shap_values.tolist() if isinstance(shap_values, np.ndarray) else shap_values,
                'base_value': base_value,
                'prediction': {
                    'good_risk': float(prediction[0]),
                    'bad_risk': float(prediction[1])
                },
                'feature_importance': dict(sorted_features),
                'top_features': readable_top_features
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
                clean_name = self._clean_feature_name(feature)
                feature_importance[clean_name] = float(importance)
            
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

