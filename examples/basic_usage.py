"""Basic usage example for skill-cell-fusion."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from skill_cell_fusion import Colony


def main() -> None:
    colony = Colony("demo-lab")
    colony.spawn_cell("compute", ["monitor", "heal"])
    colony.spawn_cell("storage", ["backup", "index"])
    for _ in range(15):
        colony.run_tick(task_success_rate=0.72)
    snapshot = colony.to_dict()
    print(
        f"ticks={snapshot['tick_count']} alive={snapshot['alive_cells']} fitness={snapshot['colony_fitness']}"
    )


if __name__ == "__main__":
    main()
