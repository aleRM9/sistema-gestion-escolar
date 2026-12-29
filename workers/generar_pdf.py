import os
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
load_dotenv()

NOMBRE_LICEO = os.getenv("NOMBRE_LICEO", "Liceo Un Mejor Futuro C.A.")
RIF_LICEO = os.getenv("RIF_LICEO", "J-1234567-8")
DIRECCION_LICEO = os.getenv("DIRECCION_LICEO", "Avenida Principal de Lechería, entre el C.C. Marima y la redoma de Los Cerezos, Local / Quinta N° 45, Lechería, Estado Anzoátegui.")
TELEFONO_LICEO = os.getenv("TELEFONO_LICEO", "0412-233123")
CORREO_INSTITUCIONAL = os.getenv("CORREO_INSTITUCIONAL", "unmejorfut@gmail.com")
LOGO = os.getenv("LOGO", "logo.jpg")
ZONA_HORARIA = os.getenv("ZONA_HORARIA", "America/Caracas")



estilos = getSampleStyleSheet()

estilo_titulo = ParagraphStyle('titulo', parent=estilos["Heading1"], fontSize=18,textColor=colors.HexColor('#1A365D'))
estilo_sub = ParagraphStyle('sub', parent=estilos["Heading2"], fontSize=14, textColor=colors.HexColor('#1A365D'))
estilo_normal = estilos['Normal']
estilo_celda = ParagraphStyle('celda', parent=estilos["Normal"], fontSize=9)

estilo_monto_total= ParagraphStyle('m_total', parent=estilos["Normal"], fontSize=12, alignment=2, fontName='Helvetica-Bold')
estilo_encabezado = ParagraphStyle('encabezado', parent=estilos["Normal"], fontSize=9, leading=12,textColor=colors.HexColor('#4A5568'), alignment=1)

def fecha_actual():
    return datetime.now(ZoneInfo(ZONA_HORARIA)).strftime("%d/%m/%Y")



def crear_documento():
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=50,leftMargin =50, topMargin=50, bottomMargin=50)
    elementos =[]
    texto = Paragraph(
        "<b>" + NOMBRE_LICEO + "</b><br/>"
        + RIF_LICEO + "<br/>"+ DIRECCION_LICEO + '<br/>' + TELEFONO_LICEO+ '<br/>'
        + CORREO_INSTITUCIONAL
        , estilo_encabezado
    )
    if os.path.exists(LOGO):
        logo = Image(LOGO, width=70, height=70) #kind="proportional"
        tabla = Table([[logo,texto]], colWidths=[100,412])
    else:
        tabla = Table([[texto]], colWidths=[512])
    tabla.setStyle(TableStyle([("VALIGN", (0,0), (-1,-1), 'MIDDLE')]))
    elementos.append(tabla)
    elementos.append(Spacer(1,20))
    return doc, buffer, elementos

def grafico_reporte(etiquetas, valores):
    dibujo = Drawing(500, 230)
    grafico = VerticalBarChart()
    grafico.x =55
    grafico.y = 50
    grafico.width = 420
    grafico.height = 150
    grafico.data = [valores]
    grafico.categoryAxis.categoryNames = etiquetas
    grafico.categoryAxis.labels.fontSize = 8
    grafico.bars[0].fillColor = colors.HexColor('#6CABD5')
    grafico.valueAxis.labels.fontSize =8
    maximo = max(valores)
    if maximo<=0:
        maximo=100
    tope = int(maximo * 1.20 ) + 1
    grafico.valueAxis.valueMin = 0
    grafico.valueAxis.valueMax = tope
    grafico.valueAxis.valueStep = tope/5
    grafico.valueAxis.labelTextFormat = "%.0f"
    dibujo.add(grafico)
    return dibujo

def formatear_materias(notas):
    materias = {}
    for nota in notas:
        nombre = nota["materia"]
        if nombre not in materias:
            materias[nombre] = {}
        materias[nombre][nota['lapso']] = nota['calificacion']
    return materias


def cobroPDF(info):
    doc, buffer, elementos =crear_documento()
    elementos.append(Paragraph("Aviso de Cobro", estilo_titulo))
    elementos.append(Paragraph(
        f"<b>Fecha: </b> {fecha_actual()} <br/>"
        f"<b>Estimado(a) Sr.(a): </b> {info['nombre_representante']} <br/>"
        f"Por medio de la presente, le remitimos el detalle de los conceptos pendientes de pagos pendientes correspondiente a sus representados",estilo_normal


    ))
    elementos.append(Spacer(1,12))
    filas = [["ID", "Alumno", "Concepto", "Monto total", "Monto por Pagar"]]
    for recibo in info["recibos"]:
        filas.append([
            str(recibo["id_recibo"]),
            Paragraph(recibo["nombre_alumno"], estilo_encabezado),
            Paragraph(recibo["concepto"], estilo_encabezado),
            f'${format(recibo["monto_total"], ".2f")}',
            f'${format(recibo["monto_faltante"], ".2f")}'
        ])
    tabla = Table(filas, colWidths=[40, 160, 130, 76, 96], repeatRows=1)
    tabla.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#96BEF6")),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ]
        )
    )
    elementos.append(tabla)
    elementos.append(Spacer(1,12))
    elementos.append(Paragraph(f"Monto total a pagar: {format(info['deuda'], ".2f")} ", estilo_monto_total))
    doc.build(elementos)
    return buffer.getvalue()


def boletinNormalPDF(info):
    doc, buffer, elementos = crear_documento()
    elementos.append(Paragraph("Boletin de Calificaciones", estilo_titulo))
    temp_text = Paragraph(
        f"<b>Alumno:</b> {info['nombre_alumno']}<br/>"
        f"<b>Grado:</b> {info['anio_cursando']}<br/>"
        f"<b>Perido Escolar:</b> {info['periodo_escolar']}<br/>"
        f"<b>Lapso:</b> {info['lapso_culminado']}<br/>", estilo_normal
    )
    elementos.append(temp_text)
    elementos.append(Spacer(1,12))

    materias = formatear_materias(info['notas'])
    filas = [["Materia", "Primer Lapso", "Segundo Lapso", "Tercer Lapso"]]
    for nombre, notas in materias.items():
        fila=[nombre]
        for lapso in range(1,4):
            if lapso<= int(info['lapso_culminado']) and lapso in notas:
                fila.append(str(notas[lapso]))
            else:
                fila.append("")
        filas.append(fila)
    tabla = Table(filas, colWidths=[160,90,100,90], repeatRows=1)
    tabla.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#96BEF6")),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ALIGN", (1, 0), (-1, -1), "CENTER")
        ])
    )
    elementos.append(tabla)

    doc.build(elementos)
    return buffer.getvalue()

def boletinFinalPDF(info):
    doc, buffer, elementos = crear_documento()
    elementos.append(Paragraph('Boletin Final de Calificaciones', estilo_titulo))
    temp_text = Paragraph(
        f"<b>Alumno:</b> {info['nombre_alumno']}<br/>"
        f"<b>Grado:</b> {str(info['anio_cursando'])}<br/>"
        f"<b>Periodo Escolar:</b> {str(info['periodo_escolar'])}<br/>"
        f"<b>Promedio del Grado:</b> {str(info['promedio_periodo'])}<br/>", estilo_normal
    )
    elementos.append(temp_text)
    elementos.append(Spacer(1,12))
    materias = formatear_materias(info['notas'])
    elementos.append(Paragraph("Notas", estilo_sub))
    filas = [["Materia", "Primer Lapso", "Segundo Lapso", "Tercer Lapso"]]
    for nombre, notas in materias.items():
        fila = [nombre]
        for lapso in range(1,4):
            if lapso in notas:
                fila.append(str(notas[lapso]))
            else:
                fila.append("-")
        filas.append(fila)

    tabla = Table(filas, colWidths=[160,90,100,90],repeatRows=1)
    tabla.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#96BEF6")),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),

    ]))
    elementos.append(tabla)
    elementos.append(Spacer(1,20))

    if len(info["materias_reparar"]) > 0:
        elementos.append(Paragraph("Materia a Reparar", estilo_sub))
        filas = [["Materia", "Pormedio"]]
        for materia in info["materias_reparar"]:
            filas.append([materia["nombre"], str(materia["promedio"])])
        tabla = Table(filas,colWidths=[200,100], repeatRows=1)
        tabla.setStyle(
            TableStyle([

                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#96BEF6")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (1, 0), (-1, -1), "CENTER")
            ])
        )
        elementos.append(tabla)
    else:
        elementos.append(Paragraph("El estudiante no tiene materias a reparar", estilo_normal))
    doc.build(elementos)
    return buffer.getvalue()


def facturaPDF(info):
    doc, buffer, elementos = crear_documento()
    hoy =  datetime.now(ZoneInfo(ZONA_HORARIA))
    numero_factura = f"F-{hoy.strftime("%Y%m%d")}-{str(info['id_representante'])}"
    elementos.append(Paragraph("Factura de Pago", estilo_titulo))
    temp_text = Paragraph(
        f"<b>Numero de factura:</b> {numero_factura}<br/>"
        f"<b>Fecha:</b> {hoy.strftime('%d/%m/%Y')}<br/>"
        f"<b>Representante:</b> {info['nombre_representante']}<br/>"
        f"Se confirma el pago completo de los siguientes conceptos:", estilo_normal
    )
    elementos.append(temp_text)
    elementos.append(Spacer(1,12))
    filas = [["Recibo", "Alumno", "Concepto", "Monto Pagado"]]
    total = 0
    for recibo in info['recibos']:
        filas.append(

            [
                str(recibo['id_recibo']),
                Paragraph(recibo['nombre_alumno'], estilo_celda),
                Paragraph(recibo["concepto"], estilo_celda),
                f"${format(recibo['monto_total'], '.2f')}"
            ]
        )
        total += recibo["monto_total"]
    tabla = Table(filas, colWidths=[60,190,160,92], repeatRows=1)
    tabla.setStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#96BEF6")),
        ("FONTSIZE", (0, 0), (-1, -1), 9)
    ])
    elementos.append(tabla)
    elementos.append(Spacer(1,12))
    elementos.append(Paragraph(f"Total pagado: ${format(total, '.2f')}", estilo_monto_total))
    doc.build(elementos)
    return buffer.getvalue()

def reporteFinacioeroPDF(datos):
    doc, buffer, elementos = crear_documento()
    elementos.append(Paragraph("Reporte Financiero", estilo_titulo))
    elementos.append(Paragraph(f"Fecha: {fecha_actual()}", estilo_normal))
    elementos.append(Spacer(1,12))

    generado = datos["monto_general_generado"]
    pagado = datos["monto_total_pagado"]
    porcentaje = 0
    if generado > 0:
        porcentaje = pagado/generado*100
    filas = [

        ["Dato", "Valor"],
        ["Recibos Emitidos", str(datos['cantidad_total_recibos_emitidos'])],
        ["Monto total generado", f'${format(generado,".2f")}'],
        ["Monto total pagado", f'${format(pagado, ".2f")}'],
        ["Deuda total", f'${format(datos["monto_deuda_total"], ".2f")}'],
        ["Recibos con deuda", str(datos["cantidad_recibos_deuda"])],
        ["Porcentaje cobrado", f'{format(porcentaje, ".1f")}%']
    ]
    tabla =Table(filas, colWidths=[250,150], repeatRows=1)
    tabla.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#96BEF6")),
            ("FONTSIZE", (0, 0), (-1, -1), 9)
        ])
    )
    elementos.append(tabla)
    meses_data = datos.get("deudas_meses") or []
    meses = sorted(meses_data, key=lambda m:(m["year"], m["mes"])) if meses_data else []
    if len(meses)>0:
        elementos.append(Paragraph("Deuda pro mes", estilo_sub))
        etiquetas = []
        valores = []
        for m in meses:
            etiquetas.append(f"{str(m['mes'])}/{str(m['year'])}")
            valores.append(m["monto_deuda"])
        elementos.append(grafico_reporte(etiquetas, valores))

    if len(datos.get('deudas_grados') or []) > 0:
        elementos.append(Paragraph("Deuda por grado", estilo_sub))
        grados_ord = sorted(datos["deudas_grados"], key=lambda x:x["grado"])
        etiquetas = [f"Grado {str(grado['grado'])}" for grado in grados_ord]
        valores = [grado['monto_deuda'] for grado in grados_ord]
        elementos.append(grafico_reporte(etiquetas, valores))
        elementos.append(Spacer(1,12))
    if len(datos.get("deudas_representantes") or []) > 0:
        elementos.append(Paragraph("Representantes con mayor deuda", estilo_sub))
        reps = datos['deudas_representantes'][:10]
        etiquetas = [r["nombre"] for r in reps]
        valores =  [r['monto_deuda'] for r in reps]
        elementos.append(grafico_reporte(etiquetas, valores))
        elementos.append(Spacer(1,12))
    if len(datos.get('deudas_alumnos') or []) > 0:
        elementos.append(Paragraph("Alumnos con mayor deudad", estilo_sub))
        alumnos= datos["deudas_alumnos"][:10]
        etiquetas = [a['nombre'] for a in alumnos]
        valores = [a["monto_deuda"] for a in alumnos]
        elementos.append(grafico_reporte(etiquetas, valores))
        elementos.append(Spacer(1,12))
    if len(datos.get("deudas_cursos") or []) > 0:
        elementos.append(Paragraph("Cursos con mayor deuda", estilo_sub))
        cursos =  datos["deudas_cursos"][:10]
        etiquetas = [f"Cursp {str(c['curso_id'])}" for c in cursos]
        valores = [c["monto_deuda"] for c in cursos]
        elementos.append(grafico_reporte(etiquetas, valores))
    doc.build(elementos)
    return buffer.getvalue()

    

SECCIONES = [
    ("lapso", "Promedio por lapso"),
    ("grado", "Promedio por grado"),
    ("curso", "Promedio por curso"),
    ("materia", "Promedio por materia"),
    ("profesor", "Promedio por profesor"),
    ("periodo_escolar", "Promedio por periodo escolar"),
]

# --- REPORTE ACADÉMICO PARA UN SOLO CRITERIO ---
def crearPDFReporteAcademico(resumen, titulo_criterio, datos_criterio, periodo, lapso):
    doc, buffer, elementos = crear_documento()
    elementos.append(Paragraph("Reporte de Desempeño Académico", estilo_titulo))
    elementos.append(Paragraph(
        "<b>Período escolar:</b> " + periodo + "<br/>"
        "<b>Lapso culminado:</b> " + str(lapso) + "<br/>"
        "<b>Fecha:</b> " + fecha_actual(), estilo_normal))
    elementos.append(Spacer(1, 12))

    elementos.append(Paragraph("Resumen general", estilo_sub))
    if resumen is None:
        elementos.append(Paragraph("No hay datos de resumen disponibles.", estilo_normal))
    else:
        filas = [
            ["Dato", "Valor"],
            ["Alumnos evaluados", str(resumen["cantidad_alumnos"])],
            ["Aprobados", str(resumen["cantidad_aprobados"])],
            ["Desaprobados", str(resumen["cantidad_desaprobados"])],
            ["Promedio general", f"{resumen['promedio_notas']:.2f}"],
            ["Mejor promedio", f"{resumen['mejor_nota']:.2f}"],
            ["Peor promedio", f"{resumen['peor_nota']:.2f}"],
        ]
        tabla = Table(filas, colWidths=[250, 150], repeatRows=1)
        tabla.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#96BEF6")),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
        ]))
        elementos.append(tabla)
        elementos.append(Spacer(1, 12))
    elementos.append(Paragraph(titulo_criterio, estilo_sub))
    
    if datos_criterio is None or len(datos_criterio.get("datos", [])) == 0:
        elementos.append(Paragraph("Sin datos para este criterio.", estilo_normal))
    else:
        datos = datos_criterio["datos"]
        # Ordenar según el tipo de datos
        if titulo_criterio.lower() in ["curso", "materia", "profesor"]:
            datos = sorted(datos, key=lambda d: d["promedio"], reverse=True)
        else:
            datos = sorted(datos, key=lambda d: d["nombre_item"])

        etiquetas = [d["nombre_item"] for d in datos]
        valores = [d["promedio"] for d in datos]
        
        elementos.append(grafico_reporte(etiquetas, valores))
        elementos.append(Spacer(1, 12))

    doc.build(elementos)
    return buffer.getvalue()