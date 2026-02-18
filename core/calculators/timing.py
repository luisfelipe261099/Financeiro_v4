# core/calculators/timing.py
import math
from typing import Dict, List
from datetime import datetime

class TimingCalculator:
    """
    Calcula alinhamento temporal estratégico
    T = exp[-0.5 * Σ ω_j * ((t - T_j)/τ_j)²]
    """
    
    def __init__(self):
        self.default_windows = {
            'profitability': {
                'target': 24,
                'tolerance': 6,
                'weight': 0.35,
                'metric': 'margin',
                'threshold': 0.15
            },
            'diversification': {
                'target': 36,
                'tolerance': 9,
                'weight': 0.25,
                'metric': 'revenue_diversity',
                'threshold': 0.3
            },
            'scale': {
                'target': 48,
                'tolerance': 12,
                'weight': 0.20,
                'metric': 'revenue',
                'threshold': 50000000  # R$ 50M
            },
            'innovation': {
                'target': 18,
                'tolerance': 4,
                'weight': 0.20,
                'metric': 'new_products',
                'threshold': 5
            }
        }
    
    def calculate_timing(self,
                        company_data: Dict,
                        market_context: Dict,
                        parameters: Dict) -> float:
        """
        Calcula score de timing adaptativo
        """
        
        windows = self.adapt_windows(company_data, market_context, parameters)
        
        total_deviation = 0.0
        
        for window_name, window in windows.items():
            # Progresso atual
            current_progress = self.calculate_progress(
                window['metric'],
                company_data,
                window['threshold']
            )
            
            # Tempo decorrido desde início
            time_elapsed = company_data.get('months_since_start', 12)
            
            # Desvio do alvo
            deviation = (current_progress - window['target_progress']) / window['tolerance']
            
            # Contribuição ponderada
            total_deviation += window['weight'] * (deviation ** 2)
        
        # Score de timing
        timing_score = math.exp(-0.5 * total_deviation)
        
        return timing_score
    
    def adapt_windows(self,
                     company_data: Dict,
                     market_context: Dict,
                     parameters: Dict) -> Dict:
        """
        Adapta janelas temporais ao contexto
        """
        
        windows = self.default_windows.copy()
        
        # Ajusta baseado no setor
        sector = company_data.get('sector', 'SERVICES')
        
        if sector == 'TECH':
            windows['innovation']['target'] = 12
            windows['scale']['target'] = 36
        elif sector == 'MANUFACTURING':
            windows['profitability']['target'] = 36
            windows['scale']['target'] = 60
        
        # Ajusta baseado no tamanho
        size = company_data.get('size', 'MEDIUM')
        
        if size == 'STARTUP':
            windows['profitability']['target'] = 36
            windows['diversification']['target'] = 48
        elif size == 'SMALL':
            windows['scale']['target'] = 60
        
        # Adiciona progresso esperado
        for window in windows.values():
            window['target_progress'] = 1.0  # 100% do alvo
        
        return windows
    
    def calculate_progress(self,
                          metric: str,
                          company_data: Dict,
                          threshold: float) -> float:
        """
        Calcula progresso atual em relação à meta
        """
        
        if metric == 'margin':
            current = company_data.get('margin', 0)
            return min(current / threshold, 2.0)
            
        elif metric == 'revenue_diversity':
            # HHI inverso
            segments = company_data.get('revenue_segments', [])
            if segments:
                hhi = sum(s ** 2 for s in segments)
                diversity = 1 - hhi
                return min(diversity / threshold, 2.0)
            return 0.0
            
        elif metric == 'revenue':
            current = company_data.get('revenue', 0)
            return min(current / threshold, 2.0)
            
        elif metric == 'new_products':
            current = company_data.get('new_products_last_year', 0)
            return min(current / threshold, 2.0)
        
        return 0.0
