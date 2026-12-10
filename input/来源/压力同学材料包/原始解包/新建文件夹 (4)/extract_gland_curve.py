import json
import os
from pathlib import Path
import re
import sys

from check_gland import ANSYS, RESULT_DIR, load_nodes

def parse_surface_elements(solver_input):
    pairs = {}
    current = None
    ids = {}
    in_block = False
    with solver_input.open('r', encoding='ascii', errors='replace') as stream:
        for line in stream:
            match = re.search(r'Create Contact "([^"]+)"', line)
            if match:
                current = match.group(1)
                pairs[current] = {'source': {}, 'target': {}}
                ids = {}
                in_block = False
            if current is None:
                continue
            match = re.match(r'\*set,([ct]id),(\d+)', line, re.I)
            if match:
                ids[match.group(1).lower()] = int(match.group(2))
            if line.lower().startswith('eblock,10'):
                in_block = True
                continue
            if not in_block or line.lstrip().startswith('('):
                continue
            tokens = line.split()
            if tokens == ['-1']:
                in_block = False
            elif len(tokens) == 13 and all(re.fullmatch(r'\d+', token) for token in tokens):
                values = [int(token) for token in tokens]
                side = 'source' if values[1] == ids.get('cid') else ('target' if values[1] == ids.get('tid') else None)
                if side:
                    pairs[current][side][values[0]] = values[5:]
    return pairs


def surface_nodes(elements):
    triangles = {}
    for node_list in elements.values():
        if node_list[2] != node_list[3] or node_list[2] != node_list[6]:
            raise RuntimeError('Expected degenerate quadratic triangular contact surface')
        nodes = tuple(node_list[index] for index in (0, 1, 2, 4, 5, 7))
        if len(set(nodes)) != 6:
            raise RuntimeError('Expected six unique quadratic triangle nodes')
        key = tuple(sorted(nodes[:3]))
        if key in triangles and set(triangles[key]) != set(nodes):
            raise RuntimeError('Inconsistent duplicate surface triangle')
        triangles[key] = nodes
    return list(triangles.values())


def integration_weights(triangles, coordinates, np):
    barycentric = [(1/3, 1/3, 1/3)]
    quadrature_weights = [0.225]
    for first, second, weight in ((0.059715871789770, 0.470142064105115, 0.132394152788506), (0.797426985353087, 0.101286507323456, 0.125939180544827)):
        barycentric.extend([(first, second, second), (second, first, second), (second, second, first)])
        quadrature_weights.extend([weight]*3)
    lumped = {}
    linear_lumped = {}
    area = 0.0
    for nodes in triangles:
        points = np.asarray([coordinates[node_id] for node_id in nodes])
        corner_area = abs(np.cross(points[1]-points[0], points[2]-points[0])[2])/2
        for node_id in nodes[:3]:
            linear_lumped[node_id] = linear_lumped.get(node_id, 0.0)+corner_area/3
        for (first, second, third), weight in zip(barycentric, quadrature_weights):
            shape = np.array([first*(2*first-1), second*(2*second-1), third*(2*third-1), 4*first*second, 4*second*third, 4*third*first])
            derivative_first = np.array([1-4*first, 4*second-1, 0, 4*(first-second), 4*third, -4*third])
            derivative_second = np.array([1-4*first, 0, 4*third-1, -4*second, 4*second, 4*(first-third)])
            jacobian = abs(np.cross(derivative_first@points, derivative_second@points)[2])
            projected_weight = weight*jacobian/2
            area += projected_weight
            for node_id, shape_value in zip(nodes, shape):
                lumped[node_id] = lumped.get(node_id, 0.0)+projected_weight*shape_value
    if abs(sum(lumped.values())-area) > area*1e-10:
        raise RuntimeError('Quadrature weights do not preserve rigid translation')
    return {'nodes': list(lumped), 'weights': np.asarray(list(lumped.values())), 'area': area, 'linear_nodes': list(linear_lumped), 'linear_weights': np.asarray(list(linear_lumped.values())), 'linear_area': sum(linear_lumped.values())}


def extract(dpf, np, server):
    model = dpf.Model(str(RESULT_DIR / 'file.rst'), server=server)
    mesh = model.metadata.meshed_region
    coordinate_field = mesh.nodes.coordinates_field
    if coordinate_field.unit != 'mm':
        raise ValueError('Expected mm coordinates')
    coordinates = dict(zip(coordinate_field.scoping.ids, np.asarray(coordinate_field.data)))
    pairs = parse_surface_elements(RESULT_DIR / 'ds.dat')
    definitions = (
        ('SEAL_C_P1_S1', 'source'), ('SEAL_C_P1_P2', 'source'),
        ('SEAL_C_P1_P2', 'target'), ('SEAL_C_P2_P3', 'source'),
        ('SEAL_C_P2_P3', 'target'), ('SEAL_C_P3_G1', 'source'),
    )
    node_ids = np.asarray(mesh.nodes.scoping.ids)
    weights_by_face = []
    for face_index, (pair, side) in enumerate(definitions):
        ring = face_index // 2 + 1
        scope = mesh.named_selection(f'SEAL_PACKING_{ring}')
        body_nodes = set()
        for element in scope.ids:
            indices = mesh.elements.connectivities_field.get_entity_data_by_id(int(element))
            body_nodes.update(node_ids[indices])
        weights = integration_weights(surface_nodes(pairs[pair][side]), coordinates, np)
        expected_area = np.pi * (16**2 - 11**2) - 0.12 * 5
        if not set(weights['nodes']).issubset(body_nodes) or abs(weights['area'] / expected_area - 1) > 0.002:
            raise ValueError(f'Unexpected packing {ring} face for {pair} {side}')
        weights_by_face.append(weights)
    for lower, upper in zip(weights_by_face[::2], weights_by_face[1::2]):
        mean_z = [np.dot(face['weights'], [coordinates[node][2] for node in face['nodes']]) /
                  face['area'] for face in (lower, upper)]
        if not np.isclose(mean_z[1] - mean_z[0], 5.0, atol=1e-5, rtol=0):
            raise ValueError('Unexpected original packing thickness')
    print('Six packing faces verified', flush=True)
    gland_nodes = set(load_nodes())
    displacement_nodes = gland_nodes.union(*(face['nodes'] for face in weights_by_face))
    displacement_scope = dpf.Scoping(ids=sorted(displacement_nodes), location='Nodal', server=server)
    force_scope = dpf.Scoping(ids=sorted(gland_nodes), location='Nodal', server=server)
    times = np.asarray(model.metadata.time_freq_support.time_frequencies.data)
    source = model.metadata.data_sources
    rows = []
    for set_id, time in enumerate(times, start=1):
        options = dict(time_scoping=[set_id], data_sources=source, server=server)
        displacement = dpf.operators.result.displacement(mesh_scoping=displacement_scope, **options).outputs.fields_container()[0]
        reaction = dpf.operators.result.reaction_force(mesh_scoping=force_scope, **options).outputs.fields_container()[0]
        if (set(displacement.scoping.ids) != displacement_nodes or set(reaction.scoping.ids) != gland_nodes
                or displacement.unit != 'mm' or reaction.unit != 'N'):
            raise ValueError(f'Missing nodes or unexpected units at result set {set_id}')
        axial = dict(zip(displacement.scoping.ids, np.asarray(displacement.data)[:, 2]))
        mean_uz = [np.dot(face['weights'], [axial[node] for node in face['nodes']]) / face['area']
                   for face in weights_by_face]
        shortening = np.subtract(mean_uz[::2], mean_uz[1::2])
        if set_id == 1:
            if not np.isclose(time, 1.0):
                raise ValueError('Missing step 1 baseline')
            baseline = shortening.copy()
        relative = (shortening - baseline) * 1000
        travel = -float(np.mean([axial[node] for node in gland_nodes]))
        force = float(np.asarray(reaction.data)[:, 2].sum())
        rows.append(dict(set_id=set_id, time_s=float(time), gland_travel_mm=travel,
                         signed_reaction_z_N=force, applied_force_minus_z_N=-force,
                         packing_shortening_um=[float(value) for value in relative],
                         total_shortening_um=float(relative.sum())))
        if set_id % 20 == 0 or set_id == len(times):
            print(f'Read {set_id}/{len(times)} result sets', flush=True)
    return rows


def main():
    runtime = [ANSYS / folder for folder in (
        'dpf/bin/winx64', 'tp/IntelCompiler/2023.1.0/winx64',
        'tp/IntelMKL/2023.1.0/winx64', 'aisol/bin/winx64', 'ansys/bin/winx64',
    )]
    handles = [os.add_dll_directory(str(folder)) for folder in runtime]
    os.environ['PATH'] = os.pathsep.join([*(str(folder) for folder in runtime), os.environ['PATH']])
    sys.path.insert(0, str(ANSYS / 'dpf/python/dpf-site.zip'))
    import numpy as np
    from ansys.dpf import core as dpf

    server = dpf.start_local_server(ansys_path=str(ANSYS), config=dpf.AvailableServerConfigs.InProcessServer,
                                    as_global=False, use_docker_by_default=False, use_pypim_by_default=False,
                                    context=dpf.AvailableServerContexts.entry)
    try:
        dpf.load_library(str(runtime[0] / 'mapdlOperatorsCore.dll'), 'mapdlOperatorsCore', server=server)
        rows = extract(dpf, np, server)
        print(rows[-1], flush=True)
        output = Path(__file__).with_name('gland_curve_0p45mm.json')
        output.write_text(json.dumps(rows, indent=2, allow_nan=False), encoding='utf-8')
    finally:
        server.shutdown()
        for handle in handles:
            handle.close()


if __name__ == '__main__':
    main()
