/* Por que não há faixa histórica: o mesmo texto no mapa e em "Exige atenção". */

import { estado } from "./estado.js";

// no site publicado o visitante não baixa dados: a parte sobre baixar só aparece no painel instalado
export const seInstalado = (texto) => estado.meta.publico ? "" : texto;
export const MOTIVOS = {
  sem_cobertura: () => `Sem histórico suficiente (são precisos 5 anos anteriores completos${seInstalado(": baixe mais anos para poder comparar")})`,
  poucos_anos_validos: () => `Sem histórico suficiente (sobraram menos de 5 anos depois de tirar os que tiveram muito mais casos${seInstalado(": baixar mais anos pode não resolver")})`,
  semana_nao_baixada: () => "Semana ainda não baixada para esta UF",
};
