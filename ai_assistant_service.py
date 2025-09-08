
import os
import google.generativeai as genai
import requests
import json
from datetime import datetime
from textblob import TextBlob
import re

class AIAssistantService:
    def __init__(self):
        # Configure Gemini AI
        self.gemini_api_key = os.getenv('GEMINI_API_KEY', 'AIzaSyAuoibXIuB8rfk45EaeIVhIyA_lc6RezEo')
        self.stock_api_key = os.getenv('STOCK_API_KEY', 'sk-live-wnPUczegvJeEm5hbVEsLRVs6n5gsrfeLDemDryRb')
        
        genai.configure(api_key=self.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Language detection patterns
        self.language_patterns = {
            'hi': r'[\u0900-\u097F]',  # Devanagari (Hindi)
            'te': r'[\u0C00-\u0C7F]',  # Telugu
            'ta': r'[\u0B80-\u0BFF]',  # Tamil
            'mr': r'[\u0900-\u097F]',  # Marathi (also Devanagari)
            'gu': r'[\u0A80-\u0AFF]',  # Gujarati
            'bn': r'[\u0980-\u09FF]',  # Bengali
            'kn': r'[\u0C80-\u0CFF]',  # Kannada
            'ml': r'[\u0D00-\u0D7F]',  # Malayalam
            'pa': r'[\u0A00-\u0A7F]',  # Punjabi
        }
        
        # Investment fraud keywords in multiple languages
        self.fraud_keywords = {
            'en': ['guaranteed returns', 'double money', 'risk free', 'limited time', 'urgent investment'],
            'hi': ['गारंटीशुदा रिटर्न', 'पैसा दोगुना', 'जोखिम मुक्त', 'सीमित समय', 'तत्काल निवेश'],
            'te': ['హామీ రిటర్న్స్', 'డబుల్ మనీ', 'రిస్క్ ఫ్రీ', 'పరిమిత సమయం', 'తక్షణ పెట్టుబడి'],
            'ta': ['உத்தரவாத வருமானம்', 'பணம் இரட்டிப்பு', 'ஆபத்து இல்லை', 'வரையறுக்கப்பட்ட நேரம்', 'அவசர முதலீடு'],
            'mr': ['हमी रिटर्न', 'पैसे दुप्पट', 'जोखीम मुक्त', 'मर्यादित वेळ', 'तातडीची गुंतवणूक'],
            'gu': ['બાંયધરીકૃત વળતર', 'પૈસા બમણા', 'જોખમ મુક્ત', 'મર્યાદિત સમય', 'તાત્કાલિક રોકાણ']
        }

    def detect_language(self, text):
        """Detect the primary language of the text"""
        # Check for Indian regional languages first
        for lang_code, pattern in self.language_patterns.items():
            if re.search(pattern, text):
                return lang_code
        
        # Default to English for Latin script
        return 'en'

    def get_stock_data(self, symbol, query_type='quote'):
        """Fetch stock data from Indian stock market API"""
        try:
            base_url = "https://api.stockmarket.com/v1"  # Replace with actual API endpoint
            headers = {
                'Authorization': f'Bearer {self.stock_api_key}',
                'Content-Type': 'application/json'
            }
            
            if query_type == 'quote':
                url = f"{base_url}/quote/{symbol}"
            elif query_type == 'historical':
                url = f"{base_url}/historical/{symbol}"
            else:
                url = f"{base_url}/search/{symbol}"
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception as e:
            print(f"Stock API Error: {e}")
            return None

    def generate_multilingual_response(self, user_message, detected_language='en'):
        """Generate AI response using Gemini with multilingual support"""
        try:
            # Create context-aware prompt
            system_prompt = f"""
            You are InvestGuard AI Assistant, an expert in Indian investment and fraud prevention.
            
            User's language preference: {detected_language}
            
            Guidelines:
            1. Respond in {detected_language} language primarily
            2. If you can't respond in {detected_language}, use English with regional language terms
            3. Focus on Indian investment context (SEBI, NSE, BSE, mutual funds, etc.)
            4. Identify potential fraud indicators in any language
            5. Provide actionable investment advice
            6. Include relevant stock market data when discussing specific stocks
            7. Be conversational and helpful
            
            Investment Fraud Indicators to watch for:
            - Guaranteed returns promises
            - Pressure to invest quickly
            - Unregistered advisors
            - Unrealistic profit claims
            - Requests for banking details
            
            User Query: {user_message}
            
            Provide a helpful, accurate response in the appropriate language.
            """
            
            response = self.model.generate_content(system_prompt)
            return response.text
            
        except Exception as e:
            print(f"Gemini API Error: {e}")
            return self.get_fallback_response(user_message, detected_language)

    def get_fallback_response(self, message, language='en'):
        """Fallback response when AI service is unavailable"""
        fallback_responses = {
            'en': "I'm here to help with investment fraud prevention and market guidance. Could you please rephrase your question?",
            'hi': "मैं निवेश धोखाधड़ी रोकथाम और बाजार मार्गदर्शन में मदद के लिए यहां हूं। कृपया अपना प्रश्न दोबारा पूछें?",
            'te': "నేను పెట్టుబడి మోసం నిరోధం మరియు మార్కెట్ మార్గదర్శనంలో సహాయం చేయడానికి ఇక్కడ ఉన్నాను. దయచేసి మీ ప్రశ్నను మళ్లీ అడగండి?",
            'ta': "நான் முதலீட்டு மோசடி தடுப்பு மற்றும் சந்தை வழிகாட்டுதலில் உதவ இங்கே இருக்கிறேன். தயவுசெய்து உங்கள் கேள்வியை மீண்டும் கேளுங்கள்?",
            'mr': "मी गुंतवणूक फसवणूक प्रतिबंध आणि बाजार मार्गदर्शनात मदत करण्यासाठी येथे आहे. कृपया तुमचा प्रश्न पुन्हा विचारा?",
            'gu': "હું રોકાણ છેતરપિંડી નિવારણ અને બજાર માર્ગદર્શનમાં મદદ કરવા અહીં છું. કૃપા કરીને તમારો પ્રશ્ન ફરીથી પૂછો?"
        }
        
        return fallback_responses.get(language, fallback_responses['en'])

    def check_fraud_indicators(self, message, language):
        """Check for fraud indicators in the message"""
        fraud_keywords = self.fraud_keywords.get(language, self.fraud_keywords['en'])
        detected_indicators = []
        
        message_lower = message.lower()
        for keyword in fraud_keywords:
            if keyword.lower() in message_lower:
                detected_indicators.append(keyword)
        
        return detected_indicators

    def process_query(self, user_message):
        """Main method to process user query"""
        # Detect language
        detected_language = self.detect_language(user_message)
        
        # Check for fraud indicators
        fraud_indicators = self.check_fraud_indicators(user_message, detected_language)
        
        # Extract stock symbols if mentioned
        stock_symbols = re.findall(r'\b[A-Z]{2,5}\b', user_message.upper())
        
        # Generate AI response
        ai_response = self.generate_multilingual_response(user_message, detected_language)
        
        # Add stock data if relevant symbols found
        stock_data = None
        if stock_symbols:
            # Get data for the first mentioned stock
            stock_data = self.get_stock_data(stock_symbols[0])
        
        return {
            'response': ai_response,
            'detected_language': detected_language,
            'fraud_indicators': fraud_indicators,
            'stock_data': stock_data,
            'mentioned_stocks': stock_symbols,
            'timestamp': datetime.utcnow().isoformat()
        }

# Global service instance
ai_assistant_service = AIAssistantService()
