
import sys
import os
import asyncio

# Adiciona o diretório raiz ao path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.v42_engine import V42Engine

async def test_engine_loading():
    print("--- TESTE DE CARREGAMENTO V42ENGINE ---")
    
    # Inicializa engine
    try:
        engine = V42Engine()
        print(f"Engine inicializado. Parâmetros atuais: {engine.parameters}")
        
        # Verifica se carregou do arquivo esperado
        param_path = os.path.join("core", "config", "parameters.yaml")
        if os.path.exists(param_path):
             print(f"VERIFICAÇÃO: '{param_path}' existe.")
        else:
             print(f"ERRO: '{param_path}' não encontrado!")
             return
            
        # Simula cálculo simples
        company_data = {
            "name": "Empresa Teste",
            "sector": "TECH",
            "revenue": 1000000,
            "profit": 200000,
            "employees": 50,
            "rd_expense": 50000
        }
        
        print("Calculando E-Score...")
        score = await engine.calculate_e_score(company_data)
        print(f"E-Score Result: {score.e_score:.4f} ({score.classification})")
        print("--- TESTE CONCLUÍDO COM SUCESSO ---")
        
    except Exception as e:
        print(f"ERRO DURANTE O TESTE: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_engine_loading())
