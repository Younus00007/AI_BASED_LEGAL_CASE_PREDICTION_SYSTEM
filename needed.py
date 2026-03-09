import pandas as pd

df = pd.read_csv("judgments.csv")

# normalize column names
df.columns = df.columns.str.lower()

# keep only final judgments
df = df[df["judgement_type"] == "J"]

# randomly sample 1000 cases
df_sample = df.sample(n=1000, random_state=42)

# save sampled dataset
df_sample.to_csv("filtered_judgments.csv", index=False)

print("Sampled dataset shape:", df_sample.shape)
