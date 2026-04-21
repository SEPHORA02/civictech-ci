from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.units import cm
import io
from datetime import datetime


def generer_rapport_pdf(données):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )
    styles = getSampleStyleSheet()
    elements = []

    style_centre = ParagraphStyle(
        'centre',
        parent=styles['Normal'],
        alignment=1,
        fontSize=10,
    )

    style_titre_section = ParagraphStyle(
        'titre_section',
        parent=styles['Heading1'],
        fontSize=13,
        textColor=colors.HexColor('#F47920'),
        spaceAfter=10,
    )

    style_normal = ParagraphStyle(
        'normal_custom',
        parent=styles['Normal'],
        fontSize=9,
        leading=14,
    )

    style_localite = ParagraphStyle(
        'localite',
        parent=styles['Normal'],
        fontSize=11,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor('#0d1b2a'),
        spaceAfter=6,
    )

    # En-tête
    elements.append(Paragraph(
        "Initiative citoyenne pour la transparence en Côte d'Ivoire",
        ParagraphStyle(
            'entete',
            parent=styles['Normal'],
            alignment=1,
            fontSize=11,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor('#0d1b2a')
        )
    ))
    elements.append(Paragraph(
        "Union - Discipline - Travail",
        ParagraphStyle(
            'devise',
            parent=styles['Normal'],
            alignment=1,
            fontSize=9,
            textColor=colors.grey
        )
    ))
    elements.append(Spacer(1, 0.3*cm))
    elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#F47920')))
    elements.append(Spacer(1, 0.3*cm))

    elements.append(Paragraph(
        "RAPPORT DE TRANSPARENCE LÉGISLATIVE",
        ParagraphStyle(
            'titre',
            parent=styles['Title'],
            alignment=1,
            fontSize=16,
            textColor=colors.HexColor('#F47920')
        )
    ))
    elements.append(Paragraph(
        "Plateforme CivicTech CI",
        ParagraphStyle(
            'sous_titre',
            parent=styles['Normal'],
            alignment=1,
            fontSize=12,
            textColor=colors.HexColor('#009A44')
        )
    ))
    elements.append(Spacer(1, 0.3*cm))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
    elements.append(Spacer(1, 0.5*cm))

    elements.append(Paragraph(
        f"Date de génération : {datetime.now().strftime('%d/%m/%Y à %H:%M')}",
        style_centre
    ))
    elements.append(Spacer(1, 1*cm))

    # Statistiques globales
    elements.append(Paragraph("Statistiques Globales", style_titre_section))

    stats = données.get('statistiques_globales', {})
    data_stats = [
        ['Indicateur', 'Valeur'],
        ['Total Lois publiées', str(stats.get('total_lois', 0))],
        ['Total Citoyens inscrits', str(stats.get('total_citoyens', 0))],
        ['Total Commentaires', str(stats.get('total_commentaires', 0))],
        ['Total Pétitions', str(stats.get('total_petitions', 0))],
        ['Total Signatures', str(stats.get('total_signatures', 0))],
        ['Votes Pour', str(stats.get('total_votes_pour', 0))],
        ['Votes Contre', str(stats.get('total_votes_contre', 0))],
    ]

    table_stats = Table(data_stats, colWidths=[10*cm, 5*cm])
    table_stats.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F47920')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FFF3E0')]),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(table_stats)
    elements.append(Spacer(1, 1*cm))

    elements.append(Spacer(1, 1*cm))

    # Préoccupations par localité
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#F47920')))
    elements.append(Spacer(1, 0.5*cm))
    elements.append(Paragraph("Préoccupations Citoyennes par Localité", style_titre_section))
    elements.append(Paragraph(
        "Synthèse des préoccupations soumises par les citoyens, classées par région.",
        ParagraphStyle(
            'intro',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.grey,
            spaceAfter=12
        )
    ))

    preoccupations_par_localite = données.get('preoccupations_par_localite', [])

    if preoccupations_par_localite:
        data_localites = [['Localité', 'Nombre de préoccupations']]
        for loc in preoccupations_par_localite:
            data_localites.append([
                loc['localite'].upper(),
                str(loc['total'])
            ])

        table_localites = Table(data_localites, colWidths=[10*cm, 5*cm])
        table_localites.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d1b2a')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f2f5')]),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(table_localites)
        elements.append(Spacer(1, 0.8*cm))

        for loc in preoccupations_par_localite:
            elements.append(Paragraph(
                f"{loc['localite'].upper()} — {loc['total']} préoccupation(s)",
                style_localite
            ))

            if loc['preoccupations']:
                data_preoc = [['Titre', 'Catégorie', 'Description']]
                for p in loc['preoccupations']:
                    description = p.get('description', '')
                    if len(description) > 150:
                        description = description[:150] + '...'
                    data_preoc.append([
                        Paragraph(p.get('titre', ''), style_normal),
                        p.get('categorie', '').capitalize(),
                        Paragraph(description, style_normal),
                    ])

                table_preoc = Table(data_preoc, colWidths=[5*cm, 3*cm, 8*cm])
                table_preoc.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F47920')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FFF3E0')]),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('PADDING', (0, 0), (-1, -1), 6),
                ]))
                elements.append(table_preoc)

            elements.append(Spacer(1, 0.5*cm))

    else:
        elements.append(Paragraph(
            "Aucune préoccupation citoyenne enregistrée pour le moment.",
            style_normal
        ))

    elements.append(Spacer(1, 1*cm))

    # Section Sondages
    sondages = données.get('sondages', [])
    if sondages:
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#F47920')))
        elements.append(Spacer(1, 0.5*cm))
        elements.append(Paragraph("Sondages Citoyens", style_titre_section))
        elements.append(Paragraph(
            "Résultats des sondages soumis aux citoyens.",
            ParagraphStyle('intro', parent=getSampleStyleSheet()['Normal'], fontSize=9, textColor=colors.grey, spaceAfter=12)
        ))
        data_sondages = [['Question', 'Loi associée', 'Pour', 'Contre', 'Participants']]
        for s in sondages:
            data_sondages.append([
                Paragraph(s.get('question', ''), style_normal),
                Paragraph(s.get('loi', 'Aucune'), style_normal),
                f"{s.get('votes_pour', 0)} ({s.get('pct_pour', 0)}%)",
                f"{s.get('votes_contre', 0)} ({s.get('pct_contre', 0)}%)",
                str(s.get('total', 0)),
            ])
        table_sondages = Table(data_sondages, colWidths=[5.5*cm, 4*cm, 2*cm, 2*cm, 2.5*cm])
        table_sondages.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#009A44')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#E8F5E9')]),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(table_sondages)
        elements.append(Spacer(1, 1*cm))

    # Zone de signature
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
    elements.append(Spacer(1, 0.5*cm))
    elements.append(Paragraph("VALIDATION ET SIGNATURE", style_titre_section))
    elements.append(Spacer(1, 0.3*cm))

    data_signature = [
        [
            Paragraph("Le Parlementaire\n\n\n\n\n_______________________\nNom et Signature", style_centre),
            Paragraph("Le Président de\nl'Assemblée Nationale\n\n\n\n_______________________\nNom et Signature", style_centre),
            Paragraph("Cachet Officiel\n\n\n\n\n\n", style_centre),
        ]
    ]

    table_signature = Table(data_signature, colWidths=[5.5*cm, 5.5*cm, 5.5*cm])
    table_signature.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 10),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F5F5F5')),
    ]))
    elements.append(table_signature)
    elements.append(Spacer(1, 0.5*cm))

    # Pied de page
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#F47920')))
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph(
        "CivicTech CI — Initiative citoyenne pour la transparence en Côte d'Ivoire | Abidjan, Côte d'Ivoire",
        ParagraphStyle(
            'pied',
            parent=styles['Normal'],
            alignment=1,
            fontSize=8,
            textColor=colors.grey
        )
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer