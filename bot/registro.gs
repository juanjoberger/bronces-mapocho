/**
 * Registra en una pestaña propia las preguntas que la página no supo responder.
 *
 * Va dentro de la planilla de Google: Extensiones › Apps Script. Solo escribe en la pestaña PESTANA:
 * no lee ni cambia las demás. No guarda nombres, teléfonos ni direcciones IP.
 * Si la misma pregunta llega de nuevo desde la misma comuna, suma 1 en «Veces» en vez de repetir la fila.
 *
 * @OnlyCurrentDoc
 */
const PESTANA = "Consultas del chatbot";
const COLUMNAS = ["Fecha", "Comuna", "Pregunta", "Motivo", "Veces", "Última vez", "Respuesta", "Respondido por"];
const MOTIVOS = { "sin-respuesta": "La página no tenía respuesta", "no-sirvio": "La respuesta no le sirvió" };
const MAXIMO_DIARIO = 500;

function doPost(e) {
  const candado = LockService.getScriptLock();
  try {
    const d = JSON.parse(e.postData.contents);
    if (d.sitio) return responder(true); // Campo trampa: solo lo llenan los robots.
    const pregunta = limpiar(d.pregunta, 500);
    const comuna = limpiar(d.comuna, 60);
    const motivo = MOTIVOS[d.motivo];
    if (pregunta.length < 5 || !motivo) return responder(false);

    candado.waitLock(20000);
    if (!hayCupo()) return responder(false);
    guardar(pregunta, comuna, motivo);
    return responder(true);
  } catch (error) {
    console.error(error);
    return responder(false);
  } finally {
    candado.releaseLock();
  }
}

function guardar(pregunta, comuna, motivo) {
  const hoja = obtenerPestana();
  const ahora = new Date();
  const total = hoja.getLastRow() - 1;
  if (total > 0) {
    const filas = hoja.getRange(2, 2, total, 2).getValues();
    const i = filas.findIndex(f => clave(f[1]) === clave(pregunta) && clave(f[0]) === clave(comuna));
    if (i >= 0) {
      const veces = hoja.getRange(i + 2, 5);
      veces.setValue(Number(veces.getValue()) + 1);
      hoja.getRange(i + 2, 6).setValue(ahora);
      return;
    }
  }
  const fila = hoja.getLastRow() + 1;
  hoja.getRange(fila, 2, 1, 3).setNumberFormat("@"); // Texto: nada de lo que escriban se ejecuta como fórmula.
  hoja.getRange(fila, 1, 1, 6).setValues([[ahora, comuna, pregunta, motivo, 1, ahora]]);
}

function obtenerPestana() {
  const planilla = SpreadsheetApp.getActiveSpreadsheet();
  let hoja = planilla.getSheetByName(PESTANA);
  if (!hoja) hoja = planilla.insertSheet(PESTANA, planilla.getNumSheets());
  if (hoja.getLastRow() === 0) { // Recién creada, por el código o a mano.
    hoja.getRange(1, 1, 1, COLUMNAS.length).setValues([COLUMNAS]).setFontWeight("bold");
    hoja.setFrozenRows(1);
  }
  return hoja;
}

function hayCupo() {
  const p = PropertiesService.getScriptProperties();
  const hoy = Utilities.formatDate(new Date(), "America/Santiago", "yyyy-MM-dd");
  const usados = p.getProperty("dia") === hoy ? Number(p.getProperty("usados")) : 0;
  if (usados >= MAXIMO_DIARIO) return false;
  p.setProperties({ dia: hoy, usados: String(usados + 1) });
  return true;
}

function limpiar(t, largo) {
  return String(t || "").replace(/\s+/g, " ").trim().slice(0, largo).replace(/^[=+\-@']+\s*/, "");
}

function clave(t) {
  return String(t).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, " ").trim();
}

function responder(ok) {
  return ContentService.createTextOutput(JSON.stringify({ ok })).setMimeType(ContentService.MimeType.JSON);
}
