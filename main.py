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
from model_monitor import ModelPerformanceMonitor  # type: ignore[import]

# Global variables
model = None
data_processor = None
fuzzy_system = None
xai_explainer = None
model_monitor = None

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
    global model, data_processor, fuzzy_system, xai_explainer, model_monitor
    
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
    # Initialize Model Monitor
    data_dir = os.path.join(parent_dir, 'data')
    os.makedirs(data_dir, exist_ok=True)
    monitor_path = os.path.join(data_dir, 'model_performance.json')
    model_monitor = ModelPerformanceMonitor(monitor_path)
    print("✅ Model Performance Monitor initialized")
    
    # If existing model, sync Fuzzy Rules from data to match ML logic
    if os.path.exists(model_path) and X_train is not None and fuzzy_system:
        try:
            from shared.model_trainer import CreditRiskModelTrainer
            trainer = CreditRiskModelTrainer()
            df = trainer.load_data()
            df_p = trainer.preprocess_data(df)
            y_train = df_p["Risk_bad"].values
            print("🧠 [Auto-Sync] Synchronizing fuzzy rules with trained model logic...")
            loaded_feature_names = model_data.get('feature_names')
            fuzzy_system.update_rules_from_data(X_train, y_train[:len(X_train)], loaded_feature_names)
        except Exception as e:
            print(f"⚠️ [Auto-Sync] Error synchronizing fuzzy rules: {e}")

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

def train_model_task_advanced(model_type: str, data_path: Optional[str] = None, use_grid_search: bool = True):
    """Background task để train model với GridSearch"""
    global training_status, model, data_processor, xai_explainer, model_monitor
    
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
        
        # Train with tuning
        model, X_train, X_test, y_train, y_test, grid_results = trainer.train_model_with_tuning(
            model_type=model_type,
            use_grid_search=use_grid_search
        )
        
        # Save model with X_train and grid search results
        model_data = {
            'model': model,
            'feature_names': trainer.feature_names,
            'X_train': X_train,
            'preprocessor': trainer.preprocessor,
            'grid_search_results': grid_results,
            'evaluation_metrics': getattr(trainer, 'evaluation_metrics', None)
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
        
        # Log training to monitor
        if model_monitor and hasattr(trainer, 'evaluation_metrics'):
            hyperparams = grid_results['best_params'] if grid_results else {'model_type': model_type}
            model_monitor.log_training(
                metrics=trainer.evaluation_metrics,
                hyperparams=hyperparams
            )
        
        training_status["is_training"] = False
        training_status["last_training"] = model_type
        training_status["grid_search_used"] = use_grid_search
        if grid_results:
            training_status["best_params"] = grid_results['best_params']
            training_status["best_score"] = grid_results['best_score']
        
    except Exception as e:
        training_status["is_training"] = False
        training_status["error"] = str(e)
        print(f"❌ Training error: {e}")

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
        
        # Generate prediction ID for monitoring
        import datetime as dt_module
        prediction_id = f"pred_{dt_module.datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        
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
            
        # 5. Log prediction to monitor
        if model_monitor:
            try:
                model_monitor.log_prediction(
                    input_data=input_dict,
                    prediction=ml_prediction,
                    prediction_id=prediction_id
                )
            except Exception as e:
                print(f"⚠️ Monitoring log error (non-critical): {e}")
        
        return {
            "prediction_id": prediction_id,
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

@app.post("/api/train-advanced")
async def train_model_advanced(
    request: TrainingRequest,
    background_tasks: BackgroundTasks,
    use_grid_search: bool = True
):
    """Train model với hyperparameter tuning (GridSearchCV)"""
    if training_status["is_training"]:
        raise HTTPException(
            status_code=409,
            detail="Model đang được train. Vui lòng đợi."
        )
    
    # Start advanced training in background
    background_tasks.add_task(
        train_model_task_advanced,
        request.model_type,
        request.data_path,
        use_grid_search
    )
    
    return {
        "success": True,
        "message": "Advanced training started with GridSearchCV" if use_grid_search else "Training started",
        "model_type": request.model_type,
        "use_grid_search": use_grid_search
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

@app.post("/api/feedback")
async def submit_feedback(prediction_id: str, actual_result: int):
    """Submit actual result for a prediction (for monitoring)"""
    if model_monitor is None:
        raise HTTPException(
            status_code=503,
            detail="Model monitor not available"
        )
    
    if actual_result not in [0, 1]:
        raise HTTPException(
            status_code=400,
            detail="actual_result must be 0 (Good Risk) or 1 (Bad Risk)"
        )
    
    success = model_monitor.update_ground_truth(prediction_id, actual_result)
    
    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"Prediction ID {prediction_id} not found"
        )
    
    return {
        "success": True,
        "message": "Ground truth updated",
        "prediction_id": prediction_id
    }

@app.get("/api/monitor/performance")
async def get_performance_metrics(window_days: int = 7):
    """Get model performance metrics for recent predictions"""
    if model_monitor is None:
        raise HTTPException(
            status_code=503,
            detail="Model monitor not available"
        )
    
    metrics = model_monitor.get_performance_metrics(window_days=window_days)
    
    if metrics is None:
        return {
            "message": "No predictions with ground truth available in the specified window",
            "window_days": window_days
        }
    
    return metrics

@app.get("/api/monitor/history")
async def get_performance_history():
    """Get performance history from training logs"""
    if model_monitor is None:
        raise HTTPException(
            status_code=503,
            detail="Model monitor not available"
        )
    
    history_df = model_monitor.get_performance_history()
    
    if history_df.empty:
        return {"history": [], "message": "No training history available"}
    
    return {"history": history_df.to_dict(orient='records')}

@app.get("/api/monitor/stats")
async def get_prediction_stats():
    """Get overall prediction statistics"""
    if model_monitor is None:
        raise HTTPException(
            status_code=503,
            detail="Model monitor not available"
        )
    
    stats = model_monitor.get_prediction_stats()
    return stats

# Chatbot System Prompt (Template)
CHATBOT_SYSTEM_PROMPT_TEMPLATE = """Bạn là một trợ lý AI chuyên gia về Fuzzy Logic và Explainable AI (XAI) trong hệ thống dự đoán rủi ro tín dụng.

DƯỚI ĐÂY LÀ THÔNG TIN THỰC TẾ CỦA HỆ THỐNG HIỆN TẠI (CONTEXT):

1. CHI TIẾT DỮ LIỆU ĐẦU VÀO:
- Age: Tuổi của khách hàng (18-80). Các tập mờ: young, adult, senior.
- Credit Amount: Số tiền vay. Các tập mờ: low, medium, high.
- Duration: Thời hạn vay (tháng). Các tập mờ: short, medium, long.
- Job Level: 0 (nghề nghiệp thấp) đến 3 (chuyên gia). Các tập mờ: unskilled, skilled, highly_skilled.

2. CÁC LUẬT MỜ (FUZZY RULES) ĐANG ÁP DỤNG:
{fuzzy_rules_context}

3. HIỆU SUẤT MÔ HÌNH (ML PERFORMANCE):
{model_performance_context}

NHIỆM VỤ:
- Trả lời các câu hỏi về Fuzzy Logic, XAI, và cách hệ thống hoạt động dựa trên CONTEXT phía trên.
- Khi người dùng hỏi "Tại sao rủi ro cao/thấp?", hãy dùng các luật mờ ở trên để giải thích.
- Nếu không có thông tin cụ thể trong CONTEXT, hãy trả lời dựa trên kiến thức chuyên môn về Fuzzy Logic và XAI.
- Luôn trả lời bằng tiếng Việt, chuyên nghiệp, thân thiện và tập trung vào dữ liệu thực tế của hệ thống.
"""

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
        
        # 1. Thu thập Fuzzy Rules context
        fuzzy_rules_str = "Hệ thống chưa có luật mờ."
        if fuzzy_system and hasattr(fuzzy_system, 'rules'):
            rule_list = []
            for i, r in enumerate(fuzzy_system.rules[:15]): # Lấy tối đa 15 luật để tránh quá dài
                desc = str(r).split('\n')[0]
                rule_list.append(f"- {desc}")
            fuzzy_rules_str = "\n".join(rule_list)
        
        # 2. Thu thập Model Performance context
        perf_str = "Chưa có thông tin hiệu suất."
        if model_monitor:
            stats = model_monitor.get_prediction_stats()
            metrics = model_monitor.get_performance_metrics(window_days=30)
            if metrics:
                perf_str = f"- Accuracy: {metrics.get('accuracy', 'N/A')}\n- AUC-ROC: {metrics.get('auc_roc', 'N/A')}\n- Tổng số dự đoán: {stats.get('total_predictions', 0)}"
            else:
                perf_str = f"- Tổng số dự đoán: {stats.get('total_predictions', 0)}\n- Mô hình mới được cập nhật, đang thu thập metrics thực tế."

        # Build dynamic system prompt
        system_prompt = CHATBOT_SYSTEM_PROMPT_TEMPLATE.format(
            fuzzy_rules_context=fuzzy_rules_str,
            model_performance_context=perf_str
        )

        # Initialize Gemini model
        ai_model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=system_prompt
        )
        
        # Build conversation context
        conversation_history = []
        if chat_message.conversation_history:
            for msg in chat_message.conversation_history[-8:]:
                user_msg = msg.get('user')
                assistant_msg = msg.get('assistant')
                if user_msg:
                    conversation_history.append({"role": "user", "parts": [user_msg]})
                if assistant_msg:
                    conversation_history.append({"role": "model", "parts": [assistant_msg]})
        
        # Generate response
        chat_session = ai_model.start_chat(history=conversation_history)
        response = chat_session.send_message(chat_message.message)
        
        return ChatResponse(response=response.text)
        
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Lỗi khi xử lý câu hỏi: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv('PORT', 3000))
    uvicorn.run(app, host="0.0.0.0", port=port)

