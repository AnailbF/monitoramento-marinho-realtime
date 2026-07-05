# Monitoramento Marinho em Tempo Real

## Visão Geral

Este projeto simula um sistema de monitoramento em tempo real da altura do mar, utilizando múltiplos sensores virtuais. Ele é projetado para detectar variações significativas na altura da água, emitir alertas baseados em níveis de risco pré-definidos e registrar dados para análise posterior. O sistema inclui funcionalidades de processamento de sinais, como cálculo de média móvel, para suavizar as leituras e identificar tendências.

## Funcionalidades

-   **Sensores de Mar Simulados:** Utiliza sensores virtuais que simulam a altura do mar em diferentes localizações, incorporando variações naturais e ruído.
-   **Sistema de Alertas:** Emite alertas visuais (e sonoros, se o ambiente permitir) em três níveis (LEVE, MODERADO, FORTE) com base na variação da altura do mar entre medições consecutivas.
-   **Processamento de Sinais:** Aplica cálculo de média móvel para suavizar os dados e facilitar a identificação de padrões.
-   **Registro de Dados:** Salva todas as medições e alertas emitidos em arquivos CSV e JSON, respectivamente.
-   **Visualização Gráfica:** Gera um gráfico estático ao final da medição, mostrando a altura do mar de cada sensor e suas respectivas médias móveis.
-   **Logging:** Registra todas as operações e alertas em um arquivo de log (`medicoes_mar.log`).

## Como Funciona

O script `monitoramento_marinho.py` executa os seguintes passos:

1.  **Configuração:** Define os níveis de alerta (limiares e repetições de aviso) e configura o sistema de logging.
2.  **Inicialização de Sensores:** Cria instâncias de `SensorMarSimulado` para diferentes localizações.
3.  **Loop de Medição:** Durante a `duracao_segundos` especificada, o script:
    -   Realiza medições de cada sensor em intervalos definidos (`intervalo_segundos`).
    -   Calcula a variação da altura do mar em relação à medição anterior.
    -   Compara a variação com os limiares de alerta e emite alertas se necessário.
    -   Registra os dados brutos e processados.
4.  **Encerramento:** Finaliza os sensores e salva os dados em CSV e JSON.
5.  **Geração de Gráficos:** Cria um gráfico consolidado das alturas do mar e suas médias móveis.
6.  **Relatório de Alertas:** Salva um JSON com todos os alertas emitidos durante a simulação.

## Configuração

Você pode ajustar os seguintes parâmetros na função `realizar_medicoes`:

-   `sensores`: Uma lista de objetos `SensorMarSimulado` configurados com nome, localização e altura base.
-   `duracao_segundos`: Duração total da simulação em segundos (padrão: 180).
-   `intervalo_segundos`: Intervalo entre as leituras dos sensores em segundos (padrão: 2).
-   `salvar_csv`: Booleano para salvar os dados em CSV (padrão: `True`).
-   `salvar_json`: Booleano para salvar os dados em JSON (padrão: `True`).
-   `janela_media_movel`: Tamanho da janela para o cálculo da média móvel (padrão: 6).

Os níveis de alerta podem ser ajustados no dicionário `ALERTAS`.

## Tecnologias Utilizadas

-   Python
-   `numpy` (para cálculos numéricos, como média móvel)
-   `matplotlib` (para visualização gráfica)
-   `logging` (para registro de eventos)

## Uso

Para executar o script, certifique-se de ter as bibliotecas necessárias instaladas (`numpy`, `matplotlib`).

```bash
pip install numpy matplotlib
python monitoramento_marinho.py
```

Este projeto é uma excelente demonstração de sistemas de monitoramento em tempo real, processamento de dados de sensores e implementação de lógicas de alerta, com aplicações em oceanografia, segurança costeira e engenharia ambiental.
