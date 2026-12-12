import json
import math
import os
import struct


def make_box_mesh(w, h, d, cx, cy, cz, rx=0.0):
    """Return vertices (Nx3), normals (Nx3), and triangle indices for a box centered at (cx, cy, cz) rotated around X by rx."""
    hw, hh, hd = w / 2.0, h / 2.0, d / 2.0
    # 6 faces, 4 vertices each = 24 vertices
    faces = [
        # +Z front
        ([(-hw, -hh, hd), (hw, -hh, hd), (hw, hh, hd), (-hw, hh, hd)], (0, 0, 1)),
        # -Z back
        ([(hw, -hh, -hd), (-hw, -hh, -hd), (-hw, hh, -hd), (hw, hh, -hd)], (0, 0, -1)),
        # +X right
        ([(hw, -hh, hd), (hw, -hh, -hd), (hw, hh, -hd), (hw, hh, hd)], (1, 0, 0)),
        # -X left
        ([(-hw, -hh, -hd), (-hw, -hh, hd), (-hw, hh, hd), (-hw, hh, -hd)], (-1, 0, 0)),
        # +Y top
        ([(-hw, hh, hd), (hw, hh, hd), (hw, hh, -hd), (-hw, hh, -hd)], (0, 1, 0)),
        # -Y bottom
        ([(-hw, -hh, -hd), (hw, -hh, -hd), (hw, -hh, hd), (-hw, -hh, hd)], (0, -1, 0)),
    ]
    cos_a = math.cos(rx)
    sin_a = math.sin(rx)

    def rot_x(v):
        x, y, z = v
        return (x, y * cos_a - z * sin_a, y * sin_a + z * cos_a)

    positions = []
    normals = []
    indices = []
    for verts, norm in faces:
        base = len(positions)
        rn = rot_x(norm)
        for v in verts:
            rv = rot_x(v)
            positions.append((rv[0] + cx, rv[1] + cy, rv[2] + cz))
            normals.append(rn)
        indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])
    return positions, normals, indices


def build_cabinet_glb(shelf_count: int, out_path: str):
    """Build a valid binary glTF 2.0 (.glb) file in real meters (0.60 x 2.00 x 0.60 m)."""
    materials = [
        {   # 0: Matte black wood
            "name": "MatteBlackWood",
            "pbrMetallicRoughness": {"baseColorFactor": [0.06, 0.07, 0.09, 1.0], "metallicFactor": 0.08, "roughnessFactor": 0.72}
        },
        {   # 1: Beech wood
            "name": "BeechWood",
            "pbrMetallicRoughness": {"baseColorFactor": [0.78, 0.54, 0.30, 1.0], "metallicFactor": 0.02, "roughnessFactor": 0.58}
        },
        {   # 2: Matte black aluminum
            "name": "BlackAluminum",
            "pbrMetallicRoughness": {"baseColorFactor": [0.04, 0.05, 0.07, 1.0], "metallicFactor": 0.65, "roughnessFactor": 0.35}
        },
        {   # 3: Clear door glass
            "name": "ClearGlass",
            "pbrMetallicRoughness": {"baseColorFactor": [0.85, 0.93, 1.0, 0.22], "metallicFactor": 0.05, "roughnessFactor": 0.08},
            "alphaMode": "BLEND"
        },
        {   # 4: Warm 3000K LED
            "name": "WarmLED3000K",
            "pbrMetallicRoughness": {"baseColorFactor": [1.0, 0.90, 0.65, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.2},
            "emissiveFactor": [1.0, 0.68, 0.20]
        },
        {   # 5: Red digital readout
            "name": "RedDigitalLED",
            "pbrMetallicRoughness": {"baseColorFactor": [0.95, 0.20, 0.20, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.2},
            "emissiveFactor": [0.95, 0.15, 0.15]
        },
    ]

    buckets = {i: {"pos": [], "norm": [], "idx": []} for i in range(len(materials))}

    def add(mat_idx, w, h, d, cx, cy, cz, rx=0.0):
        b = buckets[mat_idx]
        p, n, ix = make_box_mesh(w, h, d, cx, cy, cz, rx)
        offset = len(b["pos"])
        b["pos"].extend(p)
        b["norm"].extend(n)
        b["idx"].extend([k + offset for k in ix])

    # Outer cladding (left, right, back, top)
    add(0, 0.016, 1.965, 0.60, -0.292, 0.9975, 0.0)
    add(0, 0.016, 1.965, 0.60,  0.292, 0.9975, 0.0)
    add(0, 0.568, 1.965, 0.016, 0.0,   0.9975, -0.292)
    add(0, 0.60,  0.02,  0.60,  0.0,   1.99,   0.0)
    add(0, 0.56,  0.05,  0.02,  0.0,   1.955,  0.29)

    # Interior beech lining & divider floor
    add(1, 0.008, 1.56, 0.54, -0.278, 1.16, 0.0)
    add(1, 0.008, 1.56, 0.54,  0.278, 1.16, 0.0)
    add(1, 0.556, 1.56, 0.008, 0.0,   1.16, -0.278)
    add(1, 0.556, 0.02, 0.55,  0.0,   0.37, 0.0)

    # Top-right digital display
    add(2, 0.085, 0.032, 0.01, 0.19, 1.955, 0.302)
    add(5, 0.055, 0.016, 0.004, 0.19, 1.955, 0.307)

    # Handle-less Push-to-Open Bottom Drawer (34 cm zone)
    add(0, 0.596, 0.323, 0.02,  0.0, 0.1765, 0.288)
    add(2, 0.52,  0.25,  0.006, 0.0, 0.1765, 0.296)
    add(0, 0.46,  0.19,  0.008, 0.0, 0.1765, 0.297)

    # Aluminum Glass Door + Front-Face Warm LED + LEFT Handle
    dw, dh, f_t, f_d = 0.55, 1.565, 0.036, 0.028
    dy0 = 0.355
    add(2, f_t, dh, f_d, -dw / 2 + f_t / 2, dy0 + dh / 2, 0.29)
    add(2, f_t, dh, f_d,  dw / 2 - f_t / 2, dy0 + dh / 2, 0.29)
    add(2, dw - f_t * 2, f_t, f_d, 0.0, dy0 + dh - f_t / 2, 0.29)
    add(2, dw - f_t * 2, f_t, f_d, 0.0, dy0 + f_t / 2,      0.29)
    add(3, dw - f_t * 2, dh - f_t * 2, 0.006, 0.0, dy0 + dh / 2, 0.29)

    # Front-face perimeter LED
    led_in = 0.018
    led_z = 0.29 + f_d / 2 + 0.002
    add(4, 0.007, dh - led_in * 2, 0.004, -dw / 2 + led_in, dy0 + dh / 2, led_z)
    add(4, 0.007, dh - led_in * 2, 0.004,  dw / 2 - led_in, dy0 + dh / 2, led_z)
    add(4, dw - led_in * 2, 0.007, 0.004, 0.0, dy0 + dh - led_in, led_z)
    add(4, dw - led_in * 2, 0.007, 0.004, 0.0, dy0 + led_in,      led_z)

    # LEFT door handle
    add(2, 0.018, 0.20, 0.028, -dw / 2 + 0.014, dy0 + dh * 0.48, 0.29 + f_d / 2 + 0.016)

    # Top ceiling under-LED
    add(4, 0.44, 0.008, 0.015, 0.0, 1.926, 0.05)

    # 5 or 6 Identical Tilted Slatted Beech Shelves + Under-Shelf LED
    tilt = math.atan2(0.10, 0.48)
    y_start = 0.46 if shelf_count == 6 else 0.48
    pitch = 0.25 if shelf_count == 6 else 0.31
    cos_t, sin_t = math.cos(tilt), math.sin(tilt)

    for i in range(shelf_count):
        sy = y_start + i * pitch
        sz_off = -0.015

        def place_tilted(mat_idx, w, h, d, lx, ly, lz):
            wy = sy + (ly * cos_t - lz * sin_t)
            wz = sz_off + (ly * sin_t + lz * cos_t)
            add(mat_idx, w, h, d, lx, wy, wz, tilt)

        place_tilted(1, 0.025, 0.022, 0.48, -0.258, 0.0, 0.0)
        place_tilted(1, 0.025, 0.022, 0.48,  0.258, 0.0, 0.0)
        for s in range(6):
            place_tilted(1, 0.495, 0.018, 0.052, 0.0, 0.0, -0.20 + s * 0.078)
        place_tilted(1, 0.541, 0.036, 0.018, 0.0, 0.01, 0.242)
        place_tilted(4, 0.46,  0.007, 0.014, 0.0, -0.013, 0.08)

    # Pack binary buffer
    bin_data = bytearray()
    buffer_views = []
    accessors = []
    primitives = []

    for mat_idx, b in buckets.items():
        if not b["idx"]:
            continue

        # Positions
        pos_bytes = bytearray()
        min_v = [1e9, 1e9, 1e9]
        max_v = [-1e9, -1e9, -1e9]
        for x, y, z in b["pos"]:
            pos_bytes.extend(struct.pack("<3f", x, y, z))
            min_v[0] = min(min_v[0], x); min_v[1] = min(min_v[1], y); min_v[2] = min(min_v[2], z)
            max_v[0] = max(max_v[0], x); max_v[1] = max(max_v[1], y); max_v[2] = max(max_v[2], z)

        bv_pos = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": len(bin_data), "byteLength": len(pos_bytes), "target": 34962})
        bin_data.extend(pos_bytes)
        acc_pos = len(accessors)
        accessors.append({
            "bufferView": bv_pos, "componentType": 5126, "count": len(b["pos"]),
            "type": "VEC3", "min": min_v, "max": max_v
        })

        # Normals
        norm_bytes = bytearray()
        for nx, ny, nz in b["norm"]:
            norm_bytes.extend(struct.pack("<3f", nx, ny, nz))
        bv_norm = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": len(bin_data), "byteLength": len(norm_bytes), "target": 34962})
        bin_data.extend(norm_bytes)
        acc_norm = len(accessors)
        accessors.append({
            "bufferView": bv_norm, "componentType": 5126, "count": len(b["norm"]), "type": "VEC3"
        })

        # Indices
        idx_bytes = bytearray()
        for k in b["idx"]:
            idx_bytes.extend(struct.pack("<I", k))
        bv_idx = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": len(bin_data), "byteLength": len(idx_bytes), "target": 34963})
        bin_data.extend(idx_bytes)
        acc_idx = len(accessors)
        accessors.append({
            "bufferView": bv_idx, "componentType": 5125, "count": len(b["idx"]), "type": "SCALAR"
        })

        primitives.append({
            "attributes": {"POSITION": acc_pos, "NORMAL": acc_norm},
            "indices": acc_idx,
            "material": mat_idx
        })

    # Pad binary chunk to 4-byte boundary
    while len(bin_data) % 4 != 0:
        bin_data.append(0)

    gltf = {
        "asset": {"version": "2.0", "generator": "bakery-display-cabinet-glb"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": f"BakeryDisplayCabinet_{shelf_count}Shelves"}],
        "meshes": [{"primitives": primitives}],
        "materials": materials,
        "buffers": [{"byteLength": len(bin_data)}],
        "bufferViews": buffer_views,
        "accessors": accessors
    }

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_data)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(struct.pack("<3I", 0x46546C67, 2, total_len))
        f.write(struct.pack("<2I", len(json_bytes), 0x4E4F534A))
        f.write(json_bytes)
        f.write(struct.pack("<2I", len(bin_data), 0x004E4942))
        f.write(bin_data)


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    for count in (5, 6):
        out = os.path.join(base_dir, "models", f"bakery-cabinet-{count}-shelves.glb")
        build_cabinet_glb(count, out)
        print(f"Generated {out} ({os.path.getsize(out)} bytes)")
