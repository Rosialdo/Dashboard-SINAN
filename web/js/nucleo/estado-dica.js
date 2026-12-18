/* Regras da dica flutuante (critério 1.4.13 do WCAG): abre com o foco ou o mouse, fica aberta com o mouse sobre ela
   e fecha com Esc sem tirar o foco. Sem nenhum import: tests/test_estado_dica_js.py roda este arquivo no node. */

/** Elemento cuja dica deve aparecer: o do mouse (vale também com o mouse sobre a própria dica) ou o do foco.
    Mouse fora de qualquer alvo não fecha a dica aberta pelo teclado; Esc (``dispensada``) fecha as duas. */
export const alvoDaDica = ({ foco, mouse, dispensada }) => dispensada ? null : mouse ?? foco ?? null;

const ids = (lista) => (lista || "").split(/\s+/).filter(Boolean);

/** ``aria-describedby`` com ``id`` acrescentado, sem repetir nem apagar os outros. */
export const juntarId = (lista, id) => [...new Set([...ids(lista), id])].join(" ");

/** ``aria-describedby`` sem ``id``; null quando não sobra nenhum (para remover o atributo). */
export const tirarId = (lista, id) => ids(lista).filter((x) => x !== id).join(" ") || null;
