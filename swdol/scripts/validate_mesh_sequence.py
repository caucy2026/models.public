#!/usr/bin/env python3
"""Check a native fixed-topology mesh sequence. Input NPZ: frames[N,V,3], faces[F,3], optional canonical_faces[F,3]."""
import argparse
import collections
import json
import sys
import numpy as np

def verify(path, use_bvh=False):
    data = np.load(path)
    x, f = data["frames"], data["faces"]
    assert x.ndim == 3 and x.shape[2] == 3 and len(x) > 0
    assert f.ndim == 2 and f.shape[1] == 3 and len(f) > 0
    assert np.isfinite(x).all() and f.min() >= 0 and f.max() < x.shape[1]
    assert np.all(f[:, 0] != f[:, 1]) and np.all(f[:, 1] != f[:, 2]) and np.all(f[:, 2] != f[:, 0])
    edges = collections.Counter(tuple(sorted((int(a), int(b)))) for tri in f for a, b in zip(tri, np.roll(tri, -1)))
    bad_edges = sum(v != 2 for v in edges.values())
    steps = np.linalg.norm(np.diff(x, axis=0), axis=2) * 1000
    result = dict(frames=len(x), vertices=x.shape[1], triangles=len(f), nonmanifold_edge_count=bad_edges,
                  max_adjacent_frame_vertex_step_mm=float(steps.max()) if steps.size else 0.0)
    if use_bvh:
        from mathutils.bvhtree import BVHTree
        canonical = data["canonical_faces"] if "canonical_faces" in data else f
        assert canonical.shape == f.shape
        failed = []
        for i, v in enumerate(x, 1):
            tree = BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)
            pairs = np.asarray(tree.overlap(tree), np.int32).reshape(-1, 2)
            pairs = pairs[pairs[:, 0] < pairs[:, 1]]
            a, b = canonical[pairs[:, 0]], canonical[pairs[:, 1]]
            pairs = pairs[~np.any(a[:, :, None] == b[:, None, :], axis=(1, 2))]
            if len(pairs):
                failed.append({"frame": i, "nonadjacent_self_pairs": len(pairs)})
        result["nonadjacent_self_failed_frames"] = failed
    result["scope"] = "native single mesh geometry only; not external contact, coverage, materials, or artistic acceptance"
    return result

def main():
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("sequence")
    p.add_argument("--bvh", action="store_true", help="requires Blender Python/mathutils")
    a = p.parse_args(args)
    r = verify(a.sequence, a.bvh)
    print(json.dumps(r, indent=2, ensure_ascii=False))
    return 1 if r["nonmanifold_edge_count"] or r.get("nonadjacent_self_failed_frames") else 0

if __name__ == "__main__":
    raise SystemExit(main())
