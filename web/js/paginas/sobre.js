/* Tela "Sobre os dados": fonte, definições e cuidados de interpretação. */

import { estado } from "../nucleo/estado.js";

/** Só no site publicado (decisão de 19/11/2026). */
const PRIVACIDADE = `
  <section class="card card-corpo texto" style="margin-bottom:14px;max-width:none">
    <h2>Sobre este painel e privacidade</h2>
    <p>Este é um projeto de estudo do grupo PRISM. Ele mostra apenas números agregados, calculados a partir dos dados
      públicos do SINAN disponibilizados pelo Ministério da Saúde (DATASUS). Os dados do ano corrente são preliminares, e
      este painel não substitui as fontes oficiais.</p>
    <p>Nenhuma ficha individual é publicada. Para evitar a identificação de pessoas, gestação, evolução do caso (óbito),
      hospitalização e doença relacionada ao trabalho não aparecem quando um ou mais municípios ou uma regional de saúde estão selecionados.</p>
    <p>O site não usa cookies e não coleta dados de quem o visita: o servidor não guarda registro de acesso nem o
      endereço IP. O tema e os filtros escolhidos ficam guardados só no seu navegador.</p>
  </section>`;

export function montar(raiz) {
  if (estado.meta?.publico) raiz.insertAdjacentHTML("beforeend", PRIVACIDADE);
  raiz.insertAdjacentHTML("beforeend", `
  <section class="card card-corpo texto" style="margin-bottom:14px;max-width:none">
    <h2>Fonte</h2>
    <p>Sistema de Informação de Agravos de Notificação (SINAN): microdados públicos e anonimizados do DATASUS/Ministério da Saúde
      (<code>ftp.datasus.gov.br/dissemin/publicos/SINAN</code>). População: IBGE (estimativas anuais e Censo 2022).
      Rótulos das variáveis: arquivos oficiais do tabulador TabNet. Mapa: malha municipal do IBGE.
      Regionais de saúde: base territorial do DATASUS; a divisão atual vale para todos os anos, inclusive os anteriores a ela.</p>
    <h2 style="margin-top:22px">Como os números são calculados</h2>
    <dl>
      <dt>Ano</dt><dd>Ano da notificação (igual ao arquivo do DATASUS e ao padrão do TabNet).</dd>
      <dt>Semana epidemiológica</dt><dd>Semana (domingo a sábado) do início dos sintomas; sem essa data, usa o diagnóstico ou a notificação. A semana 1 é a primeira com ao menos 4 dias no ano.</dd>
      <dt>Confirmado</dt><dd>Classificação final do caso. Dengue: dengue, com sinais de alarme e grave (e as classificações antigas antes de 2014). Chikungunya: código 13. Demais: rótulo “confirmado” da ficha. Em tuberculose, hanseníase, violência e acidentes de trabalho, toda notificação é um caso.</dd>
      <dt>Provável</dt><dd>Todas as notificações exceto as descartadas, medida usada nos boletins de arboviroses.</dd>
      <dt>Óbito</dt><dd>Evolução “óbito pelo agravo” (não conta óbito por outras causas nem em investigação).</dd>
      <dt>Letalidade</dt><dd>Óbitos pelo agravo ÷ casos confirmados × 100.</dd>
      <dt>Variação em relação ao ano anterior</dt><dd>Compara o último ano do período com o mesmo período do ano anterior, pela data de notificação, como os outros números do painel. No ano em curso, conta as fichas notificadas até a última semana epidemiológica já terminada (por exemplo, semanas 1 a 20 de 2024 contra semanas 1 a 20 de 2023); num ano já encerrado, compara o ano inteiro. Aparece em notificações, confirmados e óbitos. No ano em curso, e também logo depois que um ano se encerra, as últimas semanas ainda recebem notificações e muitos casos ainda não foram classificados, por isso uma queda, principalmente nos confirmados, pode ser só atraso. Não aparece quando os arquivos dos dois anos não foram baixados, quando o ano anterior não teve nenhum caso, nem no site publicado com município ou regional de saúde escolhidos. A seta só indica se o número subiu ou desceu: mais notificações podem vir de mais casos ou de uma vigilância mais atenta.</dd>
      <dt>Incidência</dt><dd>Casos ÷ população × 100 mil. Com vários anos, é a média anual (casos ÷ soma da população de cada ano). A incidência não aparece com filtro de sexo ou faixa etária, nem na contagem pelo município de notificação, porque a população não corresponde aos casos.</dd>
      <dt>Incidência suavizada</dt><dd>Incidência de cada município aproximada da média da área, tanto mais quanto menor a população (método bayesiano empírico global de Marshall). Serve para comparar municípios pequenos, em que poucos casos mudam muito a taxa. Como usa a média da área, um município realmente diferente dos outros também é puxado para ela: para boletins, alertas e para dizer se há surto, use a incidência. Não aparece com município ou regional de saúde escolhidos, com filtro de sexo ou faixa etária, nem na contagem pelo município de notificação, porque nesses casos a população não corresponde aos casos.</dd>
      <dt>Cores do mapa</dt><dd>Os municípios são divididos em até 5 faixas de cor, cada uma com mais ou menos o mesmo número de municípios. Quando há municípios com valor zero, eles ficam numa faixa própria, a mais clara. Assim, um município com muito mais casos que os outros não deixa todos os demais com a mesma cor. A legenda mostra o menor e o maior valor de cada faixa entre os municípios do mapa, por isso pode haver intervalos entre uma faixa e a seguinte. Os listrados não têm dado (por exemplo, sem população para calcular a incidência).</dd>
      <dt>Faixa histórica (canal endêmico)</dt><dd>A faixa cinza atrás da curva por semana mostra o que costuma acontecer em cada semana. Ela é a metade do meio dos anos anteriores: em cada semana, cerca de 1 em cada 4 anos ficou abaixo da faixa e cerca de 1 em cada 4 ficou acima. A linha tracejada é a mediana (o valor do meio). Olha os 7 anos anteriores; entram só os anos completos já baixados. Um ano só conta se os arquivos dele e do ano seguinte estiverem baixados, porque parte dos casos é notificada em janeiro. Anos com muito mais casos que o normal (mais de 1,5 vez a mediana dos totais anuais) ficam de fora, e é preciso sobrar ao menos 5 anos. A semana 53 usa a faixa da semana 52. Cada área e cada município decidem os próprios anos fora. A faixa segue a contagem escolhida (confirmados, prováveis ou notificações) e, com vários anos no filtro, é calculada para o último ano. A curva por semana mostra o último ano do período contra a faixa; marque “Mostrar anos anteriores” para pôr de volta as linhas dos outros anos. Este método é provisório, até a validação pela vigilância; a faixa é um sinal para investigar, não prova de epidemia.</dd>
      <dt>Não informado</dt><dd>A pergunta ficou em branco na ficha de notificação ou foi marcada como “ignorado” (no TabNet aparece como “Ign/Branco”). Muitos casos assim indicam ficha incompleta, não ausência da característica.</dd>
      <dt>Em aberto</dt><dd>Caso que ainda não recebeu classificação final (confirmado ou descartado), em geral porque a investigação não terminou.</dd>
      <dt>Exige atenção esta semana</dt><dd>Mostra, para cada agravo baixado, a última semana epidemiológica considerada, contando as notificações não descartadas, e compara com o que costuma acontecer nessa semana nos anos anteriores. É um sinal para investigar, não a declaração de uma epidemia; a última semana ainda recebe notificações atrasadas. Agravos sem histórico suficiente ou sem dados do período aparecem separados, porque aí não há como avaliar.</dd>
      <dt>Fichas em aberto há mais de 60 dias (tela Exige atenção)</dt><dd>Fichas notificadas neste ano e no anterior que ainda não têm classificação final (em aberto), com mais de 60 dias desde a notificação. Quando o DATASUS publica um ano em que nenhuma ficha foi classificada ainda, essas fichas também contam como em aberto; os anos cujo formulário não tem classificação final ficam fora da conta. A data de encerramento não é usada. Nos agravos em que toda notificação já é caso, ou em que nenhuma ficha baixada traz classificação (por isso a resposta pode mudar quando outros anos são baixados), a tela diz que a pendência não se aplica.</dd>
      <dt>Prazos (tela Qualidade dos dados)</dt><dd>Notificação: até 7 dias entre os primeiros sintomas e a notificação. Digitação: até 7 dias entre a notificação e o lançamento no sistema. Investigação: até 2 dias entre a notificação e a investigação; fora das doenças de notificação imediata, esse valor é uma referência provisória, ainda não validada pela vigilância. Encerramento: até 60 dias entre a notificação e o encerramento. O percentual usa só as fichas avaliáveis, isto é, com as duas datas preenchidas e válidas; datas ausentes, ilegíveis ou trocadas ficam fora. No encerramento, as fichas sem data de encerramento registrada há mais de 60 dias contam como fora do prazo (isso não é o mesmo que “Em aberto”, que é a classificação final vazia). “Há mais de 60 dias” é contado até a data do arquivo do DATASUS, mostrada na tela. Anos cujos arquivos não trazem a data de encerramento ficam fora dessa conta.</dd>
      <dt>Residência × notificação</dt><dd>Por padrão os casos são contados no município onde a pessoa mora.</dd>
      <dt>Alerta da semana (mapa e tabela)</dt><dd>No mapa, “Alerta da semana” compara, em cada município, os casos da última semana epidemiológica considerada com a faixa histórica do próprio município. Essa semana é a que contém o dia de 7 dias antes da data dos dados; ela já terminou no calendário, mas pode estar incompleta por atraso de notificação, então “abaixo” não quer dizer melhora. “Acima da faixa histórica” significa mais casos que o limite de cima da faixa; “abaixo”, menos que o limite de baixo. Quando o limite de cima é zero (poucos casos), basta 1 caso para ficar “acima”, e a tela avisa “faixa histórica zero: poucos casos, confira”. É um sinal para investigar, não a declaração de uma epidemia. Aqui contam as notificações não descartadas, qualquer que seja a contagem escolhida no filtro, porque na semana recente quase toda ficha ainda está em aberto. Sem histórico suficiente, ou com a semana ainda não baixada para a sua UF, o município aparece listrado e sem nível. No site publicado, o número de casos da semana por município não é mostrado, para proteger a privacidade; aparece só o nível.</dd>
    </dl>
    <h2 style="margin-top:22px">Cuidados na interpretação</h2>
    <ul>
      <li>Os anos mais recentes são <b>preliminares</b> e mudam a cada atualização do DATASUS.</li>
      <li>As últimas semanas sempre parecem menores por causa do atraso entre o início dos sintomas e o registro. O painel não corrige esse atraso. Para dengue, chikungunya e zika, com um município escolhido, a Visão geral traz um link para o <a href="https://info.dengue.mat.br" target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer">InfoDengue</a>, da Fundação Oswaldo Cruz e da Fundação Getulio Vargas. Lá, a estimativa das últimas semanas corrigida pelo atraso e o nível de alerta são calculados pelo InfoDengue, com método próprio, e não por este painel.</li>
      <li>Municípios pequenos têm incidências instáveis: poucos casos mudam muito a taxa. Para compará-los, use a incidência suavizada no mapa.</li>
      <li>Os arquivos de dengue do DATASUS não trazem os casos descartados.</li>
      <li>Na Amazônia Legal, a malária é notificada no SIVEP-Malária, não no SINAN.</li>
      <li>A síndrome respiratória aguda grave (SRAG) vem do SIVEP-Gripe (OpenDataSUS), não do SINAN. Inclui só casos internados ou óbitos, e os anos mais recentes mudam toda semana. Casos sem classificação aparecem como "Em investigação". Disponível apenas no painel instalado no computador.</li>
      <li>Na SRAG de 2026, os boletins do SIVEP-Gripe numeram as semanas epidemiológicas uma à frente do SINAN. O painel usa a mesma regra do SINAN para todas as doenças.</li>
      <li>Para conferir números, compare com o TabNet: <a href="http://tabnet.datasus.gov.br" target="_blank" rel="noopener">tabnet.datasus.gov.br</a>.</li>
    </ul>
  </section>`);
}
