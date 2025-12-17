from typing import Dict, List, Set, Tuple
import xml.etree.ElementTree as ET

SpeciesId = str
Edge = Tuple[SpeciesId, SpeciesId]


def _elements_with_tag_suffix(elem: ET.Element, tag_suffix: str) -> List[ET.Element]:
    """Return all child elements whose tag ends with the given suffix, ignoring namespaces."""
    return [child for child in elem.iter() if child.tag.endswith(tag_suffix)]


def parse_sbml(path: str) -> Tuple[Dict[SpeciesId, str], List[Edge]]:
    """
    Parse an SBML file to extract species and compound-to-compound edges.

    - Species come from `listOfSpecies/species` with attributes `id` and optional `name`.
    - Reactions from `listOfReactions/reaction` with `listOfReactants/speciesReference`
      and `listOfProducts/speciesReference`.
    - For each reaction, an edge is added from each reactant species to each product species.
    - If reaction has attribute `reversible="true"` (or "1"), reverse edges are added as well.

    Returns: (species_map, edges)
      species_map: dict from species id to name (or id if name missing)
      edges: list of (species_id_from, species_id_to)
    """
    tree = ET.parse(path)
    root = tree.getroot()

    # Find model element (commonly sbml/model). Namespace-insensitive by suffix.
    model_elems = [e for e in root.iter() if e.tag.endswith("model")]
    if not model_elems:
        raise ValueError("SBML file missing <model> element")
    model = model_elems[0]

    # Species
    species_map: Dict[SpeciesId, str] = {}
    for los in _elements_with_tag_suffix(model, "listOfSpecies"):
        for s in _elements_with_tag_suffix(los, "species"):
            sid = s.attrib.get("id")
            if not sid:
                # Skip species without id
                continue
            name = s.attrib.get("name", sid)
            species_map[sid] = name

    # Reactions and edges
    edges: List[Edge] = []
    for lor in _elements_with_tag_suffix(model, "listOfReactions"):
        for r in _elements_with_tag_suffix(lor, "reaction"):
            reversible_attr = r.attrib.get("reversible", "false").strip().lower()
            reversible = reversible_attr in {"true", "1"}

            reactants: Set[SpeciesId] = set()
            products: Set[SpeciesId] = set()

            for lorct in _elements_with_tag_suffix(r, "listOfReactants"):
                for sr in _elements_with_tag_suffix(lorct, "speciesReference"):
                    sid = sr.attrib.get("species")
                    if sid:
                        reactants.add(sid)

            for loprd in _elements_with_tag_suffix(r, "listOfProducts"):
                for sr in _elements_with_tag_suffix(loprd, "speciesReference"):
                    sid = sr.attrib.get("species")
                    if sid:
                        products.add(sid)

            if not reactants or not products:
                # Skip reactions that don't connect compounds bidirectionally (e.g., source/sink)
                # They don't contribute to compound-to-compound edges in this simplified model.
                continue

            for a in reactants:
                for b in products:
                    edges.append((a, b))
                    if reversible:
                        edges.append((b, a))

    return species_map, edges
