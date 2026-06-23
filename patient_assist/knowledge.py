"""General knowledge tool for patient-assist.
Provides `answer_general(query: str) -> str` which first checks a small FAQ
then falls back to a web search using the existing `tools.search_tool`.
"""
from typing import Optional as _Optional
import re

try:
    from tools.search_tool import search as web_search
except Exception:
    web_search = None

# Available doctors in the network with specialties and availability
DOCTORS = [
    {"name": "Dr. Smith", "specialty": "Cardiologist", "availability": "Available"},
    {"name": "Dr. Johnson", "specialty": "Dermatologist", "availability": "Available"},
    {"name": "Dr. Williams", "specialty": "Pediatrician", "availability": "Available"},
    {"name": "Dr. Brown", "specialty": "Neurologist", "availability": "On Leave"},
    {"name": "Dr. Davis", "specialty": "Orthopedic Surgeon", "availability": "Available"},
    {"name": "Dr. Miller", "specialty": "Gastroenterologist", "availability": "Available"},
    {"name": "Dr. Wilson", "specialty": "Pulmonologist", "availability": "Available"},
    {"name": "Dr. Moore", "specialty": "Endocrinologist", "availability": "Available"},
    {"name": "Dr. Taylor", "specialty": "Rheumatologist", "availability": "On Leave"},
    {"name": "Dr. Anderson", "specialty": "Ophthalmologist", "availability": "Available"},
    {"name": "Dr. Thomas", "specialty": "ENT Specialist", "availability": "Available"},
    {"name": "Dr. Jackson", "specialty": "Oncologist", "availability": "Available"},
    {"name": "Dr. White", "specialty": "Psychiatrist", "availability": "Available"},
    {"name": "Dr. Harris", "specialty": "Urologist", "availability": "Available"},
    {"name": "Dr. Martin", "specialty": "General Practitioner", "availability": "Available"},
]

# Symptom to Specialty Mapping
SYMPTOMS = {
    "chest pain": "Cardiologist",
    "heart": "Cardiologist",
    "palpitations": "Cardiologist",
    "shortness of breath": "Pulmonologist",
    "breathing": "Pulmonologist",
    "cough": "Pulmonologist",
    "skin": "Dermatologist",
    "rash": "Dermatologist",
    "acne": "Dermatologist",
    "back pain": "Orthopedic Surgeon",
    "joint pain": "Orthopedic Surgeon",
    "fracture": "Orthopedic Surgeon",
    "headache": "Neurologist",
    "migraine": "Neurologist",
    "seizure": "Neurologist",
    "eye": "Ophthalmologist",
    "vision": "Ophthalmologist",
    "ear": "ENT Specialist",
    "nose": "ENT Specialist",
    "throat": "ENT Specialist",
    "stomach": "Gastroenterologist",
    "digestive": "Gastroenterologist",
    "diarrhea": "Gastroenterologist",
    "fever": "General Practitioner",
    "cold": "General Practitioner",
    "flu": "General Practitioner",
    "diabetes": "Endocrinologist",
    "thyroid": "Endocrinologist",
    "joint": "Rheumatologist",
    "arthritis": "Rheumatologist",
}


FAQ = {
    # Heart & Cardiovascular
    "what is hypertension": "Hypertension (high blood pressure) is when blood pressure in arteries is persistently elevated (≥130/80 mmHg). Causes include poor diet, lack of exercise, obesity, and genetics. Managed through lifestyle changes (exercise, low-sodium diet, weight loss) and medications like ACE inhibitors, beta-blockers, or diuretics.",
    "hypertension": "High blood pressure (hypertension) is a silent condition that increases risk of heart attack and stroke. Normal BP is below 120/80 mmHg. Reduce it by limiting salt, exercising regularly, reducing alcohol, and taking prescribed medication.",
    "what is a heart attack": "A heart attack (myocardial infarction) occurs when blood flow to the heart is blocked, usually by a clot. Symptoms: chest pain/pressure, pain radiating to arm or jaw, shortness of breath, sweating. Call emergency services immediately. Every minute matters.",
    "heart attack symptoms": "Heart attack symptoms include: chest pain or tightness, pain spreading to arm/shoulder/jaw, shortness of breath, sweating, nausea, dizziness, and fatigue. Women may have less obvious symptoms like nausea and back pain. Seek emergency care immediately.",
    "what is ecg": "An ECG (electrocardiogram) is a non-invasive test recording the heart's electrical activity. It detects rhythm problems, heart attacks, and cardiac conditions. Takes 5-10 minutes with sticky electrodes on the skin. No special preparation needed.",
    "ecg": "An ECG (electrocardiogram) records the heart's electrical activity. Used to diagnose heart rhythm problems, heart attacks, and cardiomyopathy. The test is painless, takes about 10 minutes, and involves attaching electrodes to the chest, arms, and legs.",
    "cholesterol": "Cholesterol is a fatty substance in blood. High LDL ('bad') cholesterol raises heart disease risk. Healthy levels: Total < 200 mg/dL, LDL < 100 mg/dL, HDL > 60 mg/dL. Reduce it through diet (less saturated fat), exercise, and statins if prescribed.",
    "what is cholesterol": "Cholesterol is a fatty substance in blood essential for cell function. Too much LDL cholesterol causes arterial plaque buildup leading to heart disease. Managed through diet, exercise, and cholesterol-lowering medications (statins).",
    "what is angina": "Angina is chest pain caused by reduced blood flow to the heart. It's a symptom of coronary artery disease. Feels like pressure or squeezing in the chest, often triggered by exertion or stress. Managed with nitrates, beta-blockers, and lifestyle changes.",

    # Diabetes & Endocrine
    "what is diabetes": "Diabetes is a chronic condition where blood sugar is too high. Type 1: immune system destroys insulin-producing cells (requires insulin). Type 2: body doesn't use insulin well (managed with diet, exercise, oral medications). Normal fasting blood sugar: 70-99 mg/dL.",
    "diabetes symptoms": "Diabetes symptoms include: frequent urination, excessive thirst, unexplained weight loss, blurred vision, slow-healing wounds, fatigue, and frequent infections. Type 2 may develop slowly and be symptomless early on.",
    "type 2 diabetes": "Type 2 diabetes is the most common form. Blood sugar rises when cells resist insulin. Managed with healthy diet (low sugar, complex carbs), regular exercise, weight loss, and medications like metformin. HbA1c should be below 7%.",
    "blood sugar": "Normal blood sugar: fasting 70-99 mg/dL, after meals < 140 mg/dL. Prediabetes: 100-125 mg/dL fasting. Diabetes: ≥ 126 mg/dL fasting. Monitor regularly if you have risk factors: obesity, family history, sedentary lifestyle.",
    "thyroid": "The thyroid gland controls metabolism. Hypothyroidism (underactive): fatigue, weight gain, cold sensitivity — treated with levothyroxine. Hyperthyroidism (overactive): weight loss, rapid heartbeat, anxiety — treated with antithyroid drugs or radioiodine.",
    "what is thyroid": "The thyroid gland produces hormones regulating metabolism, heart rate, and energy. Hypothyroidism causes fatigue and weight gain. Hyperthyroidism causes weight loss and anxiety. Diagnosed with blood TSH levels. Both are manageable with medication.",

    # Respiratory
    "what is asthma": "Asthma is a chronic condition where airways become inflamed and narrow, making breathing difficult. Triggered by allergens, exercise, cold air, or stress. Managed with inhalers: reliever (blue) for acute attacks, preventer (brown/purple) for daily control.",
    "asthma": "Asthma causes recurring episodes of wheezing, breathlessness, chest tightness, and coughing. Triggers include dust mites, pollen, pet dander, smoke, and exercise. Treatment includes bronchodilator inhalers and corticosteroids. Avoid known triggers.",
    "pneumonia": "Pneumonia is a lung infection causing air sacs to fill with fluid or pus. Symptoms: cough with phlegm, fever, chills, difficulty breathing, chest pain. Treated with antibiotics (bacterial) or antivirals (viral). Seek medical care if breathing is labored.",
    "what is bronchitis": "Bronchitis is inflammation of the bronchial tubes. Acute bronchitis is usually viral, lasting 1-3 weeks. Chronic bronchitis (from smoking) lasts months. Symptoms: cough, mucus, fatigue, slight fever. Treated with rest, fluids, and inhalers if needed.",
    "copd": "COPD (Chronic Obstructive Pulmonary Disease) is a progressive lung disease causing breathing difficulty. Main cause: smoking. Symptoms: chronic cough, wheezing, shortness of breath. No cure but managed with inhalers, pulmonary rehab, and oxygen therapy.",

    # Digestive
    "what is ibs": "IBS (Irritable Bowel Syndrome) is a common gut disorder causing abdominal pain, bloating, and altered bowel habits (diarrhea, constipation, or both). Managed with dietary changes (low-FODMAP diet), stress reduction, and medications.",
    "acid reflux": "Acid reflux (GERD) occurs when stomach acid flows back into the esophagus, causing heartburn. Managed by avoiding trigger foods (spicy, fatty, caffeine, alcohol), eating smaller meals, not lying down after eating, and antacids or PPIs (proton pump inhibitors).",
    "what is gastritis": "Gastritis is inflammation of the stomach lining, often caused by H. pylori bacteria, NSAIDs, or alcohol. Symptoms: stomach pain, nausea, vomiting, feeling full. Treated with antacids, proton pump inhibitors, and antibiotics for H. pylori.",
    "constipation": "Constipation is fewer than 3 bowel movements per week with hard, dry stools. Causes: low fiber diet, dehydration, inactivity. Remedies: increase fiber (fruits, vegetables, whole grains), drink more water, exercise regularly, and use laxatives if needed.",
    "diarrhea treatment": "For diarrhea: stay hydrated (oral rehydration salts), eat bland foods (BRAT diet: bananas, rice, applesauce, toast), avoid dairy and fatty foods. See a doctor if diarrhea lasts more than 3 days, contains blood, or is accompanied by high fever.",

    # Mental Health
    "what is anxiety": "Anxiety is excessive worry or fear that interferes with daily life. Symptoms: racing heart, sweating, trembling, insomnia, difficulty concentrating. Treated with therapy (CBT), lifestyle changes, and medications (SSRIs, benzodiazepines). Very treatable.",
    "anxiety": "Anxiety disorders are the most common mental health condition. Types: generalized anxiety, panic disorder, social anxiety. Management: therapy, exercise, mindfulness, reduced caffeine, sleep hygiene, and if needed, medication from a psychiatrist.",
    "what is depression": "Depression is a mood disorder causing persistent sadness, hopelessness, and loss of interest. Symptoms: fatigue, sleep changes, appetite changes, difficulty concentrating. Treated with therapy (CBT), antidepressants (SSRIs), and lifestyle changes. Always seek professional help.",
    "depression": "Depression affects how you feel, think, and function. It's a medical condition, not a weakness. Treatment: psychotherapy, antidepressant medications, exercise, social support. If you're having thoughts of self-harm, contact a mental health professional immediately.",
    "stress": "Chronic stress affects physical and mental health. Symptoms: headaches, muscle tension, fatigue, insomnia, irritability. Management: exercise, relaxation techniques (deep breathing, meditation), adequate sleep, social support, and setting boundaries.",
    "insomnia": "Insomnia is difficulty falling or staying asleep. Causes: stress, anxiety, poor sleep hygiene, caffeine, screen time. Treatment: cognitive behavioral therapy (CBT-I), sleep hygiene (consistent schedule, dark/cool room), limiting screens before bed.",

    # Pain & Musculoskeletal
    "back pain": "Most back pain is musculoskeletal and resolves in weeks. Treatment: stay active (avoid bed rest), over-the-counter pain relievers (ibuprofen, acetaminophen), heat/ice therapy, and physiotherapy. See a doctor if pain radiates to legs or is severe.",
    "what is arthritis": "Arthritis is joint inflammation causing pain, swelling, and stiffness. Osteoarthritis (wear and tear): common in older adults. Rheumatoid arthritis (autoimmune): can affect all ages. Managed with exercise, pain relief, physiotherapy, and disease-modifying drugs for RA.",
    "arthritis treatment": "Arthritis treatment includes: anti-inflammatory medications (NSAIDs), physiotherapy, weight management to reduce joint stress, hot/cold therapy, and in severe cases, joint injections or replacement surgery.",
    "migraine": "Migraines are severe headaches often with nausea, vomiting, and light sensitivity. Triggers: stress, hormonal changes, certain foods (caffeine, aged cheese, alcohol), dehydration. Treated with triptans, pain relievers, and preventive medications.",

    # Infections
    "fever": "Fever (temperature > 38°C/100.4°F) is the body fighting infection. Treatment: rest, fluids, paracetamol or ibuprofen to reduce fever. See a doctor if fever is above 39.5°C, lasts more than 3 days, or is accompanied by severe symptoms.",
    "flu symptoms": "Flu symptoms: sudden fever, severe muscle aches, headache, fatigue, dry cough, sore throat, runny nose. Unlike a cold, flu comes on suddenly and feels much worse. Rest, fluids, and antivirals (oseltamivir) within 48 hours can reduce severity.",
    "covid symptoms": "COVID-19 symptoms include: fever, cough, shortness of breath, fatigue, loss of smell/taste, sore throat, headache. Get tested if symptomatic. Isolate to prevent spreading. Seek emergency care if having breathing difficulty.",
    "urinary tract infection": "UTI symptoms: burning urination, frequent urge to urinate, cloudy/dark urine, pelvic pain, mild fever. Treated with antibiotics. Drink plenty of water. More common in women. See a doctor promptly as it can spread to kidneys if untreated.",
    "uti": "A UTI (Urinary Tract Infection) is a bacterial infection in the urinary system. Symptoms: burning urination, frequency, cloudy urine. Treated with antibiotics prescribed by a doctor. Drink plenty of fluids and maintain good hygiene to prevent recurrence.",

    # Skin
    "what is eczema": "Eczema (atopic dermatitis) is a chronic skin condition causing dry, itchy, inflamed skin. Triggers: soaps, detergents, stress, allergens. Managed with moisturizers, topical corticosteroids, avoiding triggers, and antihistamines for itch.",
    "psoriasis": "Psoriasis is an autoimmune condition causing rapid skin cell buildup, forming scales and red patches. Triggers: stress, infections, certain medications. Treated with topical creams, phototherapy, and systemic medications (biologics for severe cases).",
    "what is acne": "Acne occurs when hair follicles clog with oil and dead skin. Common in teenagers but can affect adults. Treatment: gentle cleansers, benzoyl peroxide, salicylic acid, retinoids, and antibiotics. A dermatologist can prescribe stronger treatments.",

    # Women's Health
    "what is pcos": "PCOS (Polycystic Ovary Syndrome) is a hormonal disorder in women causing irregular periods, excess androgen, and ovarian cysts. Symptoms: irregular periods, acne, excess hair growth, weight gain. Managed with lifestyle changes, birth control pills, and metformin.",
    "pcos": "PCOS affects hormone levels causing irregular periods, fertility issues, and metabolic problems. Treatment focuses on managing symptoms: hormonal birth control for irregular periods, clomiphene for fertility, and metformin for insulin resistance.",
    "menstrual pain": "Menstrual cramps (dysmenorrhea) are caused by uterine contractions. Relief: ibuprofen or naproxen (anti-inflammatories), heat pads, gentle exercise. Severe or worsening cramps may indicate endometriosis — see a gynecologist.",

    # Nutrition & Lifestyle
    "healthy diet": "A healthy diet includes: plenty of fruits and vegetables (5+ servings/day), whole grains, lean proteins (fish, chicken, legumes), healthy fats (olive oil, nuts), and limited sugar, salt, and processed foods. Drink 8 glasses of water daily.",
    "how much water to drink": "Adults should drink approximately 8 cups (2 liters) of water per day. More if you exercise, live in a hot climate, or are pregnant. Signs of dehydration: dark urine, fatigue, dizziness, dry mouth.",
    "how much exercise": "Adults need at least 150 minutes of moderate aerobic exercise (brisk walking, swimming) or 75 minutes of vigorous exercise per week, plus muscle-strengthening activities twice a week. Even 30 minutes daily reduces chronic disease risk significantly.",
    "bmi": "BMI (Body Mass Index) = weight(kg) / height(m)². Ranges: Underweight: < 18.5, Normal: 18.5-24.9, Overweight: 25-29.9, Obese: ≥ 30. BMI is a screening tool — consult a doctor for complete health assessment.",
    "what is bmi": "BMI measures body fat based on height and weight. Normal BMI is 18.5-24.9. Overweight is 25-29.9, Obese is 30+. High BMI increases risk of diabetes, heart disease, and joint problems. Weight loss of even 5-10% significantly reduces health risks.",

    # First Aid
    "first aid for burns": "For minor burns: run cool (not cold) water over the burn for 10-20 minutes. Don't use ice, butter, or toothpaste. Cover with a sterile non-stick bandage. For severe burns (large area, deep, face/hands/feet): call emergency services immediately.",
    "first aid for choking": "For choking: encourage coughing. If unable to speak/breathe, perform 5 back blows between shoulder blades, then 5 abdominal thrusts (Heimlich maneuver). For infants, use back blows and chest thrusts. Call emergency services if unresolved.",
    "first aid bleeding": "To stop bleeding: apply direct pressure with a clean cloth. Maintain pressure for 10-15 minutes without removing. Elevate the injured area above heart level. For severe bleeding that doesn't stop, call emergency services immediately.",

    # Vitamins & Supplements
    "vitamin d": "Vitamin D is essential for bone health and immune function. Deficiency is common especially in low-sunlight regions. Sources: sunlight exposure, fatty fish, egg yolks, fortified foods. Supplementation of 1000-2000 IU daily is often recommended.",
    "iron deficiency": "Iron deficiency anemia causes fatigue, weakness, pale skin, and shortness of breath. Sources of iron: red meat, spinach, lentils, tofu. Vitamin C enhances iron absorption. Supplements prescribed by a doctor if dietary intake is insufficient.",
    "vitamin b12": "Vitamin B12 is essential for nerve function and red blood cell production. Deficiency causes fatigue, numbness, memory problems. Found in meat, fish, dairy, eggs. Vegans/vegetarians need supplements. Injections available for severe deficiency.",
}


def _lookup_faq(query: str) -> _Optional[str]:
    q = query.lower().strip()
    # Exact phrase match first
    for k, v in FAQ.items():
        if k in q:
            return v
    # Multi-word partial match for broader coverage
    for k, v in FAQ.items():
        words = k.split()
        if len(words) > 1 and all(word in q for word in words):
            return v
    return None


def _get_specialty_from_llm(query: str) -> _Optional[str]:
    """Use Groq to identify the medical specialty from a query."""
    try:
        from groq import Groq
        import os
        if not os.environ.get("GROQ_API_KEY"):
            return None
        specialties = list(set(doc["specialty"] for doc in DOCTORS))
        client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": (
                    f"You are a medical triage assistant. Given a patient's message, identify "
                    f"the most appropriate medical specialty from this list: {', '.join(specialties)}. "
                    f"If the message does not describe a symptom or medical concern, respond with 'none'. "
                    f"Respond with ONLY the specialty name or 'none', nothing else."
                )},
                {"role": "user", "content": query}
            ],
            max_tokens=10,
            temperature=0
        )
        result = response.choices[0].message.content.strip()
        if result.lower() == "none":
            return None
        # Match to exact specialty name (case-insensitive)
        for spec in specialties:
            if spec.lower() == result.lower():
                return spec
        return None
    except Exception:
        return None


def _check_symptoms(query: str) -> _Optional[str]:
    """Use LLM to detect symptoms and recommend appropriate doctors."""
    found_specialty = _get_specialty_from_llm(query)

    if not found_specialty:
        return None

    matching_doctors = [doc for doc in DOCTORS if doc["specialty"] == found_specialty]
    if not matching_doctors:
        return f"No doctors found for {found_specialty}."

    available = [d for d in matching_doctors if d["availability"] == "Available"]
    on_leave = [d for d in matching_doctors if d["availability"] == "On Leave"]

    response = f"Based on your symptoms, you should visit a {found_specialty}.\n\n"
    if available:
        response += "Available:\n"
        for doc in available:
            response += f"✓ {doc['name']}\n"
    if on_leave:
        response += "\nOn Leave:\n"
        for doc in on_leave:
            response += f"⏸ {doc['name']}\n"
    response += "\nYou can book an appointment with any available doctor."
    return response


def _lookup_faq(query: str) -> _Optional[str]:
    q = query.lower().strip()
    for k, v in FAQ.items():
        if k in q:
            return v
    return None


def _check_doctor(query: str) -> _Optional[str]:
    """Check if query is asking about a doctor. If not in our network, return appropriate message."""
    q = query.lower().strip()
    
    # Check if query is asking about a doctor (contains "dr." or "doctor")
    if "dr." not in q and "doctor" not in q:
        return None
    
    # Extract doctor name from query
    match = re.search(r"(?:dr\.?\s+)?([a-z]+)", q)
    if not match:
        return None
    
    doctor_name = match.group(1).capitalize()
    
    # Check if doctor exists in our network (case-insensitive)
    for doc in DOCTORS:
        doc_full_name = doc["name"]
        if doctor_name.lower() in doc_full_name.lower() or doc_full_name.lower() in f"dr. {doctor_name}".lower():
            status = "✓ Available" if doc["availability"] == "Available" else "⏸ On Leave"
            return f"{doc_full_name} - {doc['specialty']}\nStatus: {status}\nYou can book an appointment if available."
    
    # Doctor not found - show available doctors
    available_doctors = "\n".join([
        f"• {doc['name']} ({doc['specialty']}) - {doc['availability']}"
        for doc in DOCTORS
    ])
    return f"Dr. {doctor_name} is not associated with our healthcare network.\n\nAvailable Doctors:\n{available_doctors}"


def answer_general(query: str) -> str:
    """Answer general patient queries using symptom check, doctor check, FAQ, or web search fallback."""
    if not query:
        return "Please provide a question."
    
    # Check if asking about symptoms first (highest priority)
    symptom_response = _check_symptoms(query)
    if symptom_response:
        return symptom_response
    
    # Check if asking about a doctor
    doctor_response = _check_doctor(query)
    if doctor_response:
        return doctor_response
    
    # Check FAQ
    faq = _lookup_faq(query)
    if faq:
        return faq

    if web_search:
        try:
            return web_search(query)
        except Exception as e:
            return f"Search failed: {e}"
    return "I don't know that. Try asking about symptoms, conditions, or services."
