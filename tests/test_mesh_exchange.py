from __future__ import annotations

import pytest

from gaiagenesis.projects.mesh_exchange import validate_solver_mesh


GMSH = b"""$MeshFormat
2.2 0 8
$EndMeshFormat
$Nodes
3
1 0 0 0
2 1 0 0
3 0 1 0
$EndNodes
$Elements
1
1 2 0 1 2 3
$EndElements
"""


VTU = b"""<?xml version="1.0"?>
<VTKFile type="UnstructuredGrid" version="0.1" byte_order="LittleEndian">
<UnstructuredGrid><Piece NumberOfPoints="3" NumberOfCells="1">
<Points><DataArray type="Float64" NumberOfComponents="3" format="ascii">0 0 0 1 0 0 0 1 0</DataArray></Points>
<Cells>
<DataArray type="Int64" Name="connectivity" format="ascii">0 1 2</DataArray>
<DataArray type="Int64" Name="offsets" format="ascii">3</DataArray>
<DataArray type="UInt8" Name="types" format="ascii">5</DataArray>
</Cells></Piece></UnstructuredGrid></VTKFile>
"""


ABAQUS = b"""*NODE
1, 0, 0, 0
2, 1, 0, 0
3, 0, 1, 0
*ELEMENT, TYPE=CPS3
1, 1, 2, 3
"""


@pytest.mark.parametrize(("fmt", "data", "expected_type"), [
    ("msh", GMSH, "2"),
    ("vtu", VTU, "triangle"),
    ("abaqus_inp", ABAQUS, "CPS3"),
])
def test_supported_ascii_mesh_formats_report_connectivity(fmt, data, expected_type):
    result = validate_solver_mesh(fmt, data)
    assert result["status"] == "FORMAT_AND_CONNECTIVITY_CHECKED"
    assert result["node_count"] == 3
    assert result["element_count"] == 1
    assert result["element_types"][expected_type] == 1


def test_gmsh_rejects_element_referencing_missing_node():
    invalid = GMSH.replace(b"1 2 0 1 2 3", b"1 2 0 1 2 99")
    with pytest.raises(ValueError, match="connectivity"):
        validate_solver_mesh("msh", invalid)


def test_vtu_rejects_binary_data_array():
    invalid = VTU.replace(b'format="ascii"', b'format="binary"', 1)
    with pytest.raises(ValueError, match="ASCII"):
        validate_solver_mesh("vtu", invalid)


def test_abaqus_rejects_duplicate_node_id():
    invalid = ABAQUS.replace(b"2, 1, 0, 0", b"1, 1, 0, 0")
    with pytest.raises(ValueError, match="unique"):
        validate_solver_mesh("abaqus_inp", invalid)
