from __future__ import annotations

from pathlib import Path

from src.orchestrator import Orchestrator


def main() -> None:
    root = Path(__file__).resolve().parent
    outputs = Orchestrator(root).run()
    print("Experiment finished.")
    for name, path in outputs.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()

