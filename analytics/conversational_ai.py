# analytics/conversational_ai.py
import openai
import google.generativeai as genai
import os
from typing import Dict, List, Optional
import json
import asyncio
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ConversationalFinanceAI:
    """
    IA Conversacional especializada em análise financeira V4.2
    """
    
    def __init__(self, api_key: str = None):
        self.openai_key = api_key or os.getenv('OPENAI_API_KEY')
        self.gemini_key = os.getenv('GEMINI_API_KEY')
        
        if self.openai_key:
            # OpenAI v1.x uses client instantiation, global api_key is deprecated/removed
            logger.info("OpenAI API Key detectada.")
        
        if self.gemini_key:
            genai.configure(api_key=self.gemini_key)
            logger.info("Gemini API Key detectada.")
        
        if not self.openai_key and not self.gemini_key:
            logger.error("NENHUMA API KEY DETECTADA NO .ENV!")
        
        self.conversation_history = []
        self.context = {}
        self.user_profiles = {}
    
    async def process_message(self,
                             message: str,
                             user_id: str,
                             company_data: Optional[Dict] = None) -> Dict:
        """
        Processa mensagem do usuário e retorna resposta inteligente
        """
        
        # Adiciona ao histórico
        self.conversation_history.append({
            'role': 'user',
            'content': message,
            'timestamp': datetime.now()
        })
        
        # Detecta intenção
        intent = await self.detect_intent(message)
        
        # Busca contexto do usuário
        user_context = self.user_profiles.get(user_id, {})
        
        # Prepara prompt
        prompt = self.build_prompt(
            message,
            intent,
            user_context,
            company_data
        )
        
        # Chama OpenAI
        response = await self.call_openai(prompt)
        
        # Processa resposta
        processed_response = self.process_response(response)
        
        # Adiciona ao histórico
        self.conversation_history.append({
            'role': 'assistant',
            'content': processed_response['text'],
            'intent': intent,
            'timestamp': datetime.now()
        })
        
        # Aprende com interação
        self.learn_from_interaction(
            user_id,
            message,
            intent,
            processed_response
        )
        
        return processed_response
    
    async def detect_intent(self, message: str) -> str:
        """
        Detecta intenção do usuário usando NLP
        """
        
        message_lower = message.lower()
        
        intents = {
            'calculate_cac': ['cac', 'custo de aquisição', 'custo cliente'],
            'calculate_ltv': ['ltv', 'lifetime value', 'valor do cliente'],
            'calculate_margin': ['margem', 'rentabilidade', 'lucratividade'],
            'e_score': ['e-score', 'escore', 'emergência', 'v4.2'],
            'projection': ['projeção', 'forecast', 'previsão', 'futuro'],
            'comparison': ['comparar', 'benchmark', 'setor', 'concorrente'],
            'recommendation': ['recomendar', 'devo', 'sugestão', 'conselho'],
            'report': ['relatório', 'report', 'pdf', 'dashboard']
        }
        
        for intent, keywords in intents.items():
            for keyword in keywords:
                if keyword in message_lower:
                    return intent
        
        return 'general_inquiry'
    
    def build_prompt(self,
                    message: str,
                    intent: str,
                    user_context: Dict,
                    company_data: Optional[Dict]) -> str:
        """
        Constrói prompt otimizado para a IA
        """
        
        base_prompt = """
        Você é um especialista em análise financeira usando o framework V4.2.
        Responda de forma clara, objetiva e acionável.
        
        Contexto do usuário:
        - Nível de expertise: {expertise_level}
        - Empresa: {company_name}
        - Setor: {sector}
        
        Análise solicitada: {message}
        Intenção detectada: {intent}
        
        Dados disponíveis: {data_summary}
        
        Forneça:
        1. Resposta direta em linguagem natural
        2. Principais insights (bullet points)
        3. Recomendações acionáveis
        4. Alertas relevantes
        5. Próximos passos sugeridos
        """
        
        expertise_level = user_context.get('expertise', 'médio')
        company_name = company_data.get('name', 'sua empresa') if company_data else 'sua empresa'
        sector = company_data.get('sector', 'não especificado') if company_data else 'não especificado'
        
        data_summary = ""
        if company_data:
            data_summary = f"Receita: R$ {company_data.get('revenue', 0):,.0f}, Lucro: R$ {company_data.get('profit', 0):,.0f}, Funcionários: {company_data.get('employees', 0)}"
        
        return base_prompt.format(
            expertise_level=expertise_level,
            company_name=company_name,
            sector=sector,
            message=message,
            intent=intent,
            data_summary=data_summary
        )
    
    async def call_openai(self, prompt: str) -> Dict:
        """
        Chama API disponível (OpenAI ou Gemini de fallback)
        """
        
        # Priority 1: OpenAI
        if self.openai_key:
            try:
                from openai import AsyncOpenAI
                client = AsyncOpenAI(api_key=self.openai_key, timeout=10.0)
                
                response = await client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system", "content": "Você é um especialista em análise financeira profissional V4.2. Responda sempre em Português do Brasil com dados precisos."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=1500
                )
                
                return {
                    'text': response.choices[0].message.content,
                    'tokens': response.usage.total_tokens,
                    'model': 'gpt-4o'
                }
            except Exception as e:
                logger.warning(f"Erro OpenAI, tentando Gemini: {e}")

        # Priority 2: Gemini (Free Tier)
        if self.gemini_key:
            try:
                # Wrap synchronous Gemini call in a thread to avoid blocking the loop
                def call_gemini():
                    model = genai.GenerativeModel('gemini-1.5-flash')
                    return model.generate_content(prompt)

                response = await asyncio.to_thread(call_gemini)
                
                return {
                    'text': response.text,
                    'tokens': 0,
                    'model': 'gemini-1.5-flash'
                }
            except Exception as e:
                logger.error(f"Erro Gemini: {e}")

        return {
            'text': "Nenhuma API de IA configurada (OpenAI ou Gemini). Configure no seu arquivo .env para ativar a consultoria em tempo real.",
            'error': "Missing API Keys"
        }
    
    def process_response(self, response: Dict) -> Dict:
        """
        Processa resposta da IA
        """
        
        if 'error' in response:
            return response
        
        text = response['text']
        
        # Extrai insights (simplificado)
        insights = []
        recommendations = []
        alerts = []
        
        lines = text.split('\n')
        current_section = None
        
        for line in lines:
            if 'insight' in line.lower() or 'bullet' in line.lower():
                current_section = 'insights'
            elif 'recomend' in line.lower():
                current_section = 'recommendations'
            elif 'alert' in line.lower():
                current_section = 'alerts'
            elif line.strip().startswith('-') or line.strip().startswith('•'):
                content = line.strip()[1:].strip()
                if current_section == 'insights':
                    insights.append(content)
                elif current_section == 'recommendations':
                    recommendations.append(content)
                elif current_section == 'alerts':
                    alerts.append(content)
        
        return {
            'text': text,
            'insights': insights[:5],
            'recommendations': recommendations[:3],
            'alerts': alerts[:3],
            'tokens': response.get('tokens', 0)
        }
    
    def learn_from_interaction(self,
                              user_id: str,
                              message: str,
                              intent: str,
                              response: Dict):
        """
        Aprende com interações para personalizar respostas
        """
        
        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = {
                'expertise': 'médio',
                'common_intents': [],
                'preferred_format': 'detalhado',
                'interaction_count': 0
            }
        
        profile = self.user_profiles[user_id]
        profile['interaction_count'] += 1
        profile['common_intents'].append(intent)
        
        # Mantém apenas últimos 20
        if len(profile['common_intents']) > 20:
            profile['common_intents'] = profile['common_intents'][-20:]
        
        # Detecta nível de expertise
        if 'explica' in message.lower() or 'como funciona' in message.lower():
            profile['expertise'] = 'básico'
        elif 'análise avançada' in message.lower() or 'framework' in message.lower():
            profile['expertise'] = 'avançado'
        
        # Detecta formato preferido
        if 'resumo' in message.lower() or 'sumário' in message.lower():
            profile['preferred_format'] = 'resumido'
        elif 'detalhado' in message.lower() or 'completo' in message.lower():
            profile['preferred_format'] = 'detalhado'
