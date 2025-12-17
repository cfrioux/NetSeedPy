# NetSeedPy

Compute "seed" compounds from SBML metabolic networks according to the following publication:

Carr, R., and Borenstein, E. (2012). NetSeed: a network-based reverse-ecology tool for calculating the metabolic interface of an organism with its environment. *Bioinformatics*, 28(5), 734–735. [https://doi.org/10.1093/bioinformatics/btr721](https://doi.org/10.1093/bioinformatics/btr721)

The tool was previously available as a Perl implementation on the [Borenstein Lab website](http://elbo-spice.cs.tau.ac.il/cgi-bin/NetSeedWeb.cgi).

It is no longer available, therefore we propose a Python implementation. We provide no guarantee that the Python implementation is entirely identical to the Perl implementation, but tests were performed on toy and genome-scale metabolic networks showing good reproducibility (e.g. BiGG models [E_coli_core](http://bigg.ucsd.edu/models/e_coli_core) and [iCN718](http://bigg.ucsd.edu/models/iCN718)).

NetSeedPy performs the following:

- Parse SBML (XML) to extract species and reactions
- Build a directed compound graph (reactants → products; reversible adds reverse edges)
- Compute strongly connected components (SCCs) and condensation DAG
- Identify SCCs with in-degree 0; compounds inside are seeds
- Weight each seed: 1/n for an SCC with n compounds

## Install

```bash
pip install -e .
```

Install directly from GitHub (main branch):

```bash
pip install git+https://github.com/cfrioux/NetSeedPy.git@main
```

Using SSH instead of HTTPS:

```bash
pip install git+ssh://git@github.com/cfrioux/NetSeedPy.git@main
```

## CLI Usage

```bash
netseedpy --sbml path/to/model.xml --format tsv
# JSON
netseedpy --sbml path/to/model.xml --format json
# Enumerate all solutions (cartesian product of SCC choices)
# Prints lines like: "Solution_1 -- A, B, ..."
netseedpy --sbml path/to/model.xml --format enumeration --max 100
```

Outputs seed list with weights and SCC group ids. Formats: `tsv` (default), `json`, or `enumeration`.

## Library Usage

```python
from netseedpy.seeds import seeds_from_sbml
seeds = seeds_from_sbml("model.xml")
# [(species_id, species_name, weight, group_id), ...]

## Enumeration format

- Prints one solution per line as comma-separated species ids.
- The set of solutions is the cartesian product across zero in-degree SCCs; each SCC contributes one chosen compound per solution.
- Use `--max` to limit printed solutions (0 = unlimited).
```

## Assumptions

- SBML Level 2/3: reads `listOfSpecies` and `listOfReactions`
- Edges added from each reactant species to each product species
- Reaction attribute `reversible="true"` adds reverse edges
- Does not require libSBML; uses Python XML parser

## Authors

- Clémence Frioux
- Development assisted by GitHub Copilot (GPT-5)
	- Python: 3.13.3
	- Package: netseedpy 0.1.0
	- Dependency: networkx 3.6.1
