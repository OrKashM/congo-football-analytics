from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from pathlib import Path
from datetime import datetime


def export_selection_pdf(df, filename="leopards_selection.pdf"):

    styles = getSampleStyleSheet()

    # mapping des positions
    position_names = {
        "GK": "Goalkeepers",
        "CB": "Center Backs",
        "RB": "Right Backs",
        "LB": "Left Backs",
        "CM": "Central Midfielders",
        "MO": "Attacking Midfielders",
        "W": "Wingers",
        "ST": "Strikers"
    }

    today = datetime.today().strftime("%d %B %Y")
    
    # dossier reports
    output_path = Path("../reports")
    output_path.mkdir(exist_ok=True)

    filepath = output_path / filename

    elements = []

    # titre
    title = Paragraph("<para align='center'><b>DR Congo National Team</b><br/>"
                      "Squad Proposal - Playoff FIFA World Cup 2026</para>",
                      styles["Title"])
    
    elements.append(title)
    elements.append(Spacer(1,30))
    elements.append(Paragraph(f"Date: {today}", styles["Normal"]))
    elements.append(Spacer(1,20))

    # ordre des positions
    positions = ["GK","CB","RB","LB","CM","MO","W","ST"]

    for pos in positions:

        pos_df = df[df["Position"] == pos]

        # nom complet de la position
        pos_name = position_names[pos]

        elements.append(Paragraph(f"<b>{pos_name}</b>", styles["Heading2"]))
        elements.append(Spacer(1,10))

        data = [["Firstname", "Lastname", "Club"]]

        for _, row in pos_df.iterrows():
            data.append([
                row["firstname"],
                row["lastname"],
                row["Club"]
                #f"{row['performance_idx']:.2f}"
            ])

        table = Table(data)

        table.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,0),colors.grey),
            ("TEXTCOLOR",(0,0),(-1,0),colors.white),
            ("GRID",(0,0),(-1,-1),1,colors.black),
            ("ALIGN",(0,0),(-1,-1),"CENTER")
        ]))

        elements.append(table)
        elements.append(Spacer(1,20))

    # signature
    elements.append(Spacer(1,40))
    elements.append(Paragraph("Prepared by:", styles["Normal"]))
    elements.append(Spacer(1,10))
    elements.append(Paragraph("<b>To Lingaka Ndembo</b>", styles["Heading3"]))
    #elements.append(Paragraph("Allez-y les Léopards !", styles["Normal"]))

    # création du pdf
    doc = SimpleDocTemplate(str(filepath), pagesize=A4)
    doc.build(elements)

    print("PDF saved:", filepath)