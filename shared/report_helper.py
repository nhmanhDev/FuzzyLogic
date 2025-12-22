import os
import json

def generate_extracted_rules_report(fuzzy_system, output_path):
    """
    Tạo báo cáo dưới dạng Markdown cho các luật mờ hiện tại của hệ thống.
    Giúp người dùng hiểu AI đã "học" được gì từ dữ liệu.
    """
    rules = fuzzy_system.rules
    
    report_lines = [
        "# 🧠 Báo cáo Hệ thống Luật Mờ (đã học từ dữ liệu)",
        "",
        "Hệ thống đã phân tích dữ liệu lịch sử tín dụng và trích xuất ra các quy tắc logic sau đây.",
        "",
        "## 📜 Danh sách các luật mờ (Fuzzy Rules)",
        ""
    ]
    
    for i, rule in enumerate(rules):
        # Làm sạch chuỗi mô tả luật
        raw_desc = str(rule)
        # Loại bỏ các thông tin kỹ thuật không cần thiết của skfuzzy
        clean_desc = raw_desc.split('\n')[0] # Chỉ lấy dòng IF...THEN...
        clean_desc = clean_desc.replace('AND', 'VÀ').replace('OR', 'HOẶC').replace('IF', 'NẾU').replace('THEN', 'THÌ')
        
        report_lines.append(f"### Luật số {i+1}")
        report_lines.append(f"> **MÔ TẢ**: {clean_desc}")
        report_lines.append("")

    report_lines.extend([
        "## 🛠️ Giải thích về quá trình học (Learning Process)",
        "1. **Proxy Modeling**: Hệ thống sử dụng một cây quyết định (Decision Tree) để làm mô hình trung gian.",
        "2. **Rule Extraction**: Mỗi nhánh từ gốc đến lá của cây đại diện cho một quy tắc logic (ví dụ: Nếu Tuổi < 30 và Tiền vay > 5000).",
        "3. **Fuzzy Translation**: Các ngưỡng số (30 tuổi) được ánh xạ sang các tập mờ tương ứng (Young, Adult) để tạo thành luật mờ.",
        "4. **Refining**: Các luật được đưa vào hệ thống suy diễn Mamdani để đưa ra kết luận cuối cùng.",
        ""
    ])
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(report_lines))
    
    print(f"✅ Báo cáo luật mờ đã được tạo tại: {output_path}")

if __name__ == "__main__":
    # Đây là helper script, sẽ được gọi từ main.py hoặc bởi agent
    print("Report helper loaded.")
