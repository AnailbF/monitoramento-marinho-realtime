import time
import csv
import json
import logging
import random
import numpy as np
import subprocess
import sys
import matplotlib
matplotlib.use("Agg")  # backend não-interativo: sem monitor/display disponível neste ambiente
import matplotlib.pyplot as plt
from datetime import datetime
from pathlib import Path
from collections import defaultdict

# ====================== CONFIGURAÇÃO ======================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("medicoes_mar.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

def calcular_media_movel(valores, janela: int = 5):
    if len(valores) < janela:
        return valores
    return np.convolve(valores, np.ones(janela)/janela, mode=\'valid\')


# ====================== ALERTA SONORO CROSS-PLATFORM ======================
def beep(repeticoes: int = 1, intervalo: float = 0.0):
    # Ambiente sem dispositivo de áudio/exibição: silenciado para não travar a execução.
    for _ in range(repeticoes):
        logging.debug("beep (silenciado neste ambiente)")


# ====================== ALERTAS VISUAIS ======================
def mostrar_alerta_visual(nome_sensor: str, variacao: float, nivel: str):
    titulo = f"ALERTA {nivel.upper()}"
    mensagem = f"Sensor: {nome_sensor} | Variação: {variacao:.3f} metros"
    print("\n" + "="*80)
    print(f"{titulo.center(80)}")
    print("="*80)
    print(mensagem.center(80))
    print("="*80 + "\n")


def emitir_alerta(nome_sensor: str, variacao: float):
    for nivel_nome, config in sorted(ALERTAS.items(), key=lambda x: x[1]["limiar"], reverse=True):
        if variacao >= config["limiar"]:
            mostrar_alerta_visual(nome_sensor, variacao, config["nivel"])
            beep(config["repeticoes"])
            msg = f"ALERTA {config[\'nivel\']} em {nome_sensor}: variação de {variacao:.3f}m"
            logging.warning(msg)
            ALERTAS_EMITIDOS.append({"sensor": nome_sensor, "nivel": config["nivel"], "variacao": round(variacao, 4)})
            return


ALERTAS_EMITIDOS = []

# ====================== NÍVEIS DE ALERTA ======================
ALERTAS = {
    "leve":     {"limiar": 0.12, "repeticoes": 1,  "nivel": "LEVE"},
    "moderado": {"limiar": 0.20, "repeticoes": 2,  "nivel": "MODERADO"},
    "forte":    {"limiar": 0.30, "repeticoes": 3,  "nivel": "FORTE"}
}


class SensorMarSimulado:
    def __init__(self, nome: str, localizacao: str, altura_base: float = 1.35):
        self.nome = nome
        self.localizacao = localizacao
        self.altura_base = altura_base
        self.tempo_inicial = time.time()
        self.ruido_anterior = 0.0
        print(f"   - {nome} ({localizacao}) inicializado")

    def medir(self) -> float:
        tempo = time.time() - self.tempo_inicial
        onda = 0.25 * np.sin(2 * np.pi * tempo / 12)
        onda_rapida = 0.08 * np.sin(2 * np.pi * tempo / 2.5)
        deriva = 0.015 * (tempo / 60)

        ruido = random.gauss(0, 0.07)
        self.ruido_anterior = 0.7 * self.ruido_anterior + 0.3 * ruido

        altura = self.altura_base + onda + onda_rapida + deriva + self.ruido_anterior
        return round(max(0.8, altura), 4)

    def encerrar(self):
        print(f"   - {self.nome} encerrado.")


# ====================== FUNÇÃO PRINCIPAL ======================
def realizar_medicoes(
    sensores: list,
    duracao_segundos: int = 180,
    intervalo_segundos: int = 2,
    salvar_csv: bool = True,
    salvar_json: bool = True,
    plotar_tempo_real: bool = False,   # desativado: ambiente headless (sem display interativo)
    janela_media_movel: int = 6
):
    print(f"\nIniciando medições com {len(sensores)} sensor(es)")
    print("Sistema de alertas ativado (Visual + Log; sonoro silenciado no ambiente headless)\n")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = Path(f"medicoes_mar_{timestamp}.csv")
    json_path = Path(f"medicoes_mar_{timestamp}.json")

    dados = defaultdict(list)
    tempos = []
    alturas = defaultdict(list)
    ultimas_alturas = {}

    tempo_inicial = time.time()
    medicao_numero = 0

    try:
        while time.time() < tempo_inicial + duracao_segundos:
            medicao_numero += 1
            tempo_atual = time.time() - tempo_inicial
            timestamp_med = datetime.now()

            for sensor in sensores:
                nome_sensor = getattr(sensor, \'nome\', f\'Sensor_{id(sensor)}\')

                try:
                    altura = sensor.medir()
                    variacao = None

                    if nome_sensor in ultimas_alturas:
                        variacao = abs(altura - ultimas_alturas[nome_sensor])
                        if variacao > ALERTAS["leve"]["limiar"]:
                            emitir_alerta(nome_sensor, variacao)

                    ultimas_alturas[nome_sensor] = altura

                    dados[\'timestamp\'].append(timestamp_med.isoformat())
                    dados[\'sensor\'].append(nome_sensor)
                    dados[\'localizacao\'].append(getattr(sensor, \'localizacao\', \'N/A\'))
                    dados[\'altura_m\'].append(altura)
                    dados[\'tempo_seg\'].append(round(tempo_atual, 2))
                    dados[\'variacao_m\'].append(round(variacao, 4) if variacao is not None else 0.0)

                    alturas[nome_sensor].append(altura)
                    tempos.append(tempo_atual)

                    logging.info(f"{nome_sensor} | {altura:.3f}m")
                    print(f"#{medicao_numero:03d} | {timestamp_med.strftime(\"%H:%M:%S\")} | "
                          f"{nome_sensor:20} | Altura: {altura:.3f} m")

                except Exception as e:
                    logging.error(f"Erro no {nome_sensor}: {e}")

            proximo = tempo_inicial + (medicao_numero * intervalo_segundos)
            if (sleep_time := proximo - time.time()) > 0:
                time.sleep(sleep_time)

    except KeyboardInterrupt:
        print("\n\nMedição interrompida pelo usuário.")

    finally:
        if salvar_csv and dados[\'timestamp\']:
            with open(csv_path, \'w\', newline=\'\', encoding=\'utf-8\') as f:
                writer = csv.DictWriter(f, fieldnames=dados.keys())
                writer.writeheader()
                for i in range(len(dados[\'timestamp\'])):
                    writer.writerow({k: dados[k][i] for k in dados})
            print(f"\nCSV salvo: {csv_path}")

        if salvar_json and dados[\'timestamp\']:
            with open(json_path, \'w\', encoding=\'utf-8\') as f:
                json.dump(dados, f, indent=2, ensure_ascii=False)
            print(f"JSON salvo: {json_path}")

        # Gráfico final (estático, salvo em arquivo em vez de exibido em tela)
        if dados[\'timestamp\']:
            fig, ax = plt.subplots(figsize=(12, 7))
            for nome, vals in alturas.items():
                x = [dados[\'tempo_seg\'][i] for i in range(len(dados[\'sensor\'])) if dados[\'sensor\'][i] == nome]
                ax.plot(x, vals, \'o-\', alpha=0.6, markersize=4, label=f"{nome} (bruto)")
                if len(vals) >= janela_media_movel:
                    media = calcular_media_movel(vals, janela_media_movel)
                    ax.plot(x[-len(media):], media, \'--\', linewidth=2.8,
                            label=f"{nome} (média móvel {janela_media_movel})")
            ax.set_title("Monitoramento - Altura do Mar (múltiplos sensores)")
            ax.set_xlabel("Tempo (segundos)")
            ax.set_ylabel("Altura (metros)")
            ax.grid(True, alpha=0.3)
            ax.legend()
            fig.tight_layout()
            fig.savefig("grafico_monitoramento_mar.png", dpi=200)
            print("Gráfico salvo: grafico_monitoramento_mar.png")

        for sensor in sensores:
            try:
                sensor.encerrar()
            except Exception:
                pass

        with open("alertas_emitidos.json", "w", encoding="utf-8") as f:
            json.dump(ALERTAS_EMITIDOS, f, indent=2, ensure_ascii=False)

        print(f"\nMedição finalizada! Total de alertas emitidos: {len(ALERTAS_EMITIDOS)}")

    return str(csv_path), str(json_path)


# ====================== EXECUÇÃO ======================
if __name__ == "__main__":
    sensores_teste = [
        SensorMarSimulado("Sensor_Norte", "Ponta do Tubarão - SP", 1.35),
        SensorMarSimulado("Sensor_Sul",   "Praia Grande - SP",   1.28),
        SensorMarSimulado("Sensor_Centro", "Santos - SP",         1.42),
    ]

    # Duração reduzida (60 s em vez de 180 s) para viabilizar a execução em lote;
    # a lógica, cadência de amostragem (2 s) e regras de alerta permanecem idênticas ao script original.
    realizar_medicoes(
        sensores=sensores_teste,
        duracao_segundos=60,
        intervalo_segundos=2,
        janela_media_movel=6,
        plotar_tempo_real=False
    )
