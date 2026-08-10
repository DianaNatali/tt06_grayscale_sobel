import csv
import matplotlib.pyplot as plt

csv_file = "power_measurements.csv"

data = {}

with open(csv_file, newline='') as file:
    reader = csv.DictReader(file)
    for row in reader:
        process = int(row["Process"])
        freq = float(row["ASIC_Frequency_MHz"])
        power = float(row["Power_W"]) * 1000.0  # mW
        voltage = float(row["Voltage_V"])

        if process not in data:
            data[process] = {
                "10 MHz": {"power": [], "voltage": []},
                "50 MHz": {"power": [], "voltage": []},
                "100 MHz": {"power": [], "voltage": []}
            }

        if freq == 10:
            data[process]["10 MHz"]["power"].append(power)
            data[process]["10 MHz"]["voltage"].append(voltage)
        elif freq == 50:
            data[process]["50 MHz"]["power"].append(power)
            data[process]["50 MHz"]["voltage"].append(voltage)
        elif freq == 100:
            data[process]["100 MHz"]["power"].append(power)
            data[process]["100 MHz"]["voltage"].append(voltage)

# === Graficar una figura por cada Process ===
for process, freqs in data.items():
    plt.figure()

    for label, d in freqs.items():
        if len(d["voltage"]) > 0:
            plt.plot(d["voltage"], d["power"], marker='o', linestyle='-', label=label)

    if process == 0:
        name = "gray_sobel"
    elif process == 2:
        name = "gray"
    elif process == 3:
        name = "bypass"
    else:
        name = f"process_{process}"


    plt.xlabel("VDD (V)")
    plt.ylabel("Power (mW)")
    plt.title(f"Voltage vs Power - Process {name}")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    
    filename = f"plot_voltage_vs_power_{name}.png"
    plt.savefig(filename, dpi=300)
    plt.show()

    print(f"✅ Gráfico guardado como {filename}")
