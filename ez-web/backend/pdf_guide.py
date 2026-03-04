"""
Generate the comprehensive ez-web Website & Lead Capture Guide PDF (20+ pages).
"""
import os
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak,
    Table, TableStyle,
)
from reportlab.lib.colors import HexColor

# Brand colors (match website theme: style.css --primary-blue, --text-primary)
BLUE = HexColor("#1E90FF")           # site --primary-blue (ez)
TEXT_PRIMARY = HexColor("#0a2540")   # site --text-primary (-web, body)
BLUE_LIGHT = HexColor("#4DA6FF")     # site --primary-blue-light
GRAY_DARK = HexColor("#0a2540")
GRAY_MID = HexColor("#425466")       # site --text-secondary
GRAY_LIGHT = HexColor("#64748b")


def _section_line(width_inches=5):
    """Thin accent line for section breaks."""
    t = Table([[""]], colWidths=[width_inches * 72], rowHeights=[3])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BLUE),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))
    t.hAlign = "CENTER"
    return t


def _styles():
    s = getSampleStyleSheet()
    return {
        "cover_ez": ParagraphStyle(
            name="CoverEz",
            parent=s["Title"],
            fontSize=52,
            leading=52,
            spaceAfter=0,
            spaceBefore=0,
            alignment=TA_CENTER,
            textColor=BLUE,
        ),
        "cover_title": ParagraphStyle(
            name="CoverTitle",
            parent=s["Title"],
            fontSize=26,
            leading=32,
            spaceAfter=14,
            alignment=TA_CENTER,
            textColor=GRAY_DARK,
        ),
        "cover_subtitle": ParagraphStyle(
            name="CoverSubtitle",
            parent=s["Normal"],
            fontSize=13,
            spaceAfter=28,
            alignment=TA_CENTER,
            textColor=GRAY_LIGHT,
        ),
        "cover_intro": ParagraphStyle(
            name="CoverIntro",
            parent=s["Normal"],
            fontSize=11,
            leading=16,
            spaceAfter=0,
            alignment=TA_CENTER,
            textColor=GRAY_MID,
            leftIndent=36,
            rightIndent=36,
        ),
        "title": ParagraphStyle(
            name="CustomTitle",
            parent=s["Title"],
            fontSize=22,
            spaceAfter=12,
            alignment=TA_CENTER,
            textColor=BLUE,
        ),
        "subtitle": ParagraphStyle(
            name="CustomSubtitle",
            parent=s["Normal"],
            fontSize=12,
            spaceAfter=24,
            alignment=TA_CENTER,
            textColor=GRAY_LIGHT,
        ),
        "h1": ParagraphStyle(
            name="H1",
            parent=s["Heading1"],
            fontSize=17,
            spaceBefore=22,
            spaceAfter=12,
            textColor=GRAY_DARK,
        ),
        "h2": ParagraphStyle(
            name="H2",
            parent=s["Heading2"],
            fontSize=13,
            spaceBefore=16,
            spaceAfter=8,
            textColor=BLUE,
        ),
        "body": ParagraphStyle(
            name="Body",
            parent=s["Normal"],
            fontSize=11,
            leading=16,
            spaceAfter=10,
            textColor=GRAY_DARK,
        ),
        "bullet": ParagraphStyle(
            name="Bullet",
            parent=s["Normal"],
            fontSize=11,
            leading=15,
            leftIndent=22,
            spaceAfter=5,
            textColor=GRAY_DARK,
        ),
        "toc_item": ParagraphStyle(
            name="TocItem",
            parent=s["Normal"],
            fontSize=11,
            leading=18,
            leftIndent=0,
            spaceAfter=6,
            textColor=GRAY_DARK,
        ),
    }


class DocTemplateWithFooter(SimpleDocTemplate):
    """Adds a simple footer with branding on each page."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def afterDrawPage(self, canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(GRAY_LIGHT)
        canvas.drawString(inch * 0.75, inch * 0.45, "ez-web — Websites that convert for service businesses")
        canvas.restoreState()


def build_guide_pdf(static_folder: str) -> bytes:
    """Build the full guide PDF; returns PDF bytes."""
    buffer = BytesIO()
    doc = DocTemplateWithFooter(
        buffer,
        pagesize=letter,
        rightMargin=inch * 0.85,
        leftMargin=inch * 0.85,
        topMargin=inch * 0.85,
        bottomMargin=inch * 0.95,
    )
    st = _styles()
    story = []

    # Cover: accent bar (centered)
    cover_bar = Table([[""]], colWidths=[6 * 72], rowHeights=[6])
    cover_bar.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BLUE),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))
    cover_bar.hAlign = "CENTER"
    story.append(cover_bar)
    story.append(Spacer(1, 0.35 * inch))

    # "ez-web" with site colors: ez = primary blue, -web = text primary
    story.append(Paragraph(
        '<font color="#1E90FF">ez</font><font color="#0a2540">-web</font>',
        st["cover_ez"],
    ))
    story.append(Spacer(1, 0.2 * inch))

    # Cover title & subtitle
    story.append(Paragraph(
        "The Complete Guide to Websites That Convert for Service Businesses",
        st["cover_title"],
    ))
    story.append(Paragraph(
        "SEO · Google Ads · Lead Capture · Conversion — What Works and What Doesn’t",
        st["cover_subtitle"],
    ))
    story.append(Paragraph(
        "What works and what to avoid — a free resource from <b><font color=\"#1E90FF\">ez</font><font color=\"#0a2540\">-web</font></b>. "
        "Everything small and mid-size service businesses need to know about building a website "
        "that gets found, captures leads, and works with paid ads.",
        st["cover_intro"],
    ))
    story.append(Spacer(1, 0.5 * inch))
    story.append(_section_line(5))
    story.append(PageBreak())

    # Table of contents
    story.append(Paragraph("Table of Contents", st["h1"]))
    toc_items = [
        "Part 1: Why Your Website Matters for Your Business",
        "Part 2: SEO — The Complete Foundation (Technical, On-Page, Local, Schema, Measurement)",
        "Part 3: Google Ads & Landing Pages That Convert (Quality Score, Tracking, Best Practices)",
        "Part 4: Lead Capture Forms That Convert (Design, Routing, Follow-Up)",
        "Part 5: Conversion & Trust on Your Site",
        "Part 6: What ez-web Does for You (Websites, Forms, CRM, SMS, Google Ads)",
        "Next Step: Book a Free Strategy Call",
    ]
    for item in toc_items:
        story.append(Paragraph("• " + item, st["bullet"]))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("Who This Guide Is For", st["h2"]))
    story.append(Paragraph(
        "This guide is for small and mid-size service businesses — contractors, consultants, agencies, local services, and anyone who gets clients "
        "through their website and follow-up. Whether you’re building a new site, improving an existing one, or planning to run Google Ads, "
        "the principles here apply: a fast, clear, trustworthy site with strong SEO and lead capture will outperform a generic or slow one. "
        "Use the table of contents to jump to the sections that matter most to you, and refer back to the Do’s and Don’ts summary when making decisions.",
        st["body"],
    ))
    story.append(PageBreak())

    # ========== PART 1: WHY YOUR WEBSITE MATTERS ==========
    story.append(Paragraph("Part 1: Why Your Website Matters for Your Business", st["h1"]))
    story.append(Paragraph(
        "Your website is often the first place potential customers meet your business. Research shows that "
        "around 75% of users judge a company’s credibility based on its website design, and 84% of consumers "
        "see a business with a website as more credible than one that only has social media. For service businesses, "
        "a clear, fast, mobile-friendly site with an obvious way to contact you (form or call) is the foundation "
        "for both organic search and paid advertising.",
        st["body"],
    ))
    story.append(Paragraph(
        "A “converting” website does three things: (1) it helps people find you (SEO), (2) it gives them a clear "
        "next step (lead capture or call), and (3) it supports any paid traffic you run (e.g. Google Ads) so that "
        "clicks turn into leads instead of bounces. The rest of this guide breaks down how to get there.",
        st["body"],
    ))
    story.append(Paragraph(
        "Without a clear, fast, and trustworthy site, you lose leads to competitors who show up first and make it easier "
        "to get in touch. Investing in a proper website and lead system pays off in both organic search and paid campaigns — "
        "and this guide gives you the framework so you know what to ask for and what to avoid.",
        st["body"],
    ))
    story.append(Paragraph(
        "This guide is based on current best practices from search engines, ad platforms, and conversion research. We’ve combined technical SEO, "
        "Google Ads landing page guidance, lead-capture best practices, and trust/conversion principles into one resource so you can evaluate your own site "
        "or work with a partner (like ez-web) from an informed position.",
        st["body"],
    ))
    story.append(PageBreak())

    # ========== PART 2: SEO — COMPLETE FOUNDATION ==========
    story.append(Spacer(1, 0.1 * inch))
    story.append(_section_line(4))
    story.append(Spacer(1, 0.12 * inch))
    story.append(Paragraph("Part 2: SEO — The Complete Foundation", st["h1"]))
    story.append(Paragraph(
        "Search engine optimization (SEO) is how your site gets found in Google and other search engines. "
        "Effective SEO for small businesses usually takes 3–6 months for initial results and 6–12 months for "
        "meaningful lead growth. SEO leads often close at much higher rates than outbound leads, and cost per "
        "lead from SEO is typically 60–70% lower than paid ads after about a year. Here’s what actually matters.",
        st["body"],
    ))

    story.append(Paragraph("Technical SEO — Non-Negotiable Basics", st["h2"]))
    story.append(Paragraph(
        "Technical SEO is the foundation. Without it, even great content and backlinks underperform.",
        st["body"],
    ))
    for line in [
        "• <b>Sitemap &amp; indexing:</b> Submit an XML sitemap (e.g. sitemap.xml) so search engines can discover every important page. Use Google Search Console to confirm your site is indexed.",
        "• <b>robots.txt:</b> Make sure it doesn’t accidentally block important pages. It should allow crawlers to access key content.",
        "• <b>Mobile-first:</b> Google indexes the mobile version of your site first. Your site must be fully responsive and fast on phones.",
        "• <b>Core Web Vitals:</b> Aim for Largest Contentful Paint (LCP) under 2.5 seconds, minimal layout shift (CLS under 0.1), and fast interaction (INP under 200ms). Pages that pass these see higher organic engagement.",
        "• <b>HTTPS:</b> Use SSL everywhere. No mixed content (HTTP resources on an HTTPS page).",
        "• <b>Clean structure:</b> Important pages should be reachable within a few clicks from the homepage. Fix broken links and avoid orphan pages with no internal links.",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(Paragraph(
        "Core Web Vitals in brief: LCP measures how fast the main content appears (under 2.5s is good); CLS measures visual stability (no big layout jumps); "
        "INP (or FID) measures how quickly the page responds to input. Pages that pass these thresholds tend to rank and convert better. Run audits with "
        "Google PageSpeed Insights or Search Console to see where you stand.",
        st["body"],
    ))
    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph("Crawl Budget &amp; Duplicate Content", st["h2"]))
    story.append(Paragraph(
        "Crawl budget is the number of pages Google will crawl on your site in a given time. For small sites it’s rarely an issue, but you should still avoid wasting it: "
        "use canonical tags so duplicate or near-duplicate URLs don’t compete with each other; block low-value or parameter-heavy URLs in robots.txt if needed; "
        "and fix broken links so crawlers don’t hit dead ends. Duplicate content (same or very similar text on multiple URLs) can dilute rankings; canonical tags and "
        "consolidating thin pages help. For most service-business sites, a clean structure and a small sitemap are enough.",
        st["body"],
    ))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("On-Page SEO — What’s on Each Page", st["h2"]))
    story.append(Paragraph(
        "Every page should have a unique title and meta description. These are the headline and snippet that appear in search results and influence both rankings and click-through rate.",
        st["body"],
    ))
    for line in [
        "• <b>One H1 per page</b> that clearly describes the page topic.",
        "• <b>Logical heading hierarchy</b> (H2, H3) so engines and users understand structure.",
        "• <b>Natural keyword placement</b> in titles, headings, and body — avoid stuffing.",
        "• <b>Canonical tags</b> where needed to avoid duplicate-content issues.",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("Local SEO — For Location-Based Businesses", st["h2"]))
    story.append(Paragraph(
        "If you serve a geographic area, local SEO is critical. Optimize your Google Business Profile and keep your "
        "Name, Address, and Phone (NAP) consistent everywhere: website footer, contact page, and directories.",
        st["body"],
    ))
    for line in [
        "• Claim and complete your Google Business Profile.",
        "• Use the same NAP on your site and on citations (directories, review sites).",
        "• Include service areas and cities on relevant pages.",
        "• Consider LocalBusiness schema markup so search engines understand your business type and location.",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(PageBreak())

    story.append(Paragraph("Content &amp; Strategy", st["h2"]))
    story.append(Paragraph(
        "Focus on pages that match how people search and decide. Prioritize service or offer pages that convert "
        "before adding lots of blog content. Track leads and revenue tied to SEO, not just rankings or traffic.",
        st["body"],
    ))
    story.append(Paragraph(
        "Run technical SEO audits regularly — at least quarterly, and after any major site change. Use tools like "
        "Google Search Console and optional crawlers to catch broken links, crawl errors, and indexing issues early.",
        st["body"],
    ))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph("Structured Data &amp; Schema Markup", st["h2"]))
    story.append(Paragraph(
        "Schema markup is code that tells search engines what your content is (e.g. local business, service, FAQ). "
        "Only a small percentage of sites use it well, so doing it right can give you an edge. For local businesses, "
        "LocalBusiness schema (or more specific types like Plumber, LegalService, Dentist) helps Google show your name, "
        "address, phone, hours, and reviews in rich results and maps.",
        st["body"],
    ))
    for line in [
        "• <b>NAP consistency:</b> Name, Address, and Phone must match exactly on your site and in schema.",
        "• <b>GeoCoordinates:</b> Latitude and longitude improve map placement.",
        "• <b>Opening hours:</b> Include regular and special hours so Google can display them.",
        "• <b>AggregateRating:</b> Star ratings and review count can appear in search results and often improve clicks.",
        "• <b>JSON-LD:</b> Implement schema in JSON-LD format in your page code; it’s the format Google recommends.",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(Paragraph(
        "Schema doesn’t guarantee rankings, but it removes ambiguity and can improve visibility in local and “near me” searches.",
        st["body"],
    ))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph("Measuring SEO: What to Track", st["h2"]))
    story.append(Paragraph(
        "Track outcomes, not just vanity metrics. Rankings and traffic are useful, but the goal is leads and revenue. "
        "Use Google Search Console to see which queries and pages drive impressions and clicks. Tie form submissions "
        "and phone calls to organic search (e.g. UTM parameters or “How did you find us?”). Over time, aim to see "
        "cost per lead from SEO drop below paid channels; after 12 months, SEO cost per lead is often 60–70% lower than paid.",
        st["body"],
    ))
    story.append(Paragraph(
        "Common SEO mistakes to avoid: blocking important pages in robots.txt; duplicate titles and meta descriptions across pages; "
        "ignoring mobile speed; having no sitemap or a broken one; and forgetting to set up Search Console and verify your site.",
        st["body"],
    ))
    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph("Timeline &amp; Expectations", st["h2"]))
    story.append(Paragraph(
        "SEO is a medium- to long-term investment. Initial improvements in indexing and technical health can show within weeks. "
        "Rankings and traffic often take 3–6 months to move meaningfully; significant lead growth from organic search commonly takes 6–12 months. "
        "Budget expectations vary: many small businesses spend between $1,500 and $5,000 per month on SEO (content, technical work, links) when working with agencies; "
        "doing it in-house or with a focused website partner can reduce cost while still applying the same principles. The key is consistency: "
        "fix technical issues first, then optimize content and structure, then measure leads and revenue.",
        st["body"],
    ))
    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph("SEO and Paid Ads Together", st["h2"]))
    story.append(Paragraph(
        "A site built for SEO is also built for paid. The same elements — fast load, clear structure, strong headlines, obvious CTAs — improve both organic rankings and "
        "Google Ads Quality Score. When you run ads, send traffic to pages that match the offer; when you rely on organic search, those same pages can rank over time. "
        "Invest once in a conversion-focused site and use it for both channels. Track which leads come from organic vs. paid so you can optimize each.",
        st["body"],
    ))
    story.append(PageBreak())

    # ========== PART 3: GOOGLE ADS & LANDING PAGES ==========
    story.append(Paragraph("Part 3: Google Ads &amp; Landing Pages That Convert", st["h1"]))
    story.append(Paragraph(
        "Paid search can drive leads quickly, but only if your landing page matches the ad and makes the next step obvious. "
        "Landing page experience affects Quality Score, ad rank, and cost-per-click. Here’s what works.",
        st["body"],
    ))

    story.append(Paragraph("Match Your Ad to Your Page", st["h2"]))
    story.append(Paragraph(
        "If your ad promises “Book a free strategy call,” the page should show that offer and a clear way to book — not a generic homepage. "
        "Use one primary goal per landing page (e.g. “Get a quote,” “Book a call,” “Download the guide”). Create dedicated pages for different campaigns or audiences when the offer or message differs.",
        st["body"],
    ))

    story.append(Paragraph("Design for Conversion", st["h2"]))
    story.append(Paragraph(
        "Keep the layout clean and fast. Place your main call-to-action above the fold and make it obvious what the user gets. "
        "Use action-oriented button text (“Get my free call,” “Request a quote”) instead of generic “Submit.” Ensure the page is mobile-friendly and loads quickly — many clicks come from phones.",
        st["body"],
    ))

    story.append(Paragraph("Tracking &amp; Pixel-Ready Structure", st["h2"]))
    story.append(Paragraph(
        "Your site should be built so you can add Google Ads conversion tracking or Google Tag without reworking the site. "
        "Standard conversion points (forms, buttons, contact sections) and clean markup make it easier to track leads and optimize campaigns. "
        "Google can also use well-structured, clear content (headlines, CTAs) for tools like Automatically Created Assets to generate relevant ad copy.",
        st["body"],
    ))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph("Understanding Quality Score", st["h2"]))
    story.append(Paragraph(
        "Quality Score is a 1–10 diagnostic that reflects how relevant your ad and landing page are. It’s built from three components: "
        "Expected Click-Through Rate, Landing Page Experience, and Ad Relevance. Landing page experience is weighted heavily and is evaluated on "
        "ease of navigation, mobile-friendliness, load speed, original useful content, and how well the page delivers on the ad’s promise.",
        st["body"],
    ))
    story.append(Paragraph(
        "A higher Quality Score typically means lower cost per click. A score of 7 or above is considered solid; scores of 8–10 can significantly "
        "reduce CPC. The goal is a seamless path from search query to ad to landing page to conversion — message and offer should align at every step.",
        st["body"],
    ))
    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph("Automatically Created Assets &amp; Your Site", st["h2"]))
    story.append(Paragraph(
        "Google can use your landing page content to create or suggest ad copy (headlines, descriptions) through Automatically Created Assets (ACA). "
        "Sites with clear headlines, benefit-focused copy, and obvious CTAs give Google better material to work with, which can improve ad relevance and performance. "
        "So building your site with strong, scannable content and a clear value proposition doesn’t just help visitors — it helps your ads perform when you run Google Ads.",
        st["body"],
    ))
    story.append(Spacer(1, 0.08 * inch))
    story.append(Paragraph("Responsive Search Ads &amp; Your Site", st["h2"]))
    story.append(Paragraph(
        "Responsive Search Ads (RSAs) let Google test multiple headlines and descriptions. The better your landing page matches the search intent and your ad themes, "
        "the more likely those combinations will convert. Keep your key value propositions and offers consistent between your ads and your landing page copy so users see a clear, coherent message from click to conversion.",
        st["body"],
    ))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph("Google Ads: Do’s and Don’ts", st["h2"]))
    for line in [
        "• <b>Do</b> send traffic to a page that matches the ad (same offer, same CTA).",
        "• <b>Do</b> use one primary goal per landing page.",
        "• <b>Do</b> keep the page fast and mobile-friendly.",
        "• <b>Do</b> add conversion tracking so you can optimize for leads, not just clicks.",
        "• <b>Don’t</b> send all ads to the same generic homepage.",
        "• <b>Don’t</b> use slow or cluttered pages; they hurt Quality Score and conversion.",
        "• <b>Don’t</b> hide your CTA or make users hunt for the next step.",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(PageBreak())

    # ========== PART 4: LEAD CAPTURE THAT CONVERTS ==========
    story.append(Spacer(1, 0.1 * inch))
    story.append(_section_line(4))
    story.append(Spacer(1, 0.12 * inch))
    story.append(Paragraph("Part 4: Lead Capture Forms That Convert", st["h1"]))
    story.append(Paragraph(
        "Forms with fewer fields generally convert better. Studies show forms with around three fields can convert at roughly 25%, "
        "while forms with six or more fields often drop to 15% or lower. Many visitors abandon forms due to security concerns, "
        "requests for a phone number (unless optional), or unclear reasons for collecting data. Here’s how to improve.",
        st["body"],
    ))

    story.append(Paragraph("Keep Forms Short and Clear", st["h2"]))
    story.append(Paragraph(
        "Ask only for what you need: typically name, email, and a short message. Add phone if you’ll actually call back. "
        "Use a single-column layout on mobile; it’s faster to complete. Add a brief privacy or reassurance line (“We’ll only use this to respond — no spam”) to reduce hesitation.",
        st["body"],
    ))

    story.append(Paragraph("Route Every Lead Somewhere", st["h2"]))
    story.append(Paragraph(
        "Every submission should go to a place you’ll use: your CRM, a spreadsheet, or a shared inbox. Leads that sit in a black hole don’t convert. "
        "If you use a CRM (HubSpot, Salesforce, etc.) or Google Sheets, connect your forms so leads flow in automatically. Follow up quickly — response time strongly affects conversion.",
        st["body"],
    ))
    story.append(Paragraph(
        "Lead nurturing matters: an immediate auto-reply (e.g. “We got your message and will call within 24 hours”) sets expectations. "
        "A quick personal follow-up by phone or text often doubles the chance of connecting. If you offer SMS or email follow-up, use it consistently so leads don’t go cold.",
        st["body"],
    ))

    story.append(Paragraph("CTA and Trust", st["h2"]))
    story.append(Paragraph(
        "Use benefit-focused button text (“Get my free call,” “Request a quote”) instead of “Submit.” Make the button prominent and tap-friendly on mobile. "
        "Trust signals (reviews, guarantees, SSL, clear contact info) above the fold help. 84% of consumers treat online reviews like word-of-mouth; showing them can increase conversions.",
        st["body"],
    ))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph("Form Abandonment &amp; Follow-Up", st["h2"]))
    story.append(Paragraph(
        "Many visitors start a form and don’t finish. Reducing fields and friction helps. For high-intent pages (e.g. “Book a call”), "
        "keep the form short and reassure users about privacy. Follow up on every lead quickly — response time is one of the strongest "
        "predictors of conversion. If you capture email and phone, use both: an immediate auto-reply plus a quick personal follow-up (call or text) "
        "often doubles the chance of closing. Route every lead into a CRM or shared inbox so nothing gets lost.",
        st["body"],
    ))
    story.append(Paragraph(
        "Multi-step forms can sometimes increase completion by breaking the process into smaller steps with progress indicators; use 2–4 steps "
        "with a few fields each rather than one long form. Match form length to intent: a “Contact us” form can be minimal; a “Apply for funding” form may need more fields but should still be as short as possible.",
        st["body"],
    ))
    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph("When to Ask for Email vs. Phone", st["h2"]))
    story.append(Paragraph(
        "Email is lower friction and works well for auto-responders and nurture. Phone is higher intent and better when you’ll actually call back quickly. "
        "For “Book a call” or “Get a quote,” asking for both (with phone optional or with a clear “We’ll use this to call you back”) often improves lead quality. "
        "If you don’t plan to call within 24 hours, don’t make phone required — you’ll lose leads. Reassure users: “We’ll only use your info to respond; no spam.”",
        st["body"],
    ))
    story.append(PageBreak())

    # ========== PART 5: CONVERSION & TRUST ==========
    story.append(Spacer(1, 0.1 * inch))
    story.append(_section_line(4))
    story.append(Spacer(1, 0.12 * inch))
    story.append(Paragraph("Part 5: Conversion &amp; Trust on Your Site", st["h1"]))
    story.append(Paragraph(
        "Conversion rate optimization (CRO) is about making it easy and reassuring for visitors to take the next step. "
        "Above-the-fold content matters most in the first few seconds. Trust signals (reviews, security, guarantees) should be visible early.",
        st["body"],
    ))

    story.append(Paragraph("One Clear CTA Per Page", st["h2"]))
    story.append(Paragraph(
        "Reserve prime space for one primary action. Multiple competing CTAs dilute focus. Tell users what happens next (e.g. “We’ll reply within 24 hours”) so they know what to expect.",
        st["body"],
    ))

    story.append(Paragraph("Trust Signals That Work", st["h2"]))
    story.append(Paragraph(
        "Effective trust elements include: customer testimonials and reviews, security (SSL/HTTPS), clear privacy or guarantee language, and a professional, fast-loading design. "
        "Avoid pop-ups or distractions that block the main action before users have a chance to engage.",
        st["body"],
    ))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph("Above the Fold &amp; First Impressions", st["h2"]))
    story.append(Paragraph(
        "What users see in the first few seconds (above the fold) has a big impact. Put your main value proposition and one clear CTA there. "
        "Trust elements (reviews, guarantees, “As seen in”) work well in the header or just below the hero. Avoid cramming too many options; "
        "one primary action reduces decision fatigue and improves conversion. On mobile, ensure the CTA is thumb-friendly and doesn’t require zooming or horizontal scroll.",
        st["body"],
    ))
    story.append(Paragraph(
        "Conversion rate targets: for service businesses, 2–4% is often a good benchmark for contact or quote forms; e-commerce might aim for 1–2%. "
        "If you’re below that, test fewer form fields, clearer CTAs, faster load times, and stronger trust signals.",
        st["body"],
    ))
    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph("Why Speed and Mobile Matter", st["h2"]))
    story.append(Paragraph(
        "Google uses mobile-first indexing: the mobile version of your site is what’s primarily used for ranking. Slow or broken mobile experiences hurt both SEO and paid campaigns. "
        "Users on mobile abandon slow pages quickly; even a one-second delay can reduce conversions. Ensure your site is responsive (no horizontal scroll, readable text, tap-friendly buttons) "
        "and that images and scripts don’t block rendering. Tools like PageSpeed Insights and Search Console’s Core Web Vitals report show where to improve.",
        st["body"],
    ))
    story.append(PageBreak())

    # ========== PART 6: WHAT EZ-WEB DOES ==========
    story.append(Spacer(1, 0.1 * inch))
    story.append(_section_line(4))
    story.append(Spacer(1, 0.12 * inch))
    story.append(Paragraph("Part 6: What ez-web Does for You", st["h1"]))
    story.append(Paragraph(
        "ez-web builds websites and lead capture systems for service businesses. Everything in this guide is aligned with how we build: so your site is findable, converts, and works with paid ads.",
        st["body"],
    ))

    story.append(Paragraph("Websites", st["h2"]))
    story.append(Paragraph(
        "We build and host your site — from a simple Starter (up to 7 pages, basic SEO) to Growth with as many pages as you need, each SEO-optimized. "
        "Sites are mobile-first, on your custom domain, with clear CTAs and fast load times. Hosting and management are included.",
        st["body"],
    ))

    story.append(Paragraph("Lead Capture Forms", st["h2"]))
    story.append(Paragraph(
        "Forms on your site collect name, phone, email, and message. Every lead can be sent to your CRM or a spreadsheet (e.g. Google Sheets) so you can follow up quickly. "
        "No lead black holes — you decide where they go.",
        st["body"],
    ))

    story.append(Paragraph("SMS to Leads", st["h2"]))
    story.append(Paragraph(
        "Optional SMS lets you text leads from your workflow. Fast follow-up improves lead quality and conversion. "
        "You can use pay-per-text plans (e.g. 1,000 texts per month) so you’re not left waiting to respond.",
        st["body"],
    ))

    story.append(Paragraph("CRM Integration", st["h2"]))
    story.append(Paragraph(
        "Starter and Growth include HubSpot (free CRM + website integration) and Google Sheets (leads to a spreadsheet). "
        "Other CRMs (Salesforce, Zoho, etc.) are available at additional cost. Leads flow in automatically so you can act on them.",
        st["body"],
    ))

    story.append(Paragraph("Built for Google Ads", st["h2"]))
    story.append(Paragraph(
        "Every site we build is designed so you can add your pixel and run Google Ads without reworking the site. "
        "Structure, speed, and CTAs match what Google looks for in landing pages. When you’re ready to run ads, your site is already set up to convert.",
        st["body"],
    ))
    story.append(Spacer(1, 0.15 * inch))

    story.append(Paragraph("Summary: Do’s and Don’ts at a Glance", st["h1"]))
    story.append(Paragraph("<b>Your website</b>", st["h2"]))
    for line in [
        "• Do: Mobile-first, fast load, clear structure, one primary CTA per page.",
        "• Don’t: Slow pages, broken links, generic homepage as the only landing page for ads.",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(Paragraph("<b>SEO</b>", st["h2"]))
    for line in [
        "• Do: Sitemap, unique meta titles/descriptions, HTTPS, Core Web Vitals, local NAP consistency, schema where it helps.",
        "• Don’t: Block key pages in robots.txt, ignore mobile, skip Search Console, forget to track leads from organic.",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(Paragraph("<b>Google Ads &amp; landing pages</b>", st["h2"]))
    for line in [
        "• Do: Match ad to landing page, one goal per page, conversion tracking, fast and mobile-friendly.",
        "• Don’t: Send all traffic to the same page, hide the CTA, use slow or cluttered layouts.",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(Paragraph("<b>Lead capture</b>", st["h2"]))
    for line in [
        "• Do: Short forms, benefit-focused CTAs, route leads to CRM/sheet, follow up fast, add trust and privacy copy.",
        "• Don’t: Ask for too many fields, use generic “Submit,” leave leads in a black hole, delay follow-up.",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(Paragraph("<b>Conversion &amp; trust</b>", st["h2"]))
    for line in [
        "• Do: One clear CTA above the fold, reviews/testimonials, SSL, clear next steps (“We’ll reply within 24 hours”).",
        "• Don’t: Compete with multiple CTAs, skip trust signals, use pop-ups before users engage.",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(PageBreak())

    # Closing
    story.append(Paragraph("Next Step", st["h1"]))
    story.append(Paragraph(
        "If you want a website built to convert — with lead capture, SEO, and Google Ads in mind — we can help. "
        "We offer a free 15-minute strategy call to discuss your goals and how a proper site and lead system can support them. No pitch, no obligation.",
        st["body"],
    ))
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph(
        "Book a free call at ez-web.com/book-call — we’ll reach out within 24 hours.",
        st["body"],
    ))
    story.append(Spacer(1, 0.5 * inch))
    story.append(Paragraph(
        "<i>ez-web — Websites, lead capture, and follow-up for service businesses.</i>",
        ParagraphStyle(name="Footer", parent=st["body"], fontSize=9, textColor=GRAY_LIGHT, alignment=TA_CENTER),
    ))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph(
        "Thank you for reading. For a website built to convert — with SEO, lead capture, and Google Ads in mind — "
        "visit ez-web.com or book a free 15-minute strategy call. We’ll help you get a site that gets found and turns visitors into leads.",
        ParagraphStyle(name="End", parent=st["body"], fontSize=9, alignment=TA_CENTER),
    ))
    story.append(PageBreak())

    # ========== APPENDIX: PRE-LAUNCH CHECKLIST ==========
    story.append(Paragraph("Appendix A: Pre-Launch Checklist", st["h1"]))
    story.append(Paragraph(
        "Use this checklist before launching a new site or before turning on paid traffic. It reflects the practices covered in this guide.",
        st["body"],
    ))
    story.append(Paragraph(
        "Before going live (or before running paid traffic), run through this list. It aligns with everything in this guide.",
        st["body"],
    ))
    for line in [
        "• Sitemap submitted and all key pages indexable (no accidental blocks in robots.txt).",
        "• Every page has a unique title and meta description.",
        "• Site is HTTPS with no mixed content.",
        "• Mobile-friendly and fast (Core Web Vitals in the green where possible).",
        "• One clear primary CTA per page; contact/form or booking path is obvious.",
        "• Lead form is short and leads go to a CRM or spreadsheet (no black hole).",
        "• If running Google Ads: conversion tracking in place; landing page matches ad offer.",
        "• Google Business Profile claimed and NAP consistent (for local businesses).",
        "• At least one trust signal above the fold (reviews, guarantee, or clear next step).",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(PageBreak())

    # ========== APPENDIX: KEY TERMS ==========
    story.append(Paragraph("Appendix B: Key Terms", st["h1"]))
    story.append(Paragraph(
        "Definitions of terms used in this guide. Use this section as a quick reference when reading or when discussing your site with a developer or marketing partner.",
        st["body"],
    ))
    story.append(Spacer(1, 0.1 * inch))
    terms = [
        ("CTA (Call-to-Action)", "A button or link that tells the user what to do next (e.g. “Book a call,” “Get a quote”)."),
        ("Core Web Vitals", "Google’s metrics for experience: LCP (load), INP/FID (interactivity), CLS (visual stability)."),
        ("Quality Score", "A 1–10 diagnostic in Google Ads reflecting ad and landing page relevance; affects CPC."),
        ("Landing page", "A page users reach after clicking an ad; should match the ad offer and have one clear goal."),
        ("Lead capture", "Collecting contact info (and optional message) via forms so you can follow up."),
        ("Meta title / meta description", "The title and snippet that appear in search results; unique per page for SEO."),
        ("NAP", "Name, Address, Phone — must be consistent everywhere for local SEO."),
        ("Schema markup", "Structured data in your page code that helps search engines understand your content."),
        ("Sitemap", "A file (e.g. sitemap.xml) listing your pages so search engines can discover and index them."),
        ("Conversion tracking", "Measuring when a user completes a goal (form submit, call) so you can optimize ads."),
        ("Above the fold", "Content visible without scrolling; prime space for your main CTA and trust signals."),
        ("Landing page experience", "Google’s evaluation of how relevant and useful your page is to people who click your ad; affects Quality Score."),
        ("Crawl budget", "The number of pages a search engine will crawl on your site in a given period; avoid wasting it with duplicate or low-value URLs."),
        ("JSON-LD", "A format for structured data (e.g. schema) that search engines recommend for embedding in your page code."),
    ]
    for name, defn in terms:
        story.append(Paragraph(f"<b>{name}</b>: {defn}", st["bullet"]))
    story.append(PageBreak())

    # ========== APPENDIX: COMMON QUESTIONS ==========
    story.append(Paragraph("Appendix C: Common Questions", st["h1"]))
    story.append(Paragraph(
        "<b>How long until SEO shows results?</b> Technical and on-page improvements can affect indexing within weeks; "
        "meaningful rankings and lead growth often take 3–6 months, with stronger results at 6–12 months.",
        st["body"],
    ))
    story.append(Paragraph(
        "<b>Can I use the same page for all my Google Ads?</b> You can, but dedicated landing pages that match each ad or campaign usually convert better and improve Quality Score.",
        st["body"],
    ))
    story.append(Paragraph(
        "<b>How many form fields should I use?</b> As few as possible. Name, email, and a short message are enough for most contact forms; add phone if you’ll call back quickly.",
        st["body"],
    ))
    story.append(Paragraph(
        "<b>Do I need a blog for SEO?</b> Not necessarily. Service and location pages often drive more leads than a blog. Add blog content only if you can sustain it and it matches how people search.",
        st["body"],
    ))
    story.append(Paragraph(
        "<b>What if my site is already built?</b> You can still improve: add a sitemap, fix meta tags, speed up the site, shorten forms, and add conversion tracking. Many of the principles in this guide apply to existing sites.",
        st["body"],
    ))
    story.append(Paragraph(
        "<b>Should I use pop-ups for lead capture?</b> Pop-ups can work for high-intent offers (e.g. a free guide) but often hurt when they block the main CTA before users have engaged. If you use them, show them after a delay or on exit intent, and keep the main form or CTA visible and easy to find.",
        st["body"],
    ))
    story.append(PageBreak())

    # ========== APPENDIX D: WHAT TO LOOK FOR IN A WEBSITE PARTNER ==========
    story.append(Paragraph("Appendix D: What to Look For in a Website Partner", st["h1"]))
    story.append(Paragraph(
        "If you’re hiring someone to build or improve your site, use this guide as a checklist. A good partner should deliver:",
        st["body"],
    ))
    for line in [
        "• <b>Technical SEO out of the box:</b> Sitemap, unique meta tags, mobile-friendly design, fast load times.",
        "• <b>Clear lead capture:</b> Forms that send leads somewhere you’ll use (CRM, spreadsheet), not into a black hole.",
        "• <b>Google Ads–ready structure:</b> Clean pages, clear CTAs, and the ability to add conversion tracking without rebuilding.",
        "• <b>Hosting and maintenance:</b> So you’re not left managing servers or security yourself.",
        "• <b>Transparency:</b> You should know where leads go, how to access them, and what’s included in ongoing support.",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(Paragraph(
        "Avoid partners who only deliver a “pretty” site without SEO, forms, or a path to run ads. Your site should work as a business asset from day one.",
        st["body"],
    ))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph("Key Metrics to Track", st["h2"]))
    story.append(Paragraph(
        "Once your site is live, track: organic traffic and top queries (Search Console); form submissions and where they came from (organic vs. paid); "
        "time to first response and lead-to-customer rate; and if you run Google Ads, Quality Score, CPC, and cost per lead. These numbers tell you whether your site is working as a business tool.",
        st["body"],
    ))
    story.append(PageBreak())

    # ========== APPENDIX E: NEXT STEPS ==========
    story.append(Paragraph("Appendix E: Next Steps", st["h1"]))
    story.append(Paragraph(
        "After reading this guide, you can take action in any of these areas:",
        st["body"],
    ))
    for line in [
        "• <b>Audit your current site:</b> Check for sitemap, meta tags, mobile-friendliness, and a clear path to contact or book.",
        "• <b>Shorten your forms:</b> If you’re asking for more than name, email, and message (and maybe phone), test reducing fields.",
        "• <b>Set up or verify Search Console:</b> So you can see how Google indexes your site and which queries bring traffic.",
        "• <b>If you run Google Ads:</b> Ensure each campaign has a matching landing page and that conversion tracking is in place.",
        "• <b>Route every lead somewhere:</b> Connect forms to a CRM or spreadsheet and follow up within 24 hours.",
        "• <b>Consider a partner:</b> If you want a site built for SEO, lead capture, and ads from the start, work with a provider that includes all of the above (like ez-web).",
    ]:
        story.append(Paragraph(line, st["bullet"]))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph(
        "<i>ez-web — Websites, lead capture, and follow-up for service businesses. Book a free call at ez-web.com/book-call.</i>",
        ParagraphStyle(name="Footer2", parent=st["body"], fontSize=9, textColor=GRAY_LIGHT, alignment=TA_CENTER),
    ))

    doc.build(story)
    return buffer.getvalue()
