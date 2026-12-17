import asyncio
import json
import logging
import os
import ssl
from contextlib import asynccontextmanager
from datetime import datetime
from email.message import EmailMessage
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

import aiosmtplib
import httpx
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import BackgroundTasks, FastAPI, Header, HTTPException, status

try:
    from workers.generar_pdf import (
        SECCIONES,
        boletinFinalPDF,
        boletinNormalPDF,
        cobroPDF,
        facturaPDF,
        reporteFinacioeroPDF,
    )
except ModuleNotFoundError:
    from generar_pdf import (
        SECCIONES,
        boletinFinalPDF,
        boletinNormalPDF,
        cobroPDF,
        facturaPDF,
        reporteFinacioeroPDF,
    )

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
load_dotenv()

# Funciones helper para parseo seguro de variables de entorno con formato de lista JSON
def parse_list(valor, defecto):
    if not valor:
        return defecto
    try:
        resultado = json.loads(valor)
        return resultado if isinstance(resultado, list) else defecto
    except Exception:
        return defecto

def parse_int_list(valor, defecto):
    return [int(x) for x in parse_list(valor, defecto)]

def parse_str_list(valor, defecto):
    return [str(x) for x in parse_list(valor, defecto)]

# --- VARIABLES DE CONFIGURACIÓN ---
URL_API = os.getenv("URL_API", "http://127.0.0.1:8000").rstrip("/")
PERIODO_ACTUAL = os.getenv("PERIODO_ACTUAL", "2025-2026")

MENSUALIDADES = parse_list(os.getenv("MENSUALIDADES"), [200, 200, 200, 300, 450])
MESES_SIN_COBRO = parse_int_list(os.getenv("MESES_SIN_COBRO"), [])
ZONA_HORARIA = os.getenv("ZONA_HORARIA", "America/Caracas")

# Configuración SMTP
SERVIDOR_SMTP = os.getenv("SERVIDOR_SMTP") or os.getenv("SERVIRDOR_SMTP", "smtp.gmail.com")
PUERTO_SMTP = int(os.getenv("PUERTO_SMTP", 587))
CORREO_LICEO = os.getenv("CORREO_LICEO", "micorreo@gmail.com")
CLAVE_CORREO = os.getenv("CLAVE_CORREO", "clave_de_aplicacion")
PAUSA_CORREOS = float(os.getenv("PAUSA_CORREOS", 0.2))

# Destinatarios de alertas y reportes
CORREOS_ADMIN = parse_str_list(os.getenv("CORREOS_ADMIN"), ["administracion@liceo.com"])
CORREOS_ACADEMICO = parse_str_list(os.getenv("CORREOS_ACADEMICO"), ["coordinacion@liceo.com"])

# Seguridad y Clave de API
CLAVE_DISPARADOR = os.getenv("CLAVE_DISPARADOR", "cambia_esta_clave")
CRON_API_KEY = os.getenv("CRON_API_KEY", CLAVE_DISPARADOR)

# Modo prueba (si es True, guarda los correos en la carpeta correos_prueba en vez de enviarlos)
MODO_PRUEBA = os.getenv("MODO_PRUEBA", "True").lower() in ("true", "1", "yes")

# Datos del liceo
NOMBRE_LICEO = os.getenv("NOMBRE_LICEO", "Liceo Un Mejor Futuro C.A.")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("cron.log", encoding="utf-8")]
)

logger = logging.getLogger(__name__)

NOMBRES_MESES = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
    "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
]

def fecha_actual():
    return datetime.now(ZoneInfo(ZONA_HORARIA))

# --- PERSISTENCIA Y ESTADO LOCAL ---
ARCHIVO_ESTADO = os.path.join(os.path.dirname(__file__), "estado.json")

def obtener_estado():
    if not os.path.exists(ARCHIVO_ESTADO):
        return {}
    try:
        with open(ARCHIVO_ESTADO, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except Exception as e:
        logger.error("No se pudo leer estado.json: %s", e)
        return {}

estado = obtener_estado()

def guardar_estado():
    with open(ARCHIVO_ESTADO, "w", encoding="utf-8") as archivo:
        json.dump(estado, archivo, ensure_ascii=False, indent=2)

def existe(categoria, clave):
    return clave in estado.get(categoria, {})

def agregar(categoria, clave, valor="ok"):
    if categoria not in estado:
        estado[categoria] = {}
    estado[categoria][clave] = valor
    guardar_estado()

def eliminar(categoria, clave):
    if clave in estado.get(categoria, {}):
        del estado[categoria][clave]
        guardar_estado()


async def consultar_api(ruta, parametros=None, metodo="GET", cuerpo=None):
    url = URL_API + ruta
    if parametros is None:
        parametros = {}
    parametros = {k: v for k, v in parametros.items() if v is not None}
    headers = {"X-API-Key": CRON_API_KEY}

    for intento in range(1, 4):
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                respuesta = await client.request(
                    metodo,
                    url,
                    params=parametros,
                    json=cuerpo if cuerpo is not None else None,
                    headers=headers
                )
            if respuesta.status_code == 200:
                return respuesta.json()
            logger.error(f"La API respondio con {respuesta.status_code} en la ruta {ruta}: {respuesta.text}")
            if respuesta.status_code < 500:
                return None
        except httpx.RequestError as e:
            logger.error(f"Error de conexion con la API en intento {intento}: {e}")
        except Exception as e:
            logger.error(f"Error inesperado en consultar_api: {e}")
        if intento < 3:
            await asyncio.sleep(3)
    return None

servidor_smtp = None
candado_correo = asyncio.Lock()

async def conectar_smtp():
    use_ssl = PUERTO_SMTP == 465
    start_tls = PUERTO_SMTP == 587
    servidor = aiosmtplib.SMTP(
        hostname=SERVIDOR_SMTP,
        port=PUERTO_SMTP,
        use_tls=use_ssl,
        start_tls=start_tls,
        timeout=30
    )
    await servidor.connect()
    if CLAVE_CORREO:
        await servidor.login(CORREO_LICEO, CLAVE_CORREO)
    return servidor

async def enviar_mensaje(mensaje):
    global servidor_smtp
    for intento in range(2):
        try:
            if servidor_smtp is None or not servidor_smtp.is_connected:
                servidor_smtp = await conectar_smtp()
            await servidor_smtp.send_message(mensaje)
            return
        except (ConnectionError, TimeoutError, asyncio.TimeoutError, ssl.SSLError):
            if servidor_smtp is not None:
                servidor_smtp.close()
            servidor_smtp = None
            if intento == 1:
                raise

async def cerrar_smtp():
    global servidor_smtp
    async with candado_correo:
        if servidor_smtp is not None:
            try:
                await servidor_smtp.quit()
            except Exception:
                servidor_smtp.close()
            servidor_smtp = None

def nombre_archivo(texto):
    resultado = ""
    for letra in str(texto):
        if letra.isalnum():
            resultado += letra
        else:
            resultado += "_"
    return resultado

async def enviar_correo(destino, asunto, texto, pdf=None, nombre_pdf="documento.pdf"):
    if isinstance(destino, str):
        destino = [destino]
    if len(destino) == 0 or "@" not in destino[0]:
        logger.error(f"Correo invalido: {destino}")
        return False
    mensaje = EmailMessage()
    mensaje["Subject"] = asunto.replace("\n", " ")
    mensaje["From"] = CORREO_LICEO
    mensaje["To"] = ", ".join(destino)
    mensaje.set_content(texto)
    if pdf is not None:
        mensaje.add_attachment(pdf, maintype="application", subtype="pdf", filename=nombre_pdf)

    if MODO_PRUEBA:
        carpeta_prueba = os.path.join(os.path.dirname(__file__), "correos_prueba")
        os.makedirs(carpeta_prueba, exist_ok=True)
        marca = fecha_actual().strftime("%H%M%S%f")
        nombre = nombre_archivo(f"{destino[0]}_{asunto}")[:80]
        ruta_archivo = os.path.join(carpeta_prueba, f"{marca}_{nombre}.eml")
        with open(ruta_archivo, "wb") as archivo:
            archivo.write(mensaje.as_bytes())
        logger.info(f"PRUEBA: correo guardado en {ruta_archivo} para {destino}")
        return True

    try:
        async with candado_correo:
            await enviar_mensaje(mensaje)
        logger.info(f"Correo enviado a {destino}")
        await asyncio.sleep(PAUSA_CORREOS)
        return True
    except Exception as e:
        logger.error(f"ERROR enviando correo a {destino}: {e}")
        return False

async def avisar_error(nombre_tarea, error):
    logger.error(f"Enviando alerta de la tarea {nombre_tarea} con error: {error}")
    if len(CORREOS_ADMIN) == 0:
        return
    texto = (
        f"La tarea {nombre_tarea} tuvo un problema el {fecha_actual().strftime('%d/%m/%Y %H:%M')}.\n"
        f"Detalle: {str(error)}"
    )
    await enviar_correo(CORREOS_ADMIN, f"Fallo de tarea {nombre_tarea}", texto)

async def ejecutar(nombre, tarea, *argumentos):
    logger.info(f"Iniciando tarea {nombre}")
    try:
        await tarea(*argumentos)
        logger.info(f"Tarea {nombre} terminada.")
    except Exception as e:
        logger.exception(f"La tarea {nombre} fallo")
        await avisar_error(nombre, e)
    finally:
        await cerrar_smtp()

async def generar_cobros(mes=None):
    ahora = fecha_actual()
    if mes is None:
        mes = ahora.month

    if mes in MESES_SIN_COBRO:
        logger.info("Este mes (%s) no se cobra", mes)
        return
    clave = f"{PERIODO_ACTUAL}_{str(ahora.year)}_{str(mes)}"
    if existe("cobros_generados", clave):
        logger.warning("Los cobros de este mes ya se generaron previamente")
        return

    resultado = await consultar_api(
        "/reportes/cron/crear-cobros",
        {"periodo_actual": PERIODO_ACTUAL, "mes": mes},
        "POST",
        MENSUALIDADES
    )
    if resultado is None:
        raise Exception(f"La API no pudo generar los cobros del mes {str(mes)}")

    if isinstance(resultado, dict):
        logger.info(f"Cobros generados con éxito: {resultado.get('cantidad_recibos', 0)} recibos.")
        agregar("cobros_generados", clave)
    else:
        logger.warning("La API no creo recibos. Hay alumnos inscritos en %s?", PERIODO_ACTUAL)

    await guardar_snapshot()

async def enviar_cobros():
    deudores = await consultar_api("/reportes/cron/cobrar-deuda")
    if deudores is None:
        logger.info("No hay deudores o la consulta devolvio vacio")
        return
    ahora = fecha_actual()
    enviados = 0
    fallidos = 0
    for representante in deudores:
        clave = f"{str(ahora.year)}_{str(ahora.month)}_{str(representante['representante_id'])}"
        if existe("cobros_enviados", clave):
            continue

        try:
            pdf = await asyncio.to_thread(cobroPDF, representante)
        except Exception as e:
            logger.error(f"Error creando el PDF de {representante['nombre_representante']}: {e}")
            fallidos += 1
            continue

        texto = (
            f"Estimado/a representante {representante['nombre_representante']}:\n\n"
            f"Se le informa que usted tiene una deuda acumulada de ${format(representante['deuda'], '.2f')} que ya venció. "
            f"En el documento adjunto está el detalle.\n"
            f"Recuerde cancelarla para que su(s) representado(s) sigan disfrutando de una educación de calidad.\n\n"
            f"Sin más, {NOMBRE_LICEO}"
        )
        nombre_pdf = f"aviso_cobro_{nombre_archivo(representante['nombre_representante'])}.pdf"
        if await enviar_correo(representante['correo'], f"Aviso de cobro - {NOMBRE_LICEO}", texto, pdf, nombre_pdf):
            agregar("cobros_enviados", clave)
            enviados += 1
        else:
            fallidos += 1
    logger.info(f"Avisos de cobro finalizados. Enviados: {enviados}. Fallidos: {fallidos}")

async def enviar_boletines(lapso):
    estudiantes = await consultar_api(
        "/reportes/cron/fin-lapso",
        {"lapso": lapso, "periodo_actual": PERIODO_ACTUAL}
    )
    if estudiantes is None:
        raise Exception(f"No se pudieron consultar las notas del lapso {lapso}")

    enviados = 0
    fallidos = 0
    for est in estudiantes:
        if len(est.get("notas", [])) == 0:
            logger.warning(f"{est.get('nombre_alumno')} no tiene notas")
            continue
        clave = f"{PERIODO_ACTUAL}_lapso{str(lapso)}_{est['correo_representante']}_{est['nombre_alumno']}"
        if existe("boletines", clave):
            continue

        try:
            pdf = await asyncio.to_thread(boletinNormalPDF, est)
        except Exception as e:
            logger.error(f"Error al crear el boletin de {est['nombre_alumno']}: {e}")
            fallidos += 1
            continue

        texto = (
            f"Estimado/a representante {est['nombre_representante']}:\n\n"
            f"Por este medio le hacemos llegar el boletín de su representado/a {est['nombre_alumno']}, "
            f"que cursa el {str(est['anio_cursando'])} año, correspondiente al lapso {str(lapso)}.\n\n"
            f"Sin más, {NOMBRE_LICEO}"
        )
        nombre_pdf = f"boletin_{nombre_archivo(est['nombre_alumno'])}.pdf"
        asunto = f"Boletin Lapso {str(lapso)} - {est['nombre_alumno']}"
        if await enviar_correo(est["correo_representante"], asunto, texto, pdf, nombre_pdf):
            agregar("boletines", clave)
            enviados += 1
        else:
            fallidos += 1
    logger.info(f"Boletines enviados: {enviados}. Fallidos: {fallidos}")

async def enviar_boletines_fin():
    estudiantes = await consultar_api(
        "/reportes/cron/fin-anio",
        {"periodo_actual": PERIODO_ACTUAL}
    )
    if estudiantes is None:
        raise Exception("No se pudieron consultar las notas del fin de año")

    enviados = 0
    fallidos = 0
    for est in estudiantes:
        if len(est.get("notas", [])) == 0:
            logger.warning(f"{est.get('nombre_alumno')} no tiene notas")
            continue
        clave = f"{PERIODO_ACTUAL}_final_{est['correo_representante']}_{est['nombre_alumno']}"
        if existe("boletines", clave):
            continue

        try:
            pdf = await asyncio.to_thread(boletinFinalPDF, est)
        except Exception as e:
            logger.error(f"Error creando el boletin final de {est['nombre_alumno']}: {e}")
            fallidos += 1
            continue

        texto = (
            f"Estimado/a representante {est['nombre_representante']}:\n\n"
            f"Por este medio le hacemos llegar el boletín final de su representado/a {est['nombre_alumno']}, "
            f"que ha finalizado el período escolar {est['periodo_escolar']}.\n\n"
            f"Sin más, {NOMBRE_LICEO}"
        )
        nombre_pdf = f"boletin_final_{nombre_archivo(est['nombre_alumno'])}.pdf"
        if await enviar_correo(est["correo_representante"], f"Boletín final - {est['nombre_alumno']}", texto, pdf, nombre_pdf):
            agregar("boletines", clave)
            enviados += 1
        else:
            fallidos += 1
    logger.info(f"Boletines finales enviados: {enviados}. Fallidos: {fallidos}")

async def guardar_snapshot():
    pendientes = await consultar_api("/reportes/cron/recibos-pendientes")
    if pendientes is None:
        raise Exception("No se pudo ejecutar el snapshot de recibos pendientes")
    nuevos = 0
    for recibo in pendientes:
        if not existe("pendientes", str(recibo["id_recibo"])):
            agregar("pendientes", str(recibo["id_recibo"]), recibo)
            nuevos += 1
    logger.info(f"Snapshot actualizado, {nuevos} recibos nuevos.")

async def enviar_facturas():
    pendientes_hoy = await consultar_api("/reportes/cron/recibos-pendientes")
    if pendientes_hoy is None:
        raise Exception("No se pudo consultar la API de recibos pendientes")
    ids_hoy = [str(r["id_recibo"]) for r in pendientes_hoy]

    pagados = {}
    for id_recibo, recibo in list(estado.get("pendientes", {}).items()):
        if id_recibo not in ids_hoy and not existe("facturas_enviadas", id_recibo):
            id_rep = recibo["id_representante"]
            if id_rep not in pagados:
                pagados[id_rep] = []
            pagados[id_rep].append(recibo)

    fallidos = 0
    for id_rep, recibos in pagados.items():
        primero = recibos[0]
        datos_factura = {
            "id_representante": id_rep,
            "nombre_representante": primero["nombre_representante"],
            "recibos": recibos
        }
        try:
            pdf = await asyncio.to_thread(facturaPDF, datos_factura)
        except Exception as e:
            logger.error(f"Error creando la factura de {primero['nombre_representante']}: {e}")
            fallidos += 1
            continue

        texto = (
            f"Estimado/a representante {primero['nombre_representante']}:\n\n"
            f"Hemos registrado el pago completo de uno o más recibos. "
            f"Adjuntamos su factura de pago.\n¡Gracias por su puntualidad!\n\nSin más, {NOMBRE_LICEO}"
        )
        nombre_pdf = f"factura_{nombre_archivo(primero['nombre_representante'])}.pdf"
        if await enviar_correo(primero["correo_representante"], f"Factura de pago - {NOMBRE_LICEO}", texto, pdf, nombre_pdf):
            for recibo in recibos:
                agregar("facturas_enviadas", str(recibo["id_recibo"]))
                eliminar("pendientes", str(recibo["id_recibo"]))
        else:
            fallidos += 1
    await guardar_snapshot()

async def enviar_reporte_financiero():
    datos = await consultar_api("/reportes/finanzas")
    if datos is None:
        raise Exception("No se pudieron consultar los datos financieros")
    pdf = await asyncio.to_thread(reporteFinacioeroPDF, datos)
    nombre_pdf = f"reporte_financiero_{fecha_actual().strftime('%Y%m%d')}.pdf"
    texto = (
        f"Buen día,\n\nAdjuntamos el reporte financiero semanal.\n\n"
        f"Deuda total: ${format(datos['monto_deuda_total'], ',.2f')}\n"
        f"Recibos con deuda: {str(datos['cantidad_recibos_deuda'])}\n\nSaludos, {NOMBRE_LICEO}"
    )
    if not await enviar_correo(CORREOS_ADMIN, "Reporte Financiero Semanal", texto, pdf, nombre_pdf):
        raise Exception("No se pudo enviar el reporte financiero semanal")


async def fin_de_lapso(lapso):
    if lapso == 3:
        await enviar_boletines_fin()
    else:
        await enviar_boletines(lapso)

programador = AsyncIOScheduler(
    timezone=ZoneInfo(ZONA_HORARIA),
    job_defaults={"misfire_grace_time": 3600, "coalesce": True}
)
fin_lapso_procesados = []

@asynccontextmanager
async def ciclo_de_vida(app):
    programador.add_job(ejecutar, "cron", args=["generar_cobros", generar_cobros], day=1, hour=6, minute=0)
    programador.add_job(ejecutar, "cron", args=["enviar_cobros", enviar_cobros], day=6, hour=9, minute=0)
    programador.add_job(ejecutar, "cron", args=["guardar_snapshot", guardar_snapshot], hour=23, minute=30)
    programador.add_job(ejecutar, "cron", args=["enviar_facturas", enviar_facturas], day_of_week="fri", hour=15, minute=0)
    programador.add_job(ejecutar, "cron", args=["reporte_financiero", enviar_reporte_financiero], day_of_week="fri", hour=16, minute=0)
    programador.start()
    logger.info("Programador de cron jobs iniciado correctamente.")
    yield
    programador.shutdown()

app = FastAPI(title="Cron jobs del liceo", lifespan=ciclo_de_vida)

@app.get("/")
async def inicio():
    lista = []
    for tarea in programador.get_jobs():
        lista.append({
            "tarea": tarea.args[0] if tarea.args else tarea.name,
            "proxima_ejecucion": str(tarea.next_run_time)
        })
    return {"estado": "funcionando", "modo_prueba": MODO_PRUEBA, "tareas": lista}

async def fin_de_lapso_con_aviso(lapso):
    try:
        await ejecutar("fin_de_lapso_" + str(lapso), fin_de_lapso, lapso)
    finally:
        if lapso in fin_lapso_procesados:
            fin_lapso_procesados.remove(lapso)

@app.post("/fin-lapso")
async def recibir_fin_lapso(lapso: int, segundo_plano: BackgroundTasks, x_api_key: str = Header(None, alias="X-API-Key")):
    if x_api_key != CLAVE_DISPARADOR:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Clave Incorrecta")
    if lapso not in [1, 2, 3]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Lapso fuera de rango")
    if lapso in fin_lapso_procesados:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Lapso ya procesado o siendo procesado")
    fin_lapso_procesados.append(lapso)
    segundo_plano.add_task(fin_de_lapso_con_aviso, lapso)
    return {"mensaje": f"Recibido, procesando boletines del lapso {str(lapso)}"}

if __name__ == "__main__":
    print("=== INICIANDO PRUEBAS MANUALES DE TODOS LOS CRON JOBS ===")
    import asyncio

    async def probar_todas_las_tareas():
        print("\n--- 1. Probando guardar_snapshot ---")
        await ejecutar("guardar_snapshot", guardar_snapshot)

        print("\n--- 2. Probando generar_cobros ---")
        await ejecutar("generar_cobros", generar_cobros)

        print("\n--- 3. Probando enviar_cobros ---")
        await ejecutar("enviar_cobros", enviar_cobros)

        print("\n--- 4. Probando enviar_facturas ---")
        await ejecutar("enviar_facturas", enviar_facturas)

        print("\n--- 5. Probando enviar_reporte_financiero ---")
        await ejecutar("reporte_financiero", enviar_reporte_financiero)

        print("\n--- 6. Probando fin_de_lapso (Ejemplo: Lapso 1) ---")
        await ejecutar("fin_de_lapso_1", fin_de_lapso, 1)

        print("\n=== TODAS LAS PRUEBAS HAN FINALIZADO ===")

    try:
        asyncio.run(probar_todas_las_tareas())
    except (KeyboardInterrupt, SystemExit):
        print("Pruebas detenidas manualmente.")