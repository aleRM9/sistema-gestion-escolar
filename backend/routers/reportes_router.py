import hmac
import os
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from backend.controllers import reportes_controller
from backend.controllers.seguridad import decodificar_y_verificar_usuario, verificar_roles
from backend.database import get_db_session
from backend.models.usuario import Usuario
from backend.schemas.reportes_schema import (
    DetallePerLapso,
    DetalleFinAnio,
    CobroDeudas,
    RecibosPendientes2,
    ReporteAcademico,
    ReporteFinanciaro,
    ReportesAcademico,
)

def _obtener_cron_api_key() -> str:
    return os.getenv("CRON_API_KEY") or os.getenv("CLAVE_DISPARADOR", "cambia_esta_clave")


def _es_cron_api_key_valida(x_api_key: Optional[str]) -> bool:
    return bool(x_api_key) and hmac.compare_digest(x_api_key, _obtener_cron_api_key())


async def verificar_cron_api_key(
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
) -> None:
    if not _es_cron_api_key_valida(x_api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key inválida o faltante",
        )


async def verificar_reporte_finanzas(
    db: AsyncSession = Depends(get_db_session),
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    authorization: Optional[str] = Header(None),
) -> Optional[Usuario]:
    if _es_cron_api_key_valida(x_api_key):
        return None
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Se requiere autenticación Bearer o X-API-Key válida.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = authorization.split(" ", 1)[1].strip()
    usuario = await decodificar_y_verificar_usuario(token=token, db=db)
    if usuario.rol_id not in [1, 2]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos suficientes para acceder a este recurso",
        )
    return usuario


router = APIRouter(
    prefix="/reportes",
    tags=["Reportes"]
)

# CRON
@router.get(
        "/cron/fin-lapso",
        response_model=list[DetallePerLapso]
)
async def obtener_notas_fin_lapso(
    lapso: int,
    periodo_actual: str,
    _: None = Depends(verificar_cron_api_key),
):
    return await reportes_controller.obtenerNotasFinLapso(lapso, periodo_actual)

@router.get( "/cron/fin-anio", response_model=list[DetalleFinAnio])
async def obtener_notas_fin_anio(
    periodo_actual: str,
    _: None = Depends(verificar_cron_api_key),
):
    return await reportes_controller.obtenerNotasFinAnio(periodo_actual)

@router.post("/cron/crear-cobros")
async def generar_cobros(
    periodo_actual: str,
    mes: int,
    mensualidades: list[float],
    _: None = Depends(verificar_cron_api_key),
):
    return await reportes_controller.generarCobros(periodo_actual, mensualidades, mes)

@router.get("/cron/cobrar-deuda", response_model=list[CobroDeudas])
async def cobrar_deuda(
    _: None = Depends(verificar_cron_api_key),
):
    return await reportes_controller.cobrarDeuda()

@router.get("/cron/recibos-pendientes", response_model=list[RecibosPendientes2])
async def obtener_recibos_pendientes(
    _: None = Depends(verificar_cron_api_key),
):
    return await reportes_controller.obtenerRecibosPendientes()

# Reportes

@router.get("/academico", response_model=ReporteAcademico)
async def obtener_reporte_academico(
    periodo_escolar: Optional[str]= None,
    lapso_inicio: Optional[int] = None,
    lapso_fin: Optional[int] = None,
    grado: Optional[int] = None,
    seccion: Optional[str] = None,
    materia: Optional[str] = None,
    profesor: Optional[str] = None,
    usuario: Usuario = Depends(verificar_roles([1, 2])),
    ):
    return await reportes_controller.obtenerInformacion(periodo_escolar, lapso_inicio, lapso_fin, grado, seccion, materia, profesor)

@router.get("/finanzas", response_model=ReporteFinanciaro)
async def obtener_reporte_finanzas(
    limit: Optional[int] = None,
    usuario: Optional[Usuario] = Depends(verificar_reporte_finanzas),
):
    return await reportes_controller.obtenerDatosFinanzas(limit)


@router.get("/reporte/academico", response_model=ReportesAcademico)
async def obtenener_reporte_financiero2(
    periodo_escolar: Optional[str] = None,
    criterio_agrupacion: str = 'periodo_escolar',
    usuario: Usuario = Depends(verificar_roles([1, 2])),
):
    try:
        return await reportes_controller.obtenerDatosAcademicos(criterio_agrupacion, periodo_escolar)
    except ValueError:
        return JSONResponse(
            status_code=300,
            content={"error":"Criterio no valido para generar el reporte."}
        )
    except NameError:
        return JSONResponse(
            status_code=301,
            content={"error":"Debe proporcionar el periodo escolar actual."}
        )

