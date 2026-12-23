# Bronces Mapocho

Base de conocimiento abierta sobre los vertimientos de la faena Los Bronces (Anglo American) en
la cuenca del Mapocho, desde noviembre de 2026. Sirve para orientar a la militancia, responder sus
preguntas y alimentar bots de consulta.

## Reglas

- Cada dato lleva su fuente, su fecha y su estado: **verificado** (confirmado en la fuente
  oficial) o **sin verificar** (solo en prensa).
- Se responde con hechos, en lenguaje claro. Lo que no está en la base no se responde: se deriva.
- En agua, alimentos y salud mostramos solo lo que informa el organismo oficial y entregamos la
  consulta redactada para pedirle la respuesta (campos `organismo` y `consulta` de cada ficha).
- Las preguntas de salud se derivan siempre a Salud Responde (600 360 7777).
- Aquí no van datos personales ni conversaciones privadas.

## Estructura

| Carpeta | Qué contiene |
|---|---|
| `base/preguntas/` | Una ficha por pregunta frecuente (ver `_plantilla.md`). Es lo que lee el bot |
| `base/` | Cronología, instituciones y glosario |
| `fuentes/` | Registro de fuentes revisadas, con fecha |
| `datos/` | Series diarias en CSV: manganeso, bocatomas, plantas de agua potable |
| `bot/` | El código de los bots |

## Cómo aportar

Abre un *issue* con la pregunta que te hicieron o con una fuente nueva. También puedes proponer
una ficha nueva copiando `base/preguntas/_plantilla.md`.
