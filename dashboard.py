import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("train.csv")
df = df.drop_duplicates()
df["Order Date"] = pd.to_datetime(df["Order Date"], dayfirst=True)

fig, ax = plt.subplots(3, 1, figsize=(12, 9), layout="constrained")

df.groupby(df["Order Date"].dt.to_period("M"))["Sales"].sum().plot(ax=ax[0], title="Month-wise Sales", xlabel="")
df.groupby("Category")["Sales"].sum().plot.bar(ax=ax[1], title="Category-wise Sales", rot=0, xlabel="")

top = df.groupby("Product Name")["Sales"].sum().nlargest(10).sort_values()
top.index = top.index.str[:30]
top.plot.barh(ax=ax[2], title="Top 10 Products", ylabel="")

plt.savefig("dashboard.png", dpi=150)
plt.show()