
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors

def create_invoice(booking_id, guest_name, phone,
                   room_number, check_in, check_out,
                   room_amount, restaurant_amount,
                   grand_total):

    file_name = f"hotel_invoice_{booking_id}.pdf"

    pdf = canvas.Canvas(file_name, pagesize=A4)

    # Heading
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(150, 800, "HOTEL MANAGEMENT SYSTEM")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(220, 775, "HOTEL INVOICE")

    pdf.line(50, 755, 550, 755)

    # Invoice details
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, 720, f"Invoice Number: {booking_id}")

    pdf.drawString(50, 680, "GUEST DETAILS")
    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 655, f"Guest Name: {guest_name}")
    pdf.drawString(50, 635, f"Phone: {phone}")

    # Room details
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, 590, "ROOM DETAILS")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 565, f"Room Number: {room_number}")
    pdf.drawString(50, 545, f"Check-in: {check_in}")
    pdf.drawString(50, 525, f"Check-out: {check_out}")

    # Bill details
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, 475, "BILL DETAILS")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 450, f"Room Charges: Rs. {room_amount:.2f}")
    pdf.drawString(50, 430, f"Restaurant Charges: Rs. {restaurant_amount:.2f}")

    pdf.line(50, 410, 550, 410)

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, 380, f"Grand Total: Rs. {grand_total:.2f}")

    # Footer
    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 320, "Thank you for visiting our hotel!")
    pdf.drawString(50, 280, "Authorized Signature: ______________")

    pdf.save()

    return file_name
