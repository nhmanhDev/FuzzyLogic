"""
Module Fuzzy Logic để xử lý các biến mờ trong hệ thống đánh giá rủi ro tín dụng
"""
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import warnings
warnings.filterwarnings('ignore')

class FuzzyCreditRiskSystem:
    """
    Hệ thống Fuzzy Logic để đánh giá rủi ro tín dụng dựa trên:
    - Age (Tuổi)
    - Credit Amount (Số tiền vay)
    - Duration (Thời hạn vay)
    - Job Level (Mức độ công việc)
    """
    
    def __init__(self):
        self.setup_fuzzy_variables()
        self.setup_fuzzy_rules()
        self.setup_fuzzy_control()
        
    def setup_fuzzy_variables(self):
        """Thiết lập các biến fuzzy"""
        # Age: 18-80
        self.age = ctrl.Antecedent(np.arange(18, 81, 1), 'age')
        self.age['young'] = fuzz.trimf(self.age.universe, [18, 25, 35])
        self.age['adult'] = fuzz.trimf(self.age.universe, [30, 45, 60])
        self.age['senior'] = fuzz.trimf(self.age.universe, [55, 70, 80])
        
        # Credit Amount: 0-20000 (sau khi log transform, range thực tế)
        # Giả sử sau log transform, range là 5-10
        self.credit_amount = ctrl.Antecedent(np.arange(5, 11, 0.1), 'credit_amount')
        self.credit_amount['low'] = fuzz.trimf(self.credit_amount.universe, [5, 6, 7])
        self.credit_amount['medium'] = fuzz.trimf(self.credit_amount.universe, [6.5, 7.5, 8.5])
        self.credit_amount['high'] = fuzz.trimf(self.credit_amount.universe, [8, 9, 10])
        
        # Duration: 6-72 months
        self.duration = ctrl.Antecedent(np.arange(6, 73, 1), 'duration')
        self.duration['short'] = fuzz.trimf(self.duration.universe, [6, 12, 24])
        self.duration['medium'] = fuzz.trimf(self.duration.universe, [18, 36, 48])
        self.duration['long'] = fuzz.trimf(self.duration.universe, [42, 60, 72])
        
        # Job Level: 0-3
        self.job = ctrl.Antecedent(np.arange(0, 4, 1), 'job')
        self.job['unskilled'] = fuzz.trimf(self.job.universe, [0, 0, 1])
        self.job['skilled'] = fuzz.trimf(self.job.universe, [1, 2, 3])
        self.job['highly_skilled'] = fuzz.trimf(self.job.universe, [2, 3, 3])
        
        # Output: Risk Score (0-100)
        self.risk_score = ctrl.Consequent(np.arange(0, 101, 1), 'risk_score')
        self.risk_score['low'] = fuzz.trimf(self.risk_score.universe, [0, 0, 40])
        self.risk_score['medium'] = fuzz.trimf(self.risk_score.universe, [30, 50, 70])
        self.risk_score['high'] = fuzz.trimf(self.risk_score.universe, [60, 100, 100])
        
    def setup_fuzzy_rules(self):
        """Thiết lập các luật fuzzy"""
        # Rule 1: Young + High Credit + Long Duration = High Risk
        rule1 = ctrl.Rule(
            self.age['young'] & self.credit_amount['high'] & self.duration['long'],
            self.risk_score['high']
        )
        
        # Rule 2: Senior + Low Credit + Short Duration = Low Risk
        rule2 = ctrl.Rule(
            self.age['senior'] & self.credit_amount['low'] & self.duration['short'],
            self.risk_score['low']
        )
        
        # Rule 3: Adult + Medium Credit + Medium Duration = Medium Risk
        rule3 = ctrl.Rule(
            self.age['adult'] & self.credit_amount['medium'] & self.duration['medium'],
            self.risk_score['medium']
        )
        
        # Rule 4: Young + Low Credit = Medium Risk
        rule4 = ctrl.Rule(
            self.age['young'] & self.credit_amount['low'],
            self.risk_score['medium']
        )
        
        # Rule 5: Senior + High Credit = Medium Risk
        rule5 = ctrl.Rule(
            self.age['senior'] & self.credit_amount['high'],
            self.risk_score['medium']
        )
        
        # Rule 6: High Job Level reduces risk
        rule6 = ctrl.Rule(
            self.job['highly_skilled'] & (self.credit_amount['medium'] | self.credit_amount['low']),
            self.risk_score['low']
        )
        
        # Rule 7: Unskilled + High Credit = High Risk
        rule7 = ctrl.Rule(
            self.job['unskilled'] & self.credit_amount['high'],
            self.risk_score['high']
        )
        
        # Rule 8: Long Duration increases risk
        rule8 = ctrl.Rule(
            self.duration['long'] & (self.credit_amount['medium'] | self.credit_amount['high']),
            self.risk_score['high']
        )
        
        # Rule 9: Short Duration + Low Credit = Low Risk
        rule9 = ctrl.Rule(
            self.duration['short'] & self.credit_amount['low'],
            self.risk_score['low']
        )
        
        # Rule 10: Default medium risk
        rule10 = ctrl.Rule(
            self.age['adult'] & self.credit_amount['medium'],
            self.risk_score['medium']
        )
        
        self.rules = [
            rule1, rule2, rule3, rule4, rule5,
            rule6, rule7, rule8, rule9, rule10
        ]
        
    def setup_fuzzy_control(self):
        """Thiết lập hệ thống điều khiển fuzzy"""
        self.risk_ctrl = ctrl.ControlSystem(self.rules)
        self.risk_sim = ctrl.ControlSystemSimulation(self.risk_ctrl)
        
    def calculate_fuzzy_risk(self, age, credit_amount, duration, job):
        """
        Tính toán risk score bằng fuzzy logic
        
        Parameters:
        -----------
        age: int - Tuổi của người vay
        credit_amount: float - Số tiền vay (sau log transform)
        duration: int - Thời hạn vay (tháng)
        job: int - Mức độ công việc (0-3)
        
        Returns:
        --------
        dict: Kết quả fuzzy risk với các thông tin chi tiết
        """
        # Đảm bảo giá trị trong range
        age = max(18, min(80, age))
        credit_amount = max(5, min(10, credit_amount))
        duration = max(6, min(72, duration))
        job = max(0, min(3, job))
        
        # Set input values safely (some variables might not be used in data-driven rules)
        for key, value in [('age', age), ('credit_amount', credit_amount), 
                          ('duration', duration), ('job', job)]:
            try:
                self.risk_sim.input[key] = value
            except ValueError:
                # Key not expected by the current ruleset
                pass
        
        # Compute
        try:
            self.risk_sim.compute()
            
            # Kiểm tra xem có kết quả không (phòng trường hợp không có luật nào kích hoạt)
            if 'risk_score' not in self.risk_sim.output:
                print("⚠️ No fuzzy rules activated for this input. Using default score.")
                risk_score = 50.0
            else:
                risk_score = self.risk_sim.output['risk_score']
            
            # Xác định mức độ rủi ro
            if risk_score < 40:
                risk_level = "Thấp"
                risk_category = "low"
            elif risk_score < 70:
                risk_level = "Trung bình"
                risk_category = "medium"
            else:
                risk_level = "Cao"
                risk_category = "high"
            
            # Tính membership values cho các biến đầu vào
            age_membership = {
                'young': fuzz.interp_membership(self.age.universe, self.age['young'].mf, age),
                'adult': fuzz.interp_membership(self.age.universe, self.age['adult'].mf, age),
                'senior': fuzz.interp_membership(self.age.universe, self.age['senior'].mf, age)
            }
            
            credit_membership = {
                'low': fuzz.interp_membership(self.credit_amount.universe, self.credit_amount['low'].mf, credit_amount),
                'medium': fuzz.interp_membership(self.credit_amount.universe, self.credit_amount['medium'].mf, credit_amount),
                'high': fuzz.interp_membership(self.credit_amount.universe, self.credit_amount['high'].mf, credit_amount)
            }
            
            duration_membership = {
                'short': fuzz.interp_membership(self.duration.universe, self.duration['short'].mf, duration),
                'medium': fuzz.interp_membership(self.duration.universe, self.duration['medium'].mf, duration),
                'long': fuzz.interp_membership(self.duration.universe, self.duration['long'].mf, duration)
            }
            
            return {
                'risk_score': float(risk_score),
                'risk_level': risk_level,
                'risk_category': risk_category,
                'membership_values': {
                    'age': age_membership,
                    'credit_amount': credit_membership,
                    'duration': duration_membership
                },
                'inputs': {
                    'age': age,
                    'credit_amount': credit_amount,
                    'duration': duration,
                    'job': job
                }
            }
        except Exception as e:
            import traceback
            print(f"❌ Error in fuzzy calculation: {str(e)}")
            # traceback.print_exc()
            return {
                'risk_score': 50.0,
                'risk_level': "Trung bình",
                'risk_category': "medium",
                'membership_values': {},
                'inputs': {
                    'age': age,
                    'credit_amount': credit_amount,
                    'duration': duration,
                    'job': job
                }
            }
    def update_rules_from_data(self, X, y, feature_names):
        """
        Cập nhật rules mới được trích xuất từ dữ liệu
        """
        try:
            import sys
            import os
            # Đảm bảo có thể import rule_generator
            sys.path.append(os.path.dirname(os.path.abspath(__file__)))
            from rule_generator import FuzzyRuleExtractor
            
            extractor = FuzzyRuleExtractor(max_depth=3)
            raw_rules = extractor.extract_rules(X, y, feature_names)
            new_fuzzy_rules = extractor.translate_to_fuzzy(raw_rules, self)
            
            if new_fuzzy_rules:
                print(f"✅ Extracted {len(new_fuzzy_rules)} rules from data.")
                # Cập nhật hệ thống control với rules mới
                self.rules = new_fuzzy_rules
                self.risk_ctrl = ctrl.ControlSystem(self.rules)
                self.risk_sim = ctrl.ControlSystemSimulation(self.risk_ctrl)
                
                # Tạo báo cáo luật mờ cho người dùng xem
                try:
                    from report_helper import generate_extracted_rules_report
                    report_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'extracted_rules_report.md')
                    generate_extracted_rules_report(self, report_path)
                except Exception as re:
                    print(f"⚠️ Không thể tạo báo cáo luật mờ: {re}")
                
                return True
        except Exception as e:
            print(f"❌ Error updating rules from data: {e}")
        return False

if __name__ == "__main__":
    system = FuzzyCreditRiskSystem()
    print("Fuzzy Credit Risk System initialized")
