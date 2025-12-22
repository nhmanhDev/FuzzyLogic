"""
Module trích xuất luật mờ từ dữ liệu sử dụng Decision Tree làm proxy model
"""
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, _tree
import skfuzzy as fuzz
from skfuzzy import control as ctrl

class FuzzyRuleExtractor:
    """Class để trích xuất luật mờ từ một Cây quyết định"""
    
    def __init__(self, max_depth=3):
        self.max_depth = max_depth
        self.tree_model = DecisionTreeClassifier(max_depth=max_depth, random_state=42)
        self.feature_names = None
        
    def extract_rules(self, X, y, feature_names):
        """
        Train một cây quyết định và trích xuất các quy tắc IF-THEN
        """
        self.feature_names = feature_names
        self.tree_model.fit(X, y)
        
        tree = self.tree_model.tree_
        feature_name = [
            feature_names[i] if i != _tree.TREE_UNDEFINED else "undefined!"
            for i in tree.feature
        ]
        
        rules = []
        
        def recurse(node, depth, current_rule):
            if tree.feature[node] != _tree.TREE_UNDEFINED:
                name = feature_name[node]
                threshold = tree.threshold[node]
                
                # Nhánh trái (<= threshold)
                left_rule = current_rule + [(name, "<=", threshold)]
                recurse(tree.children_left[node], depth + 1, left_rule)
                
                # Nhánh phải (> threshold)
                right_rule = current_rule + [(name, ">", threshold)]
                recurse(tree.children_right[node], depth + 1, right_rule)
            else:
                # Là lá (leaf) - xác định class
                value = tree.value[node]
                predicted_class = np.argmax(value)
                rules.append({
                    'conditions': current_rule,
                    'result': 'bad' if predicted_class == 1 else 'good',
                    'reliability': np.max(value) / np.sum(value)
                })

        recurse(0, 1, [])
        return rules

    def translate_to_fuzzy(self, extracted_rules, fuzzy_system):
        """
        Dịch các rules từ dạng số sang dạng Fuzzy (IF Age is Young...)
        """
        fuzzy_rules = []
        
        for raw_rule in extracted_rules:
            conditions = []
            
            for feat, op, val in raw_rule['conditions']:
                # Tìm antecedent tương ứng trong fuzzy system
                # Lưu ý: feat trong ML có thể là 'Age', 'Credit amount', v.v.
                # Cần mapping chính xác với tên antecedent trong fuzzy_logic.py
                
                # Mapping đơn giản (convert to lowercase to match common names)
                feat_lower = feat.lower().replace(' ', '_')
                
                # Tìm antecedent
                antecedent = None
                if 'age' in feat_lower:
                    antecedent = fuzzy_system.age
                elif 'credit' in feat_lower:
                    antecedent = fuzzy_system.credit_amount
                elif 'duration' in feat_lower:
                    antecedent = fuzzy_system.duration
                elif 'job' in feat_lower:
                    antecedent = fuzzy_system.job
                
                if antecedent:
                    # Tìm nhãn mờ (label) phù hợp nhất với giá trị val
                    best_label = self._find_best_fuzzy_label(antecedent, val, op)
                    if best_label:
                        conditions.append(antecedent[best_label])
            
            if conditions:
                # Tạo rule mờ
                rule_expr = conditions[0]
                for cond in conditions[1:]:
                    rule_expr = rule_expr & cond
                
                # Consequent
                consequent = fuzzy_system.risk_score['high'] if raw_rule['result'] == 'bad' else fuzzy_system.risk_score['low']
                
                # Tạo ctrl.Rule
                new_rule = ctrl.Rule(rule_expr, consequent)
                fuzzy_rules.append(new_rule)
        
        # BỐ TRÍ LUẬT PHỦ (COVERAGE) - Để tránh lỗi 50/100 (không có luật nào kích hoạt)
        # Thêm các luật "nền" để bao phủ toàn bộ không gian biến đầu vào
        fuzzy_rules.append(ctrl.Rule(fuzzy_system.credit_amount['low'] | fuzzy_system.credit_amount['medium'], fuzzy_system.risk_score['low']))
        fuzzy_rules.append(ctrl.Rule(fuzzy_system.credit_amount['high'], fuzzy_system.risk_score['high']))
        fuzzy_rules.append(ctrl.Rule(fuzzy_system.age['young'] & fuzzy_system.duration['long'], fuzzy_system.risk_score['high']))
        fuzzy_rules.append(ctrl.Rule(fuzzy_system.age['adult'] | fuzzy_system.age['senior'], fuzzy_system.risk_score['medium']))
        
        # In thông tin để debug
        print(f"✅ Total rules for Fuzzy System: {len(fuzzy_rules)} (extracted + fallback)")
        return fuzzy_rules

    def _find_best_fuzzy_label(self, antecedent, threshold, operator):
        """
        Tìm nhãn mờ (ví dụ 'young') dựa trên ngưỡng threshold của cây quyết định.
        Cải tiến: Chọn nhãn đại diện nhất cho vùng dữ liệu của operator.
        """
        labels = list(antecedent.terms.keys())
        
        # Tính toán membership trọng tâm của từng nhãn
        # Một cách đơn giản: chọn nhãn nào có đỉnh (peak) nằm trong vùng [min, threshold] hoặc [threshold, max]
        
        label_peaks = {}
        for label in labels:
            # Lấy giá trị peak (x tại đó membership = 1.0)
            mf_array = antecedent[label].mf
            peak_idx = np.argmax(mf_array)
            peak_val = antecedent.universe[peak_idx]
            label_peaks[label] = peak_val
            
        if operator == "<=":
            # Chọn nhãn có peak nhỏ nhất hoặc phù hợp nhất với vùng dưới threshold
            # Sắp xếp các nhãn theo peak và lấy cái phù hợp nhất
            sorted_labels = sorted(label_peaks.keys(), key=lambda x: label_peaks[x])
            for label in sorted_labels:
                if label_peaks[label] <= threshold:
                    return label
            return sorted_labels[0] # Fallback to first label
        else:
            # Operator là ">"
            sorted_labels = sorted(label_peaks.keys(), key=lambda x: label_peaks[x], reverse=True)
            for label in sorted_labels:
                if label_peaks[label] >= threshold:
                    return label
            return sorted_labels[0] # Fallback to last label

if __name__ == "__main__":
    # Test block
    print("Rule Generator Module Ready")
