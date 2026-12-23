"""Convierte las fichas de base/preguntas/ en docs/base.json, que leen la página y los bots.

Uso: python3 bot/construir.py
"""
import json
import pathlib
import re

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FICHAS = RAIZ / "base" / "preguntas"
SALIDA = RAIZ / "docs" / "base.json"


def leer_ficha(ruta):
    texto = ruta.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", texto, re.S)
    if not m:
        raise ValueError(f"{ruta.name}: falta el encabezado entre ---")
    cabeza, cuerpo = m.groups()
    datos = {"variantes": [], "fuentes": []}
    lista = None
    for linea in cabeza.splitlines():
        if not linea.strip():
            continue
        if not linea.startswith(" "):
            clave, _, valor = linea.partition(":")
            valor = valor.strip()
            if valor:
                datos[clave] = valor
                lista = None
            else:
                lista = clave
            continue
        item = linea.strip()
        if item.startswith("- "):
            item = item[2:]
            if lista == "variantes":
                datos["variantes"].append(item)
                continue
            datos["fuentes"].append({})
        clave, _, valor = item.partition(":")
        if lista == "fuentes":
            valor = valor.strip()
            datos["fuentes"][-1][clave.strip()] = valor == "true" if valor in ("true", "false") else valor
    datos["id"] = ruta.stem
    datos["respuesta"] = cuerpo.strip()
    return datos


def main():
    fichas = [leer_ficha(r) for r in sorted(FICHAS.glob("[0-9]*.md"))]
    for f in fichas:
        for campo in ("pregunta", "tema", "estado", "verificado"):
            if campo not in f:
                raise ValueError(f"{f['id']}: falta «{campo}»")
        if not f["fuentes"]:
            raise ValueError(f"{f['id']}: no tiene fuentes")
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps(fichas, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(fichas)} fichas -> {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
