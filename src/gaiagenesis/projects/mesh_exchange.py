"""Format and connectivity checks for ASCII solver-mesh exchange files.

This is not a mesh generator or a solver-quality assessor. It checks file
structure, node/element counts and connectivity for supported ASCII formats.
"""
from __future__ import annotations

import math
import re
import xml.etree.ElementTree as ET
from collections import Counter
from typing import Any


_GMSH_NODES = {
    1: 2, 2: 3, 3: 4, 4: 4, 5: 8, 6: 6, 7: 5, 8: 3, 9: 6, 10: 9,
    11: 10, 12: 27, 13: 18, 14: 14, 15: 1, 16: 8, 17: 20, 18: 15,
    19: 13, 20: 9, 21: 10, 22: 12, 23: 15,
}
_VTK_CELL_NAMES = {1: "vertex", 3: "line", 5: "triangle", 9: "quad", 10: "tetra", 11: "voxel", 12: "hexahedron", 13: "wedge", 14: "pyramid", 21: "quadratic_triangle", 22: "quadratic_quad", 24: "quadratic_tetra", 25: "quadratic_hexahedron"}


def _bounds(points: list[tuple[float, float, float]]) -> dict[str, list[float]]:
    if not points:
        raise ValueError("Solver mesh contains no nodes")
    return {
        "minimum": [min(point[i] for point in points) for i in range(3)],
        "maximum": [max(point[i] for point in points) for i in range(3)],
    }


def _result(fmt: str, points: list[tuple[float, float, float]], element_types: Counter, element_count: int) -> dict[str, Any]:
    return {
        "status": "FORMAT_AND_CONNECTIVITY_CHECKED",
        "format": fmt,
        "node_count": len(points),
        "element_count": element_count,
        "element_types": dict(sorted(element_types.items())),
        "coordinate_bounds": _bounds(points),
        "checks": ["unique node IDs", "finite node coordinates", "unique element IDs", "element connectivity references existing nodes", "supported element type and node count"],
        "limitations": ["No element Jacobian/quality checks.", "No boundary-condition or physical-group validation.", "No STEP-to-mesh geometric consistency check.", "No solver-specific suitability or convergence claim."],
    }


def _gmsh(text: str) -> dict[str, Any]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    try:
        mesh_format = lines.index("$MeshFormat")
        fmt = lines[mesh_format + 1].split()
        if len(fmt) != 3 or fmt[1] != "0" or float(fmt[0]) < 2.0 or float(fmt[0]) >= 3.0:
            raise ValueError("Only ASCII Gmsh 2.x mesh files are supported")
        nodes_start = lines.index("$Nodes")
        nodes_end = lines.index("$EndNodes")
        elements_start = lines.index("$Elements")
        elements_end = lines.index("$EndElements")
    except (ValueError, IndexError) as exc:
        raise ValueError("Malformed or unsupported Gmsh ASCII 2.x file") from exc
    node_lines = lines[nodes_start + 1:nodes_end]
    if not node_lines:
        raise ValueError("Gmsh node section is empty")
    node_count = int(node_lines[0])
    if len(node_lines) != node_count + 1:
        raise ValueError("Gmsh node count does not match node records")
    node_ids = set()
    points = []
    for line in node_lines[1:]:
        fields = line.split()
        if len(fields) != 4:
            raise ValueError("Gmsh node record must contain ID and x/y/z")
        node_id = int(fields[0])
        if node_id in node_ids:
            raise ValueError("Gmsh node IDs must be unique")
        node_ids.add(node_id)
        xyz = tuple(float(value) for value in fields[1:])
        if not all(math.isfinite(value) for value in xyz):
            raise ValueError("Gmsh node coordinates must be finite")
        points.append(xyz)
    element_lines = lines[elements_start + 1:elements_end]
    if not element_lines:
        raise ValueError("Gmsh element section is empty")
    element_count = int(element_lines[0])
    if len(element_lines) != element_count + 1:
        raise ValueError("Gmsh element count does not match element records")
    element_ids = set()
    types = Counter()
    for line in element_lines[1:]:
        fields = line.split()
        if len(fields) < 4:
            raise ValueError("Malformed Gmsh element record")
        element_id, element_type, tag_count = map(int, fields[:3])
        if element_id in element_ids:
            raise ValueError("Gmsh element IDs must be unique")
        element_ids.add(element_id)
        if element_type not in _GMSH_NODES:
            raise ValueError(f"Unsupported Gmsh element type: {element_type}")
        start = 3 + tag_count
        connectivity = [int(value) for value in fields[start:]]
        if len(connectivity) != _GMSH_NODES[element_type]:
            raise ValueError(f"Gmsh element {element_id} has the wrong node count")
        if len(set(connectivity)) != len(connectivity) or any(value not in node_ids for value in connectivity):
            raise ValueError(f"Gmsh element {element_id} has invalid node connectivity")
        types[str(element_type)] += 1
    return _result("msh", points, types, element_count)


def _abaqus(text: str) -> dict[str, Any]:
    node_ids = set()
    points = []
    element_ids = set()
    types = Counter()
    section = None
    element_type = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("**"):
            continue
        if line.startswith("*"):
            upper = line.upper()
            if upper.startswith("*NODE"):
                section, element_type = "nodes", None
            elif upper.startswith("*ELEMENT"):
                section = "elements"
                match = re.search(r"TYPE\s*=\s*([A-Z0-9_]+)", upper)
                element_type = match.group(1) if match else "UNSPECIFIED"
            else:
                section, element_type = None, None
            continue
        if section == "nodes":
            fields = [value.strip() for value in line.split(",")]
            if len(fields) < 3:
                raise ValueError("Malformed Abaqus node record")
            node_id = int(fields[0])
            if node_id in node_ids:
                raise ValueError("Abaqus node IDs must be unique")
            node_ids.add(node_id)
            coords = [float(value) for value in fields[1:4]]
            while len(coords) < 3:
                coords.append(0.0)
            if not all(math.isfinite(value) for value in coords):
                raise ValueError("Abaqus node coordinates must be finite")
            points.append(tuple(coords))
        elif section == "elements":
            fields = [value.strip() for value in line.split(",") if value.strip()]
            if len(fields) < 3:
                raise ValueError("Abaqus element record requires at least two nodes")
            element_id = int(fields[0])
            if element_id in element_ids:
                raise ValueError("Abaqus element IDs must be unique")
            element_ids.add(element_id)
            connectivity = [int(value) for value in fields[1:]]
            if len(set(connectivity)) != len(connectivity) or any(value not in node_ids for value in connectivity):
                raise ValueError(f"Abaqus element {element_id} has invalid node connectivity")
            types[element_type or "UNSPECIFIED"] += 1
    if not points or not element_ids:
        raise ValueError("Abaqus input must contain node and element sections")
    return _result("abaqus_inp", points, types, len(element_ids))


def _vtu(text: str) -> dict[str, Any]:
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError("Malformed VTK XML mesh") from exc
    if root.tag.split("}")[-1] != "VTKFile" or root.attrib.get("type") != "UnstructuredGrid":
        raise ValueError("Only VTK XML UnstructuredGrid files are supported")
    piece = next((item for item in root.iter() if item.tag.split("}")[-1] == "Piece"), None)
    if piece is None:
        raise ValueError("VTK UnstructuredGrid contains no Piece")
    expected_points = int(piece.attrib.get("NumberOfPoints", "-1"))
    expected_cells = int(piece.attrib.get("NumberOfCells", "-1"))
    arrays = {}
    for item in piece.iter():
        if item.tag.split("}")[-1] == "DataArray":
            if item.attrib.get("format", "ascii").lower() != "ascii":
                raise ValueError("Only ASCII VTK DataArray encoding is supported")
            arrays[item.attrib.get("Name", item.attrib.get("name", ""))] = item
    point_array = next((item for item in arrays.values() if item.attrib.get("NumberOfComponents", "1") == "3" and item in list(piece.iter())), None)
    points_container = next((item for item in piece.iter() if item.tag.split("}")[-1] == "Points"), None)
    if points_container is None:
        raise ValueError("VTK mesh contains no Points section")
    point_array = next((item for item in points_container.iter() if item.tag.split("}")[-1] == "DataArray"), None)
    if point_array is None:
        raise ValueError("VTK Points section contains no DataArray")
    coordinates = [float(value) for value in (point_array.text or "").split()]
    if expected_points < 1 or len(coordinates) != expected_points * 3:
        raise ValueError("VTK point count does not match coordinate data")
    points = [tuple(coordinates[i:i+3]) for i in range(0, len(coordinates), 3)]
    if not all(math.isfinite(value) for point in points for value in point):
        raise ValueError("VTK node coordinates must be finite")
    cells_container = next((item for item in piece.iter() if item.tag.split("}")[-1] == "Cells"), None)
    if cells_container is None:
        raise ValueError("VTK mesh contains no Cells section")
    cell_arrays = {}
    for item in cells_container.iter():
        if item.tag.split("}")[-1] == "DataArray":
            cell_arrays[item.attrib.get("Name", "")] = [int(value) for value in (item.text or "").split()]
    connectivity = cell_arrays.get("connectivity")
    offsets = cell_arrays.get("offsets")
    cell_types = cell_arrays.get("types")
    if connectivity is None or offsets is None or cell_types is None or len(offsets) != expected_cells or len(cell_types) != expected_cells:
        raise ValueError("VTK Cells arrays are incomplete or inconsistent")
    previous = 0
    types = Counter()
    for offset, cell_type in zip(offsets, cell_types):
        if offset <= previous or offset > len(connectivity):
            raise ValueError("VTK cell offsets are not strictly increasing")
        nodes = connectivity[previous:offset]
        if len(nodes) < 2 or len(set(nodes)) != len(nodes) or any(node < 0 or node >= expected_points for node in nodes):
            raise ValueError("VTK cell has invalid point connectivity")
        if cell_type not in _VTK_CELL_NAMES:
            raise ValueError(f"Unsupported VTK cell type: {cell_type}")
        types[_VTK_CELL_NAMES[cell_type]] += 1
        previous = offset
    if previous != len(connectivity):
        raise ValueError("VTK connectivity has unreferenced trailing indices")
    return _result("vtu", points, types, expected_cells)


def validate_solver_mesh(mesh_format: str, content: bytes) -> dict[str, Any]:
    """Validate supported ASCII mesh structure and node/element connectivity."""
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Solver mesh must be UTF-8/ASCII text in this release") from exc
    if mesh_format == "msh":
        return _gmsh(text)
    if mesh_format == "vtu":
        return _vtu(text)
    if mesh_format == "abaqus_inp":
        return _abaqus(text)
    raise ValueError(f"Unsupported solver mesh format: {mesh_format}")
