#!/usr/bin/env python3
"""Crea en datos/suscripcion/ un calendario .ics por pueblo, para que cada persona se apunte al suyo.

Lo llama actualizar_calendario.py después de cada lectura. También se puede usar solo:
    python3 herramientas/suscripcion.py
Solo usa la biblioteca estándar. Un archivo se reescribe únicamente si cambian sus cortes.
"""
import datetime as dt
import json
from pathlib import Path

DATOS = Path(__file__).resolve().parent.parent / "datos"


def limpio(texto):
    return texto.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def doblar(linea):
    """El formato no admite líneas de más de 75 bytes: las largas siguen en la línea de abajo."""
    trozos, actual = [], ""
    for letra in linea:
        if len((actual + letra).encode("utf-8")) > 73:
            trozos.append(actual)
            actual = ""
        actual += letra
    return "\r\n ".join(trozos + [actual])


def texto_calendario(nombre, ident, cortes):
    lineas = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Hay agua hoy//ES", "CALSCALE:GREGORIAN",
              "X-WR-CALNAME:" + limpio("Cortes de agua: " + nombre), "X-WR-TIMEZONE:Atlantic/Canary",
              "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H"]
    for c in cortes:
        dia = dt.date.fromisoformat(c["fecha"])
        entero = c["inicio"] == "00:00" and c["fin"] == "23:59"
        horas = "todo el día" if entero else f"de {c['inicio']} a {c['fin']}" + (" del día siguiente" if c["fin"] < c["inicio"] else "")
        # Se apunta como día entero, con las horas en el título, para que ningún móvil las cambie de huso.
        lineas += ["BEGIN:VEVENT", f"UID:{c['fecha']}-{c['inicio'].replace(':', '')}-{ident}@hayaguahoy.com",
                   f"DTSTAMP:{dia:%Y%m%d}T000000Z", f"DTSTART;VALUE=DATE:{dia:%Y%m%d}",
                   f"DTEND;VALUE=DATE:{dia + dt.timedelta(days=1):%Y%m%d}",
                   "SUMMARY:" + limpio(f"Corte de agua en {nombre}, {horas}"),
                   "DESCRIPTION:" + limpio("Corte programado en el calendario oficial. Puede cambiar. Míralo en hayaguahoy.com"),
                   "TRANSP:TRANSPARENT", "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:Mañana hay corte de agua",
                   "TRIGGER:-PT4H", "END:VALARM", "END:VEVENT"]
    return "\r\n".join(doblar(x) for x in lineas + ["END:VCALENDAR"]) + "\r\n"


def crear(datos=DATOS):
    datos = Path(datos)
    cortes = json.loads((datos / "calendario.json").read_text(encoding="utf-8"))["cortes"]
    pueblos = json.loads((datos / "localidades.json").read_text(encoding="utf-8"))["localidades"]
    carpeta = datos / "suscripcion"
    carpeta.mkdir(exist_ok=True)
    cambiados = 0
    for p in pueblos:
        suyos = sorted((c for c in cortes if c["localidad"] == p["id"]), key=lambda c: (c["fecha"], c["inicio"]))
        nuevo = texto_calendario(p["nombre"], p["id"], suyos).encode("utf-8")
        archivo = carpeta / f"{p['id']}.ics"
        if not archivo.exists() or archivo.read_bytes() != nuevo:
            archivo.write_bytes(nuevo)
            cambiados += 1
    return cambiados


if __name__ == "__main__":
    print(f"{crear()} calendarios nuevos o cambiados.")
