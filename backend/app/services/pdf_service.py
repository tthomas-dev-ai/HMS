"""
PDF Service
Handles PDF generation for prescriptions
"""

from typing import Optional
from datetime import datetime
import os
from pathlib import Path

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

from app.core.exceptions import ValidationError


class PDFService:
    """Service for generating PDF documents"""
    
    # PDF storage directory
    PDF_DIR = "prescriptions"
    
    @staticmethod
    def ensure_pdf_directory():
        """Ensure PDF storage directory exists"""
        Path(PDFService.PDF_DIR).mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def generate_prescription_pdf(
        prescription_data: dict,
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate a PDF prescription.
        
        Args:
            prescription_data: Dictionary with prescription details
            output_filename: Optional custom filename
            
        Returns:
            Path to generated PDF file
            
        Raises:
            ValidationError: If prescription data is invalid
        """
        # Validate required fields
        required_fields = ["prescription_id", "date", "patient", "doctor", "diagnosis", "medicines"]
        for field in required_fields:
            if field not in prescription_data:
                raise ValidationError(f"Missing required field: {field}")
        
        # Ensure PDF directory exists
        PDFService.ensure_pdf_directory()
        
        # Generate filename
        if not output_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            prescription_id = prescription_data["prescription_id"]
            output_filename = f"prescription_{prescription_id}_{timestamp}.pdf"
        
        output_path = os.path.join(PDFService.PDF_DIR, output_filename)
        
        # Create PDF
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        # Container for PDF elements
        elements = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1976D2'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1976D2'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        normal_style = styles['Normal']
        
        # Hospital Header
        hospital_name = "Aastha Hospitals"
        hospital_tagline = "Caring for Life, Healing with Heart"
        
        elements.append(Paragraph(hospital_name, title_style))
        elements.append(Paragraph(hospital_tagline, ParagraphStyle(
            'Tagline',
            parent=normal_style,
            fontSize=12,
            textColor=colors.grey,
            alignment=TA_CENTER,
            spaceAfter=20
        )))
        
        # Horizontal line
        elements.append(Spacer(1, 0.2*inch))
        
        # Prescription header
        elements.append(Paragraph("PRESCRIPTION", heading_style))
        
        # Prescription details table
        details_data = [
            ["Prescription ID:", str(prescription_data["prescription_id"])],
            ["Date:", prescription_data["date"]],
            ["Patient Name:", prescription_data["patient"]["name"]],
            ["Doctor Name:", prescription_data["doctor"]["name"]]
        ]
        
        details_table = Table(details_data, colWidths=[2*inch, 4*inch])
        details_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#424242')),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(details_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Diagnosis
        elements.append(Paragraph("Diagnosis:", heading_style))
        elements.append(Paragraph(prescription_data["diagnosis"], normal_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Medicines
        elements.append(Paragraph("Prescribed Medicines:", heading_style))
        
        # Medicines table
        medicines_data = [["#", "Medicine Name", "Dosage", "Frequency", "Duration"]]
        
        for idx, medicine in enumerate(prescription_data["medicines"], 1):
            medicines_data.append([
                str(idx),
                medicine.get("name", ""),
                medicine.get("dosage", ""),
                medicine.get("frequency", ""),
                medicine.get("duration", "")
            ])
        
        medicines_table = Table(
            medicines_data,
            colWidths=[0.5*inch, 2*inch, 1.5*inch, 1.5*inch, 1*inch]
        )
        
        medicines_table.setStyle(TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            
            # Data rows
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),
            ('ALIGN', (1, 1), (-1, -1), 'LEFT'),
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            
            # Alternating row colors
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')])
        ]))
        
        elements.append(medicines_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Instructions
        if prescription_data.get("instructions"):
            elements.append(Paragraph("Instructions:", heading_style))
            elements.append(Paragraph(prescription_data["instructions"], normal_style))
            elements.append(Spacer(1, 0.2*inch))
        
        # Follow-up date
        if prescription_data.get("follow_up_date"):
            elements.append(Paragraph("Follow-up Date:", heading_style))
            elements.append(Paragraph(prescription_data["follow_up_date"], normal_style))
            elements.append(Spacer(1, 0.3*inch))
        
        # Doctor signature section
        elements.append(Spacer(1, 0.5*inch))
        signature_style = ParagraphStyle(
            'Signature',
            parent=normal_style,
            fontSize=10,
            alignment=TA_RIGHT
        )
        elements.append(Paragraph("_________________________", signature_style))
        elements.append(Paragraph(f"Dr. {prescription_data['doctor']['name']}", signature_style))
        
        # Footer
        elements.append(Spacer(1, 0.5*inch))
        footer_style = ParagraphStyle(
            'Footer',
            parent=normal_style,
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER
        )
        elements.append(Paragraph(
            "This is a computer-generated prescription. For any queries, please contact the hospital.",
            footer_style
        ))
        
        # Build PDF
        doc.build(elements)
        
        return output_path
    
    @staticmethod
    def generate_patient_report_pdf(
        patient_data: dict,
        vitals_history: list,
        appointments_history: list,
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate a comprehensive patient report PDF.
        
        Args:
            patient_data: Patient information
            vitals_history: List of vitals records
            appointments_history: List of appointments
            output_filename: Optional custom filename
            
        Returns:
            Path to generated PDF file
        """
        # Ensure PDF directory exists
        PDFService.ensure_pdf_directory()
        
        # Generate filename
        if not output_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            patient_id = patient_data.get("id", "unknown")
            output_filename = f"patient_report_{patient_id}_{timestamp}.pdf"
        
        output_path = os.path.join(PDFService.PDF_DIR, output_filename)
        
        # Create PDF
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'Title',
            parent=styles['Heading1'],
            fontSize=20,
            textColor=colors.HexColor('#1976D2'),
            alignment=TA_CENTER,
            spaceAfter=30
        )
        elements.append(Paragraph("Patient Medical Report", title_style))
        
        # Patient information
        elements.append(Paragraph("Patient Information", styles['Heading2']))
        patient_info = [
            ["Name:", patient_data.get("full_name", "N/A")],
            ["Patient ID:", str(patient_data.get("id", "N/A"))],
            ["Email:", patient_data.get("email", "N/A")],
            ["Phone:", patient_data.get("phone", "N/A")],
            ["Status:", patient_data.get("status", "N/A")]
        ]
        
        info_table = Table(patient_info, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(info_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Vitals history
        if vitals_history:
            elements.append(Paragraph("Recent Vitals", styles['Heading2']))
            vitals_data = [["Date", "SpO2", "HR", "BP", "Temp"]]
            
            for vital in vitals_history[:5]:  # Last 5 records
                vitals_data.append([
                    vital.get("date", "N/A"),
                    f"{vital.get('spo2', 'N/A')}%",
                    f"{vital.get('heart_rate', 'N/A')} bpm",
                    f"{vital.get('bp_systolic', 'N/A')}/{vital.get('bp_diastolic', 'N/A')}",
                    f"{vital.get('temperature', 'N/A')}°F"
                ])
            
            vitals_table = Table(vitals_data)
            vitals_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
            ]))
            elements.append(vitals_table)
        
        # Build PDF
        doc.build(elements)
        
        return output_path
    
    @staticmethod
    def delete_pdf(pdf_path: str) -> bool:
        """
        Delete a PDF file.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            True if deleted successfully
        """
        try:
            if os.path.exists(pdf_path):
                os.remove(pdf_path)
                return True
            return False
        except Exception:
            return False

# Made with Bob
