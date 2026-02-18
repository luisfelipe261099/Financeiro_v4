# core/v42_engine.py
import asyncio
import math
import random
import yaml
from typing import Dict, List, Optional, Union, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import logging
import os

from core.calculators.financial import FinancialCalculator
from core.calculators.synergies import SynergyCalculator
from core.calculators.timing import TimingCalculator
from core.calculators.complexity import ComplexityCalculator
from core.calculators.black_scholes import BlackScholesCalculator
from core.calculators.execution import ExecutionCalculator
from core.ml.learning import ContinuousLearning
from core.ml.prediction import PredictionEngine
from core.ml.optimization import ParameterOptimizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class CompanyProfile:
    """Perfil completo da empresa"""
    id: str
    name: str
    sector: str
    size: str
    location: str
    founded_year: int
    revenue: float
    profit: float
    employees: int
    market_cap: Optional[float]
    ticker: Optional[str]

@dataclass
class V42Score:
    """Score completo V4.2 - Enhanced for Revolutionary Report"""
    e_score: float
    classification: str
    components: Dict[str, float]
    synergies: Dict[str, float]       # Matrix of specific pairs
    timing: float
    timing_windows: Dict[str, Any]    # Status of each window
    complexity: float
    complexity_factors: Dict[str, float] # Breakdown of complexity
    real_options: float
    real_options_breakdown: List[Any] # List of valued options
    execution: float
    execution_factors: Dict[str, float] # Breakdown of execution
    timestamp: datetime
    confidence: float
    market_context: Dict[str, Any] # Contexto de mercado usado

class V42Engine:
    """
    Motor principal do framework V4.2
    Responsável por todos os cálculos e análises
    """
    
    def __init__(self, config_path: str = "config/development.yaml"):
        # Ensure config path exists or use default
        if not os.path.exists(config_path):
            self.config = self._get_default_config()
        else:
            self.config = self.load_config(config_path)
        
        # Inicializa calculadoras
        self.financial_calc = FinancialCalculator()
        self.synergy_calc = SynergyCalculator()
        self.timing_calc = TimingCalculator()
        self.complexity_calc = ComplexityCalculator()
        self.bs_calc = BlackScholesCalculator()
        self.execution_calc = ExecutionCalculator()
        
        # Inicializa ML
        self.learning_engine = ContinuousLearning()
        self.prediction_engine = PredictionEngine()
        self.optimizer = ParameterOptimizer()
        
        # Cache e estado
        self.cache = {}
        self.models = {}
        self.parameters = self.load_parameters()
        
        logger.info("V42Engine inicializado com sucesso (LITE MODE)")
    
    def _get_default_config(self) -> Dict:
        return {
            'environment': 'development',
            'api': {'port': 8000}
        }

    def load_config(self, config_path: str) -> Dict:
        """Carrega configuração"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except:
            return self._get_default_config()
    
    async def calculate_e_score(self, 
                               company_data: Dict,
                               market_context: Optional[Dict] = None,
                               historical_data: Any = None) -> V42Score:
        """
        Calcula E-Score completo V4.2
        """
        try:
            # 1. Normaliza dados da empresa
            normalized_data = self.normalize_company_data(company_data)
            
            # 2. Obtém contexto de mercado
            if not market_context:
                market_context = await self.get_market_context(normalized_data['sector'])
            
            # 3. Calcula componentes V4.2
            
            # Ψ - Indicadores transformados
            psi_scores = self.financial_calc.calculate_psi(normalized_data)
            
            # S - Sinergias
            synergy_matrix = self.synergy_calc.calculate_synergies(
                psi_scores, 
                normalized_data,
                market_context
            )
            synergy_score = self.synergy_calc.get_total_synergy(synergy_matrix)
            
            # T - Timing
            timing_score = self.timing_calc.calculate_timing(
                normalized_data,
                market_context,
                self.parameters['timing']
            )
            
            # C - Complexidade
            complexity_score = self.complexity_calc.calculate_complexity(
                normalized_data,
                synergy_matrix
            )
            
            # BS - Opções reais
            real_options_value = self.bs_calc.calculate_real_options(
                normalized_data,
                market_context
            )
            
            # X^δ - Execução
            execution_score = self.execution_calc.calculate_execution(
                normalized_data,
                historical_data,
                market_context
            )
            
            # 4. Calcula termo de evolução-fragilidade
            evolution_term = self.calculate_evolution_term(
                normalized_data,
                real_options_value
            )
            
            # 5. E-score final
            e_score = (
                synergy_score * 
                timing_score * 
                complexity_score * 
                evolution_term * 
                execution_score
            )
            
            # 6. Classificação
            classification = self.classify_e_score(e_score)
            
            # 7. Confiança da análise
            confidence = self.calculate_confidence(
                normalized_data,
                historical_data
            )
            
            # --- EXTRACT DETAILED BREAKDOWNS ---
            # Timing Windows
            app_timing = self.timing_calc.adapt_windows(normalized_data, market_context, self.parameters['timing'])
            # Since calculate_timing only returns a float, we need to manually inspect or modify calculate_timing to return details.
            # For now, we reconstruct the status here for the report.
            timing_details = {}
            for name, window in app_timing.items():
                prog = self.timing_calc.calculate_progress(window['metric'], normalized_data, window['threshold'])
                status = "ON_TRACK" if abs(prog - window.get('target_progress', 1.0)) < 0.2 else "OFF_TRACK"
                if prog > window.get('target_progress', 1.0) + 0.2: status = "AHEAD"
                timing_details[name] = {
                    "progress": prog,
                    "target": window.get('target_progress', 1.0),
                    "status": status,
                    "metric": window['metric']
                }

            # Complexity Factors breakdown (real data from calculator)
            complexity_result = self.complexity_calc.calculate_complexity_with_factors(
                normalized_data, synergy_matrix
            )
            complexity_factors = {
                k: v for k, v in complexity_result.items() if k != 'total'
            }

            # Real Options breakdown (real data from calculator)
            real_options_result = self.bs_calc.calculate_real_options_with_breakdown(
                normalized_data, market_context
            )
            real_options_breakdown = real_options_result['breakdown']

            # Execution Factors (real data from calculator)
            execution_result = self.execution_calc.calculate_execution_with_factors(
                normalized_data, historical_data, market_context
            )
            execution_factors = {
                k: v for k, v in execution_result.items() if k != 'total'
            }

            # 8. Aprendizado com resultado
            self.learning_engine.learn_from_analysis(
                company_data,
                {
                    'e_score': e_score,
                    'components': {
                        'synergy': synergy_score,
                        'timing': timing_score,
                        'complexity': complexity_score,
                        'evolution': evolution_term,
                        'execution': execution_score
                    }
                },
                confidence
            )
            
            return V42Score(
                e_score=e_score,
                classification=classification,
                components={
                    'synergy': synergy_score,
                    'timing': timing_score,
                    'complexity': complexity_score,
                    'evolution': evolution_term,
                    'execution': execution_score
                },
                synergies=synergy_matrix,
                timing=timing_score,
                timing_windows=timing_details,
                complexity=complexity_score,
                complexity_factors=complexity_factors,
                real_options=real_options_value,
                real_options_breakdown=real_options_breakdown,
                execution=execution_score,
                execution_factors=execution_factors,
                timestamp=datetime.now(),
                confidence=confidence,
                market_context=market_context
            )
            
        except Exception as e:
            logger.error(f"Erro no cálculo do E-Score: {e}")
            raise
    
    def calculate_evolution_term(self, 
                                company_data: Dict,
                                real_options_value: float) -> float:
        """Calcula termo de evolução vs fragilidade"""
        
        # I_evo - Inovação
        innovation_score = self.calculate_innovation_score(company_data)
        
        # R - Fragilidade
        fragility_score = self.calculate_fragility_score(company_data)
        
        # Parâmetros calibrados
        gamma = self.parameters['evolution']['gamma']
        omega = self.parameters['evolution']['omega']
        eta = self.parameters['evolution']['eta']
        
        # BS normalizado
        bs_norm = real_options_value / max(company_data.get('revenue', 1), 1)
        
        evolution_term = 1 + gamma * innovation_score + omega * bs_norm - eta * fragility_score
        
        return max(evolution_term, 0.1)  # Limite inferior
    
    def calculate_innovation_score(self, company_data: Dict) -> float:
        """Calcula score de inovação baseado nos dados reais"""
        
        # R&D / Receita
        rd_ratio = company_data.get('rd_expense', 0) / max(company_data.get('revenue', 1), 1)
        
        # Novos produtos
        new_products = company_data.get('new_products_last_year', 0)
        product_score = min(new_products / 10, 1)  # 10+ produtos = 1.0
        
        # Patentes
        patents = company_data.get('patents_filed', 0)
        patent_score = min(patents / 5, 1)  # 5+ patentes = 1.0
        
        # Difusão de inovação — derivada dos dados da empresa
        # Empresas com R&D alto, muitos produtos e patentes têm alta difusão
        diffusion = company_data.get('innovation_diffusion', None)
        if diffusion is None:
            # Estima difusão a partir dos indicadores disponíveis
            diffusion = min(1.0, rd_ratio * 5 + product_score * 0.3 + patent_score * 0.2)
        
        innovation_score = (
            0.4 * rd_ratio * 10 +  # Normaliza R&D 0-10% -> 0-1
            0.3 * product_score +
            0.2 * patent_score +
            0.1 * diffusion
        )
        
        return min(innovation_score, 1.0)
    
    def calculate_fragility_score(self, company_data: Dict) -> float:
        """Calcula score de fragilidade estrutural baseado nos dados reais"""
        
        # Volatilidade EBITDA — derivada dos dados financeiros
        ebitda_vol = company_data.get('ebitda_volatility', None)
        if ebitda_vol is None:
            # Estima volatilidade a partir da margem e setor
            margin = company_data.get('margin', 0)
            revenue = float(company_data.get('revenue', 0))
            profit = float(company_data.get('profit', 0))
            if revenue > 0:
                actual_margin = profit / revenue
                # Margens baixas ou negativas = alta volatilidade
                ebitda_vol = max(0.05, 0.4 - actual_margin * 0.8)
            else:
                ebitda_vol = 0.4  # Sem receita = alta fragilidade
        
        # Alavancagem operacional — derivada da estrutura de custos
        operating_leverage = company_data.get('operating_leverage', None)
        if operating_leverage is None:
            debt = float(company_data.get('debt', 0))
            equity = float(company_data.get('equity', 0))
            revenue = float(company_data.get('revenue', 0))
            if equity > 0:
                operating_leverage = 1.0 + (debt / equity) * 0.5
            elif revenue > 0:
                # Sem dados de dívida: usa porte como proxy (empresas maiores = mais alavancadas)
                employees = int(company_data.get('employees', 10))
                operating_leverage = 1.0 + min(employees / 1000, 1.5)
            else:
                operating_leverage = 1.5
        
        # Risco sistêmico — derivado do contexto de mercado
        systemic_risk = company_data.get('systemic_risk', None)
        if systemic_risk is None:
            # Usa volatilidade do setor e market share como proxy
            market_share = float(company_data.get('market_share', 0.05))
            years = float(company_data.get('years_in_market', 1))
            # Empresas novas e com pouco market share = mais expostas
            systemic_risk = max(0.1, 0.6 - market_share * 2 - min(years / 30, 0.2))
        
        fragility = ebitda_vol * operating_leverage * systemic_risk
        
        return min(fragility, 1.0)
    
    def classify_e_score(self, e_score: float) -> str:
        """Classifica E-score"""
        if e_score > 0.90:
            return "SINGULARITY"
        elif e_score > 0.75:
            return "SUPERNOVA"
        elif e_score > 0.60:
            return "NOVA"
        elif e_score > 0.40:
            return "MAIN_SEQUENCE"
        elif e_score > 0.25:
            return "DWARF"
        else:
            return "BLACK_HOLE"
    
    def calculate_confidence(self, 
                           company_data: Dict,
                           historical_data: Any) -> float:
        """Calcula confiança da análise baseado na completude dos dados."""
        
        # Campos que influenciam a confiança (quanto mais dados, mais confiança)
        all_fields = [
            'revenue', 'profit', 'employees', 'rd_expense', 'market_share',
            'years_in_market', 'sector', 'margin', 'ebitda', 'roic',
            'revenue_growth', 'operational_efficiency', 'agility_score',
            'has_expansion_plan', 'expansion_value', 'expansion_cost',
            'new_products_last_year', 'patents_filed', 'equity', 'debt'
        ]
        
        present = sum(1 for f in all_fields if company_data.get(f) not in (None, 0, '', False))
        data_ratio = present / len(all_fields)
        
        # Base de confiança proporcional aos dados disponíveis (50% a 90%)
        confidence = 0.50 + data_ratio * 0.40
        
        # Bonus para dados históricos
        if historical_data:
            confidence += 0.05
        
        # Bonus para empresas com mais tempo de mercado (dados mais estáveis)
        years = company_data.get('years_in_market', 0)
        if years >= 10:
            confidence += 0.04
        elif years >= 5:
            confidence += 0.02
        
        return min(confidence, 0.99)
    
    async def get_market_context(self, sector: str) -> Dict:
        """Obtém contexto de mercado (Benchmarks Reais via Yahoo Finance)"""
        try:
            from core.market_data import MarketDataService
            if not hasattr(self, 'market_service'):
                self.market_service = MarketDataService()
            
            return self.market_service.get_sector_benchmark(sector)
        except Exception as e:
            logger.error(f"Falha ao carregar MarketDataService: {e}")
            # Tries to at least get macro data from BCB even if market service fails
            try:
                from core.market_data import MarketDataService
                svc = MarketDataService()
                return svc._get_fallback_benchmark(sector)
            except:
                return {
                    'sector': sector,
                    'sector_growth': 0.05,
                    'avg_margin': 0.10,
                    'volatility': 0.20,
                    'competition_index': 0.5,
                    'source': 'OFFLINE (Last Resort Fallback)'
                }
    
    def normalize_company_data(self, data: Dict) -> Dict:
        """Normaliza dados da empresa"""
        
        normalized = data.copy()
        
        # Converte para float
        for key in ['revenue', 'profit', 'market_cap', 'rd_expense']:
            if key in normalized:
                try:
                    normalized[key] = float(normalized[key])
                except:
                    normalized[key] = 0.0
        
        # Calcula derivados
        if normalized.get('revenue', 0) > 0:
            normalized['margin'] = normalized.get('profit', 0) / normalized['revenue']
        else:
            normalized['margin'] = 0.0
        
        return normalized
    
    def load_parameters(self) -> Dict:
        """Carrega parâmetros calibrados de arquivo externo ou usa padrão"""
        
        # 1. Tentar carregar de core/config/parameters.yaml
        param_path = os.path.join(os.path.dirname(__file__), "config", "parameters.yaml")
        if os.path.exists(param_path):
            try:
                with open(param_path, 'r', encoding='utf-8') as f:
                    params = yaml.safe_load(f)
                    if params:
                        logger.info("V42Engine: Parâmetros carregados de parameters.yaml")
                        return params
            except Exception as e:
                logger.warning(f"V42Engine: Falha ao carregar parameters.yaml: {e}")

        # 2. Fallback: Parâmetros padrão (Seguros para público)
        logger.info("V42Engine: Usando parâmetros padrão (Fallback)")
        return {
            'timing': {
                'profitability_window': 12,
                'diversification_window': 24,
                'scale_window': 36,
                'innovation_window': 12
            },
            'evolution': {
                'gamma': 0.5,
                'omega': 0.1,
                'eta': 0.5
            },
            'synergy': {
                'alpha': 0.4,
                'beta_base': 0.3
            },
            'execution': {
                'beat_weight': 0.25,
                'roic_weight': 0.25,
                'efficiency_weight': 0.25,
                'agility_weight': 0.25
            }
        }

# Global instance
v42_engine = V42Engine()

