from typing import Dict, Iterable, List, Tuple
import networkx as nx

SpeciesId = str
Edge = Tuple[SpeciesId, SpeciesId]


def build_compound_graph(species: Dict[SpeciesId, str], edges: Iterable[Edge]) -> nx.DiGraph:
    """
    Build a directed compound graph where nodes are species ids incident to at least one
    edge (reactant -> product). Species that do not participate in any reaction are skipped
    to mirror NetSeed's behavior.
    """
    G = nx.DiGraph()
    for u, v in edges:
        if u in species and v in species:
            G.add_edge(u, v)
    return G
