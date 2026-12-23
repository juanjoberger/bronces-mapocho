"""Muestra qué preguntas y respuestas cambiaron en la planilla del equipo desde la última revisión.

Uso: python3 bot/comparar.py            muestra lo nuevo y lo cambiado
     python3 bot/comparar.py --listo    además lo marca como revisado

El enlace va en privado/planilla.txt y la última revisión en privado/revisado.json: ninguno se sube.
Solo lee las columnas Tema, Pregunta y Respuesta: nunca nombres, cargos ni teléfonos.
"""
import io
import json
import pathlib
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

PRIVADO = pathlib.Path(__file__).resolve().parent.parent / "privado"
REVISADO = PRIVADO / "revisado.json"
N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def descargar():
    enlace = (PRIVADO / "planilla.txt").read_text(encoding="utf-8")
    m = re.search(r"/d/([\w-]+)", enlace)
    if not m:
        raise SystemExit("privado/planilla.txt no tiene un enlace de Google Sheets")
    url = f"https://docs.google.com/spreadsheets/d/{m.group(1)}/export?format=xlsx"
    datos = urllib.request.urlopen(url, timeout=40).read()
    if not datos.startswith(b"PK"):
        raise SystemExit("No se pudo leer: la planilla no está compartida con el enlace.")
    return zipfile.ZipFile(io.BytesIO(datos))


def leer(z):
    textos = [""]
    if "xl/sharedStrings.xml" in z.namelist():
        textos = ["".join(t.text or "" for t in s.iter(N + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    rutas = {r.get("Id"): r.get("Target").lstrip("/") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    salida = {}
    for hoja in ET.fromstring(z.read("xl/workbook.xml")).iter(N + "sheet"):
        ruta = rutas[hoja.get(R)]
        columnas = None
        for fila in ET.fromstring(z.read(ruta if ruta.startswith("xl/") else "xl/" + ruta)).iter(N + "row"):
            celdas = {}
            for c in fila:
                v = c.find(N + "v")
                if v is not None:
                    celdas[re.sub(r"\d", "", c.get("r"))] = textos[int(v.text)] if c.get("t") == "s" else v.text
            if not celdas:
                continue
            if columnas is None:
                columnas = {t.strip().lower(): letra for letra, t in celdas.items()}
                continue
            pregunta = (celdas.get(columnas.get("pregunta")) or "").strip()
            if pregunta and pregunta.lower() != "pregunta":
                salida[f"{hoja.get('name')} · {pregunta}"] = {
                    "tema": (celdas.get(columnas.get("tema")) or "").strip(),
                    "respuesta": (celdas.get(columnas.get("respuesta")) or "").strip()}
    return salida


def main():
    ahora = leer(descargar())
    antes = json.loads(REVISADO.read_text(encoding="utf-8")) if REVISADO.exists() else {}
    for clave, d in ahora.items():
        if clave not in antes:
            print(f"\nNUEVA · {clave}\n  {d['respuesta'] or '(sin respuesta)'}")
        elif d["respuesta"] != antes[clave]["respuesta"]:
            print(f"\nCAMBIÓ · {clave}\n  antes: {antes[clave]['respuesta'] or '(sin respuesta)'}\n  ahora: {d['respuesta'] or '(sin respuesta)'}")
    for clave in antes.keys() - ahora.keys():
        print(f"\nYA NO ESTÁ · {clave}")
    print(f"\n{len(ahora)} preguntas; {sum(not d['respuesta'] for d in ahora.values())} sin respuesta.")
    if "--listo" in sys.argv:
        REVISADO.write_text(json.dumps(ahora, ensure_ascii=False, indent=1), encoding="utf-8")
        print("Marcado como revisado.")


if __name__ == "__main__":
    main()
