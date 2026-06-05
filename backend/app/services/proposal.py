"""Professional PDF proposal generator using ReportLab."""
from __future__ import annotations

import io
from datetime import datetime, timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.lineplots import LinePlot

PRIMARY = colors.HexColor("#F97316")
SECONDARY = colors.HexColor("#1E3A5F")
PANEL_BG = colors.HexColor("#F8FAFC")
TEXT = colors.HexColor("#1A1A2E")

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _styles():
    ss = getSampleStyleSheet()
    ss.add(ParagraphStyle("H1", parent=ss["Title"], textColor=SECONDARY, fontSize=28,
                          spaceAfter=12))
    ss.add(ParagraphStyle("H2", parent=ss["Heading1"], textColor=PRIMARY, fontSize=18,
                          spaceBefore=6, spaceAfter=10))
    ss.add(ParagraphStyle("Body", parent=ss["Normal"], textColor=TEXT, fontSize=11,
                          leading=16))
    ss.add(ParagraphStyle("Small", parent=ss["Normal"], textColor=colors.grey,
                          fontSize=8, leading=11))
    ss.add(ParagraphStyle("Big", parent=ss["Normal"], textColor=PRIMARY, fontSize=22,
                          leading=24))
    return ss


def _money(v: float) -> str:
    return f"${v:,.0f}"


def _kv_table(rows: list[tuple[str, str]], col_widths=(2.6 * inch, 3.2 * inch)):
    t = Table(rows, colWidths=col_widths, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 11),
        ("TEXTCOLOR", (0, 0), (0, -1), SECONDARY),
        ("TEXTCOLOR", (1, 0), (1, -1), TEXT),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("LINEBELOW", (0, 0), (-1, -2), 0.5, colors.HexColor("#E2E8F0")),
    ]))
    return t


def _monthly_bar_chart(monthly_kwh: list[float]) -> Drawing:
    d = Drawing(460, 200)
    chart = VerticalBarChart()
    chart.x, chart.y = 30, 30
    chart.width, chart.height = 400, 150
    chart.data = [monthly_kwh or [0] * 12]
    chart.bars[0].fillColor = PRIMARY
    chart.categoryAxis.categoryNames = MONTHS
    chart.categoryAxis.labels.fontSize = 7
    chart.valueAxis.valueMin = 0
    d.add(chart)
    return d


def _cumulative_line_chart(yearly: list[dict], years: int = 10) -> Drawing:
    d = Drawing(460, 200)
    lp = LinePlot()
    lp.x, lp.y = 40, 30
    lp.width, lp.height = 390, 150
    pts = [(r["year"], r["cumulative_savings"]) for r in yearly[:years]]
    lp.data = [pts] if pts else [[(0, 0)]]
    lp.lines[0].strokeColor = PRIMARY
    lp.lines[0].strokeWidth = 2
    d.add(lp)
    return d


def generate_proposal_pdf(
    *,
    customer_name: str,
    address: str,
    company_name: str | None,
    design: dict,
    imagery_quality: str = "HIGH",
) -> bytes:
    """Render the proposal and return PDF bytes.

    `design` is a dict with keys: panel_count, panel_watt, panel_model, system_kw,
    annual_kwh, inverter_recommendation, losses_json, financials_json.
    """
    buf = io.BytesIO()
    ss = _styles()
    doc = BaseDocTemplate(buf, pagesize=LETTER,
                          leftMargin=0.8 * inch, rightMargin=0.8 * inch,
                          topMargin=0.8 * inch, bottomMargin=0.8 * inch)
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame])])

    fin = design.get("financials_json", {}) or {}
    losses = design.get("losses_json", {}) or {}
    company = company_name or "Your Solar Company"
    today = datetime.now(timezone.utc).strftime("%B %d, %Y")

    story: list = []

    # ---- Page 1: Cover ----
    story.append(Spacer(1, 1.5 * inch))
    story.append(Paragraph("☀ Solar Energy Proposal", ss["H1"]))
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph(f"<b>Prepared for:</b> {customer_name}", ss["Body"]))
    story.append(Paragraph(f"<b>Property:</b> {address}", ss["Body"]))
    story.append(Paragraph(f"<b>Date:</b> {today}", ss["Body"]))
    story.append(Spacer(1, 0.5 * inch))
    story.append(Paragraph(f"Prepared by {company}", ss["H2"]))
    story.append(PageBreak())

    # ---- Page 2: System Summary ----
    story.append(Paragraph("System Summary", ss["H2"]))
    story.append(_kv_table([
        ("System Size", f"{design.get('system_kw', 0):.2f} kW"),
        ("Panels", f"{design.get('panel_count', 0)} × {int(design.get('panel_watt', 400))}W"),
        ("Panel Model", design.get("panel_model", "Generic 400W")),
        ("Inverter", design.get("inverter_recommendation", "—")),
        ("Annual Production", f"{design.get('annual_kwh', 0):,.0f} kWh/year"),
        ("Imagery Quality", imagery_quality),
    ]))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph(
        "Estimates based on Google Maps Solar API satellite modeling. "
        "Final design subject to site survey.", ss["Small"]))
    story.append(PageBreak())

    # ---- Page 3: Energy Production ----
    story.append(Paragraph("Energy Production", ss["H2"]))
    story.append(Paragraph(
        f"Estimated annual production: <b>{design.get('annual_kwh', 0):,.0f} kWh</b>",
        ss["Body"]))
    story.append(_monthly_bar_chart(fin.get("monthly_production_kwh", [])))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("System Efficiency / Derate Breakdown", ss["Body"]))
    loss_rows = [
        ("Inverter efficiency", f"{losses.get('inverter_efficiency', 0)*100:.0f}%"),
        ("Temperature losses", f"{losses.get('temperature_losses', 0)*100:.0f}%"),
        ("Wiring losses", f"{losses.get('wiring_losses', 0)*100:.0f}%"),
        ("Soiling", f"{losses.get('soiling_losses', 0)*100:.0f}%"),
        ("Shading", f"{losses.get('shading_losses', 0)*100:.0f}%"),
        ("Net derate", f"{losses.get('combined_derate', 0)*100:.0f}%"),
    ]
    story.append(_kv_table(loss_rows))
    story.append(PageBreak())

    # ---- Page 4: Financial Analysis ----
    story.append(Paragraph("Financial Analysis", ss["H2"]))
    story.append(_kv_table([
        ("System cost (before incentives)", _money(fin.get("system_cost_total", 0))),
        ("Federal ITC (30%)", f"-{_money(fin.get('federal_itc', 0))}"),
        ("Net cost after incentives", _money(fin.get("net_cost_after_incentives", 0))),
        ("Year 1 annual savings", _money(fin.get("annual_savings_year1", 0))),
        ("Payback period", f"{fin.get('payback_period_years', 0)} years"),
        ("25-year lifetime savings", _money(fin.get("lifetime_savings_25yr", 0))),
        ("25-year ROI", f"{fin.get('roi_25yr_pct', 0)}%"),
        ("CO₂ offset / year", f"{fin.get('co2_offset_kg_per_year', 0):,.0f} kg "
                              f"(~{fin.get('trees_equivalent', 0):.0f} trees)"),
    ]))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("10-Year Cumulative Savings", ss["Body"]))
    story.append(_cumulative_line_chart(fin.get("yearly_breakdown", [])))
    story.append(PageBreak())

    # ---- Page 5: Yearly Breakdown Table ----
    story.append(Paragraph("25-Year Production & Savings", ss["H2"]))
    table_data = [["Year", "Energy (kWh)", "Annual Savings", "Cumulative Savings"]]
    for r in fin.get("yearly_breakdown", []):
        table_data.append([
            str(r["year"]),
            f"{r['energy_kwh']:,.0f}",
            _money(r["savings"]),
            _money(r["cumulative_savings"]),
        ])
    t = Table(table_data, colWidths=[0.8 * inch, 1.6 * inch, 1.7 * inch, 1.9 * inch])
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), SECONDARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
    ]
    for i in range(1, len(table_data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), PANEL_BG))
    t.setStyle(TableStyle(style))
    story.append(t)
    story.append(PageBreak())

    # ---- Page 6: Disclaimer ----
    story.append(Paragraph("Disclaimer", ss["H2"]))
    story.append(Paragraph(
        "This proposal is based on satellite imagery and modeling data provided by "
        "the Google Maps Solar API and NREL. All figures are estimates. Final system "
        "design is subject to site survey, structural assessment, and electrical "
        "inspection by a licensed engineer. Energy production may vary based on actual "
        "weather conditions, shading, and system maintenance.", ss["Body"]))
    story.append(Spacer(1, 0.4 * inch))
    story.append(Paragraph(f"Contact: {company}", ss["Body"]))
    story.append(Paragraph("Phone: (___) ___-____   |   Email: ____@____", ss["Small"]))

    doc.build(story)
    return buf.getvalue()
