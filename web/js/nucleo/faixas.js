/* Faixas de cor do mapa: divide os valores dos municípios por quantis, com o zero numa faixa própria.
   Sem nenhum import: tests/test_faixas_js.py roda este arquivo sozinho no node.
   Valores negativos (não ocorrem nos dados) caem na faixa do zero. */

/** Até ``n`` faixas {min, max} em ordem crescente, sem faixa vazia e sem um mesmo valor em duas. */
export function faixas(valores, n = 5) {
  const pos = valores.filter((v) => v > 0).sort((a, b) => a - b);
  const out = valores.some((v) => v === 0) ? [{ min: 0, max: 0 }] : [];
  let restam = Math.max(1, n - out.length), ini = 0, ult = null;
  pos.forEach((v, i) => {
    // depois de um empate, os cortes são recalculados sobre o que sobrou, para não perder faixas
    if (!ult || (v !== ult.max && restam > 0 && i - ini >= (pos.length - ini) / (restam + 1))) {
      ult = { min: v, max: v }; out.push(ult); ini = i; restam--;
    } else ult.max = v; // empate na fronteira fica na faixa de baixo
  });
  return out;
}

/** Índice da faixa de ``v``; acima da última fica na última; -1 sem valor (nulo, não numérico). */
export function classe(fx, v) {
  if (!Number.isFinite(v)) return -1;
  const i = fx.findIndex((f) => v <= f.max);
  return i < 0 ? fx.length - 1 : i;
}

/** Posição da faixa ``i`` na rampa de cor (0 a 1): a faixa do zero é sempre a mais clara. */
export function tom(fx, i) {
  if (fx[i].max === 0) return 0;
  return fx.length > 1 ? i / (fx.length - 1) : 1;
}
