# 🧪 Phân tích Kỹ thuật Chuyên sâu (Manual & Learning)

Tài liệu này giải thích chi tiết cơ chế cốt lõi của hệ thống để anh nắm rõ bản chất "học" của máy tính.

---

## 1. Cơ chế "Học" của Random Forest (Rừng Ngẫu Nhiên)

Random Forest không phải là một mô hình đơn lẻ mà là một **Hợp xướng (Ensemble)** của nhiều Cây quyết định (Decision Trees).

### Quá trình học (Training Phase):
1.  **Lấy mẫu Bootstrap (Bagging)**: Từ 1000 hồ sơ gốc, máy tính tạo ra 100 bộ dữ liệu con bằng cách lấy mẫu ngẫu nhiên có lặp lại.
2.  **Xây dựng Cây Ngẫu nhiên**: Với mỗi bộ dữ liệu con, một cây quyết định được tạo ra. Tuy nhiên, tại mỗi nút chia (như chia theo Tuổi hay Tiền vay), máy tính chỉ được phép nhìn vào một **nhóm ngẫu nhiên các đặc trưng** (ví dụ: chỉ được chọn giữa Tuổi và Giới tính, không được nhìn tiền vay). Điều này giúp các cây khác nhau và không bị "bias" vào một đặc trưng quá mạnh.
3.  **Tối ưu hóa (GridSearch)**: Máy tính thử nghiệm hàng trăm tổ hợp tham số (ví dụ: thử rừng có 50 cây, 100 cây, 200 cây; thử cây cao 5 tầng, 10 tầng...). Nó sẽ chọn ra bộ tham số có **Accuracy** hoặc **F1-score** cao nhất trên dữ liệu kiểm thử.

### Quá trình dự đoán (Prediction Phase):
Khi có một khách hàng mới, 100 cây này sẽ cùng quan sát và đưa ra biểu quyết. Nếu 85 cây bảo "Xấu", hệ thống trả về xác suất rủi ro là **85%**.

### ⚡ Tối ưu hóa bằng GPU (XGBoost):
Hệ thống đã được tích hợp **XGBoost** - một phiên bản nâng cao của Random Forest có khả năng tận dụng phần cứng GPU (như NVIDIA RTX 4050).
-   **Smart Hardware Selection**: Máy tính tự động tính toán:
    -   Nếu dữ liệu < 10.000 dòng: Dùng **CPU Parallel** để đạt tốc độ nhanh nhất (do không tốn thời gian khởi tạo CUDA).
    -   Nếu dữ liệu > 10.000 dòng: Tự động kích hoạt **GPU (CUDA)** để xử lý hàng triệu phép tính trong tích tắc.

---

## 2. Cách trích xuất Luật Mờ từ Dữ liệu (Rule Learning)

Đây là phần "đặc sản" của hệ thống này. Chúng ta không dùng luật mờ viết tay mà để AI tự tìm ra.

### Quy trình 4 bước:
1.  **Huấn luyện Proxy Model**: Chúng ta dùng một cây quyết định đơn giản (Decision Tree) để học lại tri thức của Random Forest. Tại sao? Vì Random Forest quá phức tạp để đọc, còn 1 cây đơn lẻ thì rất dễ đọc.
2.  **Duyệt cây (Tree Traversal)**: Máy tính đi theo từng nhánh của cây từ gốc đến lá.
    - Nhánh 1: `Age <= 30` -> `Duration > 24` -> `Bad`.
    - Nhánh 2: `Age > 30` -> `Savings_little == 1` -> `Bad`.
3.  **Ánh xạ sang Tập Mờ (Fuzzy Mapping)**:
    - Máy tính nhìn vào giá trị `30` của Tuổi. Nó so sánh với các tập mờ đã định nghĩa trong `fuzzy_logic.py`.
    - Vì `30` nằm trong vùng của tập `young` (Trẻ), nó sẽ dịch `Age <= 30` thành `Age is young`.
    - Nếu giá trị là `50`, nó sẽ dịch thành `Age is adult`.
4.  **Tạo Luật Mamdani**: Cuối cùng, nó ghép các điều kiện lại: `NẾU Age is young VÀ Duration is long THÌ Risk is high`.

---

## 3. Tại sao lại cần One-Hot Encoding? (Mở rộng từ 9 lên 24 Feature)

Như anh thấy trên biểu đồ SHAP, có những cột như `Check_no_inf` hay `Purpose_education`.

- **Mục tiêu**: Máy tính chỉ làm việc được với số thực. Nó không biết "Tiết kiệm: Ít" hay "Tiết kiệm: Nhiều" là gì.
- **Giải pháp**: Chúng ta tạo ra các "công tắc" (0 hoặc 1). 
    - Nếu mục đích là `education`, thì cột `Purpose_education` = 1, các cột mục đích khác = 0.
- **Check_no_inf**: Đây là một khám phá quan trọng của AI. Nó thấy rằng những người **không cung cấp thông tin tài khoản (no info)** thường có hành vi tín dụng khác biệt so với người có tài khoản. Vì vậy, `Check_no_inf` thường xuất hiện trong nhóm 5 đặc trưng quan trọng nhất.

---

## 4. XAI (SHAP & LIME) - Bạn đường của sự minh bạch

- **SHAP**: Tính toán giá trị đóng góp của từng đặc trưng dựa trên lý thuyết trò chơi. Nó cho biết: "Nếu không có đặc trưng X, dự báo sẽ thay đổi bao nhiêu?".
- **LIME**: Giống như một "kính lúp". Nó tạo ra 5000 biến thể giả lập quanh hồ sơ của anh (thay đổi tuổi một tí, thay đổi số tiền một tí) để xem model phản ứng thế nào. Từ đó nó rút ra kết luận cục bộ cho riêng hồ sơ đó.

---
*Hy vọng tài liệu này giúp anh tự tin bảo vệ đồ án của mình!*
