# GG-0043 — CNW-Grass crop-model adapter

**Status:** LINKED / ADAPTER CONTRACT IMPLEMENTED / TESTED; optional runtime smoke pending.

Added OpenAlea/CNW-Grass as an eighth immutable source submodule at b1967a170582bacf99c84646b9c7177ba732ef07 (CeCILL-C). Added a JSON adapter for the pinned ADEL-Wheat/Soissons vegetative hydraulics reference profile, a separate conda environment, contract tests and an isolated runtime workflow.

Scope is deliberately narrow: field-grown wheat using soil/root hydraulics and Ljutovac2002 reference weather. It is not a generic crop model, not hydroponic/underwater, not a Kenya ASAL result and has no P state. Native outputs are preserved without guessed unit conversions. Runtime smoke remains pending.
