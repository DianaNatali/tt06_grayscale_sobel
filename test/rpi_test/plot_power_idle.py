import pandas as pd
import matplotlib.pyplot as plt

# ---- Load CSV ----
df = pd.read_csv(
    "power_idle_measurements.csv",
    names=["VDD_V", "Current_A", "Power_W"],
    skiprows=1
)

# ---- Convert columns to numeric ----
for col in ["VDD_V", "Current_A", "Power_W"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# ---- Remove negative artifacts ----
df["Current_A"] = df["Current_A"].clip(lower=0)
df["Power_W"] = df["Power_W"].clip(lower=0)

# ---- Convert to microwatts ----
df["Power_uW"] = df["Power_W"] * 1e6

print(df)

# ---- Plot ----
plt.figure(figsize=(8,5))
plt.plot(df["VDD_V"], df["Power_uW"], marker="o", linewidth=2)

plt.xlabel("VDD (V)")
plt.ylabel("Power (µW)")
plt.title("ASIC Power vs VDD")
plt.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("plot_idle_ASIC_Power_vs_VDD_5s.png", dpi=300)
plt.show()
