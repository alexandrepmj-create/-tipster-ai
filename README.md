# TIPSTER AI V1.2 — coleta automática inicial

## O que esta versão faz
- Coleta automaticamente calendário e placares de seis ligas de futebol e da NBA usando feeds públicos da ESPN.
- Tenta obter tabelas das ligas de futebol.
- Coleta box scores de jogos recentes da NBA e calcula médias observadas por atleta dentro da amostra disponível.
- Publica `data/radar.json` no próprio repositório.
- Atualiza por GitHub Actions a cada seis horas e permite execução manual pelo botão **Run workflow**.
- O aplicativo lê o JSON publicado sem exigir digitação de estatísticas pelo usuário.

## Ativação no GitHub
1. Envie todos os arquivos e pastas deste pacote para a raiz do repositório, substituindo os arquivos existentes.
2. Confirme o commit.
3. Abra **Actions** no GitHub. Se aparecer uma confirmação para habilitar workflows, confirme.
4. Selecione **TIPSTER AI - coleta automática** e toque em **Run workflow**.
5. Aguarde a execução terminar. O workflow cria/atualiza `data/radar.json`.
6. O GitHub Pages publica o JSON junto com o aplicativo. Abra o app e atualize a página.

## Observações técnicas e limites
- O coletor usa endpoints públicos não oficiais da ESPN, sem chave. A ESPN não oferece garantia pública de estabilidade, disponibilidade ou limite de requisições para esses endpoints; podem ocorrer bloqueios ou mudanças.
- A frequência programada é de seis em seis horas. O agendamento do GitHub Actions pode atrasar em períodos de alta demanda.
- A cobertura de dados depende da fonte. Tabela, jogos ou box scores ausentes são apresentados como indisponíveis, não estimados.
- O feed inicial não inclui odds de casas de apostas, linhas de mercado, escalações confirmadas ou relatórios de lesões. Portanto, esta versão não aprova nem recomenda apostas. Odds justas/EV só serão calculados quando houver linha e preço verificáveis.
- As médias NBA são médias da amostra coletada e mostram o número de jogos. Não devem ser tratadas como histórico completo de 5/10/15/20 jogos enquanto a coleta não formar essas amostras.
- GitHub Pages é apenas hospedagem estática; GitHub Actions executa o coletor e grava os dados no repositório.
