"""
Monolithic FastAPI Application
Gộp tất cả services vào một ứng dụng duy nhất
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from contextlib import asynccontextmanager
import httpx
import pickle
import numpy as np
import os
import sys
import pandas as pd

# Load environment variables for Gemini API
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Configure Gemini API
GEMINI_AVAILABLE = False
genai = None
try:
    import google.generativeai as genai  # type: ignore
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    if GEMINI_API_KEY:
        genai.configure(api_key=GEMINI_API_KEY)
        GEMINI_AVAILABLE = True
        print("✅ Gemini API configured successfully")
    else:
        print("⚠️ Warning: GEMINI_API_KEY not found. Chatbot will be disabled.")
except ImportError:
    print("⚠️ Warning: google-generativeai not installed. Chatbot will be disabled.")
except Exception as e:
    print(f"⚠️ Warning: Error configuring Gemini API: {e}")

# Add shared modules to path
parent_dir = os.path.dirname(os.path.abspath(__file__))
shared_dir = os.path.join(parent_dir, 'shared')
if shared_dir not in sys.path:
    sys.path.insert(0, shared_dir)

from data_processor import DataProcessor  # type: ignore[import]
from fuzzy_logic import FuzzyCreditRiskSystem  # type: ignore[import]
from xai_explainer import XAIExplainer  # type: ignore[import]
from model_trainer import CreditRiskModelTrainer  # type: ignore[import]

# Global variables
model = None
data_processor = None
fuzzy_system = None
xai_explainer = None

# Training status
training_status = {
    "is_training": False,
    "last_training": None,
    "error": None
}

# Pydantic models
class CreditRiskInput(BaseModel):
    Age: int
    Sex: str
    Job: int
    Housing: str
    Saving_accounts: str
    Checking_account: str
    Credit_amount: float
    Duration: int
    Purpose: str

class TrainingRequest(BaseModel):
    model_type: str = "rf"
    data_path: Optional[str] = None

class ChatMessage(BaseModel):
    message: str
    conversation_history: Optional[List[Dict[str, str]]] = []

class ChatResponse(BaseModel):
    response: str
    error: Optional[str] = None

def load_model():
    """Load model khi app start"""
    global model, data_processor, fuzzy_system, xai_explainer
    
    # Load ML model
    model_path = os.getenv('MODEL_PATH', None)
    if model_path is None:
        data_dir = os.path.join(parent_dir, 'data')
        model_path = os.path.join(data_dir, 'credit_risk_model.pkl')
        if not os.path.exists(model_path):
            model_path = os.path.join(parent_dir, 'credit_risk_model.pkl')
    
    if os.path.exists(model_path):
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
            model = model_data['model']
        
        data_processor = DataProcessor(model_path)
        print("✅ Model loaded successfully")
        
        # Load XAI explainer if X_train available
        X_train = model_data.get('X_train', None)
        if X_train is not None and len(X_train) > 0:
            try:
                xai_explainer = XAIExplainer(model_path, X_train)
                print("✅ XAI Explainer initialized")
            except Exception as e:
                print(f"⚠️ XAI Explainer error: {e}")
    else:
        print(f"⚠️ Model not found at {model_path}")
    
    # Initialize Fuzzy Logic system
    fuzzy_system = FuzzyCreditRiskSystem()
    print("✅ Fuzzy Logic System initialized")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    load_model()
    yield
    # Shutdown (if needed)
    pass

app = FastAPI(
    title="Credit Risk Prediction System",
    description="Monolithic Application - Fuzzy Logic & XAI",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def train_model_task(model_type: str, data_path: Optional[str] = None):
    """Background task để train model"""
    global training_status, model, data_processor, xai_explainer
    
    try:
        training_status["is_training"] = True
        training_status["error"] = None
        
        # Use data directory if path not provided
        if data_path is None:
            data_dir = os.path.join(parent_dir, 'data')
            data_path = os.path.join(data_dir, 'german_credit_data.csv')
            if not os.path.exists(data_path):
                data_path = os.path.join(parent_dir, 'german_credit_data.csv')
        
        assert data_path is not None, "Data path must be provided"
        trainer = CreditRiskModelTrainer(data_path)
        model, X_train, X_test, y_train, y_test = trainer.train_model(model_type=model_type)
        
        # Save model with X_train
        model_data = {
            'model': model,
            'feature_names': trainer.feature_names,
            'X_train': X_train,
            'preprocessor': trainer.preprocessor
        }
        
        # Save to data directory
        model_path = os.getenv('MODEL_PATH', None)
        if model_path is None:
            data_dir = os.path.join(parent_dir, 'data')
            os.makedirs(data_dir, exist_ok=True)
            model_path = os.path.join(data_dir, 'credit_risk_model.pkl')
        
        with open(model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        # Reload model and explainer
        data_processor = DataProcessor(model_path)
        if X_train is not None and len(X_train) > 0:
            try:
                xai_explainer = XAIExplainer(model_path, X_train)
            except Exception as e:
                print(f"⚠️ XAI Explainer error: {e}")
        
        training_status["is_training"] = False
        training_status["last_training"] = model_type
        
    except Exception as e:
        training_status["is_training"] = False
        training_status["error"] = str(e)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Credit Risk Prediction System - Monolithic",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/api/health")
async def health_check():
    """Health check"""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "fuzzy_system_loaded": fuzzy_system is not None,
        "xai_explainer_loaded": xai_explainer is not None
    }

@app.post("/api/predict")
async def predict_combined(input_data: CreditRiskInput):
    """Dự đoán kết hợp (ML + Fuzzy + XAI)"""
    try:
        # 1. ML Prediction
        if model is None or data_processor is None:
            raise HTTPException(
                status_code=503,
                detail="Model chưa được load. Vui lòng train model trước."
            )
        
        input_dict = {
            'Age': input_data.Age,
            'Sex': input_data.Sex,
            'Job': input_data.Job,
            'Housing': input_data.Housing,
            'Saving accounts': input_data.Saving_accounts,
            'Checking account': input_data.Checking_account,
            'Credit amount': input_data.Credit_amount,
            'Duration': input_data.Duration,
            'Purpose': input_data.Purpose
        }
        
        feature_vector = data_processor.process_input(input_dict)
        prediction = model.predict(feature_vector.reshape(1, -1))[0]
        prediction_proba = model.predict_proba(feature_vector.reshape(1, -1))[0]
        
        ml_prediction = {
            'predicted_class': int(prediction),
            'predicted_label': 'Bad Risk' if prediction == 1 else 'Good Risk',
            'probabilities': {
                'good_risk': float(prediction_proba[0]),
                'bad_risk': float(prediction_proba[1])
            },
            'feature_vector': feature_vector.tolist()
        }
        
        # 2. Fuzzy Logic
        if fuzzy_system is None:
            raise HTTPException(
                status_code=503,
                detail="Fuzzy system chưa được khởi tạo"
            )
        
        credit_amount_log = np.log(input_data.Credit_amount)
        fuzzy_result = fuzzy_system.calculate_fuzzy_risk(
            input_data.Age,
            credit_amount_log,
            input_data.Duration,
            input_data.Job
        )
        
        # 3. XAI Explanations (optional)
        explanations = None
        if xai_explainer is not None:
            try:
                explanations = xai_explainer.explain_instance(
                    feature_vector,
                    methods=["shap", "lime"]
                )
            except Exception as e:
                print(f"XAI explanation error (non-critical): {e}")
        
        # 4. Calculate combined score
        ml_proba = ml_prediction["probabilities"]["bad_risk"]
        fuzzy_score = fuzzy_result["risk_score"]
        combined_score = (ml_proba * 100 + fuzzy_score) / 2
        
        if combined_score > 60:
            combined_risk = "Cao"
        elif combined_score > 40:
            combined_risk = "Trung bình"
        else:
            combined_risk = "Thấp"
        
        return {
            "ml_prediction": ml_prediction,
            "fuzzy_result": fuzzy_result,
            "explanations": explanations,
            "combined_score": float(combined_score),
            "combined_risk": combined_risk,
            "success": True
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error in prediction: {str(e)}"
        )

@app.post("/api/train")
async def train_model(request: TrainingRequest, background_tasks: BackgroundTasks):
    """Train model"""
    if training_status["is_training"]:
        raise HTTPException(
            status_code=409,
            detail="Model đang được train. Vui lòng đợi."
        )
    
    # Start training in background
    background_tasks.add_task(
        train_model_task,
        request.model_type,
        request.data_path
    )
    
    return {
        "success": True,
        "message": "Training started in background",
        "model_type": request.model_type
    }

@app.get("/api/training/status")
async def get_training_status():
    """Get training status"""
    return training_status

@app.get("/api/data/stats")
async def get_data_stats():
    """Get dataset statistics"""
    try:
        # Try data directory first
        data_path = os.path.join(parent_dir, 'data', 'german_credit_data.csv')
        if not os.path.exists(data_path):
            data_path = os.path.join(parent_dir, 'german_credit_data.csv')
        
        df = pd.read_csv(data_path, index_col=0)
        return {
            "total_samples": len(df),
            "total_features": len(df.columns) - 1,
            "good_risk": int(len(df[df['Risk'] == 'good'])),
            "bad_risk": int(len(df[df['Risk'] == 'bad'])),
            "risk_distribution": {
                "good": int(len(df[df['Risk'] == 'good'])),
                "bad": int(len(df[df['Risk'] == 'bad']))
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error loading data: {str(e)}"
        )

# Chatbot System Prompt
CHATBOT_SYSTEM_PROMPT = """Bạn là một trợ lý AI chuyên gia về Fuzzy Logic và Explainable AI (XAI) trong hệ thống dự đoán rủi ro tín dụng.

KIẾN THỨC CHUYÊN SÂU:

1. FUZZY LOGIC:
- Fuzzy Logic là một phương pháp xử lý thông tin không chắc chắn và mơ hồ
- Sử dụng các hàm thành viên (membership functions) để mô tả mức độ thuộc về của một giá trị vào một tập mờ
- Trong hệ thống này, chúng ta xử lý các biến mờ như: Tuổi (Age), Số tiền vay (Credit Amount), Thời hạn vay (Duration), Mức độ công việc (Job)
- Hệ thống sử dụng Mamdani hoặc Sugeno inference để tính toán risk score
- Risk score được tính từ 0-100, với các mức: Thấp (0-40), Trung bình (40-70), Cao (70-100)

2. EXPLAINABLE AI (XAI):
- SHAP (SHapley Additive exPlanations): Giải thích đóng góp của từng feature vào prediction
- LIME (Local Interpretable Model-agnostic Explanations): Giải thích local cho từng prediction cụ thể
- Feature Importance: Xác định features nào quan trọng nhất trong quyết định
- Rule-based explanations: Giải thích dựa trên các fuzzy rules được kích hoạt

3. HỆ THỐNG HIỆN TẠI:
- Sử dụng Random Forest và Gaussian Naive Bayes cho ML prediction
- Kết hợp ML prediction với Fuzzy Logic score để tạo Combined Risk Score
- Cung cấp explanations qua SHAP, LIME và fuzzy rules
- Dataset: German Credit Dataset với 1000 mẫu và 10 features

NHIỆM VỤ:
- Trả lời các câu hỏi về Fuzzy Logic, XAI, và cách hệ thống hoạt động
- Giải thích các khái niệm một cách dễ hiểu, có ví dụ cụ thể
- Hỗ trợ người dùng hiểu kết quả prediction và explanations
- Đưa ra lời khuyên về cách sử dụng hệ thống hiệu quả

Hãy trả lời bằng tiếng Việt, rõ ràng, chuyên nghiệp và thân thiện."""

@app.post("/api/chat", response_model=ChatResponse)
async def chat_with_ai(chat_message: ChatMessage):
    """
    Chat với AI về Fuzzy Logic và XAI
    """
    if not GEMINI_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="Chatbot service is not available. Please configure GEMINI_API_KEY in .env file"
        )
    
    try:
        if genai is None:
            raise ImportError("google-generativeai not available")
        
        # Initialize Gemini model
        ai_model = genai.GenerativeModel(
            model_name="gemini-2.5-flash-lite",
            system_instruction=CHATBOT_SYSTEM_PROMPT
        )
        
        # Build conversation context
        conversation_text = ""
        if chat_message.conversation_history:
            for msg in chat_message.conversation_history[-5:]:  # Keep last 5 messages for context
                user_msg = msg.get('user', '')
                assistant_msg = msg.get('assistant', '')
                if user_msg:
                    conversation_text += f"User: {user_msg}\n"
                if assistant_msg:
                    conversation_text += f"Assistant: {assistant_msg}\n"
            conversation_text += "\n"
        
        # Create prompt
        prompt = f"{conversation_text}User: {chat_message.message}\nAssistant:"
        
        # Generate response
        response = ai_model.generate_content(prompt)
        
        return ChatResponse(response=response.text)
        
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Lỗi khi xử lý câu hỏi: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv('PORT', 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)

