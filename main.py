import json, math, os

def med(a):
    a = sorted(a); n = len(a)
    return a[n // 2] if n % 2 else (a[n // 2 - 1] + a[n // 2]) / 2

def rm(y, w):
    h = w // 2; n = len(y); o = []
    for i in range(n):
        o.append(med(y[max(0, i - h):min(n, i + h + 1)]))
    return o

def clf(t, v):
    y = [math.log10(x) for x in v]
    n = len(t)
    s = sorted(y)
    cd = []
    for i in range(n - 1):
        g = s[i + 1] - s[i]
        if g >= 0.18 and 10 ** s[i] <= 0.3:
            cd.append((g, i))
    cut = None
    for g, i in cd:
        if med(s[:i + 1]) <= 0.4 * med(s[i + 1:]) and (cut is None or g > cut[0]):
            cut = (g, s[i])
    act = [i for i in range(n) if cut is None or y[i] > cut[1]]
    if len(act) < 15 or t[act[-1]] - t[act[0]] < 14:
        return "insufficient_data", None
    at = [t[i] for i in act]; ay = [y[i] for i in act]
    m = len(ay)
    tx = []; yx = []
    for i in range(m):
        nb = [ay[j] for j in range(max(0, i - 2), min(m, i + 3)) if j != i]
        gl = nb and abs(ay[i] - med(nb)) > 0.35 and max(nb) - min(nb) < 0.3
        if not gl:
            tx.append(at[i]); yx.append(ay[i])
    N = len(tx)
    if N == 0:
        return "insufficient_data", None
    P = [[0.0] * (N + 1) for _ in range(6)]
    for i in range(N):
        x = tx[i]; z = yx[i]
        for r, q in enumerate((1.0, x, z, x * x, x * z, z * z)):
            P[r][i + 1] = P[r][i] + q
    def sg(a, b):
        return tuple(P[r][b] - P[r][a] for r in range(6))
    def sf(S):
        nn, _, sy, _, _, syy = S
        return syy - sy * sy / nn if nn else 0.0
    def sq(S):
        nn, st, sy, stt, sty, syy = S
        den = nn * stt - st * st
        if den <= 1e-12:
            return sf(S)
        b = (nn * sty - st * sy) / den
        ic = (sy - b * st) / nn
        return max(0.0, syy - ic * sy - b * sty)
    def sl(S):
        nn, st, sy, stt, sty, syy = S
        den = nn * stt - st * st
        return (nn * sty - st * sy) / den if den > 1e-12 else 0.0
    bs = None; br = None
    for k in range(6, N - 6):
        if tx[k - 1] - tx[0] < 10 or tx[-1] - tx[k] < 14:
            continue
        es = sf(sg(0, k)) + sf(sg(k, N))
        er = sf(sg(0, k)) + sq(sg(k, N))
        if bs is None or es < bs[0]:
            bs = (es, k)
        if br is None or er < br[0]:
            br = (er, k)
    def ss(k):
        pre = yx[:k]; pm = med(pre)
        md = med([abs(z - pm) for z in pre]) or 0.005
        se = 1.25 * md * math.sqrt(1.0 / len(pre) + 1.0 / max(1, N - k))
        return pm, md, med(yx[k:]) - pm, se
    def ls(xs, ys):
        n = len(xs)
        if n < 2:
            return 0.0
        mx = sum(xs) / n; my = sum(ys) / n
        den = sum((x - mx) ** 2 for x in xs)
        return sum((xs[i] - mx) * (ys[i] - my) for i in range(n)) / den if den > 1e-12 else 0.0
    def ox(k):
        pm, md, _, _ = ss(k)
        R = med(yx[-5:]) - pm
        thr = pm + max(0.10 * R, 2.5 * md)
        r3 = rm(yx, 3)
        if r3[k] > thr:
            j = k
            while j > 0 and r3[j - 1] > thr and tx[j] - tx[j - 1] <= 7:
                j -= 1
            return (tx[j - 1] + tx[j]) / 2 if j > 0 else tx[0]
        for i in range(k, N - 2):
            if r3[i] > thr and r3[i + 1] > thr and r3[i + 2] > thr:
                return (tx[i - 1] + tx[i]) / 2
        return (tx[k - 1] + tx[k]) / 2
    def or_(k, spo):
        pm, md, _, _ = ss(k)
        r3 = rm(yx, 3)
        for i in range(6, N - 11):
            if tx[i - 1] - tx[0] < 10:
                continue
            sl_a = ls(tx[i:i + 6], r3[i:i + 6])
            sl_b = ls(tx[i - 6:i], r3[i - 6:i])
            if (sl_a > 0.7 * spo and sl_b < 0.5 * spo and
                    r3[i + 11] > pm + 0.7 * spo * (tx[i + 11] - tx[i])):
                return (tx[i - 1] + tx[i]) / 2
        return ox(k)
    def ee(k, pm):
        return sum(1 for z in yx[k:] if z > pm + 0.10) >= 7
    def cn(onset):
        af = [x for x in at if x >= onset]
        bf = [x for x in at if x < onset]
        return (len(af) >= 7 and at[-1] - onset >= 14 and len(bf) >= 6 and
                len(bf) > 1 and bf[-1] - bf[0] >= 10)
    def sp(post, off, pm):
        r5 = rm(post, 5)
        peak = max(r5)
        if peak - pm < 0.12:
            return None
        pend = med(post[-max(5, len(post) // 4):])
        if pend - pm > max(0.10, 0.5 * (peak - pm)):
            return None
        rf = rm(yx, 5)
        runs = 0
        i = 0
        while i < N:
            if rf[i] > pm + 0.12:
                j = i
                while j < N and rf[j] > pm + 0.12:
                    j += 1
                gok = all(tx[m + 1] - tx[m] <= 5 for m in range(i, j - 1))
                if (gok and j - i >= 3 and tx[j - 1] - tx[i] >= 2 and N - j >= 5 and
                        med(yx[j:j + 5]) <= pm + 0.10):
                    runs += 1
                i = j
            else:
                i += 1
        if runs >= 2:
            return None
        i = 0
        while i < len(post):
            if r5[i] > pm + 0.12:
                j = i
                while j < len(post) and r5[j] > pm + 0.12:
                    j += 1
                gok = all(tx[off + m + 1] - tx[off + m] <= 5
                             for m in range(i, j - 1))
                if (gok and j - i >= 3 and tx[off + j - 1] - tx[off + i] >= 2 and
                        off + i >= 6 and tx[off + i - 1] - tx[0] >= 10 and
                        N - (off + i) >= 7 and tx[-1] - tx[off + i] >= 14 and
                        len(post) - j >= 5 and
                        med(post[j:j + 5]) <= pm + 0.10):
                    return (tx[off + i - 1] + tx[off + i]) / 2
                i = j
            else:
                i += 1
        return None
    rise = False; k = None; spo = 0.0
    if br is not None and bs is not None:
        pmr, mdr, dr, _ = ss(br[1])
        slr = sl(sg(br[1], N)) * (tx[-1] - tx[br[1]])
        if (slr >= 0.18 and dr >= 0.05 and (bs[0] - br[0]) > 0.3 * bs[0] and
                ee(br[1], pmr)):
            rise = True; k = br[1]; spo = sl(sg(br[1], N))
    if not rise and bs is not None:
        pms, mds, ds, se = ss(bs[1])
        if ds >= max(0.06, 5 * se):
            rmp = rm(yx[:bs[1]], 3)
            recur = False
            i = 0
            while i < len(rmp):
                if rmp[i] > pms + ds - 0.05:
                    j = i
                    while j < len(rmp) and rmp[j] > pms + ds - 0.05:
                        j += 1
                    gok = all(tx[m + 1] - tx[m] <= 5 for m in range(i, j - 1))
                    if (gok and j - i >= 4 and tx[j - 1] - tx[i] >= 4 and
                            med(yx[i:j]) >= pms + ds - 0.05):
                        recur = True
                    i = j
                else:
                    i += 1
            if not recur:
                k = bs[1]
    if k is not None:
        pm, md, delta, _ = ss(k)
        post = yx[k:]
        sv = sp(post, k, pm)
        if sv is not None and cn(sv):
            return "spike_recovery", sv
        if rise:
            on = or_(k, spo)
            if cn(on):
                return "sustained_rise", on
        else:
            q = post[2 * len(post) // 3:]
            qs = sl(sg(k + 2 * len(post) // 3, N)) if len(q) > 1 else 0.0
            if (qs * (tx[-1] - tx[k + 2 * len(post) // 3]) >= 0.08 and
                    med(yx[-5:]) - pm >= 0.15 and ee(k, pm)):
                on = or_(k, sl(sg(k, N)))
                if cn(on):
                    return "sustained_rise", on
            on = ox(k)
            if cn(on):
                return "step_stable", on
    base = med(yx)
    sv = sp(yx, 0, base)
    if sv is not None:
        return "spike_recovery", sv
    r3 = rm(yx, 3)
    e = N - 1
    while e >= 0 and r3[e] > base + 0.12:
        e -= 1
    cnt = [i for i in range(e + 1, N) if yx[i] > base + 0.08]
    if 2 <= len(cnt) <= 5 and e >= 0:
        ft = tx[cnt[0]]
        pa = [a for a in at if a < ft]
        if pa and at[-1] - (pa[-1] + ft) / 2 < 7:
            el = max(r3[:e + 1]) if e >= 0 else base
            tm = med([yx[i] for i in cnt])
            dc = med([yx[i] for i in cnt[-2:]]) <= base + 0.08
            if el <= base + 0.12 and tm > base + 0.12 and not dc:
                return "insufficient_data", None
    return "no_change", None

def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outd, exist_ok=True)
    for fn in sorted(os.listdir(ind)):
        if not fn.endswith(".in"):
            continue
        with open(os.path.join(ind, fn), encoding="utf-8") as f:
            d = json.load(f)
        label, on = clf(d["timestamps"], d["values"])
        with open(os.path.join(outd, fn[:-3] + ".out"), "w", encoding="utf-8") as f:
            f.write(json.dumps({"label": label, "onset_time": on}) + "\n")

if __name__ == "__main__":
    main()
