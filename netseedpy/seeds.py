from typing import Dict, Iterable, List, Tuple
import networkx as nx

SpeciesId = str
Seed = Tuple[SpeciesId, float]


def compute_seeds(G: nx.DiGraph) -> Dict[SpeciesId, Tuple[float, int]]:
    """
    Compute seed compounds from the directed compound graph G.

    - Compute SCCs (strongly connected components)
    - Build condensation DAG
    - Identify SCCs with in-degree 0 (no incoming edges)
    - Each species within such SCCs is a seed with weight 1/n where n is the SCC size

    Returns: dict mapping species_id -> (weight, group_id)
    """
    # Condensation graph where each node is an SCC, with attribute 'members'
    # NetworkX >=3 provides node attribute 'members' for each SCC node.
    C = nx.condensation(G)

    # Collect zero in-degree SCCs and sort by member ids for deterministic grouping labels
    zero_indegree_sccs: List[List[SpeciesId]] = []
    for comp_node, indeg in C.in_degree():
        if indeg == 0:
            members = sorted(C.nodes[comp_node].get("members", set()))
            if members:
                zero_indegree_sccs.append(members)

    zero_indegree_sccs.sort()

    seeds: Dict[SpeciesId, Tuple[float, int]] = {}
    for group_idx, members in enumerate(zero_indegree_sccs, start=1):
        weight = 1.0 / len(members)
        for sid in members:
            seeds[sid] = (weight, group_idx)
    return seeds


def seed_groups_from_graph(G: nx.DiGraph) -> List[List[SpeciesId]]:
    """Return list of zero in-degree SCCs as lists of species ids (sorted)."""
    C = nx.condensation(G)
    groups: List[List[SpeciesId]] = []
    for comp_node, indeg in C.in_degree():
        if indeg == 0:
            members = sorted(C.nodes[comp_node].get("members", set()))
            if members:
                groups.append(members)
    groups.sort()
    return groups


def seed_groups_from_sbml(path: str) -> List[List[SpeciesId]]:
    from .sbml_parser import parse_sbml
    from .graph import build_compound_graph

    species_map, edges = parse_sbml(path)
    G = build_compound_graph(species_map, edges)
    return seed_groups_from_graph(G)


def seeds_from_sbml(path: str) -> List[Tuple[SpeciesId, str, float, int]]:
    """Convenience function: parse SBML, build graph, compute seeds, return list of (id, name, weight, group)."""
    from .sbml_parser import parse_sbml
    from .graph import build_compound_graph

    species_map, edges = parse_sbml(path)
    G = build_compound_graph(species_map, edges)
    seed_weights = compute_seeds(G)

    result: List[Tuple[SpeciesId, str, float, int]] = []
    for sid, (w, grp) in seed_weights.items():
        result.append((sid, species_map.get(sid, sid), w, grp))
    # Sort deterministically by species id
    result.sort(key=lambda x: x[0])
    return result
