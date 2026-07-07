import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def run(script: str) -> None:
    print(f"\n=== Ejecutando {script} ===", flush=True)
    subprocess.run([sys.executable, str(ROOT / script)], check=True)


def main() -> None:
    run("01_profile.py")
    run("02_build_dataset.py")
    run("03_train_score.py")
    print("\nPipeline finalizado.")


if __name__ == "__main__":
    main()
