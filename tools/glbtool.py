#!/usr/bin/env python3
"""Tiny glTF-binary (GLB) tool, stdlib only.

  glbtool.py make-cube out.glb            write a valid 1-mesh cube GLB (positions, normals, indices, PBR material)
  glbtool.py inspect in.glb [--max-tris N] [--max-bytes N] [--need-anim] [--need-skin]
      prints meshes/triangles/materials/animations/skins/bytes; exit 1 if a budget or need fails
"""
import json, struct, sys


def make_cube(path):
    P, N, I = [], [], []
    faces = [((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, 1, 0), (0, 0, -1)), ((0, 1, 0), (0, 0, 1), (1, 0, 0)),
             ((0, -1, 0), (0, 0, -1), (1, 0, 0)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (-1, 0, 0), (0, 1, 0))]
    for n, u, v in faces:
        base = len(P)
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            P.append(tuple(0.5 * (n[i] + su * u[i] + sv * v[i]) for i in range(3)))
            N.append(n)
        I += [base, base + 1, base + 2, base, base + 2, base + 3]
    pos = b"".join(struct.pack("<3f", *p) for p in P)
    nor = b"".join(struct.pack("<3f", *x) for x in N)
    idx = b"".join(struct.pack("<H", i) for i in I)
    idx += b"\0" * ((4 - len(idx) % 4) % 4)
    blob = pos + nor + idx
    g = {"asset": {"version": "2.0", "generator": "lp glbtool"}, "scene": 0, "scenes": [{"nodes": [0]}],
         "nodes": [{"mesh": 0, "name": "cube"}],
         "meshes": [{"name": "cube", "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2, "material": 0}]}],
         "materials": [{"name": "orange", "pbrMetallicRoughness": {"baseColorFactor": [1, 0.45, 0.1, 1], "metallicFactor": 0.1, "roughnessFactor": 0.5}}],
         "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pos), "target": 34962},
                         {"buffer": 0, "byteOffset": len(pos), "byteLength": len(nor), "target": 34962},
                         {"buffer": 0, "byteOffset": len(pos) + len(nor), "byteLength": len(I) * 2, "target": 34963}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": len(P), "type": "VEC3", "min": [-0.5] * 3, "max": [0.5] * 3},
                       {"bufferView": 1, "componentType": 5126, "count": len(N), "type": "VEC3"},
                       {"bufferView": 2, "componentType": 5123, "count": len(I), "type": "SCALAR"}]}
    js = json.dumps(g, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob))
    out += struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(blob), 0x004E4942) + blob
    open(path, "wb").write(out)


def read(path):
    data = open(path, "rb").read()
    magic, ver, length = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67 or ver != 2 or length != len(data):
        raise SystemExit("FAIL not a valid GLB v2 (magic/version/length)")
    jl, jt = struct.unpack_from("<II", data, 12)
    if jt != 0x4E4F534A:
        raise SystemExit("FAIL first chunk is not JSON")
    return json.loads(data[20:20 + jl]), len(data)


def inspect(path, a):
    g, size = read(path)
    tris = 0
    for m in g.get("meshes", []):
        for pr in m["primitives"]:
            acc = g["accessors"][pr["indices"]] if "indices" in pr else g["accessors"][pr["attributes"]["POSITION"]]
            tris += acc["count"] // 3
    info = {"meshes": len(g.get("meshes", [])), "triangles": tris, "materials": len(g.get("materials", [])),
            "animations": len(g.get("animations", [])), "skins": len(g.get("skins", [])), "bytes": size,
            "images": len(g.get("images", []))}
    print(json.dumps(info))
    bad = []
    if "--max-tris" in a and tris > int(a[a.index("--max-tris") + 1]):
        bad.append("triangles over budget")
    if "--max-bytes" in a and size > int(a[a.index("--max-bytes") + 1]):
        bad.append("file over budget")
    if "--need-anim" in a and not info["animations"]:
        bad.append("no animations")
    if "--need-skin" in a and not info["skins"]:
        bad.append("no skins")
    if info["meshes"] == 0:
        bad.append("no meshes")
    print("FAIL " + ", ".join(bad) if bad else "GLB OK")
    return 1 if bad else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "make-cube":
        make_cube(a[1]); print("wrote", a[1])
    elif a and a[0] == "inspect":
        sys.exit(inspect(a[1], a))
    else:
        print(__doc__); sys.exit(2)
