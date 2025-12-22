# 🛡️ Credit Risk Prediction System (Fuzzy Logic & Machine Learning)

Hệ thống dự đoán rủi ro tín dụng kết hợp giữa **Hệ chuyên gia (Fuzzy Logic)** và **Học máy (Machine Learning)**, hỗ trợ giải thích mô hình (XAI) và tối ưu hóa phần cứng (GPU).

---

## 🏗️ Kiến trúc Hệ thống

Hệ thống là sự kết hợp Hybrid:
-   **Backend**: FastAPI (Python 3.11+) xử lý tính toán logic mờ và inference.
-   **Frontend**: React + Vite + Tailwind/Modern CSS cho giao diện người dùng mượt mà.
-   **ML Engine**: Random Forest & XGBoost (Hỗ trợ GPU CUDA).
-   **Fuzzy Engine**: Scikit-Fuzzy với cơ chế tự động trích xuất luật từ dữ liệu.
-   **XAI**: SHAP & LIME giúp giải thích "tại sao" mô hình đưa ra quyết định đó.

---

## 📁 Cấu trúc Thư mục

```text
FuzzyLogic/
├── data/                  # Dữ liệu CSV, Model (.pkl) và các báo cáo luật mờ
├── docs/                  # Tài liệu hướng dẫn và phân tích kỹ thuật chuyên sâu
├── frontend/              # Mã nguồn giao diện React (Vite)
├── shared/                # Thư viện dùng chung (Fuzzy, ML, XAI, Processors)
├── main.py                # Backend Server (FastAPI)
├── train_optimized.py     # Script tối ưu hóa mô hình tại Local (Hỗ trợ GPU)
├── Dockerfile             # Cấu hình đóng gói Docker
└── requirements.txt       # Danh sách các thư viện Python
```

---

## 🚀 Hướng dẫn Khởi động nhanh

### 1. Cài đặt Môi trường
```bash
# Tạo môi trường ảo
python -m venv venv
source venv/bin/activate  # Hoặc .\venv\Scripts\activate trên Windows

# Cài đặt thư viện
pip install -r requirements.txt
```

### 2. Tối ưu hóa Mô hình (GridSearch - Chỉ cần chạy 1 lần)
Sử dụng script riêng để tìm bộ thông số tốt nhất và cập nhật luật mờ mà không làm nặng Backend. script này hỗ trợ **Smart Hardware Selection**:
- Tự động dùng CPU Parallel cho dữ liệu nhỏ (<10k dòng).
- Tự động dùng GPU (RTX 4050/3060...) cho dữ liệu lớn.

```bash
python train_optimized.py
```

### 3. Chạy App
**Backend:**
```bash
python main.py
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

---

## 🧠 Các tính năng nổi bật

### 1. Hệ luật mờ thích ứng (Data-Driven Fuzzy)
Hệ thống không sử dụng các quy tắc "cứng" do con người viết. Thay vào đó, nó sử dụng một **Proxy Decision Tree** để học các quy tắc từ mô hình ML và dịch chúng sang ngôn ngữ tự nhiên (Ví dụ: `NẾU Tiền vay Lớn VÀ Tuổi Trẻ THÌ Rủi ro Cao`).

### 2. Giải thích mô hình chuyên sâu (XAI)
Cung cấp cái nhìn đa chiều với:
-   **SHAP**: Đóng góp của từng đặc trưng (Feature Importance).
-   **LIME**: Giải thích cụ thể cho từng khách hàng (Local Explanation).
-   **Comparison**: So sánh sự thống nhất giữa các phương pháp giải thích.

### 3. Tối ưu hóa phần cứng
Hỗ trợ card đồ họa NVIDIA thông qua thư viện XGBoost, giúp rút ngắn thời gian huấn luyện từ hàng chục phút xuống còn vài giây.

---

## 📚 Tài liệu tham khảo
-   [Phân tích kỹ thuật chuyên sâu](docs/phan_tich_ky_thuat_sau.md)
-   [Hướng dẫn sử dụng Docker](docs/README_DOCKER.md)

---
*Phát triển bởi Đội ngũ Nghiên cứu Rủi ro Tín dụng AI.*
