/* Endereço da página do município no InfoDengue (alerta e estimativa das últimas semanas). Sem imports: testado no node. */

const DOENCAS = { DENG: "dengue", CHIK: "chikungunya", ZIKA: "zika" };

/** URL do InfoDengue para o agravo e o código IBGE de 7 dígitos, ou null quando não há página. */
export function urlInfoDengue(agravo, cod7) {
  const doenca = Object.hasOwn(DOENCAS, agravo) ? DOENCAS[agravo] : null;
  if (!doenca || !/^\d{7}$/.test(cod7 ?? "")) return null;
  return `https://info.dengue.mat.br/alerta/${cod7}/${doenca}`;
}
