from __future__ import annotations

"""
Skill-Cell Fusion — Agent Skills as Living Genome
===================================================
A simulation engine that models agent skills as biological genomes within
infrastructure cells. Colony-level fitness drives survival, extinction is
permanent, and cultural DNA exchange produces emergent evolution.

Key concepts:
- Skill = Gene: fitness tracked via EMA on success/failure
- Cell = Organism: genome is its skill set, fitness = mean skill fitness
- Apoptosis: low-fitness cells die, neighbors absorb their genome
- DNA Exchange: living cells swap mutated skill copies (cultural evolution)
- Extinction: lost skill variants don't come back

Usage:
    python3 skill_cell_fusion.py                    # Run all scenarios
    python3 skill_cell_fusion.py --scenario stable  # Run specific scenario
    python3 skill_cell_fusion.py --ticks 100        # Custom duration
    python3 skill_cell_fusion.py --json             # JSON output
    python3 skill_cell_fusion.py --seed 42          # Reproducible

Requires: Python 3.10+ (no external dependencies)
"""

import argparse
import hashlib
import json
import logging
import random
import sys
import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Optional

__version__ = "0.2.0"

logger = logging.getLogger("skill-cell-fusion")

# ─── Skill (Genome Unit) ───────────────────────────────────────────────

SKILL_TEMPLATES: dict[str, dict[str, list[str]]] = {
    "monitor": {
        "actions": ["check_health", "alert_on_threshold", "collect_metrics"],
        "domains": ["infrastructure", "services", "network"],
    },
    "backup": {
        "actions": ["snapshot_data", "verify_integrity", "rotate_backups"],
        "domains": ["storage", "database", "configs"],
    },
    "route": {
        "actions": ["resolve_target", "balance_load", "fallback_route"],
        "domains": ["networking", "api", "mesh"],
    },
    "heal": {
        "actions": ["detect_failure", "restart_service", "notify_agent"],
        "domains": ["containers", "processes", "infrastructure"],
    },
    "index": {
        "actions": ["embed_documents", "search_similar", "update_index"],
        "domains": ["memory", "tools", "knowledge"],
    },
    "secure": {
        "actions": ["scan_vulnerabilities", "enforce_policy", "audit_access"],
        "domains": ["network", "files", "identities"],
    },
}

MUTATION_TYPES = ["extend_action", "drop_action", "change_domain", "simplify", "crossbreed"]

ALL_DOMAINS = [
    "infrastructure", "services", "network", "storage", "database",
    "configs", "api", "mesh", "memory", "tools", "knowledge",
    "containers", "processes", "files", "identities",
]

EXTEND_ACTION_POOL = ["log_event", "cache_result", "retry_on_fail", "parallelize", "validate_input"]


@dataclass
class Skill:
    """A single skill — one gene in the cell's genome.

    Fitness is tracked via exponential moving average (EMA), weighting
    recent performance more heavily than historical data.
    """

    name: str
    actions: list[str]
    domains: list[str]
    generation: int = 0
    fitness: float = 0.5
    success_count: int = 0
    fail_count: int = 0
    parent_id: Optional[str] = None
    _id: str = field(
        default_factory=lambda: hashlib.md5(
            f"{time.time()}{random.random()}".encode()
        ).hexdigest()[:8]
    )

    def record_success(self, speed: float = 1.0, efficiency: float = 1.0) -> None:
        """Record a successful skill execution, updating EMA fitness."""
        self.success_count += 1
        total = self.success_count + self.fail_count
        success_rate = self.success_count / max(total, 1)
        raw = 0.5 * success_rate + 0.25 * speed + 0.25 * efficiency
        self.fitness = 0.7 * self.fitness + 0.3 * raw

    def record_failure(self) -> None:
        """Record a failed skill execution, updating EMA fitness."""
        self.fail_count += 1
        total = self.success_count + self.fail_count
        success_rate = self.success_count / max(total, 1)
        raw = 0.5 * success_rate
        self.fitness = 0.7 * self.fitness + 0.3 * raw

    def mutate(self, mutation_type: Optional[str] = None) -> Skill:
        """Produce a mutated copy of this skill."""
        mt = mutation_type or random.choice(MUTATION_TYPES)
        new_actions = list(self.actions)
        new_domains = list(self.domains)

        if mt == "extend_action":
            for a in EXTEND_ACTION_POOL:
                if a not in new_actions:
                    new_actions.append(a)
                    break
        elif mt == "drop_action":
            if len(new_actions) > 1:
                new_actions.pop(random.randint(0, len(new_actions) - 1))
        elif mt == "change_domain":
            new_domains = [random.choice(ALL_DOMAINS)]
        elif mt == "simplify":
            new_actions = new_actions[: max(2, len(new_actions) // 2)]
        elif mt == "crossbreed":
            if new_actions:
                dup = random.choice(new_actions)
                new_actions.append(f"{dup}_v2")

        return Skill(
            name=f"{self.name}-g{self.generation + 1}",
            actions=new_actions,
            domains=new_domains,
            generation=self.generation + 1,
            parent_id=self._id,
        )

    def to_dna(self) -> dict[str, Any]:
        """Serialize skill to DNA dictionary."""
        return {
            "name": self.name,
            "actions": self.actions,
            "domains": self.domains,
            "generation": self.generation,
            "fitness": round(self.fitness, 3),
            "id": self._id,
        }


# ─── Cell ──────────────────────────────────────────────────────────────


@dataclass
class Organelle:
    """Physical resource of a cell (CPU, memory, network)."""

    name: str
    capacity: float = 1.0
    usage: float = 0.0

    @property
    def load(self) -> float:
        return self.usage / max(self.capacity, 0.01)


class CellState:
    """Cell lifecycle states."""
    ALIVE = "alive"
    DYING = "dying"
    DEAD = "dead"


@dataclass
class Cell:
    """An infrastructure cell whose genome is its skill set.

    Fitness combines mean skill fitness, domain diversity bonus,
    and organelle load penalty.
    """

    cell_id: str
    role: str
    genome: list[Skill]
    organelles: list[Organelle] = field(default_factory=list)
    state: str = CellState.ALIVE
    generation: int = 0
    absorbed_genomes: int = 0
    _fitness_cache: float = 0.0
    _tick: int = 0

    @property
    def fitness(self) -> float:
        """Compute cell fitness from genome + diversity - load."""
        if not self.genome:
            return 0.0
        skill_fitnesses = [s.fitness for s in self.genome]
        mean_fitness = sum(skill_fitnesses) / len(skill_fitnesses)
        unique_domains: set[str] = set()
        for s in self.genome:
            unique_domains.update(s.domains)
        diversity_bonus = min(len(unique_domains) * 0.02, 0.2)
        avg_load = sum(o.load for o in self.organelles) / max(len(self.organelles), 1)
        load_penalty = avg_load * 0.1
        self._fitness_cache = mean_fitness + diversity_bonus - load_penalty
        return self._fitness_cache

    @property
    def genome_summary(self) -> str:
        return "+".join(s.name for s in self.genome)

    def absorb_genome(self, dead_genome: list[Skill], max_skills: int = 6) -> int:
        """Absorb skills from a dead cell. Keep best of each species.

        Returns the number of skills absorbed. Role may mutate if
        absorbed skills shift the cell's dominant domain.
        """
        absorbed = 0
        for dead_skill in dead_genome:
            base = dead_skill.name.split("-g")[0]
            existing = [s for s in self.genome if s.name.split("-g")[0] == base]
            if existing:
                best_existing = max(existing, key=lambda s: s.fitness)
                if dead_skill.fitness > best_existing.fitness:
                    self.genome.remove(best_existing)
                    self.genome.append(dead_skill)
                    absorbed += 1
            else:
                if len(self.genome) < max_skills:
                    self.genome.append(dead_skill)
                    absorbed += 1

        self.absorbed_genomes += absorbed
        if absorbed > 0:
            all_species = set(s.name.split("-g")[0] for s in self.genome)
            role_hints = {
                "monitor": "monitor", "heal": "healer", "backup": "storage",
                "index": "indexer", "route": "gateway", "secure": "security",
            }
            top_species = max(
                all_species,
                key=lambda sp: sum(
                    s.fitness for s in self.genome if s.name.split("-g")[0] == sp
                ),
            )
            if top_species in role_hints:
                new_role = f"{self.role}+{role_hints[top_species]}"
                if new_role != self.role:
                    self.role = new_role
        return absorbed

    def exchange_dna(self, neighbor: Cell) -> tuple[int, int]:
        """Cultural DNA exchange: share mutated best-skill copies."""
        given = 0
        received = 0

        if self.genome and neighbor.genome:
            my_best = max(self.genome, key=lambda s: s.fitness)
            their_best = max(neighbor.genome, key=lambda s: s.fitness)

            variant = their_best.mutate()
            if len(self.genome) < 6:
                self.genome.append(variant)
                received += 1

            variant2 = my_best.mutate()
            if len(neighbor.genome) < 6:
                neighbor.genome.append(variant2)
                given += 1

        return given, received

    def tick(self, task_success_rate: float = 0.7) -> None:
        """Simulate one work cycle. Update skill fitness and check thresholds."""
        self._tick += 1
        for skill in self.genome:
            if random.random() < task_success_rate:
                speed = random.uniform(0.5, 1.0)
                efficiency = random.uniform(0.5, 1.0)
                skill.record_success(speed, efficiency)
            else:
                skill.record_failure()

        for org in self.organelles:
            org.usage = min(
                org.capacity, len(self.genome) * 0.15 + random.uniform(0, 0.2)
            )

        if self.fitness < 0.35 and self.state == CellState.ALIVE:
            self.state = CellState.DYING
        elif self.fitness < 0.30 and self.state == CellState.DYING:
            self.state = CellState.DEAD
        elif self.fitness >= 0.40 and self.state == CellState.DYING:
            self.state = CellState.ALIVE


# ─── Colony ────────────────────────────────────────────────────────────


@dataclass
class ExtinctionRecord:
    """Record of a cell extinction event."""
    cell_id: str
    role: str
    genome_summary: str
    tick: int
    cause: str


class Colony:
    """A colony of skill-carrying cells.

    Manages the simulation loop: work ticks, DNA exchange,
    apoptosis detection, and genome absorption.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self.cells: dict[str, Cell] = {}
        self.extinction_log: list[ExtinctionRecord] = []
        self.dna_pool: list[dict[str, Any]] = []
        self.tick_count = 0
        self.history: list[dict[str, Any]] = []

    @property
    def alive_cells(self) -> list[Cell]:
        return [c for c in self.cells.values() if c.state != CellState.DEAD]

    @property
    def colony_fitness(self) -> float:
        """Colony fitness = mean cell fitness + diversity bonus."""
        alive = self.alive_cells
        if not alive:
            return 0.0
        mean_fitness = sum(c.fitness for c in alive) / len(alive)
        unique_skills: set[str] = set()
        for c in alive:
            for s in c.genome:
                unique_skills.add(s.name.split("-g")[0])
        diversity = min(len(unique_skills) * 0.03, 0.3)
        return mean_fitness + diversity

    def add_cell(self, cell: Cell) -> None:
        self.cells[cell.cell_id] = cell

    def spawn_cell(self, role: str, skill_names: list[str]) -> Cell:
        """Create a new cell with specified skills from templates."""
        genome: list[Skill] = []
        for sn in skill_names:
            if sn in SKILL_TEMPLATES:
                template = SKILL_TEMPLATES[sn]
                genome.append(
                    Skill(
                        name=sn,
                        actions=list(template["actions"]),
                        domains=list(template["domains"]),
                    )
                )
        cell = Cell(
            cell_id=f"{role}-{hashlib.md5(f'{role}{time.time()}{random.random()}'.encode()).hexdigest()[:6]}",
            role=role,
            genome=genome,
            organelles=[
                Organelle("cpu", capacity=random.uniform(0.8, 1.5)),
                Organelle("memory", capacity=random.uniform(0.5, 1.0)),
                Organelle("network", capacity=random.uniform(0.8, 2.0)),
            ],
        )
        self.add_cell(cell)
        return cell

    def run_tick(self, task_success_rate: float = 0.7) -> None:
        """Run one simulation tick."""
        self.tick_count += 1

        for cell in self.alive_cells:
            cell.tick(task_success_rate)

        alive = self.alive_cells
        if len(alive) >= 2:
            for _ in range(random.randint(1, max(1, len(alive) // 2))):
                a, b = random.sample(alive, 2)
                a.exchange_dna(b)

        newly_dead = [
            cell for cell in list(self.cells.values())
            if cell.state == CellState.DEAD and cell.cell_id in self.cells
        ]

        for dead_cell in newly_dead:
            if not self.alive_cells:
                continue
            absorber = max(self.alive_cells, key=lambda c: c.fitness)
            absorbed = absorber.absorb_genome(dead_cell.genome)
            self.extinction_log.append(
                ExtinctionRecord(
                    cell_id=dead_cell.cell_id,
                    role=dead_cell.role,
                    genome_summary=dead_cell.genome_summary,
                    tick=self.tick_count,
                    cause=f"fitness={dead_cell.fitness:.3f}, absorbed_by={absorber.cell_id} ({absorbed} skills)",
                )
            )
            del self.cells[dead_cell.cell_id]

        if self.tick_count % 5 == 0:
            self.history.append(self._snapshot())

    def _snapshot(self) -> dict[str, Any]:
        alive = self.alive_cells
        all_skills: list[Skill] = []
        for c in alive:
            all_skills.extend(c.genome)
        unique_species = set(s.name.split("-g")[0] for s in all_skills)

        return {
            "tick": self.tick_count,
            "alive_cells": len(alive),
            "colony_fitness": round(self.colony_fitness, 3),
            "total_skills": len(all_skills),
            "unique_skill_species": len(unique_species),
            "species": sorted(unique_species),
            "extinctions": len(self.extinction_log),
            "top_cell": max(alive, key=lambda c: c.fitness).cell_id if alive else "none",
            "top_fitness": round(max((c.fitness for c in alive), default=0), 3),
        }

    def print_status(self) -> None:
        """Print current colony status to stdout."""
        alive = self.alive_cells
        print(f"\n{'=' * 60}")
        print(
            f"Colony '{self.name}' — Tick {self.tick_count}"
        )
        print(
            f"Alive: {len(alive)} | Colony fitness: {self.colony_fitness:.3f}"
            f" | Extinctions: {len(self.extinction_log)}"
        )
        print(f"{'─' * 60}")

        for cell in sorted(alive, key=lambda c: c.fitness, reverse=True):
            skills_str = ", ".join(
                f"{s.name}({s.fitness:.2f})"
                for s in sorted(cell.genome, key=lambda s: s.fitness, reverse=True)
            )
            print(
                f"  [{cell.state:5s}] {cell.cell_id:20s}"
                f" fit={cell.fitness:.3f} gen={cell.generation}"
                f" absorbed={cell.absorbed_genomes}"
            )
            print(f"          Skills: {skills_str}")

        if self.extinction_log:
            print(f"\n  Extinctions ({len(self.extinction_log)}):")
            for ext in self.extinction_log[-3:]:
                print(f"    ⚰️  tick={ext.tick} {ext.cell_id} ({ext.role}) — {ext.cause}")

    def to_dict(self) -> dict[str, Any]:
        """Serialize colony state to dictionary (for JSON output)."""
        alive = self.alive_cells
        all_skills: list[Skill] = []
        for c in alive:
            all_skills.extend(c.genome)
        species = set(s.name.split("-g")[0] for s in all_skills)
        max_gen = max((s.generation for s in all_skills), default=0)

        return {
            "name": self.name,
            "tick_count": self.tick_count,
            "alive_cells": len(alive),
            "colony_fitness": round(self.colony_fitness, 3),
            "extinctions": len(self.extinction_log),
            "total_skills": len(all_skills),
            "unique_species": len(species),
            "max_generation": max_gen,
            "total_absorbed": sum(c.absorbed_genomes for c in alive),
            "cells": [
                {
                    "id": c.cell_id,
                    "role": c.role,
                    "state": c.state,
                    "fitness": round(c.fitness, 3),
                    "skills": [s.to_dna() for s in c.genome],
                }
                for c in sorted(alive, key=lambda c: c.fitness, reverse=True)
            ],
            "extinction_log": [
                {
                    "cell_id": e.cell_id,
                    "role": e.role,
                    "tick": e.tick,
                    "cause": e.cause,
                }
                for e in self.extinction_log
            ],
            "history": self.history,
        }


# ─── Simulation Scenarios ──────────────────────────────────────────────


def scenario_stable_colony(ticks: int = 50) -> Colony:
    """5 cells, normal conditions — watch natural evolution."""
    logger.info("Running scenario: stable colony (%d ticks)", ticks)
    colony = Colony("stable-homelab")
    colony.spawn_cell("compute", ["monitor", "heal"])
    colony.spawn_cell("storage", ["backup", "index"])
    colony.spawn_cell("gateway", ["route", "secure"])
    colony.spawn_cell("monitor", ["monitor", "index"])
    colony.spawn_cell("security", ["secure", "heal"])

    for tick in range(ticks):
        colony.run_tick(task_success_rate=0.7)
        if tick % 10 == 9:
            colony.print_status()
    return colony


def scenario_skill_degradation(ticks: int = 50) -> Colony:
    """Cells with pre-degraded skills — watch extinction and absorption."""
    logger.info("Running scenario: skill degradation (%d ticks)", ticks)
    colony = Colony("degrading-homelab")
    colony.spawn_cell("compute", ["monitor", "heal"])
    colony.spawn_cell("storage", ["backup", "index"])
    colony.spawn_cell("gateway", ["route", "secure"])

    weak_cell = colony.spawn_cell("legacy", ["monitor", "backup"])
    for skill in weak_cell.genome:
        skill.fitness = 0.1
        skill.fail_count = 20
        skill.success_count = 1

    weak_cell2 = colony.spawn_cell("unstable", ["route"])
    for skill in weak_cell2.genome:
        skill.fitness = 0.15
        skill.fail_count = 15
        skill.success_count = 2

    for tick in range(ticks):
        colony.run_tick(task_success_rate=0.45)
        if tick % 8 == 7:
            colony.print_status()
    return colony


def scenario_cultural_evolution(ticks: int = 60) -> Colony:
    """DNA exchange between cells — watch skill migration and generation growth."""
    logger.info("Running scenario: cultural evolution (%d ticks)", ticks)
    colony = Colony("cultural-homelab")
    colony.spawn_cell("alpha", ["monitor", "heal"])
    colony.spawn_cell("beta", ["backup", "route"])
    colony.spawn_cell("gamma", ["secure", "index"])

    for tick in range(ticks):
        colony.run_tick(task_success_rate=0.75)
        if tick % 12 == 11:
            colony.print_status()

    # Final DNA audit
    print(f"\n{'=' * 60}")
    print("DNA AUDIT — Final Skill Distribution:")
    skill_owners: dict[str, list[tuple[str, float, int]]] = defaultdict(list)
    for cell in colony.alive_cells:
        for skill in cell.genome:
            base_name = skill.name.split("-g")[0]
            skill_owners[base_name].append(
                (cell.cell_id, skill.fitness, skill.generation)
            )

    for species, owners in sorted(skill_owners.items()):
        print(f"  🧬 {species}: {len(owners)} variants")
        for owner_id, fitness, gen in sorted(owners, key=lambda x: x[1], reverse=True):
            print(f"      → {owner_id}: fitness={fitness:.3f}, gen={gen}")
    return colony


def scenario_mass_extinction_recovery(ticks_phase: int = 15) -> Colony:
    """Normal → mass extinction → recovery. Tests colony resilience."""
    logger.info("Running scenario: mass extinction + recovery")
    colony = Colony("disaster-homelab")
    colony.spawn_cell("compute-1", ["monitor", "heal"])
    colony.spawn_cell("compute-2", ["monitor", "index"])
    colony.spawn_cell("storage-1", ["backup", "index"])
    colony.spawn_cell("storage-2", ["backup", "secure"])
    colony.spawn_cell("gateway", ["route", "secure"])

    print("\n--- Phase 1: Normal operation ---")
    for _ in range(ticks_phase):
        colony.run_tick(task_success_rate=0.8)
    colony.print_status()

    print("\n--- Phase 2: MASS EXTINCTION EVENT ---")
    for tick in range(ticks_phase):
        colony.run_tick(task_success_rate=0.1)
        if tick % 5 == 4:
            colony.print_status()

    print("\n--- Phase 3: Recovery ---")
    recovery_ticks = ticks_phase + 5
    for tick in range(recovery_ticks):
        colony.run_tick(task_success_rate=0.75)
        if tick % 10 == 9:
            colony.print_status()
    return colony


SCENARIOS = {
    "stable": scenario_stable_colony,
    "degradation": scenario_skill_degradation,
    "cultural": scenario_cultural_evolution,
    "mass_extinction": scenario_mass_extinction_recovery,
}


# ─── Summary & Reporting ───────────────────────────────────────────────


def print_summary(results: dict[str, Colony]) -> None:
    """Print cross-scenario results summary."""
    print(f"\n{'=' * 60}")
    print("📊 SKILL-CELL FUSION — RESULTS SUMMARY")
    print("=" * 60)

    for name, colony in results.items():
        alive = colony.alive_cells
        all_skills: list[Skill] = []
        for c in alive:
            all_skills.extend(c.genome)
        species = set(s.name.split("-g")[0] for s in all_skills)
        max_gen = max((s.generation for s in all_skills), default=0)

        print(f"\n  {name}:")
        print(f"    Alive: {len(alive)} cells, Extinctions: {len(colony.extinction_log)}")
        print(f"    Colony fitness: {colony.colony_fitness:.3f}")
        print(f"    Skills: {len(all_skills)} total, {len(species)} species, max gen={max_gen}")
        print(f"    Total absorbed genomes: {sum(c.absorbed_genomes for c in alive)}")

        if colony.extinction_log:
            print("    Extinction timeline:")
            for ext in colony.extinction_log:
                print(f"      tick={ext.tick}: {ext.role} ({ext.cell_id}) → {ext.cause[:60]}")

    print(f"\n{'=' * 60}")
    print("KEY FINDINGS:")
    print("=" * 60)

    cultural = results.get("cultural")
    if cultural:
        cultural_skills: list[Skill] = []
        for c in cultural.alive_cells:
            cultural_skills.extend(c.genome)
        cultural_max_gen = max((s.generation for s in cultural_skills), default=0)
        cultural_species = set(s.name.split("-g")[0] for s in cultural_skills)
        print(f"1. Cultural DNA exchange produced generation {cultural_max_gen} skills")
        print(f"   Species spread: {len(cultural_species)} unique across {len(cultural.alive_cells)} cells")

    mass = results.get("mass_extinction")
    if mass:
        print(f"2. Mass extinction: {len(mass.extinction_log)} cells died")
        print(
            f"   Recovery: {len(mass.alive_cells)} cells survived"
            f" with {sum(c.absorbed_genomes for c in mass.alive_cells)} absorbed genomes"
        )

    degrad = results.get("degradation")
    if degrad:
        print(f"3. Skill degradation: {len(degrad.extinction_log)} cells went extinct")
        if degrad.extinction_log:
            print(f"   First extinction at tick {degrad.extinction_log[0].tick}")

    print("\n4. Skill Diversity Analysis:")
    for name, colony in results.items():
        alive = colony.alive_cells
        skill_per_cell = [len(c.genome) for c in alive]
        avg_skills = sum(skill_per_cell) / max(len(skill_per_cell), 1)
        print(
            f"   {name}: avg {avg_skills:.1f} skills/cell"
            f" (range {min(skill_per_cell, default=0)}-{max(skill_per_cell, default=0)})"
        )


# ─── CLI ───────────────────────────────────────────────────────────────


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Skill-Cell Fusion — Agent Skills as Living Genome Simulation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Scenarios:
  stable           5 cells, normal conditions, watch natural evolution
  degradation      Pre-degraded cells, watch extinction and absorption
  cultural         DNA exchange between cells, watch skill migration
  mass_extinction  Normal → mass extinction → recovery cycle

Examples:
  python3 skill_cell_fusion.py                        # All scenarios
  python3 skill_cell_fusion.py --scenario stable      # One scenario
  python3 skill_cell_fusion.py --ticks 100 --seed 42  # Custom config
  python3 skill_cell_fusion.py --json > results.json  # JSON output
""",
    )
    parser.add_argument(
        "--scenario",
        choices=list(SCENARIOS.keys()),
        help="Run a specific scenario (default: all)",
    )
    parser.add_argument(
        "--ticks",
        type=int,
        default=50,
        help="Number of ticks per scenario (default: 50)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducibility",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="Output results as JSON",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress status prints (still shows summary)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    if args.quiet:
        logging.basicConfig(level=logging.WARNING)
    else:
        logging.basicConfig(level=logging.INFO, format="%(message)s")

    if not args.json_output:
        print(f"🧪 Skill-Cell Fusion v{__version__}")
        print("   Skills as genome + Colony fitness + Extinction + Absorption\n")

    results: dict[str, Colony] = {}

    if args.scenario:
        fn = SCENARIOS[args.scenario]
        if args.scenario == "mass_extinction":
            results[args.scenario] = fn(ticks_phase=args.ticks // 3)
        else:
            results[args.scenario] = fn(ticks=args.ticks)
    else:
        results["stable"] = scenario_stable_colony(ticks=args.ticks)
        results["degradation"] = scenario_skill_degradation(ticks=args.ticks)
        results["cultural"] = scenario_cultural_evolution(ticks=args.ticks)
        results["mass_extinction"] = scenario_mass_extinction_recovery(
            ticks_phase=args.ticks // 3
        )

    if args.json_output:
        output = {
            "version": __version__,
            "seed": args.seed,
            "scenarios": {name: colony.to_dict() for name, colony in results.items()},
        }
        print(json.dumps(output, indent=2))
    else:
        print_summary(results)
        print("\n✅ Simulation complete.")


if __name__ == "__main__":
    main()
