import pytest
from gaiagenesis.models.reaction_extent import calculate_reaction_extent
from gaiagenesis.core.errors import ModelInputError

def model(extent=1.0):
    return {"reaction_id":"water-formation","evidence_class":"SYNTHETIC","extent_mol":extent,
      "species":[{"species_id":"H2","initial_mol":4.0},{"species_id":"O2","initial_mol":2.0},{"species_id":"H2O","initial_mol":0.0}],
      "stoichiometry":{"H2":-2.0,"O2":-1.0,"H2O":2.0},
      "molar_mass_g_mol":{"H2":2.016,"O2":31.998,"H2O":18.015}}

def test_extent_accounting_reports_limiting_reactants_and_mass_closure():
    result=calculate_reaction_extent(model())
    assert result.maximum_extent_mol==pytest.approx(2.0)
    assert result.final_mass_g==pytest.approx(result.initial_mass_g)
    assert result.mass_balance_passed

def test_extent_rejects_overdraw():
    with pytest.raises(ModelInputError,match="exceeds maximum"):
        calculate_reaction_extent(model(3.0))
