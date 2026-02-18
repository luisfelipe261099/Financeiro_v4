# core/calculators/synergies.py
import math
from typing import Dict, List, Tuple
from dataclasses import dataclass

@dataclass
class SynergyMatrix:
    """Matriz de sinergias entre indicadores"""
    matrix: List[List[float]] 
    indicators: List[str]
    scores: Dict[str, float]

class SynergyCalculator:
    """
    Calcula sinergias entre indicadores
    Baseado no framework V4.2
    """
    
    def __init__(self):
        # Matriz de elasticidades setoriais
        self.elasticity_matrix = {
            'TECH': {'γ': 0.7, 'β': 0.45},
            'FINANCIAL': {'γ': 0.4, 'β': 0.35},
            'RETAIL': {'γ': 0.5, 'β': 0.40},
            'MANUFACTURING': {'γ': 0.3, 'β': 0.30},
            'HEALTHCARE': {'γ': 0.6, 'β': 0.38},
            'SERVICES': {'γ': 0.5, 'β': 0.35}
        }
        
        # Pares de sinergia padrão
        self.synergy_pairs = [
            ('margin', 'roic'),
            ('revenue_growth', 'profit_growth'),
            ('fcf', 'ebitda'),
            ('market_share', 'revenue'),
            ('rd_expense', 'new_products'),
            ('customer_satisfaction', 'revenue_growth')
        ]
    
    def calculate_synergies(self,
                           psi_scores: Dict[str, float],
                           company_data: Dict,
                           market_context: Dict) -> Dict[str, float]:
        """
        Calcula matriz de sinergias
        S = 1 + Σ β_ij * (I_i * I_j)^α * e^{-λt}
        """
        
        sector = company_data.get('sector', 'SERVICES')
        beta_base = self.elasticity_matrix.get(sector, self.elasticity_matrix['SERVICES'])['β']
        
        synergies = {}
        
        for i, indicator_i in enumerate(psi_scores.keys()):
            for j, indicator_j in enumerate(psi_scores.keys()):
                if i < j:  # Cada par uma vez
                    pair_key = f"{indicator_i}_⊗_{indicator_j}"
                    
                    # Valor dos indicadores transformados
                    psi_i = psi_scores[indicator_i]
                    psi_j = psi_scores[indicator_j]
                    
                    # β específico do par
                    beta = self.get_pair_elasticity(indicator_i, indicator_j, beta_base)
                    
                    # α - elasticidade da sinergia derivada do setor
                    sector_params = self.elasticity_matrix.get(sector, self.elasticity_matrix['SERVICES'])
                    alpha = sector_params['γ'] * 0.7  # Derivado da elasticidade gamma do setor
                    
                    # Decaimento temporal
                    company_age = company_data.get('years_in_market', 5)
                    lambda_decay = 0.05
                    decay = math.exp(-lambda_decay * company_age)
                    
                    # Cálculo da sinergia
                    synergy = beta * (psi_i * psi_j) ** alpha * decay
                    synergies[pair_key] = synergy
        
        return synergies
    
    def get_total_synergy(self, synergies: Dict[str, float]) -> float:
        """Calcula sinergia total"""
        total = 1.0 + sum(synergies.values())
        return min(total, 3.0)  # Limite máximo 300%
    
    def get_pair_elasticity(self, 
                           indicator_i: str, 
                           indicator_j: str,
                           beta_base: float) -> float:
        """Retorna elasticidade específica do par"""
        
        # Pares com alta sinergia
        high_synergy_pairs = [
            ('margin', 'roic'),
            ('revenue_growth', 'profit_growth'),
            ('fcf', 'ebitda')
        ]
        
        pair = (indicator_i, indicator_j)
        pair_rev = (indicator_j, indicator_i)
        
        if pair in high_synergy_pairs or pair_rev in high_synergy_pairs:
            return beta_base * 1.5  # 50% mais sinergia
        else:
            return beta_base
