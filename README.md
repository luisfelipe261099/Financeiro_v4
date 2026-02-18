# 🚀 SISTEMA AUTÔNOMO V4.2
## Ecossistema Completo de Inteligência Empresarial

Sistema de análise financeira avançada baseado na fórmula revolucionária V4.2: `E = S × T × C × Evo × X^δ`

### 🧠 Core V4.2
O motor principal (`core/v42_engine.py`) realiza cálculos complexos envolvendo:
- **E-Score**: Classificação de emergência empresarial (Singularity, Supernova, etc).
- **Sinergias**: Matriz de elasticidades setoriais.
- **Timing**: Alinhamento temporal com janelas de lucratividade e inovação.
- **Black-Scholes**: Avaliação de opções reais de expansão e abandono.

### 🌐 Conectividade & IA
- **IA Conversacional**: Chat especializado em finanças com insights acionáveis via Google Gemini.
- **Dashboard Premium**: Interface React com visualizações interativas.

### 🛠️ Stack Técnica
- **Backend**: Python 3.9+ com FastAPI e Scikit-Learn
- **Frontend**: React 18+ com Vite, TypeScript e Framer Motion
- **Infraestrutura**: Docker Compose, SQLite/MySQL/TiDB

---

### 🚀 Como Rodar

1. **Clone o repositório**
   ```bash
   git clone https://github.com/luisfelipe261099/Financeiro_v4.git
   cd Financeiro_v4
   ```

2. **Configure as variáveis de ambiente**
   ```bash
   # Variáveis de sistema
   cp .env.example .env
   # Parâmetros da Fórmula V4.2 (Opcional - usa padrão se omitido)
   cp core/config/parameters.yaml.example core/config/parameters.yaml
   ```

3. **Execute o sistema**
   ```bash
   # Windows
   start.bat
   ```
   Ou manualmente:
   ```bash
   # Backend
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python api/main.py

   # Frontend (em outro terminal)
   cd web
   npm install
   npm run dev
   ```

4. **Acesse**
   - 🖥️ Dashboard: `http://localhost:5173`
   - 📡 API Docs: `http://localhost:8000/docs`

---

### 📋 Variáveis de Ambiente

| Variável | Descrição | Obrigatória |
|----------|-----------|-------------|
| `SECRET_KEY` | Chave secreta para JWT tokens | ✅ Sim |
| `DATABASE_URL` | URL de conexão com banco de dados | Não (usa SQLite local) |
| `GEMINI_API_KEY` | Google Gemini API Key | Não (IA conversacional) |
| `OPENAI_API_KEY` | OpenAI API Key | Não (alternativa) |

---

*Desenvolvido por Luis Felipe como Ecossistema Autônomo de Alta Performance.*
