import pandas as pd
import matplotlib.pyplot as plt

print("Generating Circuit Demographics Plot...")

df = pd.read_csv('trial_result_annotations.csv', dtype=str)

class_col = next((c for c in df.columns if 'superclass' in c.lower() or 'class' in c.lower()), None)
nt_col = next((c for c in df.columns if 'nt_type' in c.lower() or 'neurotrans' in c.lower()), None)

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

if class_col:
    counts = df[class_col].value_counts(dropna=True).head(5)
    axes[0].pie(counts, labels=counts.index, autopct='%1.1f%%', 
                startangle=140, colors=plt.cm.Set3.colors, wedgeprops={'edgecolor': 'white'})
    axes[0].set_title("Constituent Cell Classes", fontsize=16, fontweight='bold', pad=15)
else:
    axes[0].text(0.5, 0.5, "Class column not found", ha='center')

if nt_col:
    counts = df[nt_col].value_counts(dropna=True).head(5)
    axes[1].pie(counts, labels=counts.index, autopct='%1.1f%%', 
                startangle=140, colors=plt.cm.Pastel1.colors, wedgeprops={'edgecolor': 'white'})
    axes[1].set_title("Neurotransmitter Profile", fontsize=16, fontweight='bold', pad=15)
else:
    axes[1].text(0.5, 0.5, "Neurotransmitter column not found", ha='center')

plt.suptitle("Functional Profiling of the Visual-Motor Circuit", fontsize=20, y=1.05)

plt.tight_layout()
plt.savefig("circuit_demographics.png", dpi=300, bbox_inches='tight')
print("Saved circuit_demographics.png")