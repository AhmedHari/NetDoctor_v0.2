"""Privacy-safe exports, no external assets."""
from copy import deepcopy
from io import BytesIO

def redact(result):
    r = deepcopy(result)
    r["route"] = {k: None for k in ("ip","gateway","interface")}
    for name in ("dns","tcp"):
        if name in r:
            r[name].pop("addresses", None)
            r[name].pop("error", None)
    return r

def pdf_report(item):
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
    from xml.sax.saxutils import escape
    r = redact(item["result"])
    p = r["internet_ping"]
    def val(n, unit=""):
        return "Unavailable" if n is None else f"{n:g}{unit}"
    styles = getSampleStyleSheet()
    out = BytesIO()
    doc = SimpleDocTemplate(out, rightMargin=42,leftMargin=42,topMargin=40,bottomMargin=40)
    rows = [["Probe","Observed result"],["TCP to 1.1.1.1:443",r["tcp"]["status"]],["DNS example.com",r["dns"]["status"]+" / "+val(r["dns"].get("ms")," ms")],["Gateway ICMP",r["gateway_ping"]["status"]],["Internet ICMP",p["status"]],["Mean RTT",val(p.get("avg_ms")," ms")],["RTT variation (std dev)",val(p.get("variation_ms")," ms")],["ICMP loss",val(p.get("loss_pct"),"%")]]
    table = Table(rows,colWidths=[2.4*inch,3.6*inch],repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#087f76")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#f1f6f5"),colors.white]),("BOTTOMPADDING",(0,0),(-1,-1),8),("TOPPADDING",(0,0),(-1,-1),8)]))
    story=[Paragraph("NetDoctor | Network diagnostic report",styles["Title"]),Paragraph("Run "+str(item["id"])+" · "+escape(item["created"]),styles["Normal"]),Spacer(1,14),Paragraph("Observed findings",styles["Heading2"]),table,Spacer(1,12),Paragraph("Suggested actions (not confirmed causes)",styles["Heading2"])]
    story.extend(Paragraph("• "+escape(t),styles["BodyText"]) for t in r["recommendations"])
    story.extend([Spacer(1,12),Paragraph("Interpretation and privacy",styles["Heading2"]),Paragraph("Four ICMP probes are a small sample. Filtering can resemble loss. One TCP endpoint cannot establish an internet outage. DNS is a system resolver measurement, potentially cached. Local identifiers and raw errors are omitted; review before sharing. This is a snapshot, not a certified network audit.",styles["BodyText"])])
    doc.build(story)
    return out.getvalue()
