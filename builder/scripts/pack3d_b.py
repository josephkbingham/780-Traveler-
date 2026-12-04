"""Per-part 3D asset from the Altium STEP (PC00781-05 rev B, no variations).
Output: work/board.b64 (gz: uint16 pos, uint32 idx, uint8 colour index per vertex) + work/board_meta.json
meta.parts[ref] = [triStart, triCount, x0,y0,z0,x1,y1,z1, side]  (side 'T' or 'B'), coords = Gerber mm."""
import numpy as np, json, re, gzip, base64, sys
import fast_simplification as fs
src, names_f, out_b64, out_meta = sys.argv[1:5]
d = np.load(src); V, F, C, P = d['V'], d['F'], d['C'], d['P']
names = [re.sub(r'PC00781-05_REV B_MODEL F$', '', n) for n in json.load(open(names_f))]
BOARD_TOP, BOARD_BOT = 0.0, -2.149

def colour(ref, z0, z1, h):
    p = re.match(r'[A-Z_]+', ref).group(0) if re.match(r'[A-Z_]+', ref) else ''
    if ref == 'Board': return (0.06, 0.36, 0.18)
    if p == 'TP': return (0.80, 0.62, 0.20)
    if p in ('R', 'RT'): return (0.13, 0.13, 0.14) if h < 2 else (0.80, 0.78, 0.70)
    if p == 'C': return (0.70, 0.55, 0.36) if h < 2.5 else (0.12, 0.22, 0.55)
    if p in ('U', 'Q', 'D'): return (0.15, 0.15, 0.16)
    if p == 'K': return (0.10, 0.14, 0.30)
    if p in ('L', 'T'): return (0.78, 0.52, 0.20)
    if p == 'H': return (0.72, 0.74, 0.77)
    if p == 'F': return (0.62, 0.62, 0.62)
    if p == 'J': return (0.88, 0.86, 0.80)
    return (0.55, 0.57, 0.60)

outV, outF, outC = [], [], []
parts = {}; off = 0; tri0 = 0
order = np.argsort(P, kind='stable')
bounds = np.searchsorted(P[order], np.arange(len(names) + 1))
for i, ref in enumerate(names):
    tri_ids = order[bounds[i]:bounds[i + 1]]
    if len(tri_ids) == 0: continue
    f = F[tri_ids]; u, inv = np.unique(f, return_inverse=True)
    v = V[u]; f = inv.reshape(-1, 3)
    # weld coincident vertices so the simplifier can collapse across STEP face seams
    key = np.round(v / 0.005).astype(np.int64)
    _, first, inv2 = np.unique(key, axis=0, return_index=True, return_inverse=True)
    v = v[first]; f = inv2.reshape(-1)[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    z0, z1 = v[:, 2].min(), v[:, 2].max()
    side = 'B' if z1 < -1.5 else 'T'   # body entirely under the board = bottom side
    # body height above/below the board face it sits on
    h = (z1 - BOARD_TOP) if side == 'T' else (BOARD_BOT - z0)
    n = len(f)
    target = 0.0
    if ref == 'Board': target = 0.6
    elif n > 4000: target = 0.9
    elif n > 1500: target = 0.8
    elif n > 400: target = 0.65
    elif n > 150: target = 0.45
    if target > 0:
        try:
            v2, f2 = fs.simplify(v.astype(np.float32), f.astype(np.int64), target_reduction=target)
            if len(f2) > 8: v, f = v2, f2
        except Exception as e:
            print('simplify failed', ref, e)
    # unshare vertices per triangle for flat shading consistency is not needed; keep indexed
    base = np.array(colour(ref, z0, z1, h))
    col = np.tile(base, (len(v), 1))
    if ref != 'Board':
        # leads / pins through or below the board read as tin
        lead = (v[:, 2] < BOARD_BOT - 0.05) if side == 'T' else (v[:, 2] > BOARD_TOP + 0.05)
        col[lead] = (0.74, 0.75, 0.77)
    outV.append(v); outF.append(f + off); outC.append(col)
    lo, hi = v.min(0), v.max(0)
    if ref != 'Board':
        parts[ref] = [int(tri0), int(len(f)), *[round(float(x), 2) for x in lo], *[round(float(x), 2) for x in hi], side] + ([1] if ((z1 - z0) < 0.1 or (side == 'T' and z1 < 0.5)) else [])   # 1 = no real body in the model
    off += len(v); tri0 += len(f)
V2 = np.vstack(outV).astype(np.float64); F2 = np.vstack(outF); C2 = np.vstack(outC)
pal, cidx = np.unique(np.round(C2, 2), axis=0, return_inverse=True)
lo = V2.min(0); hi = V2.max(0); sc = (hi - lo) / 65535
Q = np.round((V2 - lo) / sc).astype(np.uint16)
blob = Q.tobytes() + F2.astype(np.uint32).tobytes() + cidx.astype(np.uint8).tobytes()
gz = gzip.compress(blob, 9)
open(out_b64, 'w').write(base64.b64encode(gz).decode())
json.dump(dict(nv=len(V2), nf=len(F2), lo=lo.tolist(), sc=sc.tolist(), pal=pal.tolist(), parts=parts,
               board=[-6.35, -6.35, 374.65, 196.95], top=BOARD_TOP, bot=BOARD_BOT), open(out_meta, 'w'), separators=(',', ':'))
print('tris', len(F2), 'verts', len(V2), 'gz MB', round(len(gz) / 1e6, 2), 'parts', len(parts),
      'bottom', sum(1 for p in parts.values() if p[8] == 'B'), 'no-body', sum(1 for p in parts.values() if len(p) > 9))
