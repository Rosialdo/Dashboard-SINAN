/* Unidade da incidência nos quadros, no mapa e na tabela. Sem import: tests/test_incidencia_js.py roda no node. */

/** "por 100 mil hab./ano" (``porAno`` falso: "por 100 mil hab."). Com semanas escolhidas a incidência é a
    acumulada no intervalo, não uma taxa anual: "por 100 mil hab., semanas 1 a 20". */
export function unidadeIncidencia({ ini, fim, semini, semfim }, porAno = true) {
  if (!semini) return porAno ? "por 100 mil hab./ano" : "por 100 mil hab.";
  const uma = semini === semfim, sem = uma ? `semana ${semini}` : `semanas ${semini} a ${semfim}`;
  return fim > ini ? `por 100 mil hab., média por ano ${uma ? "da" : "das"} ${sem}` : `por 100 mil hab., ${sem}`;
}
