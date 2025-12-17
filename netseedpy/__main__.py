import argparse
import json
from typing import List, Tuple
import itertools

from .seeds import seeds_from_sbml


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute seed compounds from an SBML network")
    parser.add_argument("--sbml", required=True, help="Path to SBML file")
    parser.add_argument("--format", choices=["tsv", "json", "enumeration"], default="tsv", help="Output format")
    parser.add_argument("--max", type=int, default=0, help="Max solutions for enumeration (0 = no limit)")
    args = parser.parse_args()

    seeds: List[Tuple[str, str, float, int]] = seeds_from_sbml(args.sbml)

    if args.format == "enumeration":
        # Build groups: group id -> sorted list of species ids
        groups: dict[int, list[str]] = {}
        for sid, _name, _w, g in seeds:
            groups.setdefault(g, []).append(sid)
        ordered_groups = [sorted(groups[k]) for k in sorted(groups.keys())]
        count = 0
        for combo in itertools.product(*ordered_groups):
            count += 1
            print(f"Solution_{count} -- " + ", ".join(combo))
            if args.max and count >= args.max:
                break
    elif args.format == "json":
        print(json.dumps([
            {"id": sid, "name": name, "weight": w, "group": g} for sid, name, w, g in seeds
        ], indent=2))
    else:
        # TSV header
        print("id\tname\tweight\tgroup")
        for sid, name, w, g in seeds:
            print(f"{sid}\t{name}\t{w}\t{g}")


if __name__ == "__main__":
    main()
