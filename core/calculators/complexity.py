# core/calculators/complexity.py
import math
from typing import Dict, List, Tuple

class ComplexityCalculator:
    """Calculadora de complexidade holística"""
    
    def calculate_complexity(self, company_data: Dict, synergy_matrix: Dict) -> float:
        """
        Calcula score de complexidade C
        Baseado na integração de sistemas e sinergias
        """
        factors = self.calculate_complexity_with_factors(company_data, synergy_matrix)
        return factors['total']

    def calculate_complexity_with_factors(self, company_data: Dict, synergy_matrix: Dict) -> Dict:
        """
        Calcula score de complexidade C com breakdown detalhado dos fatores.
        Retorna dict com 'total' e fatores individuais.
        """
        # Integração técnica (0-1)
        tech_integration = company_data.get('tech_integration', 0.5)
        
        # Estrutura orgânica
        employees = company_data.get('employees', 10)
        try:
            size_complexity = min(math.log10(max(employees, 1)) / 5, 1.0)
        except ValueError:
            size_complexity = 0.0
            
        # Sinergia média como proxy de complexidade positiva
        if synergy_matrix:
            values = list(synergy_matrix.values())
            avg_synergy = sum(values) / len(values)
        else:
            avg_synergy = 0.1
        
        # Weighted contributions
        tech_contrib = 0.5 * tech_integration
        size_contrib = 0.3 * (1 - size_complexity)
        synergy_contrib = 0.2 * avg_synergy
        
        complexity = tech_contrib + size_contrib + synergy_contrib
        total = max(min(complexity, 1.0), 0.1)
        
        return {
            'total': total,
            'tech_integration': tech_integration,
            'size_complexity': 1 - size_complexity,
            'synergy_avg': avg_synergy,
        }
