#!/usr/bin/env python3
"""Generate a simple text-based lab report for testing"""

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from datetime import datetime, timedelta

# Create PDF
pdf_path = "/Users/sudhersonjeyakodi/Projects/python/ai-patient-assist/db/sample_lab_report.pdf"
doc = SimpleDocTemplate(pdf_path, pagesize=letter,
                       rightMargin=72, leftMargin=72,
                       topMargin=72, bottomMargin=18)

elements = []
styles = getSampleStyleSheet()

# Title
title = ParagraphStyle(
    'CustomTitle',
    parent=styles['Heading1'],
    fontSize=16,
    textColor=colors.HexColor('#000000'),
    spaceAfter=6,
    alignment=1
)

# Add header
elements.append(Paragraph("PATHOLOGY LAB REPORT", title))
elements.append(Spacer(1, 0.2*inch))

# Patient info
patient_info = [
    ["Patient Name:", "John Doe"],
    ["Age/Gender:", "45 / Male"],
    ["Test Date:", datetime.now().strftime("%Y-%m-%d")],
    ["Report Date:", (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")],
]
t = Table(patient_info, colWidths=[2*inch, 3*inch])
t.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, -1), 10),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ('GRID', (0, 0), (-1, -1), 1, colors.grey),
]))
elements.append(t)
elements.append(Spacer(1, 0.3*inch))

# Lab results
elements.append(Paragraph("COMPLETE BLOOD COUNT (CBC)", styles['Heading2']))
elements.append(Spacer(1, 0.1*inch))

lab_data = [
    ["Test Name", "Result", "Unit", "Reference Range", "Status"],
    ["Hemoglobin", "14.5", "g/dL", "13.5 - 17.5", "Normal"],
    ["Hematocrit", "42", "%", "40 - 50", "Normal"],
    ["WBC (White Blood Cells)", "7.2", "K/uL", "4.5 - 11.0", "Normal"],
    ["Platelets", "250", "K/uL", "150 - 400", "Normal"],
    ["RBC", "4.8", "M/uL", "4.5 - 5.9", "Normal"],
]

table = Table(lab_data, colWidths=[2.2*inch, 1*inch, 1*inch, 1.5*inch, 1*inch])
table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, 0), 9),
    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ('FONTSIZE', (0, 1), (-1, -1), 9),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
]))
elements.append(table)
elements.append(Spacer(1, 0.2*inch))

# Chemistry panel
elements.append(Paragraph("BASIC METABOLIC PANEL (BMP)", styles['Heading2']))
elements.append(Spacer(1, 0.1*inch))

chem_data = [
    ["Test Name", "Result", "Unit", "Reference Range", "Status"],
    ["Glucose", "105", "mg/dL", "70 - 100", "Elevated"],
    ["Creatinine", "1.0", "mg/dL", "0.7 - 1.3", "Normal"],
    ["BUN", "18", "mg/dL", "7 - 20", "Normal"],
    ["Sodium", "140", "mEq/L", "135 - 145", "Normal"],
    ["Potassium", "4.2", "mEq/L", "3.5 - 5.0", "Normal"],
]

table2 = Table(chem_data, colWidths=[2.2*inch, 1*inch, 1*inch, 1.5*inch, 1*inch])
table2.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, 0), 9),
    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ('FONTSIZE', (0, 1), (-1, -1), 9),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
]))
elements.append(table2)
elements.append(Spacer(1, 0.2*inch))

# Lipid panel
elements.append(Paragraph("LIPID PANEL", styles['Heading2']))
elements.append(Spacer(1, 0.1*inch))

lipid_data = [
    ["Test Name", "Result", "Unit", "Reference Range", "Status"],
    ["Total Cholesterol", "210", "mg/dL", "< 200", "Elevated"],
    ["LDL", "135", "mg/dL", "< 100", "Elevated"],
    ["HDL", "45", "mg/dL", "> 40", "Normal"],
    ["Triglycerides", "120", "mg/dL", "< 150", "Normal"],
]

table3 = Table(lipid_data, colWidths=[2.2*inch, 1*inch, 1*inch, 1.5*inch, 1*inch])
table3.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, 0), 9),
    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ('FONTSIZE', (0, 1), (-1, -1), 9),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
]))
elements.append(table3)
elements.append(Spacer(1, 0.2*inch))

# Summary
elements.append(Paragraph("CLINICAL SUMMARY", styles['Heading2']))
summary = """
Patient presents with mild elevations in glucose (105 mg/dL) and lipid profile (Total Cholesterol 210, LDL 135). 
These findings suggest early metabolic changes. Complete blood count is within normal limits. 
Recommend dietary modifications and follow-up testing in 3 months.
"""
elements.append(Paragraph(summary, styles['Normal']))

# Build PDF
doc.build(elements)
print(f"✅ Sample lab report created: {pdf_path}")
