import io
import json
import math
import os
import random
import struct
from PIL import Image, ImageDraw


def img_to_png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def make_matte_black_wood_png(size: int = 512) -> bytes:
    """Deep charcoal matte-black painted wood veneer with subtle vertical grain pores."""
    rng = random.Random(42)
    img = Image.new("RGB", (size, size))
    px = img.load()
    col_offsets = [rng.uniform(-4.5, 4.5) for _ in range(size)]
    for x in range(size):
        base_v = 11 + col_offsets[x] * 0.65 + 1.5 * math.sin(x * 0.11)
        pore = -2.5 if (x % 17 == 0 or (x + int(col_offsets[x])) % 29 == 0) else 0.0
        for y in range(size):
            grain = math.sin(y * 0.055 + x * 0.22) * 1.1 + rng.uniform(-0.8, 0.8)
            v = max(5, min(22, int(base_v + pore + grain)))
            px[x, y] = (v, v + 1, v + 2)
    return img_to_png_bytes(img)


def make_beech_grain_png(size: int = 512) -> bytes:
    """Warm natural honey-beech wood grain texture."""
    rng = random.Random(108)
    img = Image.new("RGB", (size, size))
    px = img.load()
    row_shift = [rng.uniform(-6.0, 6.0) for _ in range(size)]
    for y in range(size):
        streak = row_shift[y] + 5.0 * math.sin(y * 0.09)
        fleck = -9.0 if (y % 23 == 0) else 0.0
        for x in range(size):
            wave = math.sin(x * 0.03 + y * 0.25) * 4.0 + rng.uniform(-2.2, 2.2)
            r = max(120, min(235, int(198 + streak + wave + fleck)))
            g = max(80, min(185, int(142 + (streak + wave + fleck) * 0.78)))
            b = max(40, min(125, int(84 + (streak + wave + fleck) * 0.55)))
            px[x, y] = (r, g, b)
    return img_to_png_bytes(img)


def make_beech_lit_wall_png(shelf_count: int, w: int = 512, h: int = 1024):
    """Return (baseColor_png, emissive_png) for interior beech walls with baked 3000K under-shelf lighting."""
    rng = random.Random(77)
    base_img = Image.new("RGB", (w, h))
    emis_img = Image.new("RGB", (w, h))
    bpx = base_img.load()
    epx = emis_img.load()

    y_start = 0.46 if shelf_count == 6 else 0.48
    pitch = 0.25 if shelf_count == 6 else 0.31
    # Ceiling LED at y=1.93 plus each shelf LED just below shelf center
    led_ys = [1.93] + [y_start + i * pitch - 0.015 for i in range(shelf_count)]
    # Normalize to [0..1] over interior lining height [0.38 .. 1.94]
    led_vs = [max(0.0, min(1.0, (1.94 - ly) / 1.56)) for ly in led_ys]

    col_noise = [rng.uniform(-4.0, 4.0) for _ in range(w)]
    for y in range(h):
        v = y / (h - 1)
        # Compute warm under-shelf pool intensity (strongest right below an LED, soft AO above next shelf)
        glow = 0.22
        for lv in led_vs:
            dv = v - lv
            if 0.0 <= dv <= 0.22:
                # Peak right under the LED strip, tapering down
                glow += 0.92 * math.exp(-dv * 11.0)
            elif -0.025 <= dv < 0.0:
                # Soft shadow right on top edge of shelf
                glow *= 0.75
        glow = min(1.22, glow)

        # Horizontal vignette (subtle darker corners at left/right edges)
        for x in range(w):
            u = x / (w - 1)
            edge_ao = 0.80 + 0.20 * math.sin(u * math.pi)
            grain = col_noise[x] + 4.5 * math.sin(y * 0.07 + x * 0.14)
            lt = glow * edge_ao

            r = max(55, min(255, int((185 + grain) * lt)))
            g = max(35, min(215, int((128 + grain * 0.78) * lt * 0.94)))
            b = max(18, min(145, int((72 + grain * 0.55) * lt * 0.85)))
            bpx[x, y] = (r, g, b)

            # Warm emissive glow map so AR/Viewers look warmly illuminated inside
            er = max(0, min(255, int(115 * glow * edge_ao)))
            eg = max(0, min(255, int(68 * glow * edge_ao)))
            eb = max(0, min(255, int(24 * glow * edge_ao)))
            epx[x, y] = (er, eg, eb)

    return img_to_png_bytes(base_img), img_to_png_bytes(emis_img)


def make_digital_display_png(w: int = 256, h: int = 128) -> bytes:
    """Crisp dark digital bezel with glowing red '18°C' 7-segment style digits."""
    img = Image.new("RGB", (w, h), (10, 12, 16))
    draw = ImageDraw.Draw(img)
    draw.rectangle([6, 6, w - 7, h - 7], outline=(45, 52, 64), width=3)

    red = (255, 55, 55)
    t = 8  # segment thickness

    def draw_seg_digit(x0, y0, dw, dh, segs):
        # segs: a(top), b(tr), c(br), d(bot), e(bl), f(tl), g(mid)
        hm = y0 + dh // 2
        if "a" in segs: draw.rectangle([x0 + t, y0, x0 + dw - t, y0 + t], fill=red)
        if "g" in segs: draw.rectangle([x0 + t, hm - t // 2, x0 + dw - t, hm + t // 2], fill=red)
        if "d" in segs: draw.rectangle([x0 + t, y0 + dh - t, x0 + dw - t, y0 + dh], fill=red)
        if "f" in segs: draw.rectangle([x0, y0 + t, x0 + t, hm - 2], fill=red)
        if "e" in segs: draw.rectangle([x0, hm + 2, x0 + t, y0 + dh - t], fill=red)
        if "b" in segs: draw.rectangle([x0 + dw - t, y0 + t, x0 + dw, hm - 2], fill=red)
        if "c" in segs: draw.rectangle([x0 + dw - t, hm + 2, x0 + dw, y0 + dh - t], fill=red)

    # '1'
    draw_seg_digit(46, 26, 36, 76, "bc")
    # '8'
    draw_seg_digit(102, 26, 44, 76, "abcdefg")
    # degree dot + 'C'
    draw.ellipse([158, 28, 170, 40], outline=red, width=4)
    draw_seg_digit(180, 38, 32, 62, "afed")
    return img_to_png_bytes(img)


def make_box_mesh(w, h, d, cx, cy, cz, rx=0.0):
    """Return positions, normals, uvs, and triangle indices for a box centered at (cx, cy, cz)."""
    hw, hh, hd = w / 2.0, h / 2.0, d / 2.0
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
    face_uvs = [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)]

    cos_a = math.cos(rx)
    sin_a = math.sin(rx)

    def rot_x(v):
        x, y, z = v
        return (x, y * cos_a - z * sin_a, y * sin_a + z * cos_a)

    positions, normals, uvs, indices = [], [], [], []
    for verts, norm in faces:
        base = len(positions)
        rn = rot_x(norm)
        for v, uv in zip(verts, face_uvs):
            rv = rot_x(v)
            positions.append((rv[0] + cx, rv[1] + cy, rv[2] + cz))
            normals.append(rn)
            uvs.append(uv)
        indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])
    return positions, normals, uvs, indices


def build_cabinet_glb(shelf_count: int, out_path: str):
    """Build a photorealistic PBR glTF 2.0 (.glb) file with embedded PNG textures in real meters."""
    black_wood_png = make_matte_black_wood_png()
    beech_png = make_beech_grain_png()
    wall_base_png, wall_emis_png = make_beech_lit_wall_png(shelf_count)
    display_png = make_digital_display_png()

    # Textures indices:
    # 0: black_wood, 1: beech_grain, 2: wall_base, 3: wall_emis, 4: display
    png_blobs = [black_wood_png, beech_png, wall_base_png, wall_emis_png, display_png]

    materials = [
        {   # 0: Matte black painted wood veneer
            "name": "MatteBlackVeneer",
            "pbrMetallicRoughness": {
                "baseColorTexture": {"index": 0},
                "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
                "metallicFactor": 0.05,
                "roughnessFactor": 0.72
            }
        },
        {   # 1: Natural honey beech wood shelves
            "name": "BeechWoodShelves",
            "pbrMetallicRoughness": {
                "baseColorTexture": {"index": 1},
                "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
                "metallicFactor": 0.02,
                "roughnessFactor": 0.56
            },
            "emissiveFactor": [0.10, 0.06, 0.02]
        },
        {   # 2: Interior beech walls with baked warm 3000K under-shelf light pools
            "name": "BeechInteriorLit",
            "pbrMetallicRoughness": {
                "baseColorTexture": {"index": 2},
                "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
                "metallicFactor": 0.02,
                "roughnessFactor": 0.62
            },
            "emissiveTexture": {"index": 3},
            "emissiveFactor": [0.85, 0.78, 0.65]
        },
        {   # 3: Unified matte-black aluminum door frame
            "name": "BlackAluminum",
            "pbrMetallicRoughness": {
                "baseColorFactor": [0.035, 0.038, 0.045, 1.0],
                "metallicFactor": 0.25,
                "roughnessFactor": 0.55
            }
        },
        {   # 4: Crystal-clear low-haze tempered glass
            "name": "CrystalGlass",
            "pbrMetallicRoughness": {
                "baseColorFactor": [0.06, 0.09, 0.12, 0.08],
                "metallicFactor": 0.15,
                "roughnessFactor": 0.04
            },
            "alphaMode": "BLEND"
        },
        {   # 5: Warm 3000K LED strip (door perimeter + under-shelves)
            "name": "WarmLED3000K",
            "pbrMetallicRoughness": {
                "baseColorFactor": [1.0, 0.92, 0.72, 1.0],
                "metallicFactor": 0.0,
                "roughnessFactor": 0.18
            },
            "emissiveFactor": [1.0, 0.76, 0.38]
        },
        {   # 6: Crisp digital thermometer readout
            "name": "DigitalDisplay",
            "pbrMetallicRoughness": {
                "baseColorTexture": {"index": 4},
                "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
                "metallicFactor": 0.1,
                "roughnessFactor": 0.15
            },
            "emissiveTexture": {"index": 4},
            "emissiveFactor": [1.0, 1.0, 1.0]
        },
        {   # 7: Dark matte-black hardware (handle / hinges)
            "name": "DarkHardware",
            "pbrMetallicRoughness": {
                "baseColorFactor": [0.045, 0.048, 0.055, 1.0],
                "metallicFactor": 0.35,
                "roughnessFactor": 0.45
            }
        }
    ]

    buckets = {i: {"pos": [], "norm": [], "uv": [], "idx": []} for i in range(len(materials))}

    def add(mat_idx, w, h, d, cx, cy, cz, rx=0.0):
        b = buckets[mat_idx]
        p, n, uv, ix = make_box_mesh(w, h, d, cx, cy, cz, rx)
        offset = len(b["pos"])
        b["pos"].extend(p)
        b["norm"].extend(n)
        b["uv"].extend(uv)
        b["idx"].extend([k + offset for k in ix])

    # Outer matte-black veneer cladding (full 200 cm sides & back, top fitted inside)
    add(0, 0.020, 2.00,  0.60, -0.290, 1.00,  0.0)
    add(0, 0.020, 2.00,  0.60,  0.290, 1.00,  0.0)
    add(0, 0.560, 2.00,  0.020, 0.0,   1.00, -0.290)
    add(0, 0.56,  0.022, 0.58,  0.0,   1.989, 0.01)
    add(0, 0.56,  0.055, 0.022, 0.0,   1.955, 0.289)

    # Interior beech walls with baked warm 3000K under-shelf light pools
    add(2, 0.008, 1.56, 0.54, -0.276, 1.16, 0.0)
    add(2, 0.008, 1.56, 0.54,  0.276, 1.16, 0.0)
    add(2, 0.552, 1.56, 0.008, 0.0,   1.16, -0.276)
    add(1, 0.552, 0.024, 0.54, 0.0,   0.37, 0.0)

    # Top-right digital readout
    add(3, 0.092, 0.038, 0.010, 0.19, 1.955, 0.301)
    add(6, 0.076, 0.028, 0.004, 0.19, 1.955, 0.306)

    # Handle-less Push-to-Open Bottom Drawer (34 cm zone) — unified matte black
    add(0, 0.596, 0.323, 0.020, 0.0, 0.1765, 0.288)
    # Subtle same-color raised molding strips around recessed center panel
    add(0, 0.540, 0.032, 0.006, 0.0, 0.314, 0.299)
    add(0, 0.540, 0.032, 0.006, 0.0, 0.039, 0.299)
    add(0, 0.032, 0.307, 0.006, -0.254, 0.1765, 0.299)
    add(0, 0.032, 0.307, 0.006,  0.254, 0.1765, 0.299)

    # Aluminum Glass Door + Front-Face Warm LED + LEFT 3-Piece Standoff C-Pull Handle + RIGHT Hinges
    dw, dh, f_t, f_d = 0.560, 1.588, 0.038, 0.028
    dy0 = 0.341
    add(3, f_t, dh, f_d, -dw / 2 + f_t / 2, dy0 + dh / 2, 0.288)
    add(3, f_t, dh, f_d,  dw / 2 - f_t / 2, dy0 + dh / 2, 0.288)
    add(3, dw - f_t * 2, f_t, f_d, 0.0, dy0 + dh - f_t / 2, 0.288)
    add(3, dw - f_t * 2, f_t, f_d, 0.0, dy0 + f_t / 2,      0.288)
    add(4, dw - f_t * 2, dh - f_t * 2, 0.006, 0.0, dy0 + dh / 2, 0.288)

    # Front-face perimeter LED halo (clear of handle)
    led_in = 0.026
    led_z = 0.288 + f_d / 2 + 0.002
    add(5, 0.007, dh - led_in * 2, 0.004, -dw / 2 + led_in, dy0 + dh / 2, led_z)
    add(5, 0.007, dh - led_in * 2, 0.004,  dw / 2 - led_in, dy0 + dh / 2, led_z)
    add(5, dw - led_in * 2, 0.007, 0.004, 0.0, dy0 + dh - led_in, led_z)
    add(5, dw - led_in * 2, 0.007, 0.004, 0.0, dy0 + led_in,      led_z)

    # LEFT 3-piece standoff C-pull door handle + RIGHT hinges
    hx, hy, hz = -dw / 2 + 0.011, dy0 + dh * 0.48, 0.288 + f_d / 2
    add(7, 0.012, 0.014, 0.030, hx, hy + 0.113, hz + 0.015)
    add(7, 0.012, 0.014, 0.030, hx, hy - 0.113, hz + 0.015)
    add(7, 0.014, 0.240, 0.014, hx, hy,         hz + 0.030)
    add(7, 0.008, 0.05, 0.016,  dw / 2 + 0.002, dy0 + dh * 0.14, 0.284)
    add(7, 0.008, 0.05, 0.016,  dw / 2 + 0.002, dy0 + dh * 0.86, 0.284)

    # Ceiling LED (rear edge)
    add(5, 0.44, 0.008, 0.015, 0.0, 1.926, -0.205)

    # 5 or 6 Identical Tilted Slatted Beech Shelves + Under-Shelf LEDs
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
        place_tilted(5, 0.46,  0.007, 0.014, 0.0, -0.013, -0.205)

    # Pack binary buffer (images first, then geometry)
    bin_data = bytearray()
    buffer_views = []
    images_gltf = []
    textures_gltf = []

    for blob in png_blobs:
        bv_idx = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": len(bin_data), "byteLength": len(blob)})
        bin_data.extend(blob)
        while len(bin_data) % 4 != 0:
            bin_data.append(0)
        img_idx = len(images_gltf)
        images_gltf.append({"bufferView": bv_idx, "mimeType": "image/png"})
        textures_gltf.append({"sampler": 0, "source": img_idx})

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

        # UVs
        uv_bytes = bytearray()
        for u, v in b["uv"]:
            uv_bytes.extend(struct.pack("<2f", u, v))
        bv_uv = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": len(bin_data), "byteLength": len(uv_bytes), "target": 34962})
        bin_data.extend(uv_bytes)
        acc_uv = len(accessors)
        accessors.append({
            "bufferView": bv_uv, "componentType": 5126, "count": len(b["uv"]), "type": "VEC2"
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
            "attributes": {"POSITION": acc_pos, "NORMAL": acc_norm, "TEXCOORD_0": acc_uv},
            "indices": acc_idx,
            "material": mat_idx
        })

    while len(bin_data) % 4 != 0:
        bin_data.append(0)

    gltf = {
        "asset": {"version": "2.0", "generator": "bakery-display-cabinet-pbr-glb"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": f"BakeryDisplayCabinet_{shelf_count}Shelves"}],
        "meshes": [{"primitives": primitives}],
        "materials": materials,
        "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
        "images": images_gltf,
        "textures": textures_gltf,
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
