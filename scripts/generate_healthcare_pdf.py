"""Generate comprehensive healthcare policy PDF document."""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib import colors
from datetime import datetime


def create_healthcare_pdf(filename="healthcare_policies.pdf"):
    """Create a comprehensive multi-page healthcare policy PDF."""
    
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Define custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1f4788'),
        spaceAfter=12,
        alignment=1  # Center
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#2c5aa0'),
        spaceAfter=10,
        spaceBefore=10
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=6,
        alignment=4  # Justify
    )
    
    # ==================== PAGE 1: COVER & COMPANY DETAILS ====================
    story.append(Paragraph("HEALTHCARE SERVICES", title_style))
    story.append(Paragraph("Comprehensive Policy & Procedure Manual", styles['Heading2']))
    story.append(Spacer(1, 0.3*inch))
    
    story.append(Paragraph(f"Document Generated: {datetime.now().strftime('%B %d, %Y')}", body_style))
    story.append(Spacer(1, 0.5*inch))
    
    # Company Details
    story.append(Paragraph("COMPANY DETAILS", heading_style))
    company_data = [
        ["Organization Name:", "MedCare Healthcare Solutions Ltd."],
        ["Established:", "2010"],
        ["License Number:", "HC-2010-08-45678"],
        ["Headquarters:", "123 Medical Plaza, Health City, HC 45000"],
        ["Phone:", "+1-800-MEDCARE (633-2273)"],
        ["Email:", "info@medcare-healthcare.com"],
        ["Website:", "www.medcare-healthcare.com"],
        ["Registration Authority:", "State Medical Board & Health Department"],
        ["Accreditation:", "JCAHO, CAP, CLIA Certified"],
        ["Operating Hours:", "24/7 Emergency | 8 AM - 6 PM Outpatient Services"],
    ]
    
    company_table = Table(company_data, colWidths=[2*inch, 4*inch])
    company_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f0f8')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    story.append(company_table)
    
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("Service Divisions:", heading_style))
    divisions = [
        "• Emergency Department (ED)",
        "• Outpatient Clinics (General Practice, Specialties)",
        "• Laboratory Services (Clinical & Diagnostic)",
        "• Medical Imaging (X-Ray, CT, MRI, Ultrasound)",
        "• Surgical Services (General, Orthopedic, Cardiac)",
        "• Pharmacy Services",
    ]
    for div in divisions:
        story.append(Paragraph(div, body_style))
    
    story.append(PageBreak())
    
    # ==================== PAGE 2: BILLING & PAYMENT POLICIES ====================
    story.append(Paragraph("BILLING & PAYMENT POLICIES", heading_style))
    
    story.append(Paragraph("1. BILLING OVERVIEW", styles['Heading3']))
    story.append(Paragraph(
        "MedCare Healthcare Solutions operates on a comprehensive billing system that ensures "
        "transparent pricing and patient accountability. All services are billed according to "
        "service type, complexity, and insurance coverage status.",
        body_style
    ))
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("2. BILLING RATES & CHARGES", styles['Heading3']))
    
    billing_data = [
        ["Service Type", "Insurance Rate", "Self-Pay Rate", "Notes"],
        ["General Consultation", "$150", "$200", "Per visit, 30 minutes"],
        ["Specialist Consultation", "$250", "$350", "Per visit, 45 minutes"],
        ["Emergency Department", "$500-$2000", "$600-$2500", "Varies by severity"],
        ["Lab Tests (Basic Panel)", "$100-$300", "$150-$400", "Includes 10-15 tests"],
        ["CT Scan", "$1,200", "$1,600", "With contrast"],
        ["MRI Scan", "$1,500", "$2,000", "1 hour scan"],
        ["X-Ray", "$200", "$300", "Basic imaging"],
        ["Surgery (Minor)", "$3,000-$5,000", "$4,000-$6,500", "Excludes anesthesia"],
        ["Hospitalization (per day)", "$1,500", "$2,000", "Standard room"],
        ["ICU (per day)", "$3,500", "$4,500", "Intensive care"],
    ]
    
    billing_table = Table(billing_data, colWidths=[1.8*inch, 1.5*inch, 1.5*inch, 1.7*inch])
    billing_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
    ]))
    story.append(billing_table)
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("3. PAYMENT METHODS", styles['Heading3']))
    payment_methods = [
        "• Cash & Check",
        "• Credit/Debit Cards (Visa, Mastercard, American Express)",
        "• Insurance (see insurance section)",
        "• Bank Transfers",
        "• Online Payment Portal (www.medcare-healthcare.com/pay)",
        "• Medical Financing Options (0% APR for 12 months if approved)",
    ]
    for method in payment_methods:
        story.append(Paragraph(method, body_style))
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("4. PAYMENT POLICIES", styles['Heading3']))
    payment_policies = [
        "<b>Payment Timing:</b> Payment is due within 30 days of service or upon discharge. "
        "Emergency cases may require pre-authorization verification.",
        "<b>Insurance Claims:</b> For insured patients, we bill insurance within 5 business days. "
        "Patients are responsible for copays, deductibles, and coinsurance at time of service.",
        "<b>Deductibles:</b> Patient must meet annual deductible before insurance coverage begins. "
        "Self-pay patients receive 10% discount if full payment made within 7 days.",
        "<b>Late Payment Policy:</b> Overdue accounts (90+ days) may be referred to collections. "
        "Interest charge of 1.5% per month applies to outstanding balances.",
        "<b>Financial Hardship:</b> Patients facing financial difficulties may apply for payment plans "
        "(3-12 months, no interest) or charity care (based on income verification).",
    ]
    for policy in payment_policies:
        story.append(Paragraph(policy, body_style))
        story.append(Spacer(1, 0.08*inch))
    
    story.append(PageBreak())
    
    # ==================== PAGE 3: INSURANCE DETAILS ====================
    story.append(Paragraph("INSURANCE DETAILS & COVERAGE", heading_style))
    
    story.append(Paragraph("1. ACCEPTED INSURANCE PLANS", styles['Heading3']))
    story.append(Paragraph(
        "MedCare Healthcare is a participating provider with major insurance networks and accepts "
        "most commercial, government, and managed care plans.",
        body_style
    ))
    
    story.append(Spacer(1, 0.1*inch))
    insurance_data = [
        ["Plan Name", "Network Status", "Coverage %", "Copay"],
        ["BlueCross BlueShield", "In-Network", "80-90%", "$25-$50"],
        ["Aetna Health", "In-Network", "80%", "$30-$60"],
        ["United Healthcare", "In-Network", "85%", "$25-$40"],
        ["Cigna", "In-Network", "80%", "$30-$50"],
        ["Humana", "In-Network", "75-80%", "$40-$75"],
        ["Medicare Advantage", "In-Network", "80-90%", "$20-$100"],
        ["Medicaid", "In-Network", "100%", "$3-$5"],
        ["Out-of-Network Plans", "Out-of-Network", "50-60%", "Variable"],
    ]
    
    insurance_table = Table(insurance_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
    insurance_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
    ]))
    story.append(insurance_table)
    
    story.append(Spacer(1, 0.2*inch))
    story.append(Paragraph("2. COVERAGE DETAILS", styles['Heading3']))
    
    coverage_details = [
        ("<b>Preventive Services:</b> 100% covered (annual physicals, vaccinations, cancer screening)", "Included"),
        ("<b>Emergency Services:</b> 80-90% covered after deductible", "Hospital Care"),
        ("<b>Inpatient Hospital Care:</b> 80% covered; patient pays copay + coinsurance", "Hospitalization"),
        ("<b>Outpatient Surgery:</b> 80% covered; subject to surgical facility fee", "Day Surgery"),
        ("<b>Lab & Diagnostic Tests:</b> 90% covered (routine); 80% (advanced imaging)", "Diagnostics"),
        ("<b>Prescription Medications:</b> 70-80% covered; subject to formulary", "Pharmacy"),
        ("<b>Specialist Care:</b> 80% after copay ($30-$50)", "Referral Required"),
        ("<b>Physical Therapy:</b> 80% up to 30 visits/year", "Rehabilitation"),
    ]
    
    for coverage, category in coverage_details:
        story.append(Paragraph(coverage, body_style))
        story.append(Spacer(1, 0.05*inch))
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("3. WHAT IS NOT COVERED", styles['Heading3']))
    
    not_covered = [
        "• Cosmetic procedures (unless medically necessary)",
        "• Elective procedures not pre-authorized",
        "• Weight loss programs & bariatric surgery (unless meets medical criteria)",
        "• Fertility treatments & assisted reproduction",
        "• Dental services & orthodontics",
        "• Vision services & corrective lenses",
        "• Alternative medicine (acupuncture, chiropractic - varies by plan)",
        "• Experimental treatments not FDA-approved",
        "• Services from non-participating providers (unless emergency)",
    ]
    for item in not_covered:
        story.append(Paragraph(item, body_style))
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("4. DEDUCTIBLE & OUT-OF-POCKET LIMITS", styles['Heading3']))
    
    deductible_data = [
        ["", "Individual", "Family", "Out-of-Pocket Max (Individual)"],
        ["Standard Plan", "$500-$750", "$1,000-$1,500", "$2,500"],
        ["High Deductible Plan (HDHP)", "$1,500", "$3,000", "$5,000"],
        ["Medicare Plans", "$0-$250", "N/A", "$2,850"],
        ["Medicaid Plans", "$0-$100", "N/A", "None"],
    ]
    
    ded_table = Table(deductible_data, colWidths=[1.8*inch, 1.5*inch, 1.5*inch, 1.7*inch])
    ded_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightcyan),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(ded_table)
    
    story.append(PageBreak())
    
    # ==================== PAGE 4: MEDICAL PROCEDURES & PRE-TEST REQUIREMENTS ====================
    story.append(Paragraph("MEDICAL PROCEDURES & PRE-TEST REQUIREMENTS", heading_style))
    
    story.append(Paragraph("1. LABORATORY TESTS", styles['Heading3']))
    
    story.append(Paragraph("<b>Complete Blood Count (CBC)</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Measures red blood cells, white blood cells, and platelets to detect anemia, "
        "infection, or blood disorders.<br/>"
        "<b>Pre-Test Requirements:</b> No fasting required. Avoid strenuous exercise 24 hours before. "
        "Normal daily activities are fine.<br/>"
        "<b>Duration:</b> 5 minutes (blood draw)<br/>"
        "<b>Results:</b> 24 hours",
        body_style
    ))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Fasting Glucose Test</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Measures blood sugar levels to screen for diabetes.<br/>"
        "<b>Pre-Test Requirements:</b> <b>FASTING REQUIRED</b> - No food or beverage (except water) for "
        "8-12 hours before test. No gum, candy, or smoking. Discontinue if diabetic medications as directed by physician.<br/>"
        "<b>Duration:</b> 5 minutes (blood draw)<br/>"
        "<b>Results:</b> 24 hours",
        body_style
    ))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Comprehensive Metabolic Panel (CMP)</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Measures 14 components including glucose, electrolytes, kidney & liver function.<br/>"
        "<b>Pre-Test Requirements:</b> <b>FASTING REQUIRED</b> - No food/beverage (except water) for "
        "10-12 hours. Avoid strenuous exercise 24 hours prior. Continue regular medications unless instructed otherwise. "
        "Discontinue vitamin supplements 24 hours before.<br/>"
        "<b>Duration:</b> 5-10 minutes (blood draw)<br/>"
        "<b>Results:</b> 24-48 hours",
        body_style
    ))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Lipid Panel (Cholesterol Test)</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Measures total cholesterol, LDL, HDL, and triglycerides to assess heart disease risk.<br/>"
        "<b>Pre-Test Requirements:</b> <b>FASTING REQUIRED</b> - No food for 12 hours. Water allowed. "
        "No alcohol for 24 hours before test. Avoid fatty meals for 3-4 days prior. Take regular medications.<br/>"
        "<b>Duration:</b> 5 minutes (blood draw)<br/>"
        "<b>Results:</b> 24 hours",
        body_style
    ))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Thyroid Function Test (TSH, T3, T4)</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Evaluates thyroid gland function to detect hyper/hypothyroidism.<br/>"
        "<b>Pre-Test Requirements:</b> Fasting not required. If on thyroid medications, take them after the test. "
        "Avoid biotin supplements for 3 days before (can interfere with results). Regular medications OK.<br/>"
        "<b>Duration:</b> 5 minutes (blood draw)<br/>"
        "<b>Results:</b> 24 hours",
        body_style
    ))
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("2. IMAGING PROCEDURES", styles['Heading3']))
    
    story.append(Paragraph("<b>Chest X-Ray</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Visualizes lungs and heart to detect pneumonia, fractures, or heart disease.<br/>"
        "<b>Pre-Test Requirements:</b> Remove all metal objects (jewelry, buttons, zippers). Wear loose, metal-free clothing. "
        "Notify technician if pregnant. No special preparation needed.<br/>"
        "<b>Duration:</b> 10-15 minutes<br/>"
        "<b>Radiation Dose:</b> Low (equivalent to 10 days natural radiation)<br/>"
        "<b>Results:</b> 24-48 hours (radiologist review)",
        body_style
    ))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Computed Tomography (CT) Scan</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Detailed cross-sectional images for cancer detection, internal bleeding, trauma.<br/>"
        "<b>Pre-Test Requirements:</b> "
        "<b>WITH CONTRAST:</b> 4 hours NPO (nothing by mouth). Notify if allergic to contrast or shellfish. "
        "Verify kidney function (creatinine) if diabetic or >65 years. Wear metal-free clothing.<br/>"
        "<b>WITHOUT CONTRAST:</b> No special preparation; remove metal objects.<br/>"
        "<b>Duration:</b> 10-30 minutes (depends on body area)<br/>"
        "<b>Results:</b> 24-72 hours",
        body_style
    ))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Magnetic Resonance Imaging (MRI)</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Detailed images of soft tissues, organs; no radiation (uses magnetic field).<br/>"
        "<b>Pre-Test Requirements:</b> Remove ALL metal (pacemakers contraindicated; inform if have metallic implants). "
        "Wear loose, comfortable clothing. Fasting usually not required unless contrast injection. Avoid caffeine 24 hours prior "
        "to reduce anxiety.<br/>"
        "<b>Duration:</b> 30-60 minutes<br/>"
        "<b>Noise Level:</b> Loud (protective earmuffs provided)<br/>"
        "<b>Results:</b> 24-48 hours",
        body_style
    ))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Abdominal Ultrasound</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Evaluates gallbladder, liver, pancreas, spleen, kidneys using sound waves.<br/>"
        "<b>Pre-Test Requirements:</b> <b>NPO (NOTHING BY MOUTH) for 6-8 hours</b>. Wear comfortable, easy-to-remove clothing. "
        "Empty bladder before exam. Avoid carbonated beverages.<br/>"
        "<b>Duration:</b> 20-30 minutes<br/>"
        "<b>Results:</b> 24 hours (same-day for emergencies)",
        body_style
    ))
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("3. CARDIAC PROCEDURES", styles['Heading3']))
    
    story.append(Paragraph("<b>Electrocardiogram (ECG/EKG)</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Records electrical activity of heart; detects arrhythmias, MI, structural abnormalities.<br/>"
        "<b>Pre-Test Requirements:</b> No fasting required. Wear loose-fitting clothing for easy electrode placement. "
        "Avoid caffeine 24 hours before. Avoid lotions/oils on chest.<br/>"
        "<b>Duration:</b> 5-10 minutes (resting) | 20-30 minutes (stress test)<br/>"
        "<b>Results:</b> Immediate to 24 hours",
        body_style
    ))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Stress Test (Treadmill ECG)</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Evaluates heart function during exercise; detects coronary artery disease.<br/>"
        "<b>Pre-Test Requirements:</b> <b>FASTING 4-6 hours</b>. Wear comfortable athletic shoes and loose clothing. "
        "NO caffeine/stimulants 24 hours prior. Avoid heavy meals (light snack OK 2 hours before). Continue cardiac medications. "
        "Notify if chest pain, shortness of breath, dizziness during procedure.<br/>"
        "<b>Duration:</b> 30-45 minutes<br/>"
        "<b>Results:</b> 24-48 hours",
        body_style
    ))
    
    story.append(PageBreak())
    
    # ==================== PAGE 5: MORE PROCEDURES ====================
    story.append(Paragraph("ADDITIONAL PROCEDURES & GUIDELINES", heading_style))
    
    story.append(Paragraph("4. ENDOSCOPIC PROCEDURES", styles['Heading3']))
    
    story.append(Paragraph("<b>Upper Endoscopy (EGD)</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Direct visualization of esophagus, stomach, duodenum; diagnose ulcers, GERD, bleeding.<br/>"
        "<b>Pre-Test Requirements:</b> <b>NPO 6-8 hours</b>. Stop aspirin/NSAIDs 5 days before (risk of bleeding). "
        "Arrange transportation (sedation used). Sign consent forms. Remove dentures/contact lenses. Arrive 30 min early.<br/>"
        "<b>Duration:</b> 5-10 minutes procedure | 1-2 hours total visit<br/>"
        "<b>Recovery:</b> 30-60 minutes in recovery room. Throat sore for 24 hours. Soft diet advised.<br/>"
        "<b>Results:</b> Same day (biopsy results in 3-5 days)",
        body_style
    ))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Colonoscopy</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Purpose:</b> Screens/treats colon polyps, detects colorectal cancer, evaluates bleeding/diarrhea.<br/>"
        "<b>Pre-Test Requirements:</b> <b>BOWEL PREP REQUIRED</b> - Day before: clear liquid diet only, no red/purple fluids. "
        "Evening before: drink prescribed bowel prep solution (GoLYTELY, MiraLAX, etc.; results in multiple bowel movements). "
        "<b>Day of: NPO 4-6 hours</b>. Wear loose clothing. Arrange transportation. Remove valuables.<br/>"
        "<b>Duration:</b> 20-30 minutes procedure | 2-3 hours total visit<br/>"
        "<b>Recovery:</b> 30-60 minutes. Bloating/gas common. Light diet. Resume normal diet next day.<br/>"
        "<b>Results:</b> Same day discussion | detailed results in 1-2 weeks",
        body_style
    ))
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("5. SURGICAL PROCEDURES", styles['Heading3']))
    
    story.append(Paragraph("<b>Pre-Operative Requirements (All Surgeries)</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Pre-Op Evaluation:</b> History & physical within 30 days. EKG if >50 years. Lab work (CBC, CMP, PT/INR). "
        "Chest X-ray if history of lung disease.<br/>"
        "<b>Medication Management:</b> Discontinue anticoagulants (warfarin, dabigatran) 5-7 days before. "
        "Stop aspirin 7 days before. Take cardiac/antihypertensive meds with sip of water morning of surgery. "
        "Do NOT take on day of surgery: diabetes meds, diuretics.<br/>"
        "<b>Fasting (NPO):</b> <b>CRITICAL</b> - Solid food 6-8 hours before. Clear liquids up to 2 hours before. "
        "This prevents aspiration during anesthesia.<br/>"
        "<b>Skin Prep:</b> Shower/bathe night before with antibacterial soap. Do NOT apply lotion/makeup. Remove nail polish. "
        "Avoid deodorant on surgical site.<br/>"
        "<b>Day of Surgery:</b> Arrive 1-2 hours early. Use bathroom before pre-op. Remove dentures, contact lenses, jewelry, hearing aids. "
        "Wear hospital gown provided.",
        body_style
    ))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Post-Operative Care (General)</b>", styles['Heading4']))
    story.append(Paragraph(
        "<b>Immediately Post-Op:</b> Recovery room monitoring (vitals, pain control, nausea management). "
        "Gradually increase activity. Ice applied to reduce swelling.<br/>"
        "<b>First 24-48 Hours:</b> Rest at home. No driving (anesthesia effects). Pain management with prescribed medications. "
        "Elevate affected area. Compression if applicable. Soft diet, plenty of fluids.<br/>"
        "<b>Wound Care:</b> Keep incision clean & dry. Change dressings per instructions. Watch for signs of infection "
        "(increasing redness, warmth, pus, fever >101.5°F). Report immediately if present.<br/>"
        "<b>Activity Progression:</b> Return to light activities by day 3-5. Full activity in 2-6 weeks (varies by procedure). "
        "No heavy lifting (>10 lbs) for 4-6 weeks. Follow PT if prescribed.",
        body_style
    ))
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("6. VACCINATION REQUIREMENTS", styles['Heading3']))
    
    vaccination_data = [
        ["Vaccine", "Frequency", "Age Group", "Special Notes"],
        ["COVID-19", "Every 6 months", "All ages", "Updated boosters recommended"],
        ["Influenza (Flu)", "Annually (Fall)", "6 months+", "LAIV contraindicated if immunocompromised"],
        ["Pneumococcal", "1-2 doses", ">65 or high-risk", "2024 guideline: single dose (Pneumococcal20)"],
        ["Tdap", "One dose + Td booster q10yr", "All adults", "Pertussis protection"],
        ["Measles/Mumps/Rubella", "2 doses", "Age 1-2", "Contraindicated if pregnant"],
        ["Varicella (Chickenpox)", "2 doses", "Age 1-2", "Or immunity documentation"],
        ["HPV", "2-3 doses", "Age 9-45", "Better efficacy if <26 years"],
        ["Shingles (Shingrix)", "2 doses (2-6mo apart)", ">50 years", "Preferred over Zostavax"],
    ]
    
    vac_table = Table(vaccination_data, colWidths=[1.3*inch, 1.3*inch, 1.2*inch, 1.9*inch])
    vac_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(vac_table)
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("<b>Post-Vaccination Guidelines:</b>", body_style))
    post_vac = [
        "• Observe for 15 minutes (common reactions occur immediately)",
        "• Mild fever, soreness at injection site, mild malaise are normal",
        "• Take acetaminophen/ibuprofen for fever or discomfort",
        "• Rest and hydrate well for 24-48 hours after",
        "• Report severe reactions immediately to clinic",
    ]
    for item in post_vac:
        story.append(Paragraph(item, body_style))
    
    story.append(PageBreak())
    
    # ==================== PAGE 6: INFECTION CONTROL & PATIENT RIGHTS ====================
    story.append(Paragraph("INFECTION CONTROL & PATIENT RIGHTS", heading_style))
    
    story.append(Paragraph("1. INFECTION PREVENTION MEASURES", styles['Heading3']))
    
    story.append(Paragraph("<b>Universal Precautions:</b>", body_style))
    precautions = [
        "• All staff uses hand hygiene (wash/sanitize) before/after patient contact",
        "• Personal protective equipment (gloves, masks, gowns) used per procedure type",
        "• Instruments sterilized per CDC guidelines in authorized autoclave",
        "• Single-use equipment (syringes, needles) disposed in approved sharps containers",
        "• Respiratory droplet precautions for contagious respiratory conditions",
        "• Contact precautions for certain infectious conditions",
    ]
    for p in precautions:
        story.append(Paragraph(p, body_style))
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("2. PATIENT RIGHTS & RESPONSIBILITIES", styles['Heading3']))
    
    story.append(Paragraph("<b>Patient Rights:</b>", body_style))
    rights = [
        "• Right to respectful, dignified care regardless of race, gender, religion, sexual orientation",
        "• Right to informed consent (understand procedure, risks, alternatives before proceeding)",
        "• Right to medical privacy (HIPAA compliance)",
        "• Right to access medical records (request within 5-7 business days)",
        "• Right to refuse treatment",
        "• Right to pain management",
        "• Right to provider continuity where possible",
        "• Right to file complaints/grievances without retaliation",
    ]
    for r in rights:
        story.append(Paragraph(r, body_style))
    
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("<b>Patient Responsibilities:</b>", body_style))
    responsibilities = [
        "• Provide accurate medical/family history",
        "• Inform providers of current medications/supplements",
        "• Report new symptoms promptly",
        "• Attend appointments on time or cancel 24 hours in advance",
        "• Follow care plan recommendations",
        "• Treat staff with respect; no violence/threats tolerated",
        "• Pay bills per agreed payment plan",
        "• Notify of changes in contact information",
    ]
    for r in responsibilities:
        story.append(Paragraph(r, body_style))
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("3. CANCELLATION POLICY", styles['Heading3']))
    story.append(Paragraph(
        "• Patients must cancel/reschedule appointments 24 hours in advance. "
        "Cancellations within 24 hours may be charged a cancellation fee ($50). "
        "No-shows (missed appointments without prior notice) are charged full fee ($150). "
        "Multiple no-shows may result in discharge from practice.",
        body_style
    ))
    
    story.append(Spacer(1, 0.15*inch))
    story.append(Paragraph("4. EMERGENCY CONTACT & AFTER-HOURS POLICY", styles['Heading3']))
    story.append(Paragraph(
        "<b>Emergency Department:</b> Open 24/7 for life-threatening conditions. Call 911 or visit ED directly.<br/>"
        "<b>After-Hours Urgent Care:</b> (6 PM - 8 AM weekdays, all day weekends) - Call main number for urgent nursing advice. "
        "On-call physician available for emergencies.<br/>"
        "<b>Non-Urgent Issues:</b> Schedule regular appointment or use online patient portal for messaging (response within 24-48 hours).",
        body_style
    ))
    
    # Build PDF
    doc.build(story)
    print(f"✓ PDF created successfully: {filename}")
    return filename


if __name__ == "__main__":
    import os
    
    # Create PDF in ai-patient-assist directory
    output_path = os.path.join(os.path.dirname(__file__), "healthcare_policies.pdf")
    create_healthcare_pdf(output_path)
    print(f"Location: {output_path}")
