from datasets import load_dataset

print("Loading GAIA Level 1 validation dataset...")

dataset = load_dataset(
    "gaia-benchmark/GAIA",
    "2023_level1",
    split="validation"
)

print("\nDataset loaded!")
print(dataset)
print("\nColumns:")
print(dataset.column_names)