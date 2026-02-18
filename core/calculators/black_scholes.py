# core/calculators/black_scholes.py
import math
from typing import Dict, List, Tuple
from dataclasses import dataclass

@dataclass
class RealOption:
    """Opção real da empresa"""
    name: str
    value: float  # Valor presente do ativo
    cost: float   # Custo de exercício
    time: float   # Tempo até decisão (anos)
    volatility: float  # Volatilidade
    type: str  # 'call' ou 'put'

class BlackScholesCalculator:
    """
    Calculadora de opções reais usando Black-Scholes
    """
    
    def __init__(self):
        # Taxa livre de risco será buscada do market_context (BCB API real)
        # Este valor é apenas o fallback de último recurso
        self._fallback_rate = None
    
    def _norm_cdf(self, x):
        """Cumulative distribution function for the standard normal distribution"""
        return 0.5 * (1 + math.erf(x / math.sqrt(2)))

    def calculate_real_options(self,
                              company_data: Dict,
                              market_context: Dict) -> float:
        """
        Calcula valor total das opções reais da empresa
        """
        result = self.calculate_real_options_with_breakdown(company_data, market_context)
        return result['total']

    def calculate_real_options_with_breakdown(self,
                                              company_data: Dict,
                                              market_context: Dict) -> Dict:
        """
        Calcula valor total das opções reais com breakdown detalhado.
        Retorna dict com 'total' e 'breakdown' (lista de opções individuais).
        """
        options = []
        
        # 1. Opção de expansão
        if company_data.get('has_expansion_plan', False):
            options.append(RealOption(
                name='Expansão',
                value=company_data.get('expansion_value', 0),
                cost=company_data.get('expansion_cost', 0),
                time=company_data.get('expansion_time', 3),
                volatility=0.35,
                type='call'
            ))
        
        # 2. Opção de novos produtos
        if company_data.get('pipeline_value', 0) > 0:
            options.append(RealOption(
                name='Novos Produtos',
                value=company_data.get('pipeline_value', 0),
                cost=company_data.get('pipeline_cost', 0),
                time=company_data.get('pipeline_time', 2),
                volatility=0.40,
                type='call'
            ))
        
        # 3. Opção de internacionalização
        if company_data.get('international_plan', False):
            options.append(RealOption(
                name='Internacionalização',
                value=company_data.get('international_value', 0),
                cost=company_data.get('international_cost', 0),
                time=company_data.get('international_time', 4),
                volatility=0.45,
                type='call'
            ))
        
        # 4. Opção de abandono
        if company_data.get('salvage_value', 0) > 0:
            options.append(RealOption(
                name='Abandono',
                value=company_data.get('current_value', 0),
                cost=company_data.get('salvage_value', 0),
                time=1,
                volatility=0.30,
                type='put'
            ))
        
        # Calcula valor de cada opção com breakdown
        breakdown = []
        total_value = 0.0
        for option in options:
            option_value = self.calculate_option(option, market_context)
            total_value += option_value
            breakdown.append({
                'name': option.name,
                'value': option_value,
                'type': option.type,
                'volatility': option.volatility,
                'time_horizon': option.time,
            })
        
        # Se não há opções explícitas, gera estimativas baseadas nos dados da empresa
        if not breakdown:
            revenue = company_data.get('revenue', 100000)
            profit = company_data.get('profit', 10000)
            vol = market_context.get('volatility', 0.2)
            
            # Estima opção de expansão implícita
            exp_val = self._estimate_implicit_option(revenue, profit, vol, 'call', market_context)
            # Estima opção de pivot implícita
            pvt_val = self._estimate_implicit_option(revenue * 0.6, profit * 0.5, vol * 1.2, 'put', market_context)
            # Estima opção de abandono implícita
            abd_val = self._estimate_implicit_option(revenue * 0.3, profit * 0.3, vol * 0.8, 'put', market_context)
            
            total_value = exp_val + pvt_val + abd_val
            breakdown = [
                {'name': 'Expansão (Estimativa)', 'value': exp_val, 'type': 'call', 'volatility': vol, 'time_horizon': 3},
                {'name': 'Pivot (Estimativa)', 'value': pvt_val, 'type': 'put', 'volatility': vol * 1.2, 'time_horizon': 2},
                {'name': 'Abandono (Estimativa)', 'value': abd_val, 'type': 'put', 'volatility': vol * 0.8, 'time_horizon': 1},
            ]
        
        return {
            'total': total_value,
            'breakdown': breakdown,
        }

    def _estimate_implicit_option(self, asset_value: float, exercise_cost: float, 
                                   volatility: float, opt_type: str, market_context: Dict) -> float:
        """Estimates an implicit option value when explicit data is not provided."""
        if asset_value <= 0 or exercise_cost <= 0:
            return 0.0
        opt = RealOption(
            name='implicit',
            value=asset_value,
            cost=exercise_cost,
            time=2,
            volatility=max(volatility, 0.1),
            type=opt_type,
        )
        return self.calculate_option(opt, market_context)

    def _get_risk_free_rate(self, market_context: Dict) -> float:
        """Obtém taxa livre de risco real do market_context (BCB API)."""
        rate = market_context.get('interest_rate', 0)
        if rate > 0:
            return rate
        # Fallback: tenta buscar do BCB diretamente
        if self._fallback_rate is not None:
            return self._fallback_rate
        try:
            from core.market_data import MarketDataService
            svc = MarketDataService()
            macro = svc._get_macro_indicators()
            self._fallback_rate = macro['selic']
            return self._fallback_rate
        except:
            return 0.1075  # Último valor SELIC conhecido como último recurso

    def calculate_option(self,
                        option: RealOption,
                        market_context: Dict) -> float:
        """
        Calcula valor da opção usando Black-Scholes
        """
        
        # Usa taxa real do BCB
        r = self._get_risk_free_rate(market_context)
        
        if option.type == 'call':
            d1 = (math.log(max(option.value / max(option.cost, 0.01), 0.01)) + 
                  (r + option.volatility ** 2 / 2) * option.time) / \
                 (option.volatility * math.sqrt(option.time))
            d2 = d1 - option.volatility * math.sqrt(option.time)
            
            value = option.value * self._norm_cdf(d1) - \
                    option.cost * math.exp(-r * option.time) * self._norm_cdf(d2)
            
        elif option.type == 'put':
            d1 = (math.log(max(option.value / max(option.cost, 0.01), 0.01)) + 
                  (r + option.volatility ** 2 / 2) * option.time) / \
                 (option.volatility * math.sqrt(option.time))
            d2 = d1 - option.volatility * math.sqrt(option.time)
            
            value = option.cost * math.exp(-r * option.time) * self._norm_cdf(-d2) - \
                    option.value * self._norm_cdf(-d1)
        
        return max(value, 0)
