# core/calculators/financial.py
from typing import Dict

class FinancialCalculator:
    """Calculadora de indicadores financeiros transformados (Psi)"""
    
    def calculate_psi(self, company_data: Dict) -> Dict[str, float]:
        """
        Calcula indicadores transformados Ψ
        Normaliza indicadores para escala 0-1
        """
        psi = {}
        
        # Margem (0-50% -> 0-1)
        psi['margin'] = min(company_data.get('margin', 0) / 0.5, 1.0)
        
        # Crescimento de Receita (0-100% -> 0-1)
        psi['revenue_growth'] = min(company_data.get('revenue_growth', 0) / 1.0, 1.0)
        
        # ROIC (0-40% -> 0-1) — Calculado dos dados reais
        roic = company_data.get('roic', 0)
        if roic == 0:
            # Estima ROIC = Lucro / Capital Investido (Equity + Dívida)
            profit = float(company_data.get('profit', 0))
            equity = float(company_data.get('equity', 0))
            debt = float(company_data.get('debt', 0))
            invested = equity + debt
            if invested > 0:
                roic = profit / invested
            else:
                # Usa margem como proxy: ROIC ~ margem * turnover assumido
                revenue = float(company_data.get('revenue', 1))
                roic = (profit / max(revenue, 1)) * 1.5  # Turnover médio ~1.5x
        psi['roic'] = min(max(roic, 0) / 0.4, 1.0)
        
        # EBITDA/Receita (0-40% -> 0-1) — Calculado dos dados reais
        revenue = company_data.get('revenue', 1)
        ebitda = company_data.get('ebitda', 0)
        if ebitda == 0:
            # Reconstrói EBITDA: Profit + Depreciation + Amortization + Interest + Tax
            profit = float(company_data.get('profit', 0))
            depreciation = float(company_data.get('depreciation', 0))
            interest = float(company_data.get('interest_expense', 0))
            tax = float(company_data.get('tax_expense', 0))
            ebitda = profit + depreciation + interest + tax
            if ebitda == 0 and profit > 0:
                # Mínimo: Usa margem_ebitda = margem_líquida * fator setorial
                sector = company_data.get('sector', 'GENERAL')
                sector_mult = {'TECH': 1.4, 'FINANCIAL': 1.3, 'RETAIL': 1.6, 'SERVICES': 1.35, 'HEALTH': 1.5}.get(sector, 1.3)
                ebitda = profit * sector_mult
        if revenue > 0:
            psi['ebitda_margin'] = min((ebitda / revenue) / 0.4, 1.0)
        else:
            psi['ebitda_margin'] = 0.0
        
        return psi
