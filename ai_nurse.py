import os
import random
from datetime import datetime

# Optional imports for AI model - fallback to rule-based if not available
try:
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    print("PyTorch/Transformers not available, using rule-based responses only")

class AINurse:
    """AI Nurse class for conversational interaction and symptom analysis"""
    
    def __init__(self):
        self.model_name = "microsoft/DialoGPT-medium"
        self.tokenizer = None
        self.model = None
        self.conversation_pipeline = None
        self.initialize_model()
        
        # Predefined responses for better reliability
        self.greeting_responses = [
            "Hello! I'm your AI Nurse Assistant. I'm here to help assess your health concerns and guide you to the right healthcare professional.",
            "Good day! I'm an AI Nurse ready to assist you with your health assessment. Let's work together to understand your symptoms and find the best care for you.",
            "Welcome! I'm your virtual nurse assistant. I'll help evaluate your symptoms and vital signs to recommend the most suitable doctor for your needs.",
            "Hi there! As your AI Nurse, I'm here to provide a thorough health assessment and connect you with the right medical specialist."
        ]
        
        self.vitals_analysis_phrases = [
            "Thank you for providing your vital signs. Let me analyze them along with your symptoms.",
            "I've recorded your vitals. Now let's look at how they relate to your symptoms.",
            "Your vital signs have been noted. Combined with your symptoms, this gives me a clearer picture of your condition.",
            "I'm processing your vitals alongside your symptoms to provide the best recommendation."
        ]
    
    def initialize_model(self):
        """Initialize the conversational AI model"""
        if not TORCH_AVAILABLE:
            print("PyTorch not available, using rule-based responses only")
            self.model = None
            self.tokenizer = None
            self.conversation_pipeline = None
            return
                
        try:
            # Try to load the model with fallback handling
            print("Loading AI model...")
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                padding_side='left'
            )
            
            # Add padding token if it doesn't exist
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Load model with lower precision for better performance
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None
            )
            
            # Create conversation pipeline
            self.conversation_pipeline = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if torch.cuda.is_available() else -1,
                return_full_text=False,
                do_sample=True,
                temperature=0.7,
                max_length=150,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            print("AI model loaded successfully!")
            
        except Exception as e:
            print(f"Error loading AI model: {e}")
            print("Falling back to rule-based responses...")
            self.model = None
            self.tokenizer = None
            self.conversation_pipeline = None
    
    def generate_greeting(self):
        """Generate a greeting message"""
        return random.choice(self.greeting_responses)
    
    def analyze_symptoms(self, vitals, symptoms):
        """Analyze symptoms and provide AI nurse response"""
        try:
            # Prepare context for AI model
            context = self._prepare_medical_context(vitals, symptoms)
            
            if self.conversation_pipeline:
                # Use AI model for response
                response = self._generate_ai_response(context)
                return self._sanitize_medical_response(response)
            else:
                # Fall back to rule-based analysis
                return self._rule_based_symptom_analysis(vitals, symptoms)
                
        except Exception as e:
            print(f"Error in symptom analysis: {e}")
            return self._rule_based_symptom_analysis(vitals, symptoms)
    
    def _prepare_medical_context(self, vitals, symptoms):
        """Prepare medical context for AI model"""
        vital_summary = self._format_vitals_summary(vitals)
        
        context = f"""As a nurse assistant, I need to assess this patient:
        
Vital Signs: {vital_summary}
Symptoms: {symptoms}

Professional medical assessment:"""
        
        return context
    
    def _format_vitals_summary(self, vitals):
        """Format vitals into a readable summary"""
        bp = f"{vitals.get('systolic', 'N/A')}/{vitals.get('diastolic', 'N/A')} mmHg"
        hr = f"{vitals.get('heart_rate', 'N/A')} bpm"
        temp = f"{vitals.get('temperature', 'N/A')}°F"
        rr = f"{vitals.get('respiratory_rate', 'N/A')} /min"
        spo2 = f"{vitals.get('oxygen_saturation', 'N/A')}%"
        
        return f"BP {bp}, HR {hr}, Temp {temp}, RR {rr}, SpO2 {spo2}"
    
    def _generate_ai_response(self, context):
        """Generate AI response using the conversation model"""
        try:
            response = self.conversation_pipeline(
                context,
                max_new_tokens=100,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            if response and len(response) > 0:
                return response[0]['generated_text'].strip()
            else:
                return self._get_fallback_response()
                
        except Exception as e:
            print(f"Error generating AI response: {e}")
            return self._get_fallback_response()
    
    def _sanitize_medical_response(self, response):
        """Sanitize and format medical response"""
        # Remove any potentially inappropriate content
        response = response.replace("I am not a doctor", "")
        response = response.replace("consult a real doctor", "consult with a healthcare professional")
        
        # Ensure professional tone
        if not response.startswith(("Based on", "I understand", "Thank you", "I see")):
            response = f"I understand your concerns. {response}"
        
        # Limit length and add professional closing
        if len(response) > 200:
            response = response[:200] + "..."
        
        return response
    
    def _rule_based_symptom_analysis(self, vitals, symptoms):
        """Rule-based symptom analysis as fallback"""
        analysis_parts = []
        
        # Analyze vital signs
        vital_concerns = self._analyze_vital_concerns(vitals)
        if vital_concerns:
            analysis_parts.append(f"I notice some concerns with your vital signs: {', '.join(vital_concerns)}.")
        
        # Analyze symptoms
        symptom_analysis = self._analyze_symptom_keywords(symptoms)
        if symptom_analysis:
            analysis_parts.append(symptom_analysis)
        
        # General assessment
        base_response = random.choice(self.vitals_analysis_phrases)
        
        if analysis_parts:
            detailed_analysis = " ".join(analysis_parts)
            return f"{base_response} {detailed_analysis} Let me find the most appropriate specialist for your condition."
        else:
            return f"{base_response} Based on the information provided, I'll help you find the right healthcare professional to address your concerns."
    
    def _analyze_vital_concerns(self, vitals):
        """Analyze vitals for concerning values"""
        concerns = []
        
        # Blood pressure analysis
        systolic = vitals.get('systolic', 120)
        diastolic = vitals.get('diastolic', 80)
        
        if systolic > 140 or diastolic > 90:
            concerns.append("elevated blood pressure")
        elif systolic < 90 or diastolic < 60:
            concerns.append("low blood pressure")
        
        # Heart rate analysis
        hr = vitals.get('heart_rate', 72)
        if hr > 100:
            concerns.append("elevated heart rate")
        elif hr < 60:
            concerns.append("low heart rate")
        
        # Temperature analysis
        temp = vitals.get('temperature', 98.6)
        if temp > 100.4:
            concerns.append("fever")
        elif temp < 97:
            concerns.append("low body temperature")
        
        # Oxygen saturation analysis
        spo2 = vitals.get('oxygen_saturation', 98)
        if spo2 < 95:
            concerns.append("low oxygen saturation")
        
        # Respiratory rate analysis
        rr = vitals.get('respiratory_rate', 16)
        if rr > 20:
            concerns.append("elevated respiratory rate")
        elif rr < 12:
            concerns.append("low respiratory rate")
        
        return concerns
    
    def _analyze_symptom_keywords(self, symptoms):
        """Analyze symptoms for key indicators"""
        symptoms_lower = symptoms.lower()
        
        urgent_keywords = ['chest pain', 'difficulty breathing', 'severe pain', 'bleeding', 'unconscious']
        cardiac_keywords = ['chest pain', 'palpitations', 'shortness of breath', 'dizziness']
        respiratory_keywords = ['cough', 'shortness of breath', 'wheezing', 'chest congestion']
        neurological_keywords = ['headache', 'dizziness', 'confusion', 'numbness', 'weakness']
        gastrointestinal_keywords = ['nausea', 'vomiting', 'abdominal pain', 'diarrhea', 'constipation']
        
        # Check for urgent symptoms
        for keyword in urgent_keywords:
            if keyword in symptoms_lower:
                return "I notice you're experiencing symptoms that may require immediate attention."
        
        # Check for system-specific symptoms
        if any(keyword in symptoms_lower for keyword in cardiac_keywords):
            return "Your symptoms suggest we should focus on cardiovascular health."
        elif any(keyword in symptoms_lower for keyword in respiratory_keywords):
            return "Your respiratory symptoms indicate we should consider pulmonary specialists."
        elif any(keyword in symptoms_lower for keyword in neurological_keywords):
            return "Your symptoms suggest we should consider neurological evaluation."
        elif any(keyword in symptoms_lower for keyword in gastrointestinal_keywords):
            return "Your gastrointestinal symptoms indicate we should focus on digestive health specialists."
        
        return "I've analyzed your symptoms and will help find the most suitable specialist."
    
    def _get_fallback_response(self):
        """Get a fallback response when AI model fails"""
        fallback_responses = [
            "Thank you for sharing your symptoms. I'm analyzing this information to find the best healthcare provider for you.",
            "I've reviewed your vital signs and symptoms. Let me help you connect with the most appropriate medical specialist.",
            "Based on the information you've provided, I'll now search for healthcare professionals who specialize in treating your condition.",
            "I understand your concerns. Let me find the right doctor who can provide you with the best care for your symptoms."
        ]
        
        return random.choice(fallback_responses)
    
    def generate_appointment_confirmation(self, doctor, patient_name, date, time):
        """Generate appointment confirmation message"""
        confirmation_message = f"""
        Perfect! I've helped you schedule an appointment with Dr. {doctor['name']}.
        
        {patient_name}, your appointment is confirmed for {date} at {time}.
        Dr. {doctor['name']} specializes in {doctor['specialization']} and has {doctor['experience']} years of experience.
        
        Please arrive 15 minutes early and bring any relevant medical records or insurance information.
        
        Is there anything else I can help you with regarding your upcoming appointment?
        """
        
        return confirmation_message.strip()