# football-data-public
FDH • Resumos estatísticos e projeções de futebol. Dados por data de Brasília.


## Contrato da agenda
- `indice.json` indexa as datas de Brasília. `agenda/AAAA-MM-DD.json` lista as partidas disponíveis, unindo agenda da fonte e registros oficiais; `cobertura` descreve a disponibilidade informada pela fonte. Uma data ausente não significa zero partidas.
- `dados/AAAA-MM-DD.json` contém os blocos oficiais quando disponíveis e o bloco `agenda`. `previa_liga` traz médias/medianas descritivas L5 e L6, exclusivamente da competição, temporada e mando da fonte, com tamanho efetivo `n`. Não é uma projeção do motor. Amostras maiores ou séries por partida não são inferidas.
- `projecoes` / `entradas`: nulo = sem informação oficial para o jogo; zero = pacote oficial sem item para jogo identificado; números positivos = contagem.
- `agenda_utc` é o horário da coleta; `gerado_utc` é a geração do bloco. Cobertura parcial/indisponível deve ficar visível no consumidor.
- A origem continua privada. Não publicar cotações, credenciais, distribuição/modelo, dados brutos de fornecedores, séries históricas individuais ou classificações sem validar direitos de redistribuição.
