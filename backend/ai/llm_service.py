"""
LLM service for natural language processing with OLLAMA support
"""
import requests
import json
from typing import List, Dict, Any, Optional
import logging
from backend.config.settings import settings

logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with Large Language Models (OLLAMA/OpenAI)"""
    
    def __init__(self):
        self.use_openai = settings.USE_OPENAI
        if self.use_openai:
            try:
                import openai
                self.openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
                self.model = settings.OPENAI_MODEL
                logger.info(f"✅ OpenAI client initialized with model: {self.model}")
            except Exception as e:
                logger.error(f"❌ OpenAI initialization failed: {e}")
                self.use_openai = False
                logger.info("🔄 Falling back to OLLAMA")
        
        if not self.use_openai:
            self.ollama_base_url = settings.OLLAMA_BASE_URL
            self.model = settings.OLLAMA_MODEL
            logger.info(f"🦙 Using OLLAMA with model: {self.model}")
        
        self.max_tokens = settings.MAX_TOKENS
    
    def _call_ollama(self, messages: List[Dict[str, str]], temperature: float = 0.1) -> str:
        """Call OLLAMA API"""
        try:
            # Convert messages to OLLAMA format
            prompt = self._convert_messages_to_prompt(messages)
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": self.max_tokens
                }
            }
            
            response = requests.post(
                f"{self.ollama_base_url}/api/generate",
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "").strip()
            else:
                logger.error(f"OLLAMA API error: {response.status_code} - {response.text}")
                return "Error: Unable to process request"
                
        except Exception as e:
            logger.error(f"OLLAMA API call failed: {e}")
            return "Error: Service unavailable"
    
    async def generate_response_async(self, system_prompt: str, user_prompt: str, 
                                    temperature: float = 0.1) -> str:
        """Generate response asynchronously"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        if self.use_openai:
            return await self._call_openai_async(messages, temperature)
        else:
            return await self._call_ollama_async(messages, temperature)
    
    async def _call_ollama_async(self, messages: List[Dict[str, str]], temperature: float = 0.1) -> str:
        """Call OLLAMA API asynchronously"""
        try:
            import asyncio
            import aiohttp
            
            # Convert messages to OLLAMA format
            prompt = self._convert_messages_to_prompt(messages)
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": self.max_tokens
                }
            }
            
            timeout = aiohttp.ClientTimeout(total=30)  # Reduced timeout
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.post(
                    f"{self.ollama_base_url}/api/generate",
                    json=payload
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get("response", "").strip()
                    else:
                        logger.error(f"OLLAMA API error: {response.status}")
                        return "Error: Unable to process request"
                        
        except Exception as e:
            logger.error(f"OLLAMA async API call failed: {e}")
            # Fallback to synchronous call
            return self._call_ollama(messages, temperature)
    
    async def _call_openai_async(self, messages: List[Dict[str, str]], temperature: float = 0.1) -> str:
        """Call OpenAI API asynchronously"""
        try:
            if not hasattr(self, 'openai_client'):
                logger.error("❌ OpenAI client not initialized")
                return "Error: OpenAI client not available"
            
            # Use asyncio to run the synchronous call in a thread pool
            import asyncio
            loop = asyncio.get_event_loop()
            
            def sync_call():
                return self.openai_client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=temperature
                )
            
            response = await loop.run_in_executor(None, sync_call)
            
            result = response.choices[0].message.content.strip()
            logger.info(f"✅ OpenAI API call successful - {len(result)} characters")
            return result
            
        except Exception as e:
            logger.error(f"❌ OpenAI API call failed: {e}")
            return "Error: Unable to process request"
    
    def _convert_messages_to_prompt(self, messages: List[Dict[str, str]]) -> str:
        """Convert OpenAI-style messages to OLLAMA prompt format"""
        prompt_parts = []
        
        for message in messages:
            role = message.get("role", "user")
            content = message.get("content", "")
            
            if role == "system":
                prompt_parts.append(f"System: {content}")
            elif role == "user":
                prompt_parts.append(f"User: {content}")
            elif role == "assistant":
                prompt_parts.append(f"Assistant: {content}")
        
        prompt_parts.append("Assistant:")
        return "\n\n".join(prompt_parts)
    
    def _call_openai(self, messages: List[Dict[str, str]], temperature: float = 0.1) -> str:
        """Call OpenAI API synchronously"""
        try:
            if not hasattr(self, 'openai_client'):
                logger.error("❌ OpenAI client not initialized")
                return "Error: OpenAI client not available"
            
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=temperature
            )
            
            result = response.choices[0].message.content.strip()
            logger.info(f"✅ OpenAI API call successful - {len(result)} characters")
            return result
            
        except Exception as e:
            logger.error(f"❌ OpenAI API call failed: {e}")
            return "Error: Unable to process request"
    
    def analyze_user_query(self, user_message: str) -> Dict[str, Any]:
        """Analyze user query to determine intent and extract parameters"""
        
        system_prompt = """
        You are an AI assistant for the LUMINA pharmaceutical deviation management system.
        Analyze the user's query and determine the intent and key information.
        
        Available data includes:
        - Deviations with risk scores, classifications, descriptions
        - Sites, products, operations, equipment
        - CAPA effectiveness scores
        - Clusters and series analysis
        - Time-based trends
        
        Respond in JSON format only:
        {
            "intent": "search|trend_analysis|capa_analysis|comparison|ranking|count|summary",
            "entities": {
                "time_period": "recent|last_week|last_month|last_quarter|last_year|this_year",
                "risk_level": "high|medium|low",
                "status": "open|closed|active",
                "deviation_type": "temperature|pressure|contamination|equipment|process|documentation",
                "aggregation": "count|average|sum|max|min|list"
            },
            "confidence": 0.8
        }
        """
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        try:
            if self.use_openai:
                response = self._call_openai(messages, temperature=0.1)
            else:
                response = self._call_ollama(messages, temperature=0.1)
            
            # Try to parse JSON response
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                # Fallback to simple parsing if JSON fails
                return self._fallback_analysis(user_message)
                
        except Exception as e:
            logger.error(f"LLM query analysis error: {e}")
            return self._fallback_analysis(user_message)
    
    def _fallback_analysis(self, user_message: str) -> Dict[str, Any]:
        """Fallback analysis using simple keyword matching"""
        message_lower = user_message.lower()
        
        # Determine intent
        if any(word in message_lower for word in ['trend', 'over time', 'weekly', 'monthly']):
            intent = "trend_analysis"
        elif any(word in message_lower for word in ['capa', 'corrective', 'effectiveness']):
            intent = "capa_analysis"
        elif any(word in message_lower for word in ['compare', 'vs', 'versus']):
            intent = "comparison"
        elif any(word in message_lower for word in ['top', 'most', 'highest', 'ranking']):
            intent = "ranking"
        elif any(word in message_lower for word in ['count', 'how many', 'number']):
            intent = "count"
        else:
            intent = "search"
        
        # Extract entities
        entities = {}
        
        if any(word in message_lower for word in ['recent', 'latest', 'new']):
            entities["time_period"] = "recent"
        elif any(word in message_lower for word in ['last week', 'past week']):
            entities["time_period"] = "last_week"
        elif any(word in message_lower for word in ['last month', 'past month']):
            entities["time_period"] = "last_month"
        
        if any(word in message_lower for word in ['high risk', 'critical']):
            entities["risk_level"] = "high"
        elif any(word in message_lower for word in ['low risk', 'minor']):
            entities["risk_level"] = "low"
        
        return {
            "intent": intent,
            "entities": entities,
            "confidence": 0.6
        }
    
    def generate_response(self, user_query: str, sql_query: str, data: List[Dict[str, Any]], 
                         chart_config: Dict[str, Any] = None) -> str:
        """Generate natural language response based on data"""
        
        system_prompt = """
        You are an AI assistant for the LUMINA pharmaceutical deviation management system.
        
        Based on the user's query and the provided data results, generate a helpful, 
        professional response. Focus on:
        - Key insights from the data
        - Risk assessments when relevant
        - Actionable recommendations
        - Clear, concise explanations
        - Professional pharmaceutical industry language
        
        Keep responses concise and data-focused. Do not perform calculations - 
        all calculations are already done in the data.
        """
        
        # Limit data size for token efficiency
        data_summary = str(data[:20]) if len(data) > 20 else str(data)
        
        user_prompt = f"""
        User Query: {user_query}
        
        SQL Query Used: {sql_query}
        
        Data Results: {data_summary}
        
        Number of Records: {len(data)}
        
        Please provide a comprehensive response analyzing these results.
        """
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            if self.use_openai:
                return self._call_openai(messages, temperature=0.3)
            else:
                return self._call_ollama(messages, temperature=0.3)
        except Exception as e:
            logger.error(f"LLM response generation error: {e}")
            return self._generate_fallback_response(data, user_query)
    
    def _generate_fallback_response(self, data: List[Dict[str, Any]], user_query: str) -> str:
        """Generate a simple fallback response when LLM fails"""
        if not data:
            return "No data found matching your query criteria."
        
        count = len(data)
        
        # Simple response based on data structure
        if count == 1:
            return f"Found 1 record matching your query. The data shows the requested information."
        else:
            return f"Found {count} records matching your query. The results include the requested analysis."


# Global LLM service instance
llm_service = LLMService()