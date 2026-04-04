from modeling_common import load_prepared_dataset, chronological_split, save_split, TRAIN_EVENTS_FILE, TEST_EVENTS_FILE, SPLIT_SUMMARY_FILE

def main() -> None:
    df = load_prepared_dataset()
    train_df, test_df, summary = chronological_split(df)
    save_split(train_df, test_df, summary)
    print(f"Saved -> {TRAIN_EVENTS_FILE} ({len(train_df)} rows)")
    print(f"Saved -> {TEST_EVENTS_FILE} ({len(test_df)} rows)")
    print(f"Saved -> {SPLIT_SUMMARY_FILE}")
    print(summary.to_string(index=False))

if __name__ == '__main__':
    main()
