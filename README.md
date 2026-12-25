# TIPSTER AI — V1.1 Mobile (PWA)

Aplicativo web instalável para scouting de futebol e basquete.

## Funcionalidades desta versão
- Interface responsiva com Radar, Futebol, NBA, Análise e Histórico.
- Calculadora de futebol baseada em Poisson: probabilidades 1X2, totais e ambas marcam, a partir de médias inseridas pelo usuário.
- Calculadora de Player Props: média, mediana, desvio padrão, hit rate acima da linha, odd justa empírica e EV estimado a partir dos resultados inseridos.
- Registro local de previsões e exportação CSV.
- PWA com manifest e service worker.

## Limitações importantes
Esta versão não tem coleta automática de dados nem integração com casas de apostas. Os cálculos dependem dos dados e odds inseridos pelo usuário. O modelo Poisson é uma aproximação simples; o hit rate de props não é uma probabilidade calibrada. Lesões, escalações, minutos, ritmo, adversário e demais fatores devem ser avaliados separadamente. Não há execução automática de apostas.

## Publicação
Envie os arquivos para a raiz do repositório GitHub Pages, branch `main`, pasta `/(root)`.
