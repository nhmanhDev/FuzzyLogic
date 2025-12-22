# 🧠 Báo cáo Hệ thống Luật Mờ (đã học từ dữ liệu)

Hệ thống đã phân tích dữ liệu lịch sử tín dụng và trích xuất ra các quy tắc logic sau đây.

## 📜 Danh sách các luật mờ (Fuzzy Rules)

### Luật số 1
> **MÔ TẢ**: NẾU (age[young] VÀ age[young]) VÀ credit_amount[low] THÌ risk_score[low]

### Luật số 2
> **MÔ TẢ**: NẾU (age[young] VÀ age[young]) VÀ credit_amount[high] THÌ risk_score[low]

### Luật số 3
> **MÔ TẢ**: NẾU age[young] VÀ age[senior] THÌ risk_score[high]

### Luật số 4
> **MÔ TẢ**: NẾU age[young] VÀ age[senior] THÌ risk_score[low]

### Luật số 5
> **MÔ TẢ**: NẾU age[senior] THÌ risk_score[low]

### Luật số 6
> **MÔ TẢ**: NẾU age[senior] THÌ risk_score[low]

### Luật số 7
> **MÔ TẢ**: NẾU age[senior] THÌ risk_score[high]

### Luật số 8
> **MÔ TẢ**: NẾU credit_amount[low] HOẶC credit_amount[medium] THÌ risk_score[low]

### Luật số 9
> **MÔ TẢ**: NẾU credit_amount[high] THÌ risk_score[high]

### Luật số 10
> **MÔ TẢ**: NẾU age[young] VÀ duration[long] THÌ risk_score[high]

### Luật số 11
> **MÔ TẢ**: NẾU age[adult] HOẶC age[senior] THÌ risk_score[medium]

## 🛠️ Giải thích về quá trình học (Learning Process)
1. **Proxy Modeling**: Hệ thống sử dụng một cây quyết định (Decision Tree) để làm mô hình trung gian.
2. **Rule Extraction**: Mỗi nhánh từ gốc đến lá của cây đại diện cho một quy tắc logic (ví dụ: Nếu Tuổi < 30 và Tiền vay > 5000).
3. **Fuzzy Translation**: Các ngưỡng số (30 tuổi) được ánh xạ sang các tập mờ tương ứng (Young, Adult) để tạo thành luật mờ.
4. **Refining**: Các luật được đưa vào hệ thống suy diễn Mamdani để đưa ra kết luận cuối cùng.
