# TIPSTER AI — V1.0 Mobile (PWA)

Protótipo instalável como aplicativo no Android, sem custo de licença.

## Conteúdo
- Interface responsiva para celular.
- Abas Radar, Futebol, NBA e Histórico.
- Registro local de previsões de teste.
- Exportação CSV.
- Manifest e service worker para experiência PWA/offline.

## Instalação no Android
1. Publique os arquivos deste pacote em um endereço HTTPS (por exemplo, GitHub Pages).
2. Abra o endereço no Chrome do Android.
3. Toque no menu ⋮ e escolha **Instalar app** ou **Adicionar à tela inicial**.

Também pode abrir `index.html` localmente para testar a interface, mas a instalação PWA e o modo offline exigem HTTPS/servidor compatível.

## Limitações honestas da V1
- Não há coleta automática de dados esportivos.
- Não há integração com casas de apostas.
- Não calcula recomendações reais nem executa apostas.
- Os registros ficam no armazenamento local do navegador/dispositivo e não sincronizam entre aparelhos.
- A interface apresenta a estrutura do produto enquanto os motores de scouting e conectores de fontes públicas são desenvolvidos.

## Próxima implementação
Conectar os coletores de fontes públicas, criar base histórica normalizada e desenvolver os motores Football Scout, Basketball Scout e Player Props.
