"""Build tiny Skyrim NIFs, so that no game files are needed in the repository."""

import struct

HAIR_TINT = 6
DECAL = 1 << 26
NONE = 0xFFFFFFFF


def make_nif(parts, stream=83):
    """Return a NIF with one shape per part.

    A part is (name, shader type, shader flags 1, alpha), where alpha is
    (flags, threshold), the name of an earlier part to share its alpha, or None.
    """
    shape_type = "BSDynamicTriShape" if stream == 100 else "NiTriShape"
    types = [shape_type, "BSLightingShaderProperty", "NiAlphaProperty"]
    blocks = []
    alpha_ids = {}
    for index, (name, shader_type, flags_1, alpha) in enumerate(parts):
        shape_id = len(blocks)
        if isinstance(alpha, tuple):
            alpha_ids[name] = shape_id + 2
        elif alpha is not None:
            alpha_ids[name] = alpha_ids[alpha]
        refs = struct.pack("<II", shape_id + 1, alpha_ids.get(name, NONE))
        shape = struct.pack("<II", index, 0) + bytes(60) + struct.pack("<I", NONE)
        if stream == 100:  # bounding sphere, skin; then an empty geometry
            shape += bytes(16) + struct.pack("<I", NONE) + refs + bytes(8 + 2 + 2 + 4 + 4 + 4)
        else:
            shape += struct.pack("<IIIIB", NONE, NONE, 0, 0, 0) + refs
        blocks.append((0, shape))
        blocks.append((1, struct.pack("<IIIIII", shader_type, NONE, 0, NONE, flags_1, 0)))
        if isinstance(alpha, tuple):
            blocks.append((2, struct.pack("<IIIHB", NONE, 0, NONE, *alpha)))

    def text(value):
        return struct.pack("<I", len(value)) + value.encode("cp1252")

    names = [part[0] for part in parts]
    return b"".join([
        b"Gamebryo File Format, Version 20.2.0.7\n",
        struct.pack("<IBIII", 0x14020007, 1, 12, len(blocks), stream),
        b"\x01\x00" * 3,
        struct.pack("<H", len(types)),
        *map(text, types),
        *(struct.pack("<H", type_id) for type_id, _ in blocks),
        *(struct.pack("<I", len(block)) for _, block in blocks),
        struct.pack("<II", len(names), max(map(len, names))),
        *map(text, names),
        struct.pack("<I", 0),
        *(block for _, block in blocks),
    ])
