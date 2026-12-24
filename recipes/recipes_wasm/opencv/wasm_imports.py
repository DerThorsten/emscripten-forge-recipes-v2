"""Print what a linked WebAssembly side module leaves undefined, one name per
line: the names it imports and does not export itself (the address of one of
its own functions is an import too, "GOT.func"). llvm-nm -u shows nothing for
a linked module."""
import sys


def uleb(data, pos):
    value = shift = 0
    while True:
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        shift += 7
        if byte < 0x80:
            return value, pos


def name(data, pos):
    length, pos = uleb(data, pos)
    return data[pos:pos + length].decode(), pos + length


def limits(data, pos):
    flags, pos = uleb(data, pos)
    _, pos = uleb(data, pos)
    if flags & 1:
        _, pos = uleb(data, pos)
    return pos


data = open(sys.argv[1], "rb").read()
imports, exports = set(), set()
pos = 8  # magic number and version
while pos < len(data):
    section = data[pos]
    size, pos = uleb(data, pos + 1)
    if section == 2:  # imports
        count, p = uleb(data, pos)
        for _ in range(count):
            _, p = name(data, p)  # module: env, GOT.mem, GOT.func
            field, p = name(data, p)
            imports.add(field)
            kind = data[p]
            p += 1
            if kind == 0:  # function: type index
                _, p = uleb(data, p)
            elif kind == 1:  # table: element type, limits
                p = limits(data, p + 1)
            elif kind == 2:  # memory
                p = limits(data, p)
            elif kind == 3:  # global: value type, mutability
                p += 2
            elif kind == 4:  # tag: attribute, type index
                _, p = uleb(data, p + 1)
            else:
                sys.exit(f"unknown import kind {kind}")
    elif section == 7:  # exports
        count, p = uleb(data, pos)
        for _ in range(count):
            field, p = name(data, p)
            exports.add(field)
            _, p = uleb(data, p + 1)  # kind, index
    pos += size
print("\n".join(sorted(imports - exports)))
