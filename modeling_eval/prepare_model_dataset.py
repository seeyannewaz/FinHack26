from modeling_common import load_modeling_data, save_prepared_dataset, PREPARED_DATASET_FILE, FEATURE_REGISTRY_FILE

def main() -> None:
    df = load_modeling_data()
    save_prepared_dataset(df)
    print(f"Saved -> {PREPARED_DATASET_FILE} ({len(df)} rows)")
    print(f"Saved -> {FEATURE_REGISTRY_FILE}")

if __name__ == '__main__':
    main()
