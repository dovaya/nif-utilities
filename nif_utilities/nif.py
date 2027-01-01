"""Read the structure of Skyrim LE and SE NIFs. Shared by all tools."""

import struct
from typing import NamedTuple


NIF_VERSION = 0x14020007  # 20.2.0.7
SKYRIM_LE_STREAM = 83
SKYRIM_SE_STREAM = 100

SHAPE_TYPES = {"NiTriShape", "NiTriStrips", "BSLODTriShape", "BSSegmentedTriShape"}
# Skyrim SE shapes, which hold their geometry themselves.
SE_SHAPE_TYPES = {
    "BSTriShape", "BSDynamicTriShape", "BSMeshLODTriShape", "BSSubIndexTriShape"
}


class NotSkyrim(Exception):
    pass


class Shape(NamedTuple):
    """A shape and the ids of the blocks that it refers to."""

    name: str
    data_id: int | None  # None if the shape holds its geometry itself
    shader_id: int
    alpha_id: int


class Reader:
    def __init__(self, data, offset=0, end=None):
        self.data = data
        self.offset = offset
        self.end = len(data) if end is None else end

    def skip(self, size):
        """Move past size bytes and return the offset where they start."""
        if self.offset + size > self.end:
            raise ValueError("NIF data is truncated or malformed")
        start = self.offset
        self.offset += size
        return start

    def read(self, fmt):
        fmt = "<" + fmt
        return struct.unpack_from(fmt, self.data, self.skip(struct.calcsize(fmt)))

    def u8(self):
        return self.read("B")[0]

    def u16(self):
        return self.read("H")[0]

    def u32(self):
        return self.read("I")[0]

    def text(self, length):
        start = self.skip(length)
        return bytes(self.data[start:start + length]).decode("cp1252", "replace")


class Nif:
    """The block list of a NIF: blocks are (type name, start, end) tuples."""

    def __init__(self, data):
        self.data = data
        newline = data.find(b"\n", 0, 128)
        if newline < 0 or not data.startswith(b"Gamebryo File Format"):
            raise NotSkyrim("not a Gamebryo NIF")

        reader = Reader(data, newline + 1)
        version = reader.u32()
        if version != NIF_VERSION:
            raise NotSkyrim(f"NIF version 0x{version:08X}")
        little_endian, _, block_count, stream = reader.read("BIII")
        if not little_endian or stream not in (SKYRIM_LE_STREAM, SKYRIM_SE_STREAM):
            raise NotSkyrim(f"stream {stream}")
        self.stream = stream

        for _ in range(3):  # author, process script, export script
            reader.skip(reader.u8())
        type_names = [reader.text(reader.u32()) for _ in range(reader.u16())]
        type_ids = reader.read(f"{block_count}H")
        self.sizes_offset = reader.offset
        sizes = reader.read(f"{block_count}I")
        string_count = reader.u32()
        reader.u32()  # longest string
        self.strings = [reader.text(reader.u32()) for _ in range(string_count)]
        reader.skip(reader.u32() * 4)  # groups

        self.blocks = []
        for type_id, size in zip(type_ids, sizes):
            start = reader.skip(size)
            # The top bit is a PhysX flag, not part of the index.
            self.blocks.append((type_names[type_id & 0x7FFF], start, start + size))

    def type_of(self, block_id):
        return self.blocks[block_id][0] if block_id < len(self.blocks) else None

    def reader(self, block_id):
        _, start, end = self.blocks[block_id]
        return Reader(self.data, start, end)

    def shapes(self):
        """Return a Shape for every shape block."""
        shapes = []
        for block_id, (block_type, _, _) in enumerate(self.blocks):
            if block_type not in SHAPE_TYPES | SE_SHAPE_TYPES:
                continue
            reader = self.reader(block_id)
            name_id = reader.u32()
            reader.skip(reader.u32() * 4)  # extra data
            # controller, flags, translation + rotation + scale, collision object
            reader.skip(4 + 4 + 52 + 4)
            if block_type in SE_SHAPE_TYPES:
                data_id = None
                reader.skip(16 + 4)  # bounding sphere, skin instance
            else:
                data_id = reader.u32()
                reader.skip(4)  # skin instance
                reader.skip(reader.u32() * 8)  # material names and extra data
                reader.skip(4 + 1)  # active material, material needs update
            shader_id = reader.u32()
            alpha_id = reader.u32()
            name = self.strings[name_id] if name_id < len(self.strings) else "(unnamed)"
            shapes.append(Shape(name, data_id, shader_id, alpha_id))
        return shapes
