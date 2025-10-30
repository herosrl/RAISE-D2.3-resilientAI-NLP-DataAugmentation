import os
import shutil
import pandas as pd

# --- Datasets paths ---
DATASET_PATHS = [
    "RAISE_Split",
    "Mozilla_Split",
    "EasyCall_Split"
]

# --- Output folder ---
OUTPUT_PATH = "C:\\Users\\Domenico\\Downloads\\Dataset_ASR\\RAISE_ASR_Dataset"
TRAIN_PATH = os.path.join(OUTPUT_PATH, "train")
TEST_PATH = os.path.join(OUTPUT_PATH, "test")

os.makedirs(TRAIN_PATH, exist_ok=True)
os.makedirs(TEST_PATH, exist_ok=True)


# --- Join datasets ---
def merge_split(split: str, output_dir: str):
    all_metadata = []

    for dataset in DATASET_PATHS:
        split_dir = os.path.join(dataset, split)
        if not os.path.exists(split_dir):
            print(f"Warning: {split_dir} not found, skipping.")
            continue

        metadata_file = os.path.join(split_dir, "metadata.csv")
        if not os.path.exists(metadata_file):
            print(f"Warning: metadata.csv missing in {split_dir}, skipping.")
            continue

        df = pd.read_csv(metadata_file)

        for _, row in df.iterrows():
            src_file = os.path.join(split_dir, row["filename"])
            if not os.path.exists(src_file):
                print(f"Missing file: {src_file}, skipping.")
                continue

            # handle duplicates: if the file already exists, add a progressive suffix
            base_name, ext = os.path.splitext(row["filename"])
            dest_file = os.path.join(output_dir, row["filename"])
            counter = 1
            while os.path.exists(dest_file):
                new_name = f"{base_name}_{counter}{ext}"
                dest_file = os.path.join(output_dir, new_name)
                counter += 1

            # copy the file
            shutil.copy(src_file, dest_file)

            # update filename if it was changed
            new_filename = os.path.basename(dest_file)
            new_row = row.copy()
            new_row["filename"] = new_filename

            all_metadata.append(new_row)

    # save the merged metadata
    if all_metadata:
        merged_df = pd.DataFrame(all_metadata)
        merged_df.to_csv(os.path.join(output_dir, "metadata.csv"), index=False, encoding="utf-8-sig")
        print(f"Created merged metadata in {output_dir}, {len(merged_df)} rows")


def main():
    # --- Merge train and test ---
    merge_split("train", TRAIN_PATH)
    merge_split("test", TEST_PATH)

    print("Merge complete!")


if __name__ == "__main__":
    main()
