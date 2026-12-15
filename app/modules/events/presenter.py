from app.core.turnos import turno_en
from app.modules.events.schemas import (
    AnulacionResponse,
    AuditResponse,
    CierreResponse,
    DigitalizacionResponse,
    EventoResponse,
    IntervencionResponse,
    RegistroOriginalResponse,
)


def to_intervencion_response(intervencion) -> IntervencionResponse:
    return IntervencionResponse(
        id=intervencion.id,
        evento_id=intervencion.evento_id,
        servicio_actuante_id=intervencion.servicio_actuante_id,
        servicio_actuante=intervencion.servicio_actuante.nombre if intervencion.servicio_actuante else None,
        actor_usuario_id=intervencion.actor_usuario_id,
        asignado_en=intervencion.asignado_en,
        arribo_en=intervencion.arribo_en,
        cerrado_en=intervencion.cerrado_en,
        notas=intervencion.notas,
        resultado=intervencion.resultado,
        extra=intervencion.extra,
        fecha_creacion=intervencion.fecha_creacion,
    )


def servicios_del_evento(evento) -> list[str]:
    """Nombres de los servicios que actuaron: el principal primero y despues los de las intervenciones, sin repetir."""
    vs = getattr(evento, "videoseguridad", None)
    nombres: list[str] = []
    if vs and vs.servicio_actuante:
        nombres.append(vs.servicio_actuante.nombre)
    for intervencion in getattr(evento, "intervenciones", None) or []:
        nombre = intervencion.servicio_actuante.nombre if intervencion.servicio_actuante else None
        if nombre and nombre not in nombres:
            nombres.append(nombre)
    return nombres


def to_evento_response(evento) -> EventoResponse:
    tipo = getattr(evento, "tipo_evento", None)
    vs = getattr(evento, "videoseguridad", None)
    zoo = getattr(evento, "zoonosis", None)
    cierre = None
    if evento.estado == "cerrado":
        cierre = CierreResponse(
            origen=evento.cierre_origen,
            usuario_id=evento.cerrado_por_id,
            nombre=evento.cierre_nombre,
            apellido=evento.cierre_apellido,
            fecha=evento.fecha_cierre,
            observaciones=evento.observaciones_cierre,
        )
    anulacion = None
    if evento.estado == "anulado":
        anulacion = AnulacionResponse(
            usuario_id=evento.anulado_por_id,
            nombre=evento.anulado_por_nombre,
            apellido=evento.anulado_por_apellido,
            fecha=evento.fecha_anulacion,
            motivo=evento.motivo_anulacion,
        )
    registro_original = None
    digitalizacion = None
    if evento.modalidad == "historico":
        registro_original = RegistroOriginalResponse(
            fecha=evento.registro_fecha,
            responsable_nombre=evento.registro_responsable_nombre,
            responsable_apellido=evento.registro_responsable_apellido,
            area=evento.area,
            turno=evento.registro_turno,
            referencia=evento.registro_referencia,
        )
        digitalizacion = DigitalizacionResponse(
            usuario_id=evento.usuario_id,
            nombre=evento.digitalizado_por_nombre,
            apellido=evento.digitalizado_por_apellido,
            fecha=evento.fecha_creacion,
        )
    return EventoResponse(
        id=evento.id,
        area=tipo.area if tipo else "",
        tipo_evento=tipo.nombre if tipo else "",
        tipo_evento_etiqueta=(tipo.etiqueta or tipo.nombre) if tipo else None,
        tipo_evento_id=evento.tipo_evento_id,
        descripcion=evento.descripcion,
        fuente=evento.fuente,
        estado=evento.estado,
        fecha_ocurrencia=evento.fecha_ocurrencia,
        fecha_creacion=evento.fecha_creacion,
        fecha_actualizacion=evento.fecha_actualizacion,
        latitud=evento.latitud,
        longitud=evento.longitud,
        turno=evento.turno,
        direccion=evento.direccion,
        origen=evento.origen,
        numero_evento=evento.numero_evento,
        recibio_nombre=evento.recibio_nombre,
        recibio_funcion=evento.recibio_funcion,
        usuario_id=evento.usuario_id,
        fecha_cierre=evento.fecha_cierre,
        cerrado_por_id=evento.cerrado_por_id,
        observaciones_cierre=evento.observaciones_cierre,
        modalidad=evento.modalidad,
        registro_original=registro_original,
        digitalizacion=digitalizacion,
        cierre=cierre,
        anulacion=anulacion,
        servicio_actuante=vs.servicio_actuante.nombre if vs and vs.servicio_actuante else None,
        servicio_actuante_id=vs.servicio_actuante_id if vs else None,
        servicios_actuantes=servicios_del_evento(evento),
        intervenciones=[to_intervencion_response(i) for i in (getattr(evento, "intervenciones", None) or [])],
        camara=vs.camara.codigo if vs and vs.camara else None,
        camara_id=vs.camara_id if vs else None,
        prioridad=vs.prioridad if vs else None,
        movil_comisionado=vs.movil_comisionado if vs else None,
        supervisor_nombre=vs.supervisor_nombre if vs else None,
        observaciones=(vs.observaciones if vs else None) or (zoo.observaciones if zoo else None),
        especie=zoo.especie if zoo else None,
        propietario=zoo.propietario if zoo else None,
        requiere_control_antirrabico=zoo.requiere_control_antirrabico if zoo else None,
    )



def _turno_de_operacion(registro) -> str | None:
    """Turno en que se hizo una operacion del historial.

    Las operaciones nuevas guardan su turno. Las anteriores a la carga de horarios lo tienen vacio:
    en ese caso se calcula con la fecha y hora en que se hizo cada operacion y el area de quien la hizo.
    """
    if registro.actor_turno:
        return registro.actor_turno
    if registro.fecha is None:
        return None
    return turno_en(registro.fecha, registro.actor_area)


def to_audit_response(registro) -> AuditResponse:
    actor = registro.actor_usuario
    return AuditResponse(
        id=registro.id,
        evento_id=registro.evento_id,
        numeracion_area=registro.numeracion_area,
        accion=registro.accion,
        usuario_id=registro.actor_usuario_id,
        usuario_nombre=actor.nombre if actor else None,
        usuario_apellido=actor.apellido if actor else None,
        area=registro.actor_area,
        turno=_turno_de_operacion(registro),
        fecha=registro.fecha,
        detalle=registro.detalle,
    )
