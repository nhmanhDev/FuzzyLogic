# Hướng dẫn Chạy với Docker

## 🐳 Yêu cầu

- Docker Desktop (Windows/Mac) hoặc Docker Engine (Linux)
- Docker Compose (thường đi kèm với Docker Desktop)

## 🚀 Cách chạy

### 1. Build và chạy với Docker Compose (Khuyến nghị)

```bash
# Build và chạy container
docker-compose up --build

# Chạy ở background
docker-compose up -d --build

# Xem logs
docker-compose logs -f

# Dừng container
docker-compose down
```

Ứng dụng sẽ chạy tại: `http://localhost:8000`

### 2. Build và chạy với Docker

```bash
# Build image
docker build -t credit-risk-prediction .

# Chạy container
docker run -d -p 8000:8000 \
  -v $(pwd)/german_credit_data.csv:/app/german_credit_data.csv:ro \
  -v $(pwd)/credit_risk_model.pkl:/app/credit_risk_model.pkl \
  --name credit-risk-prediction \
  credit-risk-prediction

# Xem logs
docker logs -f credit-risk-prediction

# Dừng container
docker stop credit-risk-prediction
docker rm credit-risk-prediction
```

### 3. Train Model trong Docker

Nếu model chưa được train, bạn có thể train trong container:

```bash
# Vào container
docker exec -it credit-risk-prediction bash

# Train model
python model_trainer.py

# Hoặc train qua API
curl -X POST "http://localhost:8000/api/train?model_type=rf"
```

## 📁 Cấu trúc Docker

```
.
├── Dockerfile              # Docker image configuration
├── docker-compose.yml      # Docker Compose configuration
├── .dockerignore          # Files to ignore in Docker build
├── main.py                # FastAPI application
├── static/                # Frontend files
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
└── requirements.txt       # Python dependencies
```

## 🔧 Cấu hình

### Ports
- Mặc định: `8000`
- Thay đổi trong `docker-compose.yml` nếu cần

### Volumes
- `german_credit_data.csv`: Dataset (read-only)
- `credit_risk_model.pkl`: Model file (read-write)
- `static/`: Frontend files (read-only)

### Environment Variables
Có thể thêm vào `docker-compose.yml`:
```yaml
environment:
  - PYTHONUNBUFFERED=1
  - LOG_LEVEL=INFO
```

## 🐛 Troubleshooting

### Container không start
```bash
# Kiểm tra logs
docker-compose logs

# Rebuild từ đầu
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### Port đã được sử dụng
Thay đổi port trong `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # Thay 8000 thành 8001
```

### Model không load
Đảm bảo file `credit_risk_model.pkl` tồn tại hoặc train model trước:
```bash
docker exec -it credit-risk-prediction python model_trainer.py
```

## 📊 Health Check

API có endpoint health check:
```bash
curl http://localhost:8000/api/health
```

## 🔄 Update Application

```bash
# Pull code mới
git pull

# Rebuild và restart
docker-compose up --build -d
```

## 🧹 Cleanup

```bash
# Dừng và xóa containers
docker-compose down

# Xóa images
docker rmi credit-risk-prediction

# Xóa tất cả (cẩn thận!)
docker-compose down -v
docker system prune -a
```

