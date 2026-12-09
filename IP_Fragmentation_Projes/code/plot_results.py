import math
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SIZE = 4000
IP_PAYLOAD = SIZE + 8   # UDP basligi

df = pd.read_csv("data/results.csv")
df["success"] = df["received"] / df["sent"] * 100

g = df.groupby(["mtu", "loss_pct"])["success"].agg(["mean", "std"]).reset_index()
g.to_csv("data/summary.csv", index=False)

def frag_count(mtu):
    per = ((mtu - 20) // 8) * 8
    return math.ceil(IP_PAYLOAD / per)

plt.figure(figsize=(7, 4.5))
colors = {1500: "tab:blue", 1000: "tab:orange", 576: "tab:green"}
x = [0, 1, 2, 5, 10]
for mtu in [1500, 1000, 576]:
    d = g[g.mtu == mtu].sort_values("loss_pct")
    n = frag_count(mtu)
    plt.errorbar(d.loss_pct, d["mean"], yerr=d["std"], marker="o", capsize=3,
                 color=colors[mtu], label=f"MTU {mtu} olcum (n={n})")
    theory = [(1 - p / 100) ** n * 100 for p in x]
    plt.plot(x, theory, "--", color=colors[mtu], alpha=0.7, label=f"MTU {mtu} teori")

plt.xlabel("Paket kaybi orani (%)")
plt.ylabel("Teslim basarisi (%)")
plt.title("MTU ve paket kaybinin parcalanmis UDP paketlerine etkisi")
plt.grid(alpha=0.3)
plt.legend(fontsize=8)
plt.tight_layout()
plt.savefig("graphs/success_vs_loss.png", dpi=200)
print(g.round(2).to_string(index=False))
print("Grafik: graphs/success_vs_loss.png")
