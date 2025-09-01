import json
import os
from typing import List, Dict, Any
import re

class DoctorMatcher:
    """Class to match patients with appropriate doctors based on symptoms and vitals"""
    
    def __init__(self):
        self.doctors_db = self._load_doctors_database()
        self.specialization_keywords = self._initialize_specialization_keywords()
        
    def _load_doctors_database(self) -> List[Dict[str, Any]]:
        """Load doctors database from JSON file"""
        try:
            with open('doctors_database.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print("Doctors database not found, creating default database...")
            return self._create_default_database()
        except json.JSONDecodeError:
            print("Error reading doctors database, using default...")
            return self._create_default_database()
    
    def _create_default_database(self) -> List[Dict[str, Any]]:
        """Create a default doctors database if none exists"""
        default_doctors = [
            {
                "id": 1,
                "name": "Sarah Johnson",
                "specialization": "Cardiology",
                "experience": 15,
                "rating": 4.8,
                "location": "Downtown Medical Center",
                "consultation_fee": 200,
                "availability": ["Monday", "Wednesday", "Friday"],
                "keywords": ["heart", "chest pain", "palpitations", "blood pressure", "cardiac"]
            },
            {
                "id": 2,
                "name": "Michael Chen",
                "specialization": "Internal Medicine",
                "experience": 12,
                "rating": 4.6,
                "location": "City General Hospital",
                "consultation_fee": 150,
                "availability": ["Monday", "Tuesday", "Thursday", "Friday"],
                "keywords": ["fever", "fatigue", "general", "wellness", "chronic conditions"]
            },
            {
                "id": 3,
                "name": "Emily Rodriguez",
                "specialization": "Pulmonology",
                "experience": 18,
                "rating": 4.9,
                "location": "Respiratory Health Clinic",
                "consultation_fee": 225,
                "availability": ["Tuesday", "Wednesday", "Thursday"],
                "keywords": ["cough", "breathing", "shortness of breath", "lung", "respiratory"]
            },
            {
                "id": 4,
                "name": "David Wilson",
                "specialization": "Neurology",
                "experience": 20,
                "rating": 4.7,
                "location": "Neurological Institute",
                "consultation_fee": 250,
                "availability": ["Monday", "Wednesday", "Friday"],
                "keywords": ["headache", "dizziness", "numbness", "weakness", "neurological"]
            },
            {
                "id": 5,
                "name": "Lisa Thompson",
                "specialization": "Gastroenterology",
                "experience": 14,
                "rating": 4.5,
                "location": "Digestive Health Center",
                "consultation_fee": 190,
                "availability": ["Tuesday", "Thursday", "Friday"],
                "keywords": ["nausea", "vomiting", "abdominal pain", "digestive", "stomach"]
            },
        ]
        
        # Save default database to file
        try:
            with open('doctors_database.json', 'w') as f:
                json.dump(default_doctors, f, indent=2)
        except Exception as e:
            print(f"Error saving default database: {e}")
        
        return default_doctors
    
    def _initialize_specialization_keywords(self) -> Dict[str, List[str]]:
        """Initialize keyword mapping for medical specializations"""
        return {
            "cardiology": [
                "chest pain", "heart", "cardiac", "palpitations", "blood pressure",
                "hypertension", "hypotension", "arrhythmia", "coronary", "angina"
            ],
            "pulmonology": [
                "cough", "breathing", "shortness of breath", "lung", "respiratory",
                "asthma", "pneumonia", "wheezing", "chest congestion", "oxygen"
            ],
            "neurology": [
                "headache", "dizziness", "numbness", "weakness", "neurological",
                "migraine", "seizure", "confusion", "memory", "coordination"
            ],
            "gastroenterology": [
                "nausea", "vomiting", "abdominal pain", "digestive", "stomach",
                "diarrhea", "constipation", "heartburn", "bloating", "gastric"
            ],
            "internal_medicine": [
                "fever", "fatigue", "general", "wellness", "chronic conditions",
                "routine", "checkup", "health maintenance", "screening"
            ],
        }
    
    def find_suitable_doctors(self, vitals: Dict[str, Any], symptoms: str) -> List[Dict[str, Any]]:
        """Find doctors suitable for the patient's condition"""
        try:
            # Analyze symptoms and vitals to determine urgency and specialization
            urgency_score = self._assess_urgency(vitals, symptoms)
            specializations_needed = self._determine_specializations(symptoms, vitals)
            
            # Score and rank doctors
            doctor_scores = []
            
            for doctor in self.doctors_db:
                score = self._calculate_doctor_score(
                    doctor, specializations_needed, urgency_score, symptoms
                )
                if score > 0:
                    doctor_with_score = doctor.copy()
                    doctor_with_score['match_score'] = score
                    doctor_with_score['match_reason'] = self._generate_match_reason(
                        doctor, specializations_needed, symptoms
                    )
                    doctor_scores.append(doctor_with_score)
            
            # Sort by score and return top matches
            doctor_scores.sort(key=lambda x: x['match_score'], reverse=True)
            
            # Return top 3 doctors or all if less than 3
            return doctor_scores[:3] if len(doctor_scores) >= 3 else doctor_scores
            
        except Exception as e:
            print(f"Error finding suitable doctors: {e}")
            # Return a fallback list of general practitioners
            return self._get_fallback_doctors()
    
    def _assess_urgency(self, vitals: Dict[str, Any], symptoms: str) -> int:
        """Assess urgency level (1-10) based on vitals and symptoms"""
        urgency = 1
        symptoms_lower = symptoms.lower()
        
        # Check vital signs for urgent conditions
        if vitals.get('systolic', 120) > 180 or vitals.get('diastolic', 80) > 120:
            urgency += 4  # Severe hypertension
        
        if vitals.get('heart_rate', 72) > 120 or vitals.get('heart_rate', 72) < 50:
            urgency += 3  # Severe tachycardia or bradycardia
        
        if vitals.get('temperature', 98.6) > 103:
            urgency += 3  # High fever
        
        if vitals.get('oxygen_saturation', 98) < 90:
            urgency += 4  # Severe hypoxemia
        
        if vitals.get('respiratory_rate', 16) > 30:
            urgency += 3  # Severe tachypnea
        
        # Check symptoms for urgent conditions
        urgent_symptoms = [
            'chest pain', 'difficulty breathing', 'severe pain', 'bleeding',
            'unconscious', 'severe headache', 'sudden weakness', 'severe abdominal pain'
        ]
        
        for symptom in urgent_symptoms:
            if symptom in symptoms_lower:
                urgency += 2
        
        return min(urgency, 10)  # Cap at 10
    
    def _determine_specializations(self, symptoms: str, vitals: Dict[str, Any]) -> List[str]:
        """Determine which medical specializations are most relevant"""
        symptoms_lower = symptoms.lower()
        relevant_specializations = []
        
        # Score each specialization based on keyword matches
        specialization_scores = {}
        
        for specialization, keywords in self.specialization_keywords.items():
            score = 0
            matched_keywords = []
            
            for keyword in keywords:
                if keyword in symptoms_lower:
                    score += 1
                    matched_keywords.append(keyword)
            
            if score > 0:
                specialization_scores[specialization] = {
                    'score': score,
                    'keywords': matched_keywords
                }
        
        # Consider vital signs for specialization hints
        if vitals.get('systolic', 120) > 140 or vitals.get('diastolic', 80) > 90:
            specialization_scores['cardiology'] = specialization_scores.get('cardiology', {'score': 0, 'keywords': []})
            specialization_scores['cardiology']['score'] += 1
        
        if vitals.get('oxygen_saturation', 98) < 95:
            specialization_scores['pulmonology'] = specialization_scores.get('pulmonology', {'score': 0, 'keywords': []})
            specialization_scores['pulmonology']['score'] += 1
        
        # Sort specializations by score
        sorted_specializations = sorted(
            specialization_scores.items(),
            key=lambda x: x[1]['score'],
            reverse=True
        )
        
        # Return top specializations
        relevant_specializations = [spec[0] for spec in sorted_specializations[:3]]
        
        # Always include internal medicine as fallback
        if not relevant_specializations:
            relevant_specializations = ['internal_medicine']
        elif 'internal_medicine' not in relevant_specializations:
            relevant_specializations.append('internal_medicine')
        
        return relevant_specializations
    
    def _calculate_doctor_score(self, doctor: Dict[str, Any], specializations: List[str], 
                              urgency: int, symptoms: str) -> float:
        """Calculate a matching score for a doctor"""
        score = 0.0
        
        # Specialization match (primary factor)
        doctor_spec = doctor['specialization'].lower().replace(' ', '_')
        if doctor_spec in specializations:
            spec_index = specializations.index(doctor_spec)
            score += (10 - spec_index * 2)  # Higher score for better specialization match
        
        # Keyword matching in symptoms
        symptoms_lower = symptoms.lower()
        keyword_matches = 0
        for keyword in doctor.get('keywords', []):
            if keyword.lower() in symptoms_lower:
                keyword_matches += 1
        
        score += keyword_matches * 2
        
        # Doctor rating and experience
        score += doctor['rating'] * 1.5
        score += min(doctor['experience'], 25) * 0.2  # Cap experience bonus
        
        # Availability bonus (assuming more days = better)
        score += len(doctor.get('availability', [])) * 0.5
        
        return score
    
    def _generate_match_reason(self, doctor: Dict[str, Any], specializations: List[str], 
                             symptoms: str) -> str:
        """Generate explanation for why this doctor was recommended"""
        reasons = []
        
        doctor_spec = doctor['specialization'].lower().replace(' ', '_')
        
        # Specialization match reason
        if doctor_spec in specializations:
            if doctor_spec == 'cardiology':
                reasons.append("specializes in heart and cardiovascular conditions")
            elif doctor_spec == 'pulmonology':
                reasons.append("specializes in lung and respiratory disorders")
            elif doctor_spec == 'neurology':
                reasons.append("specializes in neurological conditions")
            elif doctor_spec == 'gastroenterology':
                reasons.append("specializes in digestive system disorders")
            else:
                reasons.append(f"specializes in {doctor['specialization'].lower()}")
        
        # Experience and rating
        if doctor['experience'] > 15:
            reasons.append(f"has extensive experience ({doctor['experience']} years)")
        
        if doctor['rating'] >= 4.5:
            reasons.append(f"has excellent patient ratings ({doctor['rating']}/5.0)")
        
        # Keyword matches
        symptoms_lower = symptoms.lower()
        matched_keywords = [kw for kw in doctor.get('keywords', []) if kw.lower() in symptoms_lower]
        if matched_keywords:
            if len(matched_keywords) == 1:
                reasons.append(f"has expertise treating {matched_keywords[0]}")
            else:
                reasons.append(f"has expertise in treating conditions like yours")
        
        # Combine reasons
        if len(reasons) == 1:
            return f"Dr. {doctor['name']} {reasons[0]}."
        elif len(reasons) == 2:
            return f"Dr. {doctor['name']} {reasons[0]} and {reasons[1]}."
        elif len(reasons) > 2:
            return f"Dr. {doctor['name']} {reasons[0]}, {reasons[1]}, and {reasons[2]}."
        else:
            return f"Dr. {doctor['name']} is well-qualified to address your health concerns."
    
    def _get_fallback_doctors(self) -> List[Dict[str, Any]]:
        """Return fallback doctors when matching fails"""
        fallback_doctors = []
        
        for doctor in self.doctors_db:
            if doctor['specialization'].lower() in ['internal medicine']:
                doctor_copy = doctor.copy()
                doctor_copy['match_reason'] = f"Dr. {doctor['name']} provides comprehensive general medical care and can address a wide range of health concerns."
                fallback_doctors.append(doctor_copy)
        
        # Sort by rating if we have multiple fallback doctors
        fallback_doctors.sort(key=lambda x: x['rating'], reverse=True)
        
        return fallback_doctors[:3] if len(fallback_doctors) >= 3 else fallback_doctors