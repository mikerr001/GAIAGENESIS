import json
from pathlib import Path
import pytest
from gaiagenesis.core.errors import ModelInputError
from gaiagenesis.models.reaction_extent import calculate_reaction_extent
FIXTURE=Path(__file__).resolve().parents[2]/"configs/reactions/water_formation.example.json"
def water_model(): return json.loads(FIXTURE.read_text(encoding="utf-8"))
def test_water_formation_extent_reports_limiting_reactant_and_mass_closure():
    result=calculate_reaction_extent(water_model())
    assert result.maximum_extent_mol==pytest.approx(1.0) and result.limiting_reactants==["O2"]
    assert result.mass_closure_passed and result.stoichiometric_mass_balanced and result.mass_balance_passed
    assert result.final_mass_g==pytest.approx(result.initial_mass_g)
    final={x["species_id"]:x["amount_mol"] for x in result.final_species}
    assert final=={"H2":pytest.approx(2.0),"O2":pytest.approx(0.0),"H2O":pytest.approx(2.0)}
def test_reaction_rejects_extent_beyond_limiting_reactant():
    model=water_model(); model["extent_mol"]=1.01
    with pytest.raises(ModelInputError,match="exceeds maximum feasible extent"): calculate_reaction_extent(model)
def test_reaction_reports_unbalanced_stoichiometry_without_claiming_closure():
    model=water_model(); model["molar_mass_g_mol"]["H2O"]=19.0
    result=calculate_reaction_extent(model)
    assert not result.mass_closure_passed and not result.stoichiometric_mass_balanced and not result.mass_balance_passed
    assert result.mass_closure_residual_g!=pytest.approx(0.0)
def test_reaction_requires_exact_species_keys_in_stoichiometry():
    model=water_model(); del model["stoichiometry"]["H2O"]
    with pytest.raises(ModelInputError,match="keys must match"): calculate_reaction_extent(model)
@pytest.mark.parametrize("extent",[-1,True,float("nan"),float("inf")])
def test_reaction_rejects_invalid_extent(extent):
    model=water_model(); model["extent_mol"]=extent
    with pytest.raises(ModelInputError): calculate_reaction_extent(model)
def test_reaction_rejects_zero_or_invalid_molar_mass():
    model=water_model(); model["molar_mass_g_mol"]["H2"]=0
    with pytest.raises(ModelInputError,match="greater than zero"): calculate_reaction_extent(model)
def test_reaction_rejects_product_only_equation():
    model=water_model(); model["stoichiometry"]={"H2":2,"O2":1,"H2O":2}
    with pytest.raises(ModelInputError,match="At least one reactant"): calculate_reaction_extent(model)
def test_zero_extent_does_not_hide_an_unbalanced_equation():
    model=water_model(); model["extent_mol"]=0.0; model["molar_mass_g_mol"]["H2O"]=19.0
    result=calculate_reaction_extent(model)
    assert result.mass_closure_passed and not result.stoichiometric_mass_balanced and not result.mass_balance_passed
def test_reaction_fixture_conforms_to_published_json_schema():
    from jsonschema import Draft202012Validator
    path=Path(__file__).resolve().parents[2]/"schemas/reaction-extent-input.schema.json"
    schema=json.loads(path.read_text(encoding="utf-8")); Draft202012Validator.check_schema(schema)
    assert Draft202012Validator(schema).is_valid(water_model())
def test_literature_supported_reaction_requires_registered_source_id():
    model=water_model(); model["evidence_class"]="LITERATURE_SUPPORTED"
    with pytest.raises(ModelInputError,match="requires source_id"): calculate_reaction_extent(model)
    model["source_id"]="SRC-WATER"
    with pytest.raises(ModelInputError,match="no source_registry"): calculate_reaction_extent(model)
def test_reaction_source_id_must_exist_in_validated_registry():
    model=water_model(); model["evidence_class"]="LITERATURE_SUPPORTED"; model["source_id"]="SRC-WATER"
    with pytest.raises(ModelInputError,match="Unknown source_id"): calculate_reaction_extent(model,{"registry_version":"1.0","records":[]})
def test_reaction_accepts_registered_source_reference():
    model=water_model(); model["evidence_class"]="LITERATURE_SUPPORTED"; model["source_id"]="SRC-WATER"
    registry={"registry_version":"1.0","records":[{"source_id":"SRC-WATER","title":"Synthetic test reference","creator":"Test fixture",
      "publisher":"GAIAGENESIS tests","source_type":"OTHER","publication_date":None,"retrieved_date":None,"url":None,
      "license_status":"NOT_APPLICABLE","license_name":None,"checksum_sha256":None,"applicability_domain":"UNIT_TEST_ONLY","limitations":[],"notes":[]}]}
    result=calculate_reaction_extent(model,source_registry=registry)
    assert result.source_id=="SRC-WATER" and result.evidence_class=="LITERATURE_SUPPORTED"
def test_schema_requires_source_id_for_literature_supported_values():
    from jsonschema import Draft202012Validator
    path=Path(__file__).resolve().parents[2]/"schemas/reaction-extent-input.schema.json"
    schema=json.loads(path.read_text(encoding="utf-8")); model=water_model(); model["evidence_class"]="LITERATURE_SUPPORTED"
    assert not Draft202012Validator(schema).is_valid(model)
    model["source_id"]="SRC-WATER"; assert Draft202012Validator(schema).is_valid(model)
def test_packaged_reaction_schema_matches_repository_schema():
    root=Path(__file__).resolve().parents[2]/"schemas/reaction-extent-input.schema.json"
    package=Path(__file__).resolve().parents[2]/"src/gaiagenesis/schemas/reaction-extent-input.schema.json"
    assert root.read_bytes()==package.read_bytes()
