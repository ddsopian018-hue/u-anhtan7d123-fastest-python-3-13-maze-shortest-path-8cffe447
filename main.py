import os

# Byte encoding after translation: open cell 0, visited-from-E 1,
# visited-from-S 2, wall 35 ('#'), row end 10 ('\n').  Keeping the
# newline in the flat grid (stride = columns + 1) makes it act as a
# wall, so left/right moves never wrap; one padding row of '#' above
# and below does the same for up/down moves off the grid.
_TRANS = bytes(0 if i == 46 else 2 if i == 83 else 1 if i == 69 else i
               for i in range(256))
# Reopen one side's visited cells (for the lean single-direction finish).
_REOPEN_E = bytes(0 if i == 1 else i for i in range(256))
_REOPEN_S = bytes(0 if i == 2 else i for i in range(256))


def solve(block):
    """Shortest S->E path length in one maze block, or -1."""
    nl = block.find(10)
    stride = nl + 1 if nl >= 0 else len(block) + 1
    s = block.find(83) + stride
    e = block.find(69) + stride
    pad = b"#" * stride
    g = bytearray(pad)
    g += block.translate(_TRANS)
    if block[-1] != 10:
        g.append(10)
    g += pad

    # Bidirectional BFS, expanding the smaller frontier one whole
    # level at a time.  The first edge found between the two visited
    # regions closes a shortest path: da/db are the frontier distances.
    fa = [s]
    fb = [e]
    na = []
    nb = []
    da = db = 0
    va = vb = 1
    st = stride
    forced = 0  # after a long corridor run, let the other side move
    while fa and fb:
        if va + vb > 12000:
            la = len(fa)
            lb = len(fb)
            wide = la >= 192 and lb >= 192
            corridor = (va > 4 * vb and la <= 32) or (vb > 4 * va and lb <= 32)
            if wide or corridor:
                # Both components are large (or one side is crawling a
                # corridor): a lean one-direction BFS, reopening the
                # other side's cells, beats paying the meeting check
                # on every neighbour.  Continue from the side that has
                # already visited more cells.
                if va >= vb:
                    g = g.translate(_REOPEN_E)
                    frontier, d, target = fa, da, e
                else:
                    g = g.translate(_REOPEN_S)
                    frontier, d, target = fb, db, s
                nxt = []
                while frontier:
                    app = nxt.append
                    d += 1
                    for p in frontier:
                        q = p - st
                        if not g[q]:
                            g[q] = 2
                            app(q)
                        q = p + st
                        if not g[q]:
                            g[q] = 2
                            app(q)
                        q = p - 1
                        if not g[q]:
                            g[q] = 2
                            app(q)
                        q = p + 1
                        if not g[q]:
                            g[q] = 2
                            app(q)
                    if g[target]:
                        return d
                    frontier, nxt = nxt, frontier
                    nxt.clear()
                return -1
        if forced == 1 or (forced == 0 and len(fa) <= len(fb)):
            forced = 0
            if len(fa) == 1:
                # Corridor: follow the single open neighbour directly
                # instead of paying a whole BFS level per step.
                p = fa[0]
                steps = 0
                while steps < 8192:
                    cnt = 0
                    last = 0
                    q = p - st
                    v = g[q]
                    if v < 2:
                        if v:
                            return da + db + 1
                        cnt = 1
                        last = q
                    q = p + st
                    v = g[q]
                    if v < 2:
                        if v:
                            return da + db + 1
                        cnt += 1
                        last = q
                    q = p - 1
                    v = g[q]
                    if v < 2:
                        if v:
                            return da + db + 1
                        cnt += 1
                        last = q
                    q = p + 1
                    v = g[q]
                    if v < 2:
                        if v:
                            return da + db + 1
                        cnt += 1
                        last = q
                    if cnt == 0:
                        return -1
                    if cnt > 1:
                        break
                    g[last] = 2
                    p = last
                    da += 1
                    va += 1
                    steps += 1
                fa[0] = p
                if cnt == 1:
                    forced = 2
                    continue
            va += len(fa)
            app = na.append
            da += 1
            for p in fa:
                q = p - st
                v = g[q]
                if v < 2:
                    if v:
                        return da + db
                    g[q] = 2
                    app(q)
                q = p + st
                v = g[q]
                if v < 2:
                    if v:
                        return da + db
                    g[q] = 2
                    app(q)
                q = p - 1
                v = g[q]
                if v < 2:
                    if v:
                        return da + db
                    g[q] = 2
                    app(q)
                q = p + 1
                v = g[q]
                if v < 2:
                    if v:
                        return da + db
                    g[q] = 2
                    app(q)
            fa, na = na, fa
            na.clear()
        else:
            forced = 0
            if len(fb) == 1:
                p = fb[0]
                steps = 0
                while steps < 8192:
                    cnt = 0
                    last = 0
                    q = p - st
                    v = g[q]
                    if not v:
                        cnt = 1
                        last = q
                    elif v == 2:
                        return da + db + 1
                    q = p + st
                    v = g[q]
                    if not v:
                        cnt += 1
                        last = q
                    elif v == 2:
                        return da + db + 1
                    q = p - 1
                    v = g[q]
                    if not v:
                        cnt += 1
                        last = q
                    elif v == 2:
                        return da + db + 1
                    q = p + 1
                    v = g[q]
                    if not v:
                        cnt += 1
                        last = q
                    elif v == 2:
                        return da + db + 1
                    if cnt == 0:
                        return -1
                    if cnt > 1:
                        break
                    g[last] = 1
                    p = last
                    db += 1
                    vb += 1
                    steps += 1
                fb[0] = p
                if cnt == 1:
                    forced = 1
                    continue
            vb += len(fb)
            app = nb.append
            db += 1
            for p in fb:
                q = p - st
                v = g[q]
                if not v:
                    g[q] = 1
                    app(q)
                elif v == 2:
                    return da + db
                q = p + st
                v = g[q]
                if not v:
                    g[q] = 1
                    app(q)
                elif v == 2:
                    return da + db
                q = p - 1
                v = g[q]
                if not v:
                    g[q] = 1
                    app(q)
                elif v == 2:
                    return da + db
                q = p + 1
                v = g[q]
                if not v:
                    g[q] = 1
                    app(q)
                elif v == 2:
                    return da + db
            fb, nb = nb, fb
            nb.clear()
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    answers = [str(solve(block)) for block in data.split(b"\n\n") if block]
    out_name = name.rsplit(".", 1)[0] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(answers) + "\n")


main()
