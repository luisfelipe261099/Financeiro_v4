# core/ml/prediction.py
import math
from typing import Dict

class PredictionEngine:
    """Motor de predições baseado nos dados financeiros reais da empresa."""

    def predict_growth(self, company_data: Dict) -> float:
        """
        Prediz crescimento baseado nos indicadores reais da empresa:
        - Revenue growth recente
        - Margem operacional
        - Investimento em R&D
        - Market share
        - Porte e maturidade
        """
        revenue = float(company_data.get('revenue', 0))
        profit = float(company_data.get('profit', 0))
        rd_expense = float(company_data.get('rd_expense', 0))
        revenue_growth = float(company_data.get('revenue_growth', 0))
        market_share = float(company_data.get('market_share', 0))
        years = float(company_data.get('years_in_market', 1))
        employees = int(company_data.get('employees', 1))

        # 1. Margem como proxy de sustentabilidade
        margin = profit / max(revenue, 1)
        margin_factor = min(max(margin, 0), 0.5) / 0.5  # 0-1, max at 50%

        # 2. Intensidade de R&D como proxy de inovação futura
        rd_ratio = rd_expense / max(revenue, 1)
        rd_factor = min(rd_ratio / 0.15, 1.0)  # 0-1, max at 15%

        # 3. Revenue growth recente como momentum
        momentum = min(max(revenue_growth, -0.5), 1.0)  # Clamp -50% to 100%
        momentum_norm = (momentum + 0.5) / 1.5  # Normalize to 0-1

        # 4. Market share como proxy de posição competitiva
        share_factor = min(market_share / 0.3, 1.0)  # 0-1, max at 30%

        # 5. Maturidade: empresas jovens tendem a crescer mais rápido
        maturity_factor = max(0.3, 1.0 - (years / 30))  # Decai ao longo de 30 anos

        # 6. Escala: empresas menores têm mais espaço para crescer
        try:
            scale_factor = max(0.3, 1.0 - math.log10(max(employees, 1)) / 5)
        except ValueError:
            scale_factor = 0.5

        # Predição ponderada
        predicted_growth = (
            0.30 * momentum_norm +
            0.20 * rd_factor +
            0.15 * margin_factor +
            0.15 * maturity_factor +
            0.10 * share_factor +
            0.10 * scale_factor
        )

        # Ajusta para escala de crescimento real (-0.1 a 0.5 = -10% a 50%)
        return (predicted_growth * 0.6) - 0.1
