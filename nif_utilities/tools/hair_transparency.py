"""Stop hair in Skyrim LE NIFs from turning see-through.

Hair that uses alpha BLENDING is drawn as a translucent surface, which ambient
occlusion and other screen effects (ENB, for example) can draw through. This
tool switches hair to alpha TESTING only, so every pixel is solid or absent.

For each hair shape, in its NiAlphaProperty:
  * "Enable Blending" is switched off.
  * "Enable Testing" is switched on, with the test function "Greater".
  * A threshold of 0 means that there is none yet, so it is set to the given one
    (40 by default). Any other threshold is kept, unless the user forces the
    given one on all hair.
So flags 4845 become 4844. Strand edges get harder; that is the trade-off.

A hair shape is one whose shader type is Hair Tint, or that has the flag "Hair
Soft Lighting". Decals (eyebrows, for example) and all other shapes are left
alone. Nothing except the NiAlphaProperty is changed.
"""

import struct

from nif_utilities.nif import Nif
from nif_utilities.tools.base import CheckOption, NumberOption, Result, Tool


SHADER_TYPE_HAIR_TINT = 6
FLAGS_1_HAIR_SOFT_LIGHTING = 1 << 18
FLAGS_1_DECALS = (1 << 26) | (1 << 27)

ALPHA_BLENDING = 1 << 0
ALPHA_TESTING = 1 << 9
ALPHA_FUNCTION_MASK = 7 << 10
ALPHA_FUNCTION_GREATER = 4 << 10


def _is_hair(nif, shader_id):
    if nif.type_of(shader_id) != "BSLightingShaderProperty":
        return False
    reader = nif.reader(shader_id)
    shader_type = reader.u32()
    reader.skip(4)  # name
    reader.skip(reader.u32() * 4)  # extra data
    reader.skip(4)  # controller
    flags_1 = reader.u32()
    if flags_1 & FLAGS_1_DECALS:
        return False
    return (
        shader_type == SHADER_TYPE_HAIR_TINT
        or bool(flags_1 & FLAGS_1_HAIR_SOFT_LIGHTING)
    )


def _alpha_offset(nif, block_id):
    """Return the file offset of the flags; the threshold byte follows them."""
    reader = nif.reader(block_id)
    reader.skip(4)  # name
    reader.skip(reader.u32() * 4)  # extra data
    reader.skip(4)  # controller
    offset = reader.skip(3)
    if reader.offset != reader.end:
        raise ValueError(f"alpha block {block_id} has an unexpected data layout")
    return offset


def fix_hair(original, threshold=40, force=False):
    nif = Nif(original)
    data = bytearray(original)
    changes = []
    notes = []

    users = {}  # alpha block id -> [(shape name, is hair)]
    for shape in nif.shapes():
        hair = _is_hair(nif, shape.shader_id)
        if nif.type_of(shape.alpha_id) == "NiAlphaProperty":
            users.setdefault(shape.alpha_id, []).append((shape.name, hair))
        elif hair:
            notes.append(f"{shape.name}: hair without a NiAlphaProperty, left alone")

    for alpha_id, shapes in users.items():
        if not any(hair for _, hair in shapes):
            continue
        label = ", ".join(name for name, _ in shapes)
        if not all(hair for _, hair in shapes):
            notes.append(f"{label}: hair shares its alpha with other parts, left alone")
            continue
        offset = _alpha_offset(nif, alpha_id)
        flags, old_threshold = struct.unpack_from("<HB", data, offset)
        new_flags = flags & ~ALPHA_BLENDING & ~ALPHA_FUNCTION_MASK
        new_flags |= ALPHA_TESTING | ALPHA_FUNCTION_GREATER
        new_threshold = threshold if force or not old_threshold else old_threshold
        if (new_flags, new_threshold) != (flags, old_threshold):
            struct.pack_into("<HB", data, offset, new_flags, new_threshold)
            changes.append(
                f"{label}: flags {flags} -> {new_flags}, "
                f"threshold {old_threshold} -> {new_threshold}"
            )
    return Result(bytes(data), changes, notes)


TOOL = Tool(
    name="Hair Transparency Fix",
    description=(
        "Prevents hair from appearing transparent when ENB or other post-processing "
        "effects are used, by replacing alpha blending with alpha testing. Hair edges "
        "may appear slightly harder. Other parts of the mesh are not modified.\n\n"
        "Supported files: Skyrim LE (2011). Skyrim SE files are skipped."
    ),
    process=fix_hair,
    options=(
        NumberOption(
            key="threshold",
            label="Alpha threshold",
            help=(
                "Applied only to hair without an existing threshold (0). Higher values "
                "make hair appear thinner."
            ),
            minimum=1,
            maximum=255,
            default=40,
        ),
        CheckOption(key="force", label="Overwrite existing alpha thresholds"),
    ),
)
