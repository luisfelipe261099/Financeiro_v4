# core/calculators/execution.py
from typing import Dict, Optional, Any

class ExecutionCalculator:
    """Calculadora de execução exponencial X^delta"""
    
    def calculate_execution(self, 
                            company_data: Dict, 
                            historical_data: Any,
                            market_context: Dict) -> float:
        """
        Calcula score de execução
        """
        factors = self.calculate_execution_with_factors(company_data, historical_data, market_context)
        return factors['total']

    def calculate_execution_with_factors(self,
                                          company_data: Dict,
                                          historical_data: Any,
                                          market_context: Dict) -> Dict:
        """
        Calcula score de execução com breakdown detalhado dos fatores.
        Retorna dict com 'total' e fatores individuais.
        """
        # Eficiência operacional
        efficiency = company_data.get('operational_efficiency', 0.7)
        
        # Agilidade (Time to market)
        agility = company_data.get('agility_score', 0.6)
        
        # Histórico de batimento de metas — derivado dos dados reais
        beat_rate = 0.5  # Base neutra
        if historical_data and hasattr(historical_data, 'get'):
             beat_rate = historical_data.get('beat_rate', 0.5)
        elif isinstance(historical_data, list) and len(historical_data) > 0:
             # Calcula taxa de batimento a partir do histórico real
             beats = sum(1 for h in historical_data if h.get('e_score', 0) > 0.5)
             beat_rate = beats / len(historical_data)
        else:
             # Sem histórico: estima a partir da performance financeira atual
             revenue = float(company_data.get('revenue', 0))
             profit = float(company_data.get('profit', 0))
             margin = profit / max(revenue, 1)
             years = float(company_data.get('years_in_market', 1))
             # Margem positiva + maturidade = provável batimento de metas
             beat_rate = min(0.95, 0.4 + margin * 0.8 + min(years / 20, 0.3))
            
        execution = (0.4 * efficiency + 0.3 * agility + 0.3 * beat_rate)
        
        # Fator delta baseado no market share
        delta = 1.0 + company_data.get('market_share', 0.05)
        
        total = execution ** delta
        
        return {
            'total': total,
            'efficiency': efficiency,
            'agility': agility,
            'beat_rate': beat_rate,
            'delta': delta,
        }
