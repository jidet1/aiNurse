"""
AI Nurse Chatbot - Interactive Healthcare Assistant
Integrates all your existing modules into a conversational flow
"""

import os
import json
import re
from datetime import datetime
from typing import Dict, Any, List

# Import your existing modules
from ai_nurse import AINurse
from doctor_matcher import DoctorMatcher
from utils import validate_vitals, format_consultation_summary, assess_symptom_urgency

class AINurseChatbot:
    """Main chatbot class that orchestrates the conversation flow"""
    
    def __init__(self):
        self.nurse = AINurse()
        self.matcher = DoctorMatcher()
        
        # Conversation state
        self.state = 'welcome'  # welcome -> vitals -> symptoms -> analysis -> appointment
        self.patient_data = {
            'name': '',
            'vitals': {},
            'symptoms': '',
            'selected_doctor': None
        }
        
        # Conversation history
        self.conversation_history = []
    
    def start_chat(self):
        """Start the interactive chat session"""
        print("=" * 60)
        print("🏥 AI NURSE ASSISTANT CHATBOT")
        print("=" * 60)
        
        # Generate welcome message
        welcome_msg = self.nurse.generate_greeting()
        self.display_message("AI Nurse", welcome_msg)
        
        # Get patient name
        self.get_patient_name()
        
        # Start conversation loop
        self.conversation_loop()
    
    def display_message(self, sender: str, message: str):
        """Display formatted message"""
        timestamp = datetime.now().strftime("%H:%M")
        if sender == "AI Nurse":
            print(f"\n🤖 [{timestamp}] AI Nurse:")
            print(f"   {message}")
        else:
            print(f"\n👤 [{timestamp}] You:")
            print(f"   {message}")
        
        # Store in history
        self.conversation_history.append({
            'timestamp': timestamp,
            'sender': sender,
            'message': message
        })
    
    def get_user_input(self, prompt: str = "") -> str:
        """Get user input with prompt"""
        if prompt:
            return input(f"\n💬 {prompt}: ").strip()
        else:
            return input("\n💬 Your response: ").strip()
    
    def get_patient_name(self):
        """Get patient name"""
        name = self.get_user_input("What's your name?")
        while not name:
            name = self.get_user_input("Please enter your name")
        
        self.patient_data['name'] = name
        self.display_message("You", name)
        
        greeting_response = f"Nice to meet you, {name}! I'll help assess your health concerns today."
        self.display_message("AI Nurse", greeting_response)
    
    def conversation_loop(self):
        """Main conversation loop"""
        while True:
            if self.state == 'welcome':
                self.handle_welcome_state()
            elif self.state == 'vitals':
                self.handle_vitals_state()
            elif self.state == 'symptoms':
                self.handle_symptoms_state()
            elif self.state == 'analysis':
                self.handle_analysis_state()
            elif self.state == 'appointment':
                self.handle_appointment_state()
            elif self.state == 'complete':
                break
    
    def handle_welcome_state(self):
        """Handle welcome conversation state"""
        msg = ("To provide you with the best healthcare recommendations, I'll need to collect "
               "your vital signs first, then discuss your symptoms. This helps me match you "
               "with the most suitable medical specialist.\n\n"
               "Let's start with your vital signs. Are you ready to begin?")
        
        self.display_message("AI Nurse", msg)
        
        response = self.get_user_input("Type 'yes' to begin or 'help' for more information").lower()
        self.display_message("You", response)
        
        if 'yes' in response or 'ok' in response or 'ready' in response:
            self.state = 'vitals'
        elif 'help' in response:
            help_msg = ("I'll guide you through collecting your vital signs (blood pressure, heart rate, "
                       "temperature, etc.) and then discuss your symptoms. This information helps me "
                       "recommend the right type of doctor for your specific health concerns.")
            self.display_message("AI Nurse", help_msg)
        else:
            self.display_message("AI Nurse", "No problem! Just let me know when you're ready to start.")
    
    def handle_vitals_state(self):
        """Handle vital signs collection"""
        vitals_msg = ("Now I'll collect your vital signs. Please have the following measurements ready:\n"
                     "• Blood pressure (systolic/diastolic)\n"
                     "• Heart rate\n"
                     "• Body temperature\n"
                     "• Respiratory rate\n"
                     "• Oxygen saturation (if available)\n\n"
                     "If you don't have exact measurements, please provide your best estimates.")
        
        self.display_message("AI Nurse", vitals_msg)
        
        vitals = {}
        
        # Collect each vital sign
        vitals['systolic'] = self.get_vital_input(
            "What is your systolic blood pressure (top number, normal is around 120)?", 
            70, 250, 120
        )
        
        vitals['diastolic'] = self.get_vital_input(
            "What is your diastolic blood pressure (bottom number, normal is around 80)?",
            40, 150, 80
        )
        
        vitals['heart_rate'] = self.get_vital_input(
            "What is your heart rate in beats per minute (normal is 60-100)?",
            40, 200, 72
        )
        
        vitals['temperature'] = self.get_vital_input(
            "What is your body temperature in Fahrenheit (normal is 98.6°F)?",
            95.0, 110.0, 98.6, is_float=True
        )
        
        vitals['respiratory_rate'] = self.get_vital_input(
            "What is your breathing rate per minute (normal is 12-20)?",
            8, 40, 16
        )
        
        vitals['oxygen_saturation'] = self.get_vital_input(
            "What is your oxygen saturation percentage (normal is 95-100%, enter 98 if unknown)?",
            70, 100, 98
        )
        
        self.patient_data['vitals'] = vitals
        
        # Validate vitals and provide feedback
        validation = validate_vitals(vitals)
        
        feedback_msg = "Thank you! I've recorded your vital signs:\n"
        feedback_msg += f"• Blood Pressure: {vitals['systolic']}/{vitals['diastolic']} mmHg\n"
        feedback_msg += f"• Heart Rate: {vitals['heart_rate']} bpm\n"
        feedback_msg += f"• Temperature: {vitals['temperature']}°F\n"
        feedback_msg += f"• Respiratory Rate: {vitals['respiratory_rate']} breaths/min\n"
        feedback_msg += f"• Oxygen Saturation: {vitals['oxygen_saturation']}%\n"
        
        if validation['warnings']:
            feedback_msg += "\nI notice some concerns with your vital signs:\n"
            for warning in validation['warnings']:
                feedback_msg += f"• {warning}\n"
        
        self.display_message("AI Nurse", feedback_msg)
        
        # Move to symptoms
        self.state = 'symptoms'
    
    def get_vital_input(self, prompt: str, min_val: float, max_val: float, 
                       default: float, is_float: bool = False) -> float:
        """Get and validate vital sign input"""
        while True:
            try:
                user_input = self.get_user_input(prompt)
                self.display_message("You", user_input)
                
                # Handle empty input (use default)
                if not user_input:
                    value = default
                else:
                    value = float(user_input) if is_float else int(user_input)
                
                # Validate range
                if min_val <= value <= max_val:
                    return value
                else:
                    error_msg = f"Please enter a value between {min_val} and {max_val}."
                    self.display_message("AI Nurse", error_msg)
                    
            except ValueError:
                error_msg = "Please enter a valid number."
                self.display_message("AI Nurse", error_msg)
    
    def handle_symptoms_state(self):
        """Handle symptoms collection"""
        symptoms_msg = ("Now, please describe your symptoms in detail. The more information you provide, "
                       "the better I can help you find the right healthcare professional.\n\n"
                       "Please include:\n"
                       "• What symptoms are you experiencing?\n"
                       "• When did they start?\n"
                       "• How severe are they (1-10 scale)?\n"
                       "• What makes them better or worse?\n"
                       "• Any other relevant details")
        
        self.display_message("AI Nurse", symptoms_msg)
        
        symptoms = self.get_user_input("Please describe your symptoms")
        while not symptoms or len(symptoms.strip()) < 10:
            symptoms = self.get_user_input("Please provide more detailed information about your symptoms")
        
        self.display_message("You", symptoms)
        self.patient_data['symptoms'] = symptoms
        
        # Assess urgency
        urgency = assess_symptom_urgency(symptoms)
        if urgency['urgency_level'] == 'critical':
            urgent_msg = ("⚠️  URGENT: Based on your symptoms, you may need immediate medical attention. "
                         "Please consider calling 911 or going to the nearest emergency room.\n\n"
                         "I can still help you understand your condition and find appropriate care.")
            self.display_message("AI Nurse", urgent_msg)
        elif urgency['urgency_level'] == 'high':
            urgent_msg = ("⚠️  Your symptoms suggest you should seek medical care within 24 hours. "
                         "Let me help you find the right healthcare provider.")
            self.display_message("AI Nurse", urgent_msg)
        
        # Move to analysis
        self.state = 'analysis'
    
    def handle_analysis_state(self):
        """Handle symptom analysis and doctor matching"""
        analysis_msg = ("Let me analyze your symptoms and vital signs to find the most suitable "
                       "healthcare professionals for your condition...")
        self.display_message("AI Nurse", analysis_msg)
        
        # AI Nurse analysis
        nurse_analysis = self.nurse.analyze_symptoms(
            self.patient_data['vitals'], 
            self.patient_data['symptoms']
        )
        self.display_message("AI Nurse", f"Medical Assessment: {nurse_analysis}")
        
        # Find suitable doctors
        suitable_doctors = self.matcher.find_suitable_doctors(
            self.patient_data['vitals'],
            self.patient_data['symptoms']
        )
        
        if not suitable_doctors:
            no_match_msg = ("I recommend consulting with a general practitioner or internal medicine "
                           "specialist who can comprehensively evaluate your condition.")
            self.display_message("AI Nurse", no_match_msg)
            self.state = 'complete'
            return
        
        # Display doctor recommendations
        doctors_msg = f"Based on your symptoms and vital signs, I recommend the following doctors:\n"
        
        for i, doctor in enumerate(suitable_doctors, 1):
            doctors_msg += f"\n{i}. Dr. {doctor['name']}\n"
            doctors_msg += f"   Specialization: {doctor['specialization']}\n"
            doctors_msg += f"   Experience: {doctor['experience']} years\n"
            doctors_msg += f"   Rating: {doctor['rating']}/5.0\n"
            doctors_msg += f"   Location: {doctor['location']}\n"
            doctors_msg += f"   Consultation Fee: ${doctor['consultation_fee']}\n"
            doctors_msg += f"   Match Reason: {doctor['match_reason']}\n"
        
        self.display_message("AI Nurse", doctors_msg)
        
        # Ask if they want to book appointment
        booking_msg = ("Would you like me to help you schedule an appointment with one of these doctors? "
                      "Type the doctor's number (1, 2, 3) or 'no' if you just want the recommendations.")
        self.display_message("AI Nurse", booking_msg)
        
        response = self.get_user_input().lower()
        self.display_message("You", response)
        
        # Parse doctor selection
        if response in ['1', '2', '3'] and len(suitable_doctors) >= int(response):
            selected_doctor = suitable_doctors[int(response) - 1]
            self.patient_data['selected_doctor'] = selected_doctor
            self.state = 'appointment'
        elif 'no' in response:
            self.provide_final_summary()
            self.state = 'complete'
        else:
            self.display_message("AI Nurse", "Please enter a valid doctor number (1, 2, or 3) or 'no'.")
    
    def handle_appointment_state(self):
        """Handle appointment booking"""
        doctor = self.patient_data['selected_doctor']
        
        appointment_msg = f"Great! I'll help you prepare for an appointment with Dr. {doctor['name']}.\n\n"
        appointment_msg += "Here's what you need to know:\n"
        appointment_msg += f"• Doctor: Dr. {doctor['name']} ({doctor['specialization']})\n"
        appointment_msg += f"• Location: {doctor['location']}\n"
        appointment_msg += f"• Consultation Fee: ${doctor['consultation_fee']}\n"
        appointment_msg += f"• Available Days: {', '.join(doctor['availability'])}\n\n"
        appointment_msg += "To schedule your appointment, please contact their office directly."
        
        self.display_message("AI Nurse", appointment_msg)
        
        # Generate appointment confirmation
        confirmation = self.nurse.generate_appointment_confirmation(
            doctor, 
            self.patient_data['name'], 
            "your preferred date", 
            "your preferred time"
        )
        self.display_message("AI Nurse", confirmation)
        
        self.provide_final_summary()
        self.state = 'complete'
    
    def provide_final_summary(self):
        """Provide final consultation summary"""
        if self.patient_data['selected_doctor']:
            summary = format_consultation_summary(
                self.patient_data['vitals'],
                self.patient_data['symptoms'],
                self.patient_data['selected_doctor']
            )
        else:
            # Create a basic summary without doctor selection
            summary = f"""
HEALTH CONSULTATION SUMMARY
Generated on: {datetime.now().strftime("%B %d, %Y at %I:%M %p")}

VITAL SIGNS RECORDED:
• Blood Pressure: {self.patient_data['vitals']['systolic']}/{self.patient_data['vitals']['diastolic']} mmHg
• Heart Rate: {self.patient_data['vitals']['heart_rate']} bpm
• Temperature: {self.patient_data['vitals']['temperature']}°F
• Respiratory Rate: {self.patient_data['vitals']['respiratory_rate']} breaths/min
• Oxygen Saturation: {self.patient_data['vitals']['oxygen_saturation']}%

SYMPTOMS REPORTED:
{self.patient_data['symptoms']}

IMPORTANT NOTES:
• This assessment was provided by an AI Nurse Assistant for guidance purposes
• Please discuss all symptoms and concerns with your healthcare provider
• If you experience severe or worsening symptoms, seek immediate medical attention
"""
        
        self.display_message("AI Nurse", "Here's your complete consultation summary:")
        print("\n" + "="*80)
        print(summary)
        print("="*80)
        
        final_msg = ("Thank you for using the AI Nurse Assistant! Please save this summary "
                    "and bring it to your healthcare provider. Take care and feel better soon!")
        self.display_message("AI Nurse", final_msg)


def main():
    """Main function to run the chatbot"""
    try:
        chatbot = AINurseChatbot()
        chatbot.start_chat()
    except KeyboardInterrupt:
        print("\n\n👋 Thank you for using AI Nurse Assistant. Take care!")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        print("Please restart the application.")


if __name__ == "__main__":
    main()