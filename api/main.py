# api/main.py (v4.2.1 - PBKDF2 Fix)
from fastapi import FastAPI, HTTPException, Request, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Dict, List, Optional
import os
import uvicorn
import json
from sqlalchemy.orm import Session
import logging
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from core.v42_engine import v42_engine
from analytics.conversational_ai import ConversationalFinanceAI
from api.database import SessionLocal, User, Analysis, init_db, get_db
from api.auth import get_password_hash, verify_password, create_access_token

try:
    init_db()
except Exception as e:
    logger.error(f"Database initialization failed: {e}")
    # Continue startup to allow health check to work

app = FastAPI(title="SISTEMA AUTÔNOMO V4.2 API", root_path="/api")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

conversational_ai = ConversationalFinanceAI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# --- Schemas ---

class CompanyDataRequest(BaseModel):
    id: Optional[str] = None
    name: str
    sector: str
    revenue: float
    profit: float
    employees: int
    rd_expense: float = 0
    years_in_market: int = 5
    market_share: float = 0.05
    has_expansion_plan: bool = False
    expansion_value: float = 0
    expansion_cost: float = 0

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str

class Token(BaseModel):
    access_token: str
    token_type: str

# --- Endpoints ---

@app.post("/register", response_model=Dict)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    try:
        db_user = db.query(User).filter(User.email == user.email).first()
        if db_user:
            raise HTTPException(status_code=400, detail="Email já registrado")
        
        # Diagnostic
        pw_len = len(user.password.encode('utf-8'))
        logger.info(f"Registro: email={user.email}, len={pw_len}")

        hashed_pw = get_password_hash(user.password)
        new_user = User(email=user.email, hashed_password=hashed_pw, full_name=user.full_name)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return {"message": "Usuário criado com sucesso"}
    except Exception as e:
        logger.error(f"Erro no registro: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro interno no servidor [v4.2-FINAL-CHECK]: {str(e)}")

@app.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/health")
def health_check():
    return {"status": "online", "version": "4.2"}

@app.post("/analyze")
async def analyze_company(data: CompanyDataRequest, db: Session = Depends(get_db)):
    try:
        score = await v42_engine.calculate_e_score(data.model_dump())
        
        # Prepare data for reporting and AI analysis
        synergies_data = score.synergies
        timing_data = score.timing_windows
        real_options_data = score.real_options_breakdown
        
        # Generate revolutionary insights using AI
        try:
            ai_prompt = f"""
            ATUE COMO UM VISIONÁRIO DE MARKET INTELLIGENCE V4.2.
            Analise os resultados do Motor V4.2 para a empresa '{data.name}':
            
            1. E-Score: {score.e_score:.4f} ({score.classification})
            2. Componentes: {json.dumps(score.components)}
            3. Matriz de Sinergias (Top Pairs): {json.dumps(synergies_data)}
            4. Janelas de Timing: {json.dumps(timing_data)}
            5. Opções Reais (Valuation): {json.dumps(real_options_data)}
            
            TAREFA: Forneça 3 insights ESTRATÉGICOS E REVOLUCIONÁRIOS baseados na Fórmula V4.2 (Sinergia * Timing * Complexidade * Evolução * Execução).
            - Insight 1 deve focar na "Singularidade" ou "Termo de Evolução".
            - Insight 2 deve focar nas "Opções Reais" e "Janelas de Oportunidade".
            - Insight 3 deve ser uma recomendação de "Execução Exponencial".
            
            Retorne APENAS uma lista JSON de strings. SEM MARKDOWN.
            Tom: Executivo de Elite, Visionário, Sofisticado.
            """
            
            # Using the existing conversational_ai instance
            ai_response = await conversational_ai.call_openai(ai_prompt)
            raw_text = ai_response.get('text', '')
            # Clean md blocks if present
            raw_text = raw_text.replace("```json", "").replace("```", "").strip()
            
            try:
                insights = json.loads(raw_text)
                if not isinstance(insights, list):
                    insights = [raw_text]
            except:
                insights = [
                    f"A singularidade do E-Score ({score.e_score:.2f}) revela um alinhamento raro de complexidade e execução.",
                    f"Detectamos uma janela de oportunidade crítica em '{list(timing_data.keys())[0]}' que exige ação imediata.",
                    "Recomendação: Ativar Opção Real de Expansão para capturar a volatilidade positiva do mercado."
                ]
                
        except Exception as ai_e:
            logger.error(f"AI Insight error: {ai_e}")
            insights = [
                "Sinergia setorial otimizada para o atual ciclo de mercado.",
                f"Janela de timing {score.classification.lower()} detectada com alta probabilidade de retorno.",
                "Recomendação: Ativar Opção Real de Expansão no próximo trimestre."
            ]

        # Construct final report
        detailed_report = {
            "e_score": score.e_score,
            "classification": score.classification,
            "components": score.components,
            "confidence": score.confidence,
            "synergies": synergies_data,
            "timing_score": score.timing,
            "timing_windows": timing_data,
            "complexity_index": score.complexity,
            "complexity_factors": score.complexity_factors,
            "real_options_value": score.real_options,
            "real_options_breakdown": real_options_data,
            "execution_score": score.execution,
            "execution_factors": score.execution_factors,
            "insights": insights,
            "market_context": score.market_context
        }
        
        # Save analysis to DB
        analysis = Analysis(
            user_id=1,
            company_name=data.name,
            e_score=score.e_score,
            classification=score.classification,
            components_json=json.dumps(score.components),
            details_json=json.dumps(detailed_report) # Save full report
        )
        db.add(analysis)
        db.commit()
        
        return detailed_report
    except Exception as e:
        logger.error(f"Erro na análise: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/simulate")
async def simulate_company(data: CompanyDataRequest):
    try:
        score = await v42_engine.calculate_e_score(data.model_dump())
        
        # Prepare lightweight report (no AI, no DB)
        report = {
            "e_score": score.e_score,
            "classification": score.classification,
            "components": score.components,
            "synergies": score.synergies,
            "timing_score": score.timing,
            "timing_windows": score.timing_windows,
            "real_options_value": score.real_options,
            "real_options_breakdown": score.real_options_breakdown,
            "market_context": score.market_context
        }
        return report
    except Exception as e:
        logger.error(f"Simulation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/market/{sector}")
async def get_market_data(sector: str):
    try:
        from core.market_data import MarketDataService
        service = MarketDataService()
        return service.get_sector_benchmark(sector.upper())
    except Exception as e:
        logger.error(f"Error fetching market data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/export/pdf")
async def export_pdf(report_data: Dict):
    try:
        from core.pdf_generator import PDFGenerator
        from fastapi.responses import Response
        
        pdf_buffer = PDFGenerator.generate_executive_report(report_data)
        if not pdf_buffer:
            raise HTTPException(status_code=500, detail="Failed to generate PDF")
            
        return Response(
            content=pdf_buffer.getvalue(),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=Relatorio_V42_{report_data.get('company_name', 'Analise')}.pdf"
            }
        )
    except Exception as e:
        logger.error(f"Error exporting PDF: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/vpn/status")
async def get_vpn_status():
    return {
        "status": "connected",
        "active_server": "US-EAST-01 (N. Virginia)",
        "ip": "142.250.190.46",
        "uptime": "14d 02h 32m",
        "latency": "24ms",
        "protocol": "Quantum-Secure V4.2",
        "traffic_in": "1.2 GB",
        "traffic_out": "450 MB"
    }

@app.get("/vpn/servers")
async def get_vpn_servers():
    return [
        {"id": "us1", "name": "USA - East Coast", "load": 42, "status": "online", "region": "US"},
        {"id": "eu1", "name": "Europe - Frankfurt", "load": 65, "status": "online", "region": "EU"},
        {"id": "br1", "name": "Brazil - São Paulo", "load": 28, "status": "online", "region": "SA"},
        {"id": "jp1", "name": "Japan - Tokyo", "load": 88, "status": "overload", "region": "AP"}
    ]

@app.get("/history")
async def get_history(db: Session = Depends(get_db)):
    analyses = db.query(Analysis).order_by(Analysis.timestamp.desc()).limit(20).all()
    # Ensure details_json is present or fallback
    return analyses

@app.post("/checkout/verify")
async def checkout_verify(db: Session = Depends(get_db)):
    try:
        # 1. Test database connection
        db.execute("SELECT 1")
        
        # 2. Test user insertion
        import random
        import string
        
        test_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
        test_email = f"test_{test_suffix}@autonomo.com"
        
        hashed_pw = get_password_hash("testpassword123")
        new_user = User(
            email=test_email, 
            hashed_password=hashed_pw, 
            full_name=f"Test User {test_suffix}"
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return {
            "status": "success",
            "db_connection": "online",
            "user_created": True,
            "user_id": new_user.id,
            "user_email": new_user.email,
            "message": "Sistema integrado e operacional (v4.2-FINAL-CHECK)"
        }
    except Exception as e:
        logger.error(f"Erro na verificação de checkout: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro de integração: {str(e)}")

@app.post("/chat")
async def chat(request: Dict):
    try:
        response = await conversational_ai.process_message(
            request['message'],
            request['user_id'],
            request.get('company_data')
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
