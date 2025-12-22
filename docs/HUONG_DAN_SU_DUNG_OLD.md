# Hướng dẫn Sử dụng Hệ thống Dự đoán Rủi ro Tín dụng

## 📋 Tổng quan

Hệ thống này kết hợp **Machine Learning**, **Fuzzy Logic** và **XAI (Explainable AI)** để dự đoán và giải thích rủi ro tín dụng.

## 🚀 Cài đặt

### Bước 1: Cài đặt Python
Đảm bảo bạn đã cài đặt Python 3.8 trở lên.

### Bước 2: Cài đặt thư viện
Mở terminal/command prompt và chạy:
```bash
pip install -r requirements.txt
```

### Bước 3: Train Model
Chạy lệnh sau để train model:
```bash
python model_trainer.py
```

Hoặc sử dụng giao diện web (xem bên dưới).

## 🖥️ Chạy Ứng dụng

Chạy lệnh sau để khởi động ứng dụng:
```bash
streamlit run app.py
```

Trình duyệt sẽ tự động mở tại địa chỉ `http://localhost:8501`

## 📖 Hướng dẫn Sử dụng

### 1. Trang Dự đoán (📊 Dự đoán)

#### Cách sử dụng:
1. Chọn tab **"📊 Dự đoán"** từ sidebar
2. Điền thông tin khách hàng:
   - **Tuổi (Age)**: 18-80
   - **Giới tính (Sex)**: Nam hoặc Nữ
   - **Mức độ công việc (Job)**: 
     - 0: Unskilled and non-resident
     - 1: Unskilled and resident
     - 2: Skilled
     - 3: Highly skilled
   - **Nhà ở (Housing)**: own, rent, hoặc free
   - **Tài khoản tiết kiệm**: no_inf, little, moderate, quite rich, rich
   - **Tài khoản thanh toán**: no_inf, little, moderate, rich
   - **Số tiền vay**: 250-20000 DM
   - **Thời hạn vay**: 6-72 tháng
   - **Mục đích vay**: car, furniture/equipment, radio/TV, etc.
3. Nhấn nút **"🔮 Dự đoán"**

#### Kết quả hiển thị:
- **ML Model Prediction**: Kết quả từ Machine Learning model
- **Fuzzy Logic Score**: Điểm số từ hệ thống Fuzzy Logic (0-100)
- **Kết quả Tổng hợp**: Kết hợp cả hai phương pháp

#### Giải thích XAI:
- **SHAP Explanation**: Giải thích đóng góp của từng feature
- **LIME Explanation**: Giải thích local cho prediction này
- **So sánh**: So sánh kết quả giữa SHAP và LIME

#### Chi tiết Fuzzy Logic:
- **Membership Values**: Giá trị membership của các biến đầu vào
- **Input Values**: Các giá trị đã nhập

### 2. Trang Train Model (🤖 Train Model)

#### Cách sử dụng:
1. Chọn tab **"🤖 Train Model"** từ sidebar
2. Chọn loại model:
   - **rf**: Random Forest (khuyến nghị)
   - **nb**: Gaussian Naive Bayes
3. Kiểm tra đường dẫn file CSV (mặc định: `german_credit_data.csv`)
4. Nhấn nút **"🚀 Train Model"**

#### Lưu ý:
- Quá trình train có thể mất vài phút
- Model sẽ được lưu vào `credit_risk_model.pkl`
- Sau khi train xong, cần refresh trang để load model mới

### 3. Trang Phân tích Dữ liệu (📈 Phân tích dữ liệu)

#### Hiển thị:
- Tổng quan dataset (số mẫu, số features, phân bố Risk)
- Bảng dữ liệu mẫu
- Biểu đồ phân bố Risk
- Biểu đồ phân bố theo Age
- Biểu đồ phân bố Credit Amount

### 4. Trang Giới thiệu (ℹ️ Giới thiệu)

Xem thông tin về hệ thống, công nghệ sử dụng và cách hoạt động.

## 🎯 Fuzzy Logic

### Các biến Fuzzy:

1. **Age (Tuổi)**:
   - Young: 18-35
   - Adult: 30-60
   - Senior: 55-80

2. **Credit Amount (Số tiền vay)**:
   - Low: 5-7 (sau log transform)
   - Medium: 6.5-8.5
   - High: 8-10

3. **Duration (Thời hạn)**:
   - Short: 6-24 tháng
   - Medium: 18-48 tháng
   - Long: 42-72 tháng

4. **Job Level (Mức độ công việc)**:
   - Unskilled: 0-1
   - Skilled: 1-3
   - Highly Skilled: 2-3

### Output:
- **Risk Score**: 0-100
  - 0-40: Rủi ro Thấp
  - 40-70: Rủi ro Trung bình
  - 70-100: Rủi ro Cao

## 🔍 XAI (Explainable AI)

### SHAP (SHapley Additive exPlanations):
- Giải thích đóng góp của từng feature đến prediction
- Giá trị dương: tăng rủi ro
- Giá trị âm: giảm rủi ro
- Càng lớn (tuyệt đối) = càng quan trọng

### LIME (Local Interpretable Model-agnostic Explanations):
- Giải thích local cho từng instance cụ thể
- Dễ hiểu và trực quan
- Hiển thị top features quan trọng nhất

## ⚠️ Lưu ý

1. **Model chưa train**: Nếu chưa train model, bạn sẽ thấy cảnh báo. Hãy train model trước.

2. **XAI không khả dụng**: Nếu XAI explainer chưa sẵn sàng, một số tính năng giải thích có thể bị hạn chế. Điều này xảy ra khi:
   - Model chưa có X_train
   - SHAP/LIME chưa được cài đặt đúng

3. **Dữ liệu đầu vào**: Đảm bảo nhập đúng định dạng:
   - Số: phải là số nguyên hoặc số thực
   - Text: phải khớp với các giá trị trong dropdown

4. **Performance**: 
   - Lần đầu load model có thể mất vài giây
   - Tính toán XAI có thể mất 10-30 giây tùy vào dữ liệu

## 🐛 Xử lý Lỗi

### Lỗi "Model chưa được train":
- Giải pháp: Train model từ tab "🤖 Train Model"

### Lỗi "File not found":
- Giải pháp: Đảm bảo file `german_credit_data.csv` và `credit_risk_model.pkl` ở cùng thư mục với `app.py`

### Lỗi "SHAP/LIME không khả dụng":
- Giải pháp: Cài đặt lại:
  ```bash
  pip install shap lime
  ```

### Lỗi khi train model:
- Kiểm tra file CSV có đúng định dạng không
- Kiểm tra đường dẫn file có đúng không
- Xem log lỗi chi tiết trong terminal

## 📞 Hỗ trợ

Nếu gặp vấn đề, vui lòng:
1. Kiểm tra lại các bước cài đặt
2. Xem log lỗi trong terminal
3. Đảm bảo đã cài đặt đầy đủ dependencies

## 📚 Tài liệu Tham khảo

- [Streamlit Documentation](https://docs.streamlit.io/)
- [SHAP Documentation](https://shap.readthedocs.io/)
- [LIME Documentation](https://github.com/marcotcr/lime)
- [scikit-fuzzy Documentation](https://pythonhosted.org/scikit-fuzzy/)

