import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.colors import HexColor

def generate_pdf(student, prediction, report_text, filepath):
    # Setup document
    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    story = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    primary_color = HexColor('#4f46e5')   # Indigo
    secondary_color = HexColor('#1e293b') # Dark Slate
    text_color = HexColor('#334155')      # Charcoal
    border_color = HexColor('#e2e8f0')    # Light Grey
    
    # Define colors based on risk level
    risk_level = prediction.get('risk_level', 'Medium')
    if risk_level == 'High':
        risk_color = colors.HexColor('#ef4444') # Red
    elif risk_level == 'Medium':
        risk_color = colors.HexColor('#f59e0b') # Orange
    else:
        risk_color = colors.HexColor('#10b981') # Green
        
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        textColor=primary_color,
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        textColor=colors.HexColor('#64748b'),
        spaceAfter=20
    )
    
    h1_style = ParagraphStyle(
        'Heading1_Custom',
        fontName='Helvetica-Bold',
        fontSize=12,
        textColor=secondary_color,
        spaceBefore=12,
        spaceAfter=8,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'Body_Custom',
        fontName='Helvetica',
        fontSize=9,
        textColor=text_color,
        leading=13,
        spaceAfter=6
    )
    
    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        fontName='Helvetica',
        fontSize=9,
        textColor=text_color,
        leading=13,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )
    
    # Header Section
    story.append(Paragraph("EduLoan Career Success Report", title_style))
    story.append(Paragraph("AI-Powered Placement Probability & Loan Repayment Risk Analysis", subtitle_style))
    story.append(Spacer(1, 5))
    
    # Table 1: Comprehensive Student Profile (14 features)
    profile_data = [
        [
            Paragraph("<b>Course Type:</b>", body_style), Paragraph(str(student.get('course', 'N/A')), body_style),
            Paragraph("<b>College Tier:</b>", body_style), Paragraph(str(student.get('institute_tier', 'N/A')), body_style)
        ],
        [
            Paragraph("<b>CGPA:</b>", body_style), Paragraph(str(student.get('cgpa', 'N/A')), body_style),
            Paragraph("<b>Search Region:</b>", body_style), Paragraph(str(student.get('region', 'N/A')), body_style)
        ],
        [
            Paragraph("<b>Internships Completed:</b>", body_style), Paragraph(str(student.get('internship_count', '0')), body_style),
            Paragraph("<b>Projects Completed:</b>", body_style), Paragraph(str(student.get('projects', '0')), body_style)
        ],
        [
            Paragraph("<b>Certifications count:</b>", body_style), Paragraph(str(student.get('certifications', '0')), body_style),
            Paragraph("<b>Aptitude Score:</b>", body_style), Paragraph(str(student.get('aptitude_score', '0')), body_style)
        ],
        [
            Paragraph("<b>Communication rating:</b>", body_style), Paragraph(str(student.get('soft_skill_rating', '0')), body_style),
            Paragraph("<b>Active Backlogs:</b>", body_style), Paragraph(str(student.get('backlogs', '0')), body_style)
        ],
        [
            Paragraph("<b>Applications Sent:</b>", body_style), Paragraph(str(student.get('applications_sent', '0')), body_style),
            Paragraph("<b>Interviews Attended:</b>", body_style), Paragraph(str(student.get('interviews_attended', '0')), body_style)
        ],
        [
            Paragraph("<b>Resume Updates:</b>", body_style), Paragraph(str(student.get('resume_updates', '0')), body_style),
            Paragraph("<b>Portal Activity Rating:</b>", body_style), Paragraph(str(student.get('portal_activity_score', '0')), body_style)
        ]
    ]
    
    t1 = Table(profile_data, colWidths=[140, 110, 140, 110])
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), HexColor('#f8fafc')),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    
    story.append(Paragraph("Borrower Profile Summary", h1_style))
    story.append(t1)
    story.append(Spacer(1, 10))
    
    # Table 2: Timeline Predictions & Salary forecasts
    risk_label_styled = Paragraph(f"<font color='{risk_color.hexval()}'><b>{risk_level}</b></font>", body_style)
    
    predictions_data = [
        [
            Paragraph("<b>Prob Placed 3 Months:</b>", body_style), 
            Paragraph(f"<b>{prediction.get('prob_placed_3m', 0)}%</b>", body_style),
            Paragraph("<b>Prob Placed 6 Months:</b>", body_style), 
            Paragraph(f"<b>{prediction.get('prob_placed_6m', 0)}%</b>", body_style)
        ],
        [
            Paragraph("<b>Prob Placed 12 Months:</b>", body_style), 
            Paragraph(f"<b>{prediction.get('prob_placed_12m', 0)}%</b>", body_style),
            Paragraph("<b>Salary Forecast Range:</b>", body_style), 
            Paragraph(f"<b>INR {prediction.get('salary_low', 0):,} - {prediction.get('salary_high', 0):,}</b>" if prediction.get('salary_low', 0) > 0 else "<b>Delayed</b>", body_style)
        ],
        [
            Paragraph("<b>Placement Risk Score:</b>", body_style), 
            Paragraph(f"{prediction.get('risk_score', 0)}%", body_style),
            Paragraph("<b>Placement Risk Level:</b>", body_style), 
            risk_label_styled
        ]
    ]
    
    t2 = Table(predictions_data, colWidths=[140, 110, 140, 110])
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), HexColor('#f1f5f9')),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
    ]))
    
    story.append(Paragraph("AI Prediction Engine Forecasts", h1_style))
    story.append(t2)
    story.append(Spacer(1, 10))
    
    # Table 3: SHAP Risk Drivers
    reasons = prediction.get('shap_reasons', [])
    story.append(Paragraph("Explainable AI (SHAP) Risk Drivers", h1_style))
    for r in reasons:
        story.append(Paragraph(f"• {r}", body_style))
    story.append(Spacer(1, 10))
    
    story.append(PageBreak())
    
    # Parse Markdown Report Text
    story.append(Paragraph("AI-Generated Career Advisory Report", title_style))
    story.append(Spacer(1, 8))
    
    lines = report_text.split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            story.append(Spacer(1, 3))
            continue
            
        if line.startswith('###'):
            text = line.replace('###', '').strip()
            story.append(Paragraph(text, h1_style))
        elif line.startswith('##'):
            text = line.replace('##', '').strip()
            story.append(Paragraph(text, h1_style))
        elif line.startswith('#'):
            text = line.replace('#', '').strip()
            story.append(Paragraph(text, title_style))
        elif line.startswith('-') or line.startswith('*'):
            text = line[1:].strip()
            text = text.replace('**', '<b>', 1).replace('**', '</b>', 1)
            story.append(Paragraph(f"• {text}", bullet_style))
        elif (line.startswith('1.') or line.startswith('2.') or line.startswith('3.') or 
              line.startswith('4.') or line.startswith('5.') or line.startswith('6.') or 
              line.startswith('7.') or line.startswith('8.')):
            text = line.replace('**', '')
            story.append(Paragraph(text, h1_style))
        else:
            text = line
            b_count = text.count('**')
            for _ in range(b_count // 2):
                text = text.replace('**', '<b>', 1).replace('**', '</b>', 1)
            story.append(Paragraph(text, body_style))
            
    doc.build(story)
