import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_script(script_name: str):
    """Run another Python script and stop if it fails."""

    script_path = PROJECT_ROOT / "src" / script_name

    print()
    print("=" * 50)
    print(f"RUNNING: {script_name}")
    print("=" * 50)

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=PROJECT_ROOT,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"{script_name} failed with exit code {result.returncode}"
        )


def main():
    print("============================================")
    print("FPL FULL SNAPSHOT")
    print("============================================")

    # Step 1: Snapshot bootstrap data
    run_script("fpl_snapshot.py")

    # Step 2: Load player gameweek history
    run_script("load_player_history.py")

    print()
    print("============================================")
    print("FULL SNAPSHOT COMPLETE")
    print("============================================")


if __name__ == "__main__":
    main()