from datetime import datetime
from typing import Dict, Any, List

def validate_vitals(vitals: Dict[str, Any]) -> Dict[str, Any]:
    """Validate vital signs and return validation results"""
    validation_results = {
        'is_valid': True,
        'warnings': [],
        'errors': []
    }
    
    # Blood Pressure Validation
    systolic = vitals.get('systolic', 0)
    diastolic = vitals.get('diastolic', 0)
    
    if systolic < 70 or systolic > 250:
        validation_results['errors'].append("Systolic blood pressure must be between 70-250 mmHg")
        validation_results['is_valid'] = False
    elif systolic > 140:
        validation_results['warnings'].append("Systolic blood pressure is elevated (>140 mmHg)")
    elif systolic < 90:
        validation_results['warnings'].append("Systolic blood pressure is low (<90 mmHg)")
    
    if diastolic < 40 or diastolic > 150:
        validation_results['errors'].append("Diastolic blood pressure must be between 40-150 mmHg")
        validation_results['is_valid'] = False
    elif diastolic > 90:
        validation_results['warnings'].append("Diastolic blood pressure is elevated (>90 mmHg)")
    elif diastolic < 60:
        validation_results['warnings'].append("Diastolic blood pressure is low (<60 mmHg)")
    
    # Heart Rate Validation
    heart_rate = vitals.get('heart_rate', 0)
    if heart_rate < 40 or heart_rate > 200:
        validation_results['errors'].append("Heart rate must be between 40-200 bpm")
        validation_results['is_valid'] = False
    elif heart_rate > 100:
        validation_results['warnings'].append("Heart rate is elevated (>100 bpm)")
    elif heart_rate < 60:
        validation_results['warnings'].append("Heart rate is low (<60 bpm)")
    
    # Temperature Validation
    temperature = vitals.get('temperature', 0)
    if temperature < 95.0 or temperature > 110.0:
        validation_results['errors'].append("Temperature must be between 95-110°F")
        validation_results['is_valid'] = False
    elif temperature > 100.4:
        validation_results['warnings'].append("Temperature indicates fever (>100.4°F)")
    elif temperature < 97.0:
        validation_results['warnings'].append("Temperature is low (<97°F)")
    
    # Respiratory Rate Validation
    respiratory_rate = vitals.get('respiratory_rate', 0)
    if respiratory_rate < 8 or respiratory_rate > 40:
        validation_results['errors'].append("Respiratory rate must be between 8-40 breaths/min")
        validation_results['is_valid'] = False
    elif respiratory_rate > 20:
        validation_results['warnings'].append("Respiratory rate is elevated (>20 breaths/min)")
    elif respiratory_rate < 12:
        validation_results['warnings'].append("Respiratory rate is low (<12 breaths/min)")
    
    # Oxygen Saturation Validation
    oxygen_saturation = vitals.get('oxygen_saturation', 0)
    if oxygen_saturation < 70 or oxygen_saturation > 100:
        validation_results['errors'].append("Oxygen saturation must be between 70-100%")
        validation_results['is_valid'] = False
    elif oxygen_saturation < 95:
        validation_results['warnings'].append("Oxygen saturation is low (<95%)")
    
    return validation_results

def format_consultation_summary(vitals: Dict[str, Any], symptoms: str, doctor: Dict[str, Any]) -> str:
    """Format a comprehensive consultation summary"""
    timestamp = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    
    # Format vitals
    vitals_summary = f"""
**VITAL SIGNS RECORDED:**
• Blood Pressure: {vitals.get('systolic', 'N/A')}/{vitals.get('diastolic', 'N/A')} mmHg
• Heart Rate: {vitals.get('heart_rate', 'N/A')} bpm
• Body Temperature: {vitals.get('temperature', 'N/A')}°F
• Respiratory Rate: {vitals.get('respiratory_rate', 'N/A')} breaths/min
• Oxygen Saturation: {vitals.get('oxygen_saturation', 'N/A')}%
"""
    
    # Format symptoms
    symptoms_summary = f"""
**SYMPTOMS REPORTED:**
{symptoms}
"""
    
    # Format recommendation
    recommendation_summary = f"""
**AI NURSE RECOMMENDATION:**
Based on your vital signs and symptoms, you have been matched with:

Dr. {doctor['name']}
Specialization: {doctor['specialization']}
Experience: {doctor['experience']} years
Rating: {doctor['rating']}/5.0
Location: {doctor['location']}
Consultation Fee: ${doctor['consultation_fee']}

**Reason for Recommendation:**
{doctor.get('match_reason', 'Best match based on your symptoms and medical needs.')}
"""
    
    # Combine all sections
    full_summary = f"""
AI NURSE CONSULTATION SUMMARY
Generated on: {timestamp}

{vitals_summary}

{symptoms_summary}

{recommendation_summary}

**IMPORTANT NOTES:**
• This assessment was provided by an AI Nurse Assistant for guidance purposes
• Please discuss all symptoms and concerns with your healthcare provider
• If you experience severe or worsening symptoms, seek immediate medical attention
• Bring this summary to your scheduled appointment with the doctor

**NEXT STEPS:**
1. Attend your scheduled appointment with Dr. {doctor['name']}
2. Bring any relevant medical records or insurance information
3. Prepare a list of questions you'd like to discuss
4. Follow up with the doctor's recommendations after your visit

This consultation summary is for informational purposes only and does not constitute medical advice.
"""
    
    return full_summary.strip()

def assess_symptom_urgency(symptoms: str) -> Dict[str, Any]:
    """Assess the urgency level of symptoms"""
    symptoms_lower = symptoms.lower()
    
    # Define urgency levels and keywords
    critical_keywords = [
        'chest pain', 'difficulty breathing', 'unconscious', 'severe bleeding',
        'severe head injury', 'stroke symptoms', 'heart attack', 'choking'
    ]
    
    high_urgency_keywords = [
        'severe pain', 'high fever', 'severe headache', 'sudden weakness',
        'severe abdominal pain', 'difficulty swallowing', 'severe dizziness'
    ]
    
    moderate_urgency_keywords = [
        'persistent pain', 'moderate fever', 'ongoing nausea', 'headache',
        'fatigue', 'mild chest discomfort', 'cough with blood'
    ]
    
    urgency_level = 'low'
    urgency_score = 1
    recommendations = []
    
    # Check for critical symptoms
    for keyword in critical_keywords:
        if keyword in symptoms_lower:
            urgency_level = 'critical'
            urgency_score = 10
            recommendations.append("Seek immediate emergency medical attention")
            recommendations.append("Call 911 or go to the nearest emergency room")
            break
    
    # Check for high urgency symptoms if not critical
    if urgency_level != 'critical':
        for keyword in high_urgency_keywords:
            if keyword in symptoms_lower:
                urgency_level = 'high'
                urgency_score = 7
                recommendations.append("Schedule urgent medical care within 24 hours")
                recommendations.append("Contact your doctor or visit urgent care")
                break
    
    # Check for moderate urgency symptoms if not high or critical
    if urgency_level not in ['critical', 'high']:
        for keyword in moderate_urgency_keywords:
            if keyword in symptoms_lower:
                urgency_level = 'moderate'
                urgency_score = 4
                recommendations.append("Schedule medical appointment within 2-3 days")
                recommendations.append("Monitor symptoms and seek care if worsening")
                break
    
    # Default low urgency
    if urgency_level == 'low':
        recommendations.append("Schedule routine medical consultation")
        recommendations.append("Continue monitoring symptoms")
    
    return {
        'urgency_level': urgency_level,
        'urgency_score': urgency_score,
        'recommendations': recommendations
    }

def format_appointment_details(appointment: Dict[str, Any]) -> str:
    """Format appointment details for display"""
    date_obj = datetime.fromisoformat(appointment['date'])
    formatted_date = date_obj.strftime("%A, %B %d, %Y")
    
    details = f"""
**APPOINTMENT DETAILS**

Patient: {appointment['patient_name']}
Phone: {appointment['patient_phone']}
Email: {appointment['patient_email']}

Doctor: Dr. {appointment['doctor']['name']}
Specialization: {appointment['doctor']['specialization']}
Experience: {appointment['doctor']['experience']} years
Rating: {appointment['doctor']['rating']}/5.0

Date: {formatted_date}
Time: {appointment['time']}
Location: {appointment['doctor']['location']}
Consultation Fee: ${appointment['doctor']['consultation_fee']}

Status: {appointment['status'].title()}
Scheduled: {datetime.fromisoformat(appointment['scheduled_at']).strftime("%m/%d/%Y at %I:%M %p")}
"""
    
    return details.strip()

def get_health_tips(specialization: str) -> List[str]:
    """Get health tips based on medical specialization"""
    tips_by_specialization = {
        'cardiology': [
            "Maintain a heart-healthy diet low in sodium and saturated fats",
            "Exercise regularly with your doctor's approval",
            "Monitor your blood pressure regularly",
            "Avoid smoking and limit alcohol consumption",
            "Manage stress through relaxation techniques"
        ],
        'pulmonology': [
            "Avoid smoking and secondhand smoke",
            "Practice deep breathing exercises",
            "Stay hydrated to help thin mucus",
            "Use air purifiers to reduce allergens",
            "Get vaccinated against respiratory infections"
        ],
        'gastroenterology': [
            "Eat smaller, more frequent meals",
            "Avoid foods that trigger your symptoms",
            "Stay hydrated and maintain fiber intake",
            "Limit spicy, fatty, or acidic foods",
            "Consider probiotics for digestive health"
        ],
        'neurology': [
            "Maintain a regular sleep schedule",
            "Stay mentally active with puzzles or reading",
            "Exercise regularly to improve brain health",
            "Manage stress and practice relaxation",
            "Avoid head injuries by wearing protective gear"
        ],
        'orthopedics': [
            "Maintain proper posture throughout the day",
            "Strengthen muscles around affected joints",
            "Use proper body mechanics when lifting",
            "Apply ice for acute injuries, heat for chronic pain",
            "Maintain a healthy weight to reduce joint stress"
        ],
        'dermatology': [
            "Protect skin from sun exposure with SPF",
            "Use gentle, fragrance-free skincare products",
            "Keep skin moisturized and clean",
            "Avoid scratching affected areas",
            "Monitor changes in moles or skin lesions"
        ],
        'endocrinology': [
            "Monitor blood sugar levels regularly if diabetic",
            "Maintain a consistent meal schedule",
            "Take medications as prescribed",
            "Stay active with regular physical activity",
            "Keep track of symptoms and energy levels"
        ]
    }
    
    general_tips = [
        "Follow your doctor's treatment recommendations",
        "Keep track of your symptoms and progress",
        "Maintain open communication with your healthcare team",
        "Follow up as scheduled with your doctor",
        "Ask questions during your medical appointments"
    ]
    
    specialization_key = specialization.lower().replace(' ', '_')
    specific_tips = tips_by_specialization.get(specialization_key, [])
    
    return specific_tips + general_tips[:2]  # Return specific tips + 2 general tips
