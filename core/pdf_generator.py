# core/pdf_generator.py
from fpdf import FPDF
from io import BytesIO
from datetime import datetime
import math

class PDFGenerator:
    """
    Gera relatórios executivos premium em PDF com estilização profissional V4.2 usando FPDF2 (Pure Python).
    """

    # Color palette
    PRIMARY = (79, 70, 229)       # #4f46e5 Indigo
    PRIMARY_LIGHT = (139, 92, 246) # #8b5cf6 Purple
    TEXT_DARK = (30, 41, 59)       # #1e293b
    TEXT_MID = (100, 116, 139)     # #64748b
    TEXT_LIGHT = (148, 163, 184)   # #94a3b8
    BG_LIGHT = (248, 250, 252)    # #f8fafc
    BG_CARD = (241, 245, 249)     # #f1f5f9
    GREEN = (16, 185, 129)        # #10b981
    RED = (239, 68, 68)           # #ef4444
    AMBER = (245, 158, 11)        # #f59e0b
    BLUE = (59, 130, 246)         # #3b82f6
    WHITE = (255, 255, 255)

    CLASSIFICATION_COLORS = {
        "SINGULARITY": (139, 92, 246),
        "SUPERNOVA": (16, 185, 129),
        "NOVA": (59, 130, 246),
        "MAIN_SEQUENCE": (245, 158, 11),
        "DWARF": (239, 68, 68),
        "BLACK_HOLE": (30, 41, 59),
    }

    @staticmethod
    def generate_executive_report(analysis_data: dict) -> BytesIO:
        """
        Cria um PDF executivo premium a partir dos dados de análise V4.2.
        """
        gen = PDFGenerator()
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=20)

        timestamp = datetime.now().strftime("%d/%m/%Y %H:%M")
        e_score = analysis_data.get("e_score", 0)
        e_score_pct = e_score * 100
        classification = analysis_data.get("classification", "N/A")
        company_name = analysis_data.get("company_name", "Empresa Analisada")
        confidence = analysis_data.get("confidence", 0) * 100
        cls_color = gen.CLASSIFICATION_COLORS.get(classification, gen.PRIMARY)

        # ======== PAGE 1: Cover + Score + Components ========
        pdf.add_page()
        gen._draw_header(pdf, timestamp)

        # Company Name
        pdf.set_font('helvetica', 'B', 18)
        pdf.set_text_color(*gen.TEXT_DARK)
        pdf.cell(0, 12, company_name, ln=True, align='L')
        pdf.ln(4)

        # --- E-Score Box ---
        box_y = pdf.get_y()
        pdf.set_fill_color(*gen.BG_LIGHT)
        pdf.rect(10, box_y, 190, 50, 'F')

        # Score number
        pdf.set_xy(10, box_y + 3)
        pdf.set_font('helvetica', 'B', 9)
        pdf.set_text_color(*gen.TEXT_MID)
        pdf.cell(95, 5, '  E-SCORE DE RESILIÊNCIA V4.2', align='L')
        pdf.cell(95, 5, 'CLASSIFICAÇÃO', align='R')
        pdf.ln(8)

        pdf.set_xy(10, box_y + 12)
        pdf.set_font('helvetica', 'B', 42)
        pdf.set_text_color(*cls_color)
        pdf.cell(95, 25, f'  {e_score_pct:.1f}', align='L')
        pdf.set_font('helvetica', 'B', 22)
        pdf.cell(95, 25, classification + '  ', align='R')
        pdf.ln(8)

        # Confidence bar
        pdf.set_xy(12, box_y + 38)
        pdf.set_font('helvetica', '', 8)
        pdf.set_text_color(*gen.TEXT_MID)
        pdf.cell(25, 5, f'Confiança: {confidence:.0f}%')
        bar_x = pdf.get_x() + 2
        bar_y = pdf.get_y() + 1
        pdf.set_fill_color(226, 232, 240)
        pdf.rect(bar_x, bar_y, 80, 3, 'F')
        pdf.set_fill_color(*gen.GREEN)
        pdf.rect(bar_x, bar_y, max(80 * (confidence / 100), 1), 3, 'F')

        pdf.set_y(box_y + 55)

        # --- Components Table ---
        pdf.set_font('helvetica', 'B', 14)
        pdf.set_text_color(*gen.TEXT_DARK)
        pdf.cell(0, 12, 'Decomposição dos Componentes V4.2', ln=True)

        components = analysis_data.get("components", {})
        comp_labels = {
            'synergy': ('Sinergia (S)', gen.PRIMARY_LIGHT),
            'timing': ('Timing (T)', gen.BLUE),
            'complexity': ('Complexidade (C)', gen.AMBER),
            'evolution': ('Evolução (Evo)', gen.GREEN),
            'execution': ('Execução (X^δ)', gen.RED),
        }

        # Table header
        pdf.set_font('helvetica', 'B', 9)
        pdf.set_fill_color(*gen.BG_CARD)
        pdf.set_text_color(*gen.TEXT_DARK)
        pdf.cell(60, 8, '  Componente', 1, 0, 'L', True)
        pdf.cell(25, 8, 'Score', 1, 0, 'C', True)
        pdf.cell(105, 8, 'Barra Visual', 1, 1, 'C', True)

        pdf.set_font('helvetica', '', 9)
        for key, (label, color) in comp_labels.items():
            val = components.get(key, 0)
            pdf.set_text_color(*gen.TEXT_DARK)
            pdf.cell(60, 8, f'  {label}', 1)
            pdf.cell(25, 8, f'{val:.3f}', 1, 0, 'C')

            # Draw bar inside last cell
            bar_cell_x = pdf.get_x()
            bar_cell_y = pdf.get_y()
            pdf.cell(105, 8, '', 1, 1)
            # Draw bar
            pdf.set_fill_color(226, 232, 240)
            pdf.rect(bar_cell_x + 2, bar_cell_y + 2, 100, 4, 'F')
            pdf.set_fill_color(*color)
            bar_w = max(min(val, 1.5) / 1.5 * 100, 1)
            pdf.rect(bar_cell_x + 2, bar_cell_y + 2, bar_w, 4, 'F')

        pdf.ln(8)

        # --- Synergies Section ---
        synergies = analysis_data.get("synergies", {})
        if synergies:
            pdf.set_font('helvetica', 'B', 14)
            pdf.set_text_color(*gen.TEXT_DARK)
            pdf.cell(0, 12, 'Matriz de Sinergias', ln=True)

            pdf.set_font('helvetica', 'B', 9)
            pdf.set_fill_color(*gen.BG_CARD)
            pdf.cell(120, 8, '  Par de Componentes', 1, 0, 'L', True)
            pdf.cell(35, 8, 'Índice', 1, 0, 'C', True)
            pdf.cell(35, 8, 'Nível', 1, 1, 'C', True)

            pdf.set_font('helvetica', '', 9)
            for pair, value in list(synergies.items())[:8]:
                level = 'ALTO' if value > 0.7 else ('MÉDIO' if value > 0.4 else 'BAIXO')
                level_color = gen.GREEN if value > 0.7 else (gen.AMBER if value > 0.4 else gen.RED)
                pdf.set_text_color(*gen.TEXT_DARK)
                pdf.cell(120, 8, f'  {pair}', 1)
                pdf.cell(35, 8, f'{value*100:.1f}%', 1, 0, 'C')
                pdf.set_text_color(*level_color)
                pdf.set_font('helvetica', 'B', 9)
                pdf.cell(35, 8, level, 1, 1, 'C')
                pdf.set_font('helvetica', '', 9)

        # ======== PAGE 2: Timing + Real Options + Market ========
        pdf.add_page()
        gen._draw_header(pdf, timestamp)

        # --- Timing Windows ---
        timing_windows = analysis_data.get("timing_windows", {})
        if timing_windows:
            pdf.set_font('helvetica', 'B', 14)
            pdf.set_text_color(*gen.TEXT_DARK)
            pdf.cell(0, 12, 'Janelas de Timing Estratégico', ln=True)

            pdf.set_font('helvetica', 'B', 9)
            pdf.set_fill_color(*gen.BG_CARD)
            pdf.cell(55, 8, '  Janela', 1, 0, 'L', True)
            pdf.cell(35, 8, 'Progresso', 1, 0, 'C', True)
            pdf.cell(35, 8, 'Meta', 1, 0, 'C', True)
            pdf.cell(30, 8, 'Status', 1, 0, 'C', True)
            pdf.cell(35, 8, 'Métrica', 1, 1, 'C', True)

            pdf.set_font('helvetica', '', 9)
            for name, data in timing_windows.items():
                status = data.get('status', 'N/A')
                status_color = gen.GREEN if status == 'AHEAD' else (gen.BLUE if status == 'ON_TRACK' else gen.RED)
                
                pdf.set_text_color(*gen.TEXT_DARK)
                pdf.cell(55, 8, f'  {name.replace("_", " ").title()}', 1)
                pdf.cell(35, 8, f'{data.get("progress", 0)*100:.0f}%', 1, 0, 'C')
                pdf.cell(35, 8, f'{data.get("target", 0)*100:.0f}%', 1, 0, 'C')
                pdf.set_text_color(*status_color)
                pdf.set_font('helvetica', 'B', 9)
                pdf.cell(30, 8, status.replace('_', ' '), 1, 0, 'C')
                pdf.set_font('helvetica', '', 9)
                pdf.set_text_color(*gen.TEXT_MID)
                pdf.cell(35, 8, data.get('metric', ''), 1, 1, 'C')
            pdf.ln(6)

        # --- Real Options ---
        real_options = analysis_data.get("real_options_breakdown", [])
        if real_options:
            pdf.set_font('helvetica', 'B', 14)
            pdf.set_text_color(*gen.TEXT_DARK)
            pdf.cell(0, 12, 'Avaliação de Opções Reais (Black-Scholes)', ln=True)

            total_rv = sum(opt.get('value', 0) for opt in real_options)

            pdf.set_font('helvetica', 'B', 9)
            pdf.set_fill_color(*gen.BG_CARD)
            pdf.cell(70, 8, '  Opção Estratégica', 1, 0, 'L', True)
            pdf.cell(30, 8, 'Tipo', 1, 0, 'C', True)
            pdf.cell(45, 8, 'Valuation (R$)', 1, 0, 'C', True)
            pdf.cell(45, 8, '% do Total', 1, 1, 'C', True)

            pdf.set_font('helvetica', '', 9)
            for opt in real_options:
                pct = (opt['value'] / total_rv * 100) if total_rv > 0 else 0
                pdf.set_text_color(*gen.TEXT_DARK)
                pdf.cell(70, 8, f"  {opt['name']}", 1)
                type_color = gen.GREEN if opt['type'] == 'call' else gen.RED
                pdf.set_text_color(*type_color)
                pdf.set_font('helvetica', 'B', 9)
                pdf.cell(30, 8, opt['type'].upper(), 1, 0, 'C')
                pdf.set_text_color(*gen.TEXT_DARK)
                pdf.set_font('helvetica', '', 9)
                pdf.cell(45, 8, f"R$ {opt['value']:,.0f}", 1, 0, 'C')
                pdf.cell(45, 8, f'{pct:.1f}%', 1, 1, 'C')

            # Total row
            pdf.set_font('helvetica', 'B', 9)
            pdf.set_fill_color(*gen.BG_CARD)
            pdf.cell(100, 8, '  VALOR TOTAL DAS OPÇÕES REAIS', 1, 0, 'L', True)
            pdf.set_text_color(*gen.GREEN)
            pdf.cell(45, 8, f'R$ {total_rv:,.0f}', 1, 0, 'C', True)
            pdf.cell(45, 8, '100%', 1, 1, 'C', True)
            pdf.ln(6)

        # --- Complexity & Execution Factors ---
        complexity_factors = analysis_data.get("complexity_factors", {})
        execution_factors = analysis_data.get("execution_factors", {})

        if complexity_factors or execution_factors:
            pdf.set_font('helvetica', 'B', 14)
            pdf.set_text_color(*gen.TEXT_DARK)
            pdf.cell(0, 12, 'Fatores de Complexidade e Execução', ln=True)

            col_w = 95
            start_y = pdf.get_y()

            if complexity_factors:
                pdf.set_font('helvetica', 'B', 10)
                pdf.set_text_color(*gen.AMBER)
                pdf.cell(col_w, 8, 'Complexidade', ln=True)

                factor_labels = {
                    'structural': 'Integração Técnica',
                    'market': 'Escala Organizacional',
                    'organizational': 'Sinergia Média',
                    'tech_integration': 'Integração Técnica',
                    'size_complexity': 'Escala Organizacional',
                    'synergy_avg': 'Sinergia Média',
                }
                pdf.set_font('helvetica', '', 9)
                for key, val in complexity_factors.items():
                    label = factor_labels.get(key, key.replace('_', ' ').title())
                    pdf.set_text_color(*gen.TEXT_DARK)
                    pdf.cell(60, 7, f'  {label}')
                    pdf.cell(35, 7, f'{val:.3f}', ln=True)
                pdf.ln(3)

            if execution_factors:
                pdf.set_font('helvetica', 'B', 10)
                pdf.set_text_color(*gen.RED)
                pdf.cell(col_w, 8, 'Execução', ln=True)

                factor_labels = {
                    'agility': 'Agilidade',
                    'efficiency': 'Eficiência Operacional',
                    'beat_rate': 'Taxa de Batimento de Metas',
                    'delta': 'Expoente Delta (Market Share)',
                }
                pdf.set_font('helvetica', '', 9)
                for key, val in execution_factors.items():
                    label = factor_labels.get(key, key.replace('_', ' ').title())
                    pdf.set_text_color(*gen.TEXT_DARK)
                    pdf.cell(60, 7, f'  {label}')
                    pdf.cell(35, 7, f'{val:.3f}', ln=True)
            pdf.ln(6)

        # --- Market Context ---
        market = analysis_data.get("market_context", {})
        if market:
            pdf.set_font('helvetica', 'B', 14)
            pdf.set_text_color(*gen.TEXT_DARK)
            pdf.cell(0, 12, 'Contexto de Mercado Real', ln=True)

            pdf.set_fill_color(236, 253, 245)  # emerald bg
            box_y = pdf.get_y()
            pdf.rect(10, box_y, 190, 30, 'F')

            pdf.set_xy(14, box_y + 3)
            items = [
                ('Setor', market.get('sector', 'N/A')),
                ('Volatilidade', f"{market.get('volatility', 0)*100:.1f}%"),
                ('Crescimento', f"{market.get('sector_growth', 0)*100:.1f}%"),
                ('Margem Média', f"{market.get('avg_margin', 0)*100:.1f}%"),
                ('Fonte', market.get('source', 'N/A')),
            ]
            for label, val in items:
                pdf.set_font('helvetica', 'B', 8)
                pdf.set_text_color(*gen.TEXT_MID)
                pdf.cell(38, 5, label)
            pdf.ln()
            pdf.set_x(14)
            for label, val in items:
                pdf.set_font('helvetica', 'B', 10)
                pdf.set_text_color(*gen.TEXT_DARK)
                pdf.cell(38, 7, str(val))
            pdf.set_y(box_y + 35)

        # ======== PAGE 3: Insights ========
        pdf.add_page()
        gen._draw_header(pdf, timestamp)

        pdf.set_font('helvetica', 'B', 14)
        pdf.set_text_color(*gen.TEXT_DARK)
        pdf.cell(0, 12, 'Insights Estratégicos IA', ln=True)
        pdf.ln(2)

        insights = analysis_data.get("insights", [])
        icons_labels = [
            ('SINGULARIDADE', gen.PRIMARY_LIGHT),
            ('OPORTUNIDADE', gen.GREEN),
            ('EXECUÇÃO', gen.BLUE),
            ('ESTRATÉGIA', gen.AMBER),
            ('RISCO', gen.RED),
        ]
        for i, insight in enumerate(insights):
            label, color = icons_labels[i % len(icons_labels)]
            box_y = pdf.get_y()

            # Colored left bar
            pdf.set_fill_color(*color)
            pdf.rect(10, box_y, 3, 18, 'F')

            # Background
            pdf.set_fill_color(*gen.BG_LIGHT)
            pdf.rect(13, box_y, 187, 18, 'F')

            # Label
            pdf.set_xy(16, box_y + 1)
            pdf.set_font('helvetica', 'B', 7)
            pdf.set_text_color(*color)
            pdf.cell(0, 4, label)

            # Content
            pdf.set_xy(16, box_y + 6)
            pdf.set_font('helvetica', '', 9)
            pdf.set_text_color(*gen.TEXT_DARK)
            pdf.multi_cell(180, 4, insight)
            pdf.set_y(max(pdf.get_y(), box_y + 20))
            pdf.ln(2)

        # --- Summary Box ---
        pdf.ln(8)
        pdf.set_fill_color(*gen.BG_CARD)
        sum_y = pdf.get_y()
        pdf.rect(10, sum_y, 190, 35, 'F')

        pdf.set_xy(14, sum_y + 4)
        pdf.set_font('helvetica', 'B', 11)
        pdf.set_text_color(*gen.PRIMARY)
        pdf.cell(0, 6, 'RESUMO EXECUTIVO', ln=True)

        pdf.set_x(14)
        pdf.set_font('helvetica', '', 9)
        pdf.set_text_color(*gen.TEXT_DARK)
        summary = (
            f"A empresa {company_name} obteve E-Score de {e_score_pct:.1f}/100 "
            f"(classificação {classification}) com {confidence:.0f}% de confiança preditiva. "
        )
        components_list = analysis_data.get("components", {})
        if components_list:
            best = max(components_list.items(), key=lambda x: x[1])
            worst = min(components_list.items(), key=lambda x: x[1])
            summary += (
                f"Componente mais forte: {best[0].title()} ({best[1]:.3f}). "
                f"Ponto de atenção: {worst[0].title()} ({worst[1]:.3f})."
            )
        pdf.multi_cell(180, 5, summary)

        # Footer on every page
        for page_num in range(1, pdf.page + 1):
            pdf.page = page_num
            gen._draw_footer(pdf, timestamp, page_num, pdf.pages_count)

        # Output
        buffer = BytesIO()
        pdf.output(buffer)
        buffer.seek(0)
        return buffer

    def _draw_header(self, pdf: FPDF, timestamp: str):
        """Draw consistent header on each page"""
        pdf.set_font('helvetica', 'B', 20)
        pdf.set_text_color(*self.PRIMARY)
        pdf.cell(100, 10, 'AUTÔNOMO V4.2')
        pdf.set_font('helvetica', '', 8)
        pdf.set_text_color(*self.TEXT_MID)
        pdf.cell(90, 10, f'Relatório Executivo  •  {timestamp}', align='R')
        pdf.ln(4)

        # Divider line
        pdf.set_draw_color(*self.PRIMARY)
        pdf.set_line_width(0.8)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(8)

    def _draw_footer(self, pdf: FPDF, timestamp: str, page_num: int, total_pages: int):
        """Draw footer on a specific page"""
        pdf.set_y(-18)
        pdf.set_draw_color(226, 232, 240)
        pdf.set_line_width(0.3)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(2)
        pdf.set_font('helvetica', '', 7)
        pdf.set_text_color(*self.TEXT_LIGHT)
        pdf.cell(95, 5, f'Sistema Autônomo V4.2  •  Confidencial  •  {timestamp}')
        pdf.cell(95, 5, f'Página {page_num} de {total_pages}', align='R')
