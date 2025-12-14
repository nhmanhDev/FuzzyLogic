# 🏦 Hệ thống Dự đoán Rủi ro Tín dụng

Hệ thống dự đoán rủi ro tín dụng sử dụng **Fuzzy Logic** và **Explainable AI (XAI)** với kiến trúc **Monolithic** và **React Frontend**.

## 🎯 Tính năng

- 🤖 **Machine Learning Prediction**: Random Forest Classifier
- 🎯 **Fuzzy Logic**: Xử lý các biến mờ (Age, Credit Amount, Duration, Job)
- 🔍 **XAI Explanations**: SHAP và LIME để giải thích kết quả
- 💬 **AI Chatbot**: Trợ lý AI chuyên về Fuzzy Logic và XAI (sử dụng Google Gemini)
- 📊 **Visualization**: Biểu đồ tương tác với Plotly.js
- ⚛️ **React Frontend**: Giao diện hiện đại, responsive

## 🏗️ Kiến trúc

```
┌─────────────────┐
│  React Frontend │ (Port 3000)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  FastAPI Backend│ (Port 8000)
│  (Monolithic)   │
│                 │
│  - Prediction   │
│  - Fuzzy Logic  │
│  - XAI          │
│  - Training     │
└─────────────────┘
```

## 📁 Cấu trúc Project

```
FuzzyXAIPD/
├── data/                  # Dataset và model files
│   ├── german_credit_data.csv
│   └── credit_risk_model.pkl
├── docs/                  # Tài liệu
│   ├── README.md
│   ├── README_MICROSERVICES.md
│   └── ...
├── frontend/             # React Frontend
│   ├── src/
│   ├── Dockerfile
│   └── package.json
├── notebooks/            # Jupyter notebooks
│   └── predicting-credit-risk-model-pipeline.ipynb
├── scripts/              # Scripts khởi động
│   ├── start-microservices.sh
│   ├── start-microservices.bat
│   └── start-microservices.ps1
├── services/             # Microservices
│   ├── api_gateway.py
│   ├── prediction_service.py
│   ├── fuzzy_service.py
│   ├── xai_service.py
│   ├── training_service.py
│   └── Dockerfile
├── shared/               # Shared Python modules
│   ├── data_processor.py
│   ├── fuzzy_logic.py
│   ├── xai_explainer.py
│   └── model_trainer.py
└── docker-compose.microservices.yml
```

## 🚀 Cài đặt và Chạy

### Yêu cầu

- Docker & Docker Compose
- Node.js 18+ (cho development frontend)
- Python 3.11+ (cho development backend)
- Google Gemini API Key (cho chatbot) - Lấy tại: https://aistudio.google.com/app/apikey

### Cấu hình Environment Variables

1. Tạo file `.env` từ template:
```bash
cp .env.example .env
```

2. Thêm Gemini API Key vào file `.env`:
```
GEMINI_API_KEY=your_gemini_api_key_here
```

**Lưu ý**: Chatbot sẽ không hoạt động nếu không có API key, nhưng các tính năng khác vẫn hoạt động bình thường.

### Chạy với Docker Compose (Khuyến nghị)

```bash
# Build và start
docker-compose up --build

# Chạy ở background
docker-compose up -d

# Xem logs
docker-compose logs -f

# Stop
docker-compose down
```

Sau khi chạy, truy cập:
- Frontend: http://localhost:3000
- API Gateway: http://localhost:8000

### Development Mode

#### Backend

```bash
# Install dependencies
pip install -r requirements.txt

# Run backend
python main.py
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

## 📡 API Endpoints

- `GET /` - Root endpoint
- `GET /api/health` - Health check
- `POST /api/predict` - Dự đoán kết hợp (ML + Fuzzy + XAI)
- `POST /api/train` - Train model
- `GET /api/training/status` - Trạng thái training
- `GET /api/data/stats` - Thống kê dataset
- `POST /api/chat` - Chat với AI về Fuzzy Logic và XAI (yêu cầu GEMINI_API_KEY)

## 🔧 Công nghệ

### Backend
- **FastAPI**: RESTful API framework
- **scikit-learn**: Machine Learning
- **scikit-fuzzy**: Fuzzy Logic
- **SHAP & LIME**: XAI explanations

### Frontend
- **React 18**: UI framework
- **Vite**: Build tool
- **React Router**: Routing
- **Plotly.js**: Visualizations
- **TanStack Query**: Data fetching

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Orchestration
- **Nginx**: Reverse proxy (production frontend)

## 📝 Dataset

Sử dụng **German Credit Dataset** với:
- 1000 mẫu
- 10 features
- Binary classification (Good Risk / Bad Risk)

## 📚 Tài liệu

- [HUONG_DAN_SU_DUNG.md](HUONG_DAN_SU_DUNG.md) - Hướng dẫn sử dụng (Tiếng Việt)
- [README_DOCKER.md](README_DOCKER.md) - Hướng dẫn Docker

## 🤝 Đóng góp

Mọi đóng góp đều được chào đón! Vui lòng tạo issue hoặc pull request.

## 📄 License

MIT License
