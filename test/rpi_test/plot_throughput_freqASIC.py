import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter

LABEL_SIZE = 20
TICK_SIZE = 18

with open("throughput_measurements.csv", "r") as f:
    lines = f.readlines()

filtered_lines = [line for line in lines if not line.startswith("ASIC_Frequency_MHz")]

with open("cleaned_throughput.csv", "w") as f:
    f.writelines(filtered_lines)

df = pd.read_csv(
    "cleaned_throughput.csv",
    names=["ASIC_Frequency_MHz", "Process", "SPI_Frequency_Hz", "Throughput_PixelsPerSec", "Difference_Score"]
)

df = df.apply(pd.to_numeric, errors="coerce").dropna()
df["SPI_Frequency_MHz"] = df["SPI_Frequency_Hz"] / 1e6
df["Throughput_kpx"] = df["Throughput_PixelsPerSec"] / 1e3

process_option = df["Process"].unique()
sns.set(style="whitegrid")

# Formatter para ticks enteros
def fmt_int(x, pos):
    return f"{int(x)}"

for option in process_option:
    subset = df[df["Process"] == option]
    
    process_names = {0: "Sobel + Gray", 1: "Sobel", 2: "Gray", 3: "Bypass"}
    process_label = process_names.get(option, f"Process {option}")
    
    fig, ax1 = plt.subplots(figsize=(8, 5))
    ax2 = ax1.twinx()

    best_throughput = []
    best_spi_freq = []

    for f_asic in subset["ASIC_Frequency_MHz"].unique():
        data_filter = subset[subset["ASIC_Frequency_MHz"] == f_asic].sort_values("SPI_Frequency_MHz")
        valid_data = data_filter[data_filter["Difference_Score"] == 0]
        
        if not valid_data.empty:
            best_throughput.append((f_asic, valid_data.iloc[-1]["Throughput_kpx"]))
            best_spi_freq.append((f_asic, valid_data.iloc[-1]["SPI_Frequency_MHz"]))

    best_throughput.sort(key=lambda x: x[0])
    best_spi_freq.sort(key=lambda x: x[0])

    asic_freqs, throughput_values = zip(*best_throughput)
    _, spi_freq_values = zip(*best_spi_freq)

    # -------- Curva de Throughput --------
    ax1.step(asic_freqs, throughput_values, where="post", color="blue", linewidth=2)
    ax1.scatter(asic_freqs, throughput_values, color="blue", zorder=3)
    ax1.fill_between(asic_freqs, throughput_values, color="blue", alpha=0.2, step="post")
    
    # Labels con decimales para throughput
    for x, y in zip(asic_freqs, throughput_values):
        ax1.text(x, y, f"{y:.2f}", fontsize=15, ha="right", va="bottom", color="blue")

    # -------- Curva de SPI --------
    ax2.plot(asic_freqs, spi_freq_values, linestyle="dashed", color="red", marker="o")

    # Labels con decimales para SPI (un poco a la izquierda para que quepan)
    # Labels SPI en esquina inferior derecha del punto
    for idx, (x, y) in enumerate(zip(asic_freqs[:-1], spi_freq_values[:-1])):
        if idx == 0:
            ax2.text(
                x + 0.8,      # un poco a la derecha del punto
                y + 0.2,      # un poco abajo del punto
                f"{y:.2f}",
                fontsize=15,
                ha="left",    # derecha del punto → el texto empieza a la izquierda del punto
                va="top",     # abajo del punto
                color="red"
            )
        else:
            ax2.text(
                x - 0.9,      # un poco a la derecha del punto
                y - 0.4,      # un poco abajo del punto
                f"{y:.2f}",
                fontsize=15,
                ha="left",    # derecha del punto → el texto empieza a la izquierda del punto
                va="top",     # abajo del punto
                color="red"
            )


    # Ejes y etiquetas
    ax1.set_xlabel("ASIC Frequency (MHz)", fontsize=LABEL_SIZE)
    ax1.set_ylabel("Throughput (kpx/s)", fontsize=LABEL_SIZE, color="blue")
    ax2.set_ylabel("SPI Frequency (MHz)", fontsize=LABEL_SIZE, color="red")

    ax1.tick_params(axis="both", labelsize=TICK_SIZE)
    ax2.tick_params(axis="both", labelsize=TICK_SIZE)

    # --- Ocultar 20 y 30 MHz en el eje X ---
    xticks_filtered = [x for x in asic_freqs if x not in [20, 30]]
    ax1.set_xticks(xticks_filtered)

    # Ticks formateados como enteros
    ax1.xaxis.set_major_formatter(FuncFormatter(fmt_int))
    ax1.yaxis.set_major_formatter(FuncFormatter(fmt_int))
    ax2.yaxis.set_major_formatter(FuncFormatter(fmt_int))

    ax1.set_xlim(7, 105)

    ax1.tick_params(axis="y", labelcolor="blue")
    ax2.tick_params(axis="y", labelcolor="red")

    # Ajustes de márgenes: más espacio a la derecha para que no se corte nada
    plt.subplots_adjust(bottom=0.18, right=0.9)

    plt.grid(True, linestyle="--", linewidth=0.5)
    plt.savefig(f'plot_max_throughput_process_{process_label}_px.png', dpi=300)
    plt.show()
