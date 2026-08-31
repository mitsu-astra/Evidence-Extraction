"""
Generate Sample FIR (First Information Report) PDF
Creates a forensic case FIR document for testing the case workflow
"""

import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def create_fir_pdf(output_path="drive_e01_FIR.pdf"):
    """
    Create a sample FIR PDF document for digital forensic investigation
    """

    # Create the PDF document
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=0.5 * inch,
        leftMargin=0.5 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.5 * inch,
    )

    # Container for the 'Flowable' objects
    elements = []

    # Define styles
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#8b0000"),
        spaceAfter=10,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#2c3e50"),
        spaceAfter=8,
        spaceBefore=12,
        fontName="Helvetica-Bold",
    )

    normal_style = ParagraphStyle(
        "CustomNormal", parent=styles["Normal"], fontSize=10, spaceAfter=6, leading=14
    )

    # Header
    header_data = [
        ["FIRST INFORMATION REPORT", ""],
        ["Digital Forensic Investigation", ""],
        [
            "Case No: FIR/2026/CYBER/0342",
            f"Date: {datetime.now().strftime('%d-%m-%Y')}",
        ],
    ]

    header_table = Table(header_data, colWidths=[4.5 * inch, 2.5 * inch])
    header_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (0, 1), "LEFT"),
                ("ALIGN", (1, 0), (1, 2), "RIGHT"),
                ("FONTNAME", (0, 0), (1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (1, 0), 16),
                ("FONTNAME", (0, 1), (1, 1), "Helvetica"),
                ("FONTSIZE", (0, 1), (1, 1), 12),
                ("FONTNAME", (0, 2), (1, 2), "Helvetica-Bold"),
                ("FONTSIZE", (0, 2), (1, 2), 10),
                ("TEXTCOLOR", (0, 0), (1, 0), colors.HexColor("#8b0000")),
                ("BOTTOMPADDING", (0, 0), (1, 2), 8),
            ]
        )
    )

    elements.append(header_table)
    elements.append(Spacer(1, 0.3 * inch))

    # Horizontal line
    line_table = Table([["_" * 120]], colWidths=[7 * inch])
    line_table.setStyle(
        TableStyle(
            [
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elements.append(line_table)
    elements.append(Spacer(1, 0.2 * inch))

    # Case Information Section
    elements.append(Paragraph("CASE INFORMATION", heading_style))

    case_data = [
        ["Station/Division:", "Cyber Crime Investigation Cell, Secunderabad"],
        ["District:", "Hyderabad"],
        ["Date & Time of Report:", datetime.now().strftime("%d-%m-%Y, %I:%M %p")],
        ["Investigating Officer:", "SI Ramesh Kumar, Badge #3421"],
        ["Case Type:", "Cyber Crime & Digital Evidence Analysis"],
        ["Offence:", "Data Theft, Unauthorized Access, IPC Sections 66, 43, 379"],
    ]

    case_table = Table(case_data, colWidths=[2 * inch, 5 * inch])
    case_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (0, -1), "LEFT"),
                ("ALIGN", (1, 0), (1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f5f5f5")),
            ]
        )
    )

    elements.append(case_table)
    elements.append(Spacer(1, 0.2 * inch))

    # Complainant Details
    elements.append(Paragraph("COMPLAINANT DETAILS", heading_style))

    complainant_data = [
        ["Name:", "Mr. Vikram Reddy"],
        ["Age/Gender:", "34 Years / Male"],
        ["Address:", "12-4-56, Jubilee Hills, Hyderabad - 500033, Telangana"],
        ["Contact:", "+91 98765 43210"],
        ["Email:", "vikram.reddy@techcorp.in"],
        ["Occupation:", "IT Manager, TechCorp Solutions Pvt. Ltd."],
    ]

    complainant_table = Table(complainant_data, colWidths=[2 * inch, 5 * inch])
    complainant_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (0, -1), "LEFT"),
                ("ALIGN", (1, 0), (1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f5f5f5")),
            ]
        )
    )

    elements.append(complainant_table)
    elements.append(Spacer(1, 0.2 * inch))

    # Incident Details
    elements.append(Paragraph("INCIDENT DETAILS", heading_style))

    incident_text = """
    <b>Date of Incident:</b> March 5, 2026, between 02:30 AM - 04:15 AM<br/>
    <b>Place of Occurrence:</b> TechCorp Solutions Office, Hitech City, Hyderabad<br/>
    <br/>
    <b>Brief Description:</b><br/>
    On the night of March 5, 2026, unauthorized access was detected on the company's file server. 
    The complainant reports that approximately 2.5 TB of confidential client data and proprietary 
    source code were accessed and copied to an external storage device. Security logs indicate 
    that an employee workstation (Computer ID: COMP-142) was used to perform the unauthorized 
    data transfer during non-working hours.
    <br/><br/>
    <b>Modus Operandi:</b><br/>
    • Unauthorized access using compromised employee credentials<br/>
    • Bypass of access control systems between 02:30 AM - 04:15 AM<br/>
    • Data exfiltration to external USB hard drive<br/>
    • Deletion of security logs and access traces<br/>
    • Evidence of data tampering and file modification
    """

    elements.append(Paragraph(incident_text, normal_style))
    elements.append(Spacer(1, 0.2 * inch))

    # Evidence Seized
    elements.append(Paragraph("DIGITAL EVIDENCE SEIZED", heading_style))

    evidence_data = [
        ["#", "Evidence Description", "Serial No./ID", "Custodian"],
        ["1", "Hard Drive - Western Digital 2TB", "WD-WCAV12345678", "SI Ramesh Kumar"],
        [
            "2",
            "Forensic Disk Image (E01 Format)",
            "drive.e01 (SHA256: a8f3...)",
            "Cyber Lab",
        ],
        ["3", "USB Flash Drive 64GB", "SanDisk-093421", "SI Ramesh Kumar"],
        ["4", "System Logs & Network Captures", "LOG-2026-0305", "Network Admin"],
    ]

    evidence_table = Table(
        evidence_data, colWidths=[0.5 * inch, 3.5 * inch, 1.8 * inch, 1.2 * inch]
    )
    evidence_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
            ]
        )
    )

    elements.append(evidence_table)
    elements.append(Spacer(1, 0.2 * inch))

    # Chain of Custody
    elements.append(Paragraph("CHAIN OF CUSTODY", heading_style))

    custody_text = """
    <b>Evidence Collection Date:</b> March 6, 2026, 10:30 AM<br/>
    <b>Collected By:</b> SI Ramesh Kumar (Badge #3421) & Constable Prasad<br/>
    <b>Seized From:</b> TechCorp Solutions Office, Server Room<br/>
    <b>Storage Location:</b> Cyber Crime Evidence Locker #7, Secunderabad Division<br/>
    <b>Forensic Analysis:</b> Assigned to Digital Forensics Lab, TSPC Hyderabad<br/>
    <b>Case Status:</b> Under Investigation - Evidence Analysis in Progress
    """

    elements.append(Paragraph(custody_text, normal_style))
    elements.append(Spacer(1, 0.3 * inch))

    # Investigation Requirements
    elements.append(Paragraph("FORENSIC ANALYSIS REQUIREMENTS", heading_style))

    requirements_text = """
    The seized disk image (drive.e01) requires comprehensive forensic analysis including:
    <br/><br/>
    1. <b>File System Analysis:</b> Examine all partitions, file structures, and metadata<br/>
    2. <b>Deleted File Recovery:</b> Recover deleted files and analyze recycle bin contents<br/>
    3. <b>Timeline Analysis:</b> Generate timeline of file access, modification, and creation<br/>
    4. <b>Hash Verification:</b> Verify data integrity using MD5 and SHA-256 hashing<br/>
    5. <b>Keyword Search:</b> Search for specific terms related to stolen data<br/>
    6. <b>User Activity Analysis:</b> Examine login records, browser history, and recent files<br/>
    7. <b>Data Carving:</b> Recover fragmented or partially overwritten files<br/>
    8. <b>Report Generation:</b> Prepare comprehensive forensic report with findings
    """

    elements.append(Paragraph(requirements_text, normal_style))
    elements.append(Spacer(1, 0.4 * inch))

    # Signatures
    signature_data = [
        ["", "", ""],
        ["_____________________", "_____________________", "_____________________"],
        ["Complainant Signature", "Investigating Officer", "Station House Officer"],
        ["Mr. Vikram Reddy", "SI Ramesh Kumar", "Inspector A.K. Sharma"],
        ["", f"Date: {datetime.now().strftime('%d-%m-%Y')}", ""],
    ]

    signature_table = Table(
        signature_data, colWidths=[2.3 * inch, 2.3 * inch, 2.3 * inch]
    )
    signature_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 20),
                ("TOPPADDING", (0, 1), (-1, 1), 5),
                ("FONTNAME", (0, 2), (-1, 2), "Helvetica-Bold"),
            ]
        )
    )

    elements.append(signature_table)

    # Footer
    elements.append(Spacer(1, 0.3 * inch))
    footer_style = ParagraphStyle(
        "Footer",
        parent=styles["Normal"],
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_CENTER,
    )

    footer_text = """
    <i>This is a computer-generated FIR for digital forensic investigation.</i><br/>
    <b>CONFIDENTIAL DOCUMENT - FOR OFFICIAL USE ONLY</b><br/>
    Cyber Crime Investigation Cell | Telangana State Police | FIR No: FIR/2026/CYBER/0342
    """

    elements.append(Paragraph(footer_text, footer_style))

    # Build PDF
    doc.build(elements)
    print(f"[SUCCESS] FIR PDF generated successfully: {output_path}")
    return output_path


if __name__ == "__main__":
    # Generate FIR in the current directory
    output_file = "drive_e01_FIR.pdf"
    create_fir_pdf(output_file)
    print(f"\n[INFO] Sample FIR created: {os.path.abspath(output_file)}")
    print("[INFO] Evidence File: drive.e01")
    print("[INFO] Case Number: FIR/2026/CYBER/0342")
    print("\nYou can now use this FIR to test the case creation workflow!")
