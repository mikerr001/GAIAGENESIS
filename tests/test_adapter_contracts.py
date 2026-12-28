import pytest

from gaiagenesis.adapters.contracts import ContractError, validate_request, validate_result


def test_request_accepts_versioned_json_envelope():
    request = {"contract_version": "1.0.0", "run_id": "run-001", "params": {}, "context": {}}
    assert validate_request(request) is request


def test_request_rejects_unknown_fields():
    with pytest.raises(ContractError, match="unknown"):
        validate_request({"contract_version": "1.0.0", "run_id": "r", "params": {}, "native_state": {}})


def test_result_requires_matching_run_id_and_provenance():
    result = {
        "contract_version": "1.0.0", "run_id": "r", "status": "success",
        "result": {}, "diagnostics": [],
        "provenance": {"adapter_id": "simoc-abm", "adapter_version": "0.1.0", "upstream_status": "admitted"},
    }
    assert validate_result(result, expected_run_id="r") is result
    with pytest.raises(ContractError, match="does not match"):
        validate_result(result, expected_run_id="other")


def test_pending_upstream_cannot_be_misrepresented_as_admitted():
    result = {
        "contract_version": "1.0.0", "run_id": "r", "status": "success",
        "result": {}, "diagnostics": [],
        "provenance": {"adapter_id": "future-tool", "adapter_version": "0.0.0", "upstream_status": "unknown"},
    }
    with pytest.raises(ContractError, match="upstream_status"):
        validate_result(result)


def test_native_gaiagenesis_adapter_can_declare_upstream_not_applicable():
    result = {
        "contract_version": "1.0.0", "run_id": "thermal", "status": "success",
        "result": {}, "diagnostics": [],
        "provenance": {
            "adapter_id": "GAIAGENESIS_THERMAL_RC_V1",
            "adapter_version": "0.1.0",
            "upstream_status": "not_applicable",
        },
    }
    assert validate_result(result, expected_run_id="thermal") is result
