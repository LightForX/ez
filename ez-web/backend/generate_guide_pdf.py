"""
Generate the free lead-magnet PDF guide.
Run from project root: python backend/generate_guide_pdf.py
Output: static/downloads/ez-web-website-guide.pdf
"""
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT = os.path.join(BASE, "static", "downloads", "ez-web-website-guide.pdf")
LOGO = os.path.join(BASE, "static", "images", "ez.png")

# Primary blue (ez-web brand)
BRAND_BLUE = colors.HexColor("#1e90ff")
DARK_BLUE = colors.HexColor("#1a7fe8")
GRAY = colors.HexColor("#64748b")
LIGHT_GRAY = colors.HexColor("#94a3b8")


def build_pdf():
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    doc = SimpleDocTemplate(
        OUTPUT,
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="Title",
        fontSize=24,
        textColor=BRAND_BLUE,
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    ))
    styles.add(ParagraphStyle(
        name="Subtitle",
        fontSize=12,
        textColor=GRAY,
        spaceAfter=24,
        alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        name="Section",
        fontSize=16,
        textColor=DARK_BLUE,
        spaceBefore=20,
        spaceAfter=10,
        fontName="Helvetica-Bold",
    ))
    styles.add(ParagraphStyle(
        name="Body",
        fontSize=11,
        textColor=colors.black,
        spaceAfter=8,
        leading=14,
    ))
    styles.add(ParagraphStyle(
        name="Do",
        fontSize=11,
        textColor=colors.HexColor("#16a34a"),
        leftIndent=0,
        spaceAfter=4,
        leading=13,
    ))
    styles.add(ParagraphStyle(
        name="Dont",
        fontSize=11,
        textColor=colors.HexColor("#dc2626"),
        leftIndent=0,
        spaceAfter=4,
        leading=13,
    ))

    story = []

    # Logo
    if os.path.exists(LOGO):
        img = Image(LOGO, width=1.2 * inch, height=1.2 * inch)
        story.append(img)
        story.append(Spacer(1, 0.2 * inch))

    # Title
    story.append(Paragraph("Service Business Website Guide", styles["Title"]))
    story.append(Paragraph("Dos & Don'ts for a Site That Converts", styles["Subtitle"]))
    story.append(Spacer(1, 0.15 * inch))

    # Intro
    story.append(Paragraph(
        "Your website is often the first impression potential customers have of your business. "
        "75% of users judge credibility based on design. This quick guide covers what works — and what doesn't — "
        "so your site turns visitors into leads.",
        styles["Body"],
    ))
    story.append(Spacer(1, 0.2 * inch))

    # Section 1: Structure & CTAs
    story.append(Paragraph("1. Clear CTAs & Conversion Points", styles["Section"]))
    story.append(Paragraph("<b>DO:</b> Put a prominent call-to-action above the fold — \"Book a call,\" \"Get a quote,\" or \"Contact us.\" Match your ad message to the CTA on the page.", styles["Do"]))
    story.append(Paragraph("<b>DON'T:</b> Bury your contact form at the bottom or make visitors hunt for how to reach you.", styles["Dont"]))
    story.append(Spacer(1, 0.1 * inch))

    # Section 2: Mobile & Speed
    story.append(Paragraph("2. Mobile-First & Fast Load Times", styles["Section"]))
    story.append(Paragraph("<b>DO:</b> Design for mobile first. Most traffic is on phones. Keep pages fast — compress images, minimize heavy scripts.", styles["Do"]))
    story.append(Paragraph("<b>DON'T:</b> Use tiny text, cramped buttons, or slow-loading pages that frustrate mobile users.", styles["Dont"]))
    story.append(Spacer(1, 0.1 * inch))

    # Section 3: SEO
    story.append(Paragraph("3. SEO Basics", styles["Section"]))
    story.append(Paragraph("<b>DO:</b> Use unique titles and meta descriptions per page. One H1 per page. Include sitemap.xml and robots.txt. Add location + service keywords naturally.", styles["Do"]))
    story.append(Paragraph("<b>DON'T:</b> Duplicate content across pages, skip meta tags, or ignore local SEO (NAP consistency, Google Business).", styles["Dont"]))
    story.append(Spacer(1, 0.1 * inch))

    # Section 4: Lead Capture
    story.append(Paragraph("4. Lead Capture Forms", styles["Section"]))
    story.append(Paragraph("<b>DO:</b> Keep forms short — name, email, phone, brief message. Send instant confirmations. Connect forms to your CRM or spreadsheet.", styles["Do"]))
    story.append(Paragraph("<b>DON'T:</b> Ask for 15 fields, hide the form, or let leads sit without follow-up.", styles["Dont"]))
    story.append(Spacer(1, 0.1 * inch))

    # Section 5: Google Ads Ready
    story.append(Paragraph("5. Ready for Google Ads", styles["Section"]))
    story.append(Paragraph("<b>DO:</b> Build with clear headlines and CTAs so Google (and Automatically Created Assets) can pull relevant ad copy. Keep conversion points pixel-ready.", styles["Do"]))
    story.append(Paragraph("<b>DON'T:</b> Launch a site that doesn't match your ad messaging or has no clear conversion path.", styles["Dont"]))
    story.append(Spacer(1, 0.1 * inch))

    # Section 6: Trust & Reviews
    story.append(Paragraph("6. Trust & Reviews", styles["Section"]))
    story.append(Paragraph("<b>DO:</b> Link to Google reviews, show past reviews on the page, add a call button for easy contact.", styles["Do"]))
    story.append(Paragraph("<b>DON'T:</b> Ignore review signals or make it hard for customers to leave or see reviews.", styles["Dont"]))
    story.append(Spacer(1, 0.25 * inch))

    # What winning sites have (summary box)
    story.append(Paragraph("What Winning Sites Have", styles["Section"]))
    items = [
        "SEO responsive with fast load times",
        "Google review funnel with past reviews linked",
        "Lead capture forms and follow-ups",
        "Detailed location & job notations on pages",
        "Call button on top of page",
        "Google Pixel & business page configured",
    ]
    for item in items:
        story.append(Paragraph(f"• {item}", styles["Body"]))
    story.append(Spacer(1, 0.25 * inch))

    # CTA
    story.append(Paragraph(
        "Want a website built to convert? ez-web builds sites with clear CTAs, lead capture, "
        "CRM integration, and SEO — ready for organic search and Google Ads.",
        styles["Body"],
    ))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph(
        "<b>Book a free 15-min strategy call:</b> ez-web.com/book-call",
        ParagraphStyle(name="CTA", fontSize=12, textColor=BRAND_BLUE, fontName="Helvetica-Bold", spaceAfter=12),
    ))
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("— ez-web | Websites, leads, and follow-up — done for you.", styles["Subtitle"]))

    doc.build(story)
    print(f"Generated: {OUTPUT}")


if __name__ == "__main__":
    build_pdf()
