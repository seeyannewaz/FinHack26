from pathlib import Path
import subprocess, sys

MODEL_DIR = Path(__file__).resolve().parent
SCRIPTS = ['prepare_model_dataset.py','split_time_series.py','train_baseline_model.py','train_enhanced_model.py','run_ablation_models.py','build_prediction_outputs.py','build_all_event_predictions.py','compute_feature_importance.py','select_example_events.py','build_model_comparison.py','make_evaluation_charts.py','write_evaluation_summary.py']

def main() -> None:
    for name in SCRIPTS:
        path = MODEL_DIR / name
        if not path.exists():
            raise FileNotFoundError(f'Missing pipeline script: {path}')
        print(f"\n=== Running {name} ===")
        res = subprocess.run([sys.executable, str(path)], cwd=str(MODEL_DIR))
        if res.returncode != 0:
            raise SystemExit(res.returncode)

if __name__ == '__main__':
    main()
