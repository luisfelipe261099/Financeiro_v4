# core/ml/learning.py
import logging
import json
import os
from typing import Dict, List, Any
from datetime import datetime

logger = logging.getLogger(__name__)

# Persistent storage path
LEARNING_DATA_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'learning_history.json')


class ContinuousLearning:
    """
    Sistema de aprendizado contínuo REAL.
    Armazena o histórico de análises e usa os dados acumulados
    para calibrar os parâmetros do V4.2 ao longo do tempo.
    """

    def __init__(self):
        self.performance_history: List[Dict] = []
        self._load_history()
        logger.info(f"ContinuousLearning initialized with {len(self.performance_history)} historical records.")

    def _load_history(self):
        """Carrega histórico de aprendizado do disco."""
        try:
            if os.path.exists(LEARNING_DATA_PATH):
                with open(LEARNING_DATA_PATH, 'r', encoding='utf-8') as f:
                    self.performance_history = json.load(f)
        except Exception as e:
            logger.warning(f"Could not load learning history: {e}")
            self.performance_history = []

    def _save_history(self):
        """Persiste histórico de aprendizado no disco."""
        try:
            os.makedirs(os.path.dirname(LEARNING_DATA_PATH), exist_ok=True)
            with open(LEARNING_DATA_PATH, 'w', encoding='utf-8') as f:
                json.dump(self.performance_history, f, indent=2, default=str)
        except Exception as e:
            logger.warning(f"Could not save learning history: {e}")

    def learn_from_analysis(self,
                           company_data: Dict,
                           analysis_results: Dict,
                           confidence: float):
        """
        Aprende com cada análise realizada.
        Armazena dados e recalcula parâmetros ótimos baseado no acumulado.
        """
        record = {
            'timestamp': datetime.now().isoformat(),
            'company_name': company_data.get('name', 'Unknown'),
            'sector': company_data.get('sector', 'GENERAL'),
            'revenue': company_data.get('revenue', 0),
            'employees': company_data.get('employees', 0),
            'e_score': analysis_results.get('e_score', 0),
            'components': analysis_results.get('components', {}),
            'confidence': confidence,
        }
        self.performance_history.append(record)

        # Mantém apenas os últimos 500 registros
        if len(self.performance_history) > 500:
            self.performance_history = self.performance_history[-500:]

        self._save_history()
        logger.info(f"Learned from analysis of '{record['company_name']}'. Total records: {len(self.performance_history)}")

    def extract_features(self, company_data: Dict) -> List[float]:
        """Extrai features numéricas relevantes dos dados da empresa."""
        return [
            float(company_data.get('revenue', 0)),
            float(company_data.get('profit', 0)),
            float(company_data.get('employees', 0)),
            float(company_data.get('rd_expense', 0)),
            float(company_data.get('market_share', 0)),
            float(company_data.get('years_in_market', 0)),
            float(company_data.get('operational_efficiency', 0)),
            float(company_data.get('agility_score', 0)),
        ]

    def predict_optimal_parameters(self, company_data: Dict) -> Dict:
        """
        Prediz parâmetros ótimos para a empresa baseado no histórico acumulado.
        Usa média ponderada dos resultados de empresas similares (mesmo setor, porte próximo).
        """
        sector = company_data.get('sector', 'GENERAL')
        revenue = float(company_data.get('revenue', 0))

        # Filtra registros do mesmo setor
        sector_records = [r for r in self.performance_history if r.get('sector') == sector]

        if len(sector_records) < 3:
            # Sem histórico suficiente: usa heurísticas baseadas nos dados da empresa
            return self._heuristic_parameters(company_data)

        # Ordena por similaridade de porte (distância de receita)
        sector_records.sort(key=lambda r: abs(float(r.get('revenue', 0)) - revenue))
        similar = sector_records[:min(10, len(sector_records))]

        # Calcula médias dos componentes de empresas similares com bons scores
        avg_synergy = sum(r['components'].get('synergy', 0.5) for r in similar) / len(similar)
        avg_timing = sum(r['components'].get('timing', 0.5) for r in similar) / len(similar)
        avg_execution = sum(r['components'].get('execution', 0.5) for r in similar) / len(similar)

        # Calibra parâmetros baseado nos padrões encontrados
        optimal_params = {
            'synergy_beta': 0.30 + 0.15 * avg_synergy,
            'timing_weight': 0.20 + 0.15 * avg_timing,
            'innovation_gamma': 0.5 + 0.4 * avg_execution,
            'fragility_eta': max(0.3, 0.6 - 0.2 * avg_synergy),
            'execution_delta_base': 1.0 + 0.1 * avg_execution,
        }

        logger.info(f"Optimal parameters derived from {len(similar)} similar records for sector {sector}")
        return optimal_params

    def _heuristic_parameters(self, company_data: Dict) -> Dict:
        """Heurísticas baseadas nos dados reais da empresa quando sem histórico suficiente."""
        revenue = float(company_data.get('revenue', 0))
        employees = int(company_data.get('employees', 0))
        rd_ratio = float(company_data.get('rd_expense', 0)) / max(revenue, 1)

        is_startup = revenue < 1_000_000 or employees < 20
        is_high_innovation = rd_ratio > 0.1

        return {
            'synergy_beta': 0.40 if is_startup else 0.35,
            'timing_weight': 0.30 if is_startup else 0.25,
            'innovation_gamma': 0.8 if is_high_innovation else (0.7 if is_startup else 0.6),
            'fragility_eta': 0.5 if is_startup else 0.4,
            'execution_delta_base': 1.05 if is_startup else 1.1,
        }

    def get_sector_stats(self, sector: str) -> Dict:
        """Retorna estatísticas do setor baseado no histórico acumulado."""
        sector_records = [r for r in self.performance_history if r.get('sector') == sector]
        if not sector_records:
            return {'count': 0, 'avg_e_score': 0, 'avg_confidence': 0}

        return {
            'count': len(sector_records),
            'avg_e_score': sum(r.get('e_score', 0) for r in sector_records) / len(sector_records),
            'avg_confidence': sum(r.get('confidence', 0) for r in sector_records) / len(sector_records),
            'max_e_score': max(r.get('e_score', 0) for r in sector_records),
            'min_e_score': min(r.get('e_score', 0) for r in sector_records),
        }

    def save_models(self):
        self._save_history()

    def load_models(self):
        self._load_history()
