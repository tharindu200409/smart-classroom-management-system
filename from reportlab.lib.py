from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

def create_smart_classroom_pdf(filename):
    # 1. Setup the document
    doc = SimpleDocTemplate(filename, pagesize=A4)
    elements = []
    
    # 2. Define Styles
    styles = getSampleStyleSheet()
    
    # Custom Title Style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=24,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.darkblue
    )
    
    # Custom Body Style for Index Numbers
    body_style = ParagraphStyle(
        'BodyCentered',
        parent=styles['BodyText'],
        fontSize=14,
        alignment=TA_CENTER,
        leading=18  # Spacing between lines
    )

    # 3. Add Title
    title = Paragraph("Smart Classroom System Members", title_style)
    elements.append(title)
    elements.append(Spacer(1, 12))

    # 4. Prepare Data
    index_numbers = [
        "2023/ICTS/01",
        "2023/ICTS/31",
        "2023/ICTS/75",
        "2023/ICTS/38",
        "2023/ICTS/22",
        "2023/ICTS/40",
        "2023/ICTS/28",
        "2023/ICTS/34",
        "2023/ICTS/104",
        "2023/ICTS/62",
        "2023/ICTS/46"
    ]

    # 5. format data into a table for better alignment (Optional but looks nicer)
    # Converting list to a list of lists for the Table flowable
    data = [[item] for item in index_numbers]
    
    # Create the Table
    t = Table(data, colWidths=[200])
    
    # Add style to table
    t.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey), # Adds grid lines
        ('BACKGROUND', (0, 0), (-1, -1), colors.whitesmoke), # Light background
    ]))

    elements.append(t)

    # 6. Build the PDF
    try:
        doc.build(elements)
        print(f"Success! PDF created: {filename}")
    except Exception as e:
        print(f"Error creating PDF: {e}")

if __name__ == "__main__":
    create_smart_classroom_pdf("Smart_Classroom_System_List.pdf")