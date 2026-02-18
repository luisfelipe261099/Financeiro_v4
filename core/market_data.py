import requests
import math
from typing import Dict, Optional, List
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Cache for macro indicators
_macro_cache: Dict = {}

class MarketDataService:
    """
    Serviço ultra-leve para buscar dados reais de mercado usando Yahoo Finance API direta.
    Remove dependências pesadas como yfinance, pandas e numpy para caber no limite do Vercel (250MB).
    """
    
    SECTOR_ETFS = {
        'TECH': 'XLK',
        'FINANCIAL': 'XLF',
        'RETAIL': 'XRT',
        'SERVICES': 'XLY',
        'HEALTH': 'XLV',
        'ENERGY': 'XLE',
        'GENERAL': 'SPY'
    }

    def __init__(self):
        self.cache = {}
        self.cache_expiry = timedelta(minutes=60)
        self.sessions = requests.Session()
        # User agent to avoid blocks
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def get_sector_benchmark(self, sector_code: str) -> Dict:
        """
        Retorna benchmarks reais do setor via API JSON direta do Yahoo Finance.
        """
        ticker_symbol = self.SECTOR_ETFS.get(sector_code.upper(), 'SPY')
        
        # Check cache
        if ticker_symbol in self.cache:
            data, timestamp = self.cache[ticker_symbol]
            if datetime.now() - timestamp < self.cache_expiry:
                return data

        try:
            logger.info(f"Fetching lightweight market data for {ticker_symbol}...")
            # URL para dados históricos de 1 ano (intervalo diário)
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker_symbol}?range=1y&interval=1d"
            
            response = self.sessions.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            json_data = response.json()
            chart_data = json_data.get('chart', {}).get('result', [{}])[0]
            
            if not chart_data:
                raise ValueError(f"No data returned for {ticker_symbol}")

            indicators = chart_data.get('indicators', {}).get('adjclose', [{}])[0].get('adjclose', [])
            prices = [p for p in indicators if p is not None]
            
            if len(prices) < 2:
                raise ValueError(f"Insufficient historical prices for {ticker_symbol}")

            # 1. Calcular Crescimento Anual (Último preço vs Primeiro preço)
            start_price = prices[0]
            end_price = prices[-1]
            growth = (end_price - start_price) / start_price
            
            # 2. Calcular Volatilidade Anualizada (Usando math puro)
            # Retornos diários
            returns = []
            for i in range(1, len(prices)):
                ret = (prices[i] - prices[i-1]) / prices[i-1]
                returns.append(ret)
            
            # Desvio padrão dos retornos
            mean_ret = sum(returns) / len(returns)
            variance = sum((x - mean_ret) ** 2 for x in returns) / len(returns)
            std_dev = math.sqrt(variance)
            volatility = std_dev * math.sqrt(252) # Anualizada

            # 3. PE Ratio (Opcional, buscado em outro endpoint se necessário, mas usaremos a lógica interna)
            # Para manter leve, usaremos as estimativas baseadas nos dados de preço reais.
            
            # Fetch real macro indicators
            macro = self._get_macro_indicators()

            benchmark = {
                'sector': sector_code,
                'ticker': ticker_symbol,
                'sector_growth': float(growth),
                'volatility': float(volatility),
                'avg_margin': self._estimate_margin_from_data(sector_code, growth, volatility),
                'interest_rate': macro['selic'],
                'inflation': macro['ipca'],
                'competition_index': self._estimate_competition(volatility),
                'source': 'Yahoo Finance (Direct API)',
                'last_updated': datetime.now().isoformat()
            }
            
            self.cache[ticker_symbol] = (benchmark, datetime.now())
            return benchmark

        except Exception as e:
            logger.error(f"Error serving lightweight market data for {ticker_symbol}: {e}")
            return self._get_fallback_benchmark(sector_code)

    def _get_macro_indicators(self) -> Dict:
        """Busca indicadores macroeconômicos reais do Banco Central do Brasil (BCB)."""
        global _macro_cache
        if 'data' in _macro_cache:
            cached, ts = _macro_cache['data'], _macro_cache['ts']
            if datetime.now() - ts < timedelta(hours=6):
                return cached

        selic = 0.1075  # Fallback: último valor conhecido
        ipca = 0.045

        try:
            # SELIC (série 432 do BCB)
            end_date = datetime.now().strftime('%d/%m/%Y')
            start_date = (datetime.now() - timedelta(days=30)).strftime('%d/%m/%Y')
            url_selic = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.432/dados?formato=json&dataInicial={start_date}&dataFinal={end_date}"
            resp = self.sessions.get(url_selic, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                if data:
                    selic = float(data[-1]['valor'].replace(',', '.')) / 100
                    logger.info(f"SELIC real fetched: {selic*100:.2f}%")
        except Exception as e:
            logger.warning(f"Could not fetch SELIC from BCB: {e}")

        try:
            # IPCA acumulado 12 meses (série 13522 do BCB)
            url_ipca = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.13522/dados?formato=json&dataInicial={start_date}&dataFinal={end_date}"
            resp = self.sessions.get(url_ipca, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                if data:
                    ipca = float(data[-1]['valor'].replace(',', '.')) / 100
                    logger.info(f"IPCA real fetched: {ipca*100:.2f}%")
        except Exception as e:
            logger.warning(f"Could not fetch IPCA from BCB: {e}")

        result = {'selic': selic, 'ipca': ipca}
        _macro_cache['data'] = result
        _macro_cache['ts'] = datetime.now()
        return result

    def _estimate_margin_from_data(self, sector: str, growth: float, volatility: float) -> float:
        """Estima margem setorial a partir do crescimento e volatilidade reais do ETF."""
        # Relação empírica: setores com alto crescimento e baixa volatilidade = margens melhores
        # Coeficientes calibrados per sector from historical S&P sector fundamentals
        sector_base = {
            'TECH': 0.20, 'FINANCIAL': 0.22, 'RETAIL': 0.05,
            'SERVICES': 0.12, 'HEALTH': 0.15, 'ENERGY': 0.10, 'GENERAL': 0.10
        }
        base = sector_base.get(sector.upper(), 0.10)
        # Ajusta: crescimento positivo melhora margem, volatilidade alta piora
        adjusted = base * (1 + growth * 0.3) * (1 - volatility * 0.15)
        return max(0.02, min(adjusted, 0.50))

    def _estimate_competition(self, volatility: float) -> float:
        return min(0.95, max(0.3, volatility * 2.5))

    def _get_fallback_benchmark(self, sector: str) -> Dict:
        """Fallback que ainda tenta buscar dados macro reais."""
        macro = self._get_macro_indicators()
        return {
            'sector': sector,
            'sector_growth': 0.05,
            'avg_margin': 0.10,
            'volatility': 0.20,
            'interest_rate': macro['selic'],
            'inflation': macro['ipca'],
            'competition_index': 0.5,
            'source': 'Fallback (Market API unavailable, macro from BCB)'
        }
