# core/ml/optimization.py
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


class ParameterOptimizer:
    """
    Otimizador de parâmetros do sistema V4.2.
    Usa o histórico de performance para ajustar pesos e thresholds.
    """

    def optimize(self, current_params: Dict, historic_performance: List) -> Dict:
        """
        Otimiza parâmetros baseado no histórico de performance real.
        Usa gradient-free optimization: ajusta cada parâmetro na direção
        que historicamente produziu os melhores E-Scores.
        """
        if not historic_performance or len(historic_performance) < 5:
            logger.info(f"Insufficient history ({len(historic_performance) if historic_performance else 0} records). Returning current params.")
            return current_params

        optimized = current_params.copy()

        # Separa análises em "boas" (top 30%) e "fracas" (bottom 30%)
        sorted_perf = sorted(historic_performance, key=lambda x: x.get('e_score', 0), reverse=True)
        n = len(sorted_perf)
        top_30 = sorted_perf[:max(int(n * 0.3), 1)]
        bottom_30 = sorted_perf[max(int(n * 0.7), n - 1):]

        # Calcula a média dos componentes nas análises de alta e baixa performance
        def avg_component(records: List, key: str) -> float:
            vals = [r.get('components', {}).get(key, 0) for r in records if r.get('components')]
            return sum(vals) / max(len(vals), 1)

        # Ajusta pesos de evolução baseado na diferença top vs bottom
        for param_key in ['gamma', 'omega', 'eta']:
            if param_key in optimized.get('evolution', {}):
                top_evo = avg_component(top_30, 'evolution')
                bot_evo = avg_component(bottom_30, 'evolution')
                diff = top_evo - bot_evo
                # Ajuste incremental (máximo 5% por otimização)
                adjustment = min(max(diff * 0.05, -0.05), 0.05)
                optimized['evolution'][param_key] += adjustment
                optimized['evolution'][param_key] = max(0.05, min(optimized['evolution'][param_key], 1.0))

        # Ajusta pesos de sinergia
        if 'synergy' in optimized:
            top_syn = avg_component(top_30, 'synergy')
            bot_syn = avg_component(bottom_30, 'synergy')
            diff = top_syn - bot_syn
            adjustment = min(max(diff * 0.03, -0.03), 0.03)
            optimized['synergy']['alpha'] = max(0.2, min(optimized['synergy'].get('alpha', 0.5) + adjustment, 0.8))

        logger.info(f"Parameters optimized from {len(historic_performance)} records. Top30 avg E-Score: {avg_component(top_30, 'evolution'):.3f}")
        return optimized
