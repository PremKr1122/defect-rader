import pandas as pd

reader = pd.read_json("data/Appliances.jsonl", lines=True, chunksize=100_000)

"""for chunk in reader:
    print(chunk.shape)
    break"""

df = pd.concat(chunk.sample(frac=0.02, random_state=42) for chunk in reader)

df = df.drop(columns=["user_id"])

df.to_json("data/sample.jsonl", orient="records", lines=True, date_format="iso")

print("Saved", len(df), "reviews")