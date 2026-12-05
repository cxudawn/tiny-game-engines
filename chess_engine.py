import json, os, random, urllib.request as ur

SQ = [i for i in range(128) if not i & 0x88]
KN = (-33,-31,-18,-14,14,18,31,33)
KG = (-17,-16,-15,-1,1,15,16,17)
DI = (-17,-15,15,17)
OR = (-16,-1,1,16)
V = (0,100,320,330,500,975,0,0,0,100,320,330,500,975,0)
PM = {
    1: (0,0,0,0,50,50,50,50,10,10,20,30,5,5,10,25,0,0,0,20,5,-5,-10,0,5,10,10,-15,0,0,0,0),
    2: (-50,-40,-30,-30,-40,-10,0,-20,-30,0,10,15,-30,5,15,20,-30,0,15,20,-20,5,10,15,-40,-20,0,0,-50,-40,-30,-30),
    3: (-20,-10,-10,-10,-10,5,10,10,-10,5,5,10,-10,0,10,10,-10,5,5,5,-10,0,5,5,-10,0,0,0,-20,-10,-10,-10),
    4: (0,) * 32,
    5: (0,) * 32,
    6: (-30,-40,-40,-50,-30,-40,-40,-50,-30,-40,-40,-50,-20,-30,-30,-40,-10,-20,-20,-20,20,20,0,0,20,30,10,0,20,30,10,0),
}
PE = {
    1: (0,0,0,0,60,60,65,70,40,40,45,50,25,25,30,35,15,15,18,22,8,8,10,12,5,5,5,5,0,0,0,0),
    6: (-50,-30,-30,-30,-30,-30,-30,-50,-30,-10,0,0,-30,-10,20,30,-30,10,30,40,-30,20,40,50,-50,-30,-30,-30,-50,-30,-30,-30),
}
for _k in (2,3,4,5):
    PE[_k] = PM[_k]
P = [[None] * 15 for _ in range(2)]
for _ph, _src in ((0, PM), (1, PE)):
    for _pc in range(1, 7):
        _t = _src[_pc]
        _w = [0] * 128
        for _r in range(8):
            for _f in range(8):
                _w[_r * 16 + _f] = _t[_r * 4 + min(_f, 7 - _f)]
        P[_ph][_pc] = _w
        P[_ph][_pc + 8] = [_w[(7 - (i >> 4)) * 16 + (i & 7)] for i in range(128)]

_r = random.Random(20261117)
ZP = [[_r.getrandbits(64) for _ in range(128)] for _ in range(15)]
ZC = [_r.getrandbits(64) for _ in range(16)]
ZS = _r.getrandbits(64)

B = [0] * 128
S = C = HM = Z = 0
EP = -1
KQ = [116, 4]
U = []


def fen(s):
    global S, C, EP, HM, Z
    parts = s.split()
    B[:] = [0] * 128
    r = f = 0
    for ch in parts[0]:
        if ch == "/":
            r += 1
            f = 0
        elif ch.isdigit():
            f += int(ch)
        else:
            pc = "pnbrqk".index(ch.lower()) + 1 + (8 if ch.islower() else 0)
            B[r * 16 + f] = pc
            if pc == 6:
                KQ[0] = r * 16 + f
            elif pc == 14:
                KQ[1] = r * 16 + f
            f += 1
    S = 0 if parts[1] == "w" else 1
    C = 0
    for ch, bit in (("K",1),("Q",2),("k",4),("q",8)):
        if ch in parts[2]:
            C |= bit
    EP = -1
    if parts[3] != "-":
        EP = (8 - int(parts[3][1])) * 16 + (ord(parts[3][0]) - 97)
    HM = int(parts[4])
    Z = 0
    for i in SQ:
        if B[i]:
            Z ^= ZP[B[i]][i]
    Z ^= ZC[C]
    if S:
        Z ^= ZS


def at(sq, by):
    for d in ((15, 17) if by == 0 else (-15, -17)):
        t = sq + d
        if not t & 0x88 and B[t] == (1 if by == 0 else 9):
            return True
    for dirs, want in ((KN, 2), (KG, 6)):
        for d in dirs:
            t = sq + d
            if not t & 0x88 and B[t] == (want if by == 0 else want + 8):
                return True
    for dirs, kinds in ((DI, (3, 5)), (OR, (4, 5))):
        for d in dirs:
            t = sq + d
            while not t & 0x88:
                pc = B[t]
                if pc:
                    if (pc > 8) == (by == 1) and (pc & 7) in kinds:
                        return True
                    break
                t += d
    return False


def gen(caps=False):
    mv = []
    for i in SQ:
        pc = B[i]
        if not pc or (pc > 8) != (S == 1):
            continue
        k = pc & 7
        if k == 1:
            row = i >> 4
            step = -16 if S == 0 else 16
            home = 6 if S == 0 else 1
            last = 1 if S == 0 else 6
            for df in (-1, 1):
                t = i + step + df
                if t & 0x88:
                    continue
                tp = B[t]
                if tp and (tp > 8) != (S == 1):
                    if row == last:
                        for pr in (5, 2, 3, 4):
                            mv.append(i | t << 7 | pr << 14)
                    else:
                        mv.append(i | t << 7)
                elif not tp and t == EP:
                    mv.append(i | t << 7)
            one = i + step
            if not B[one]:
                if row == last:
                    for pr in (5, 2, 3, 4):
                        mv.append(i | one << 7 | pr << 14)
                elif not caps:
                    mv.append(i | one << 7)
                    if row == home and not B[i + 2 * step]:
                        mv.append(i | (i + 2 * step) << 7)
        elif k == 2 or k == 6:
            for d in (KN if k == 2 else KG):
                t = i + d
                if t & 0x88:
                    continue
                tp = B[t]
                if not tp:
                    if not caps:
                        mv.append(i | t << 7)
                elif (tp > 8) != (S == 1):
                    mv.append(i | t << 7)
            if k == 6 and not caps:
                home = 116 if S == 0 else 4
                if i == home:
                    for bit, emp, rf, to in ((1, (117, 118), 119, 118), (2, (115, 114, 113), 112, 114), (4, (5, 6), 7, 6), (8, (3, 2, 1), 0, 2)):
                        if (C & bit) and (bit < 4) == (S == 0) and B[rf] == (4 if S == 0 else 12) and all(not B[e] for e in emp) and not at(home, 1 - S) and not at((home + to) // 2, 1 - S) and not at(to, 1 - S):
                            mv.append(home | to << 7)
        else:
            dirs = DI if k == 3 else OR if k == 4 else KG
            for d in dirs:
                t = i + d
                while not t & 0x88:
                    tp = B[t]
                    if not tp:
                        if not caps:
                            mv.append(i | t << 7)
                    else:
                        if (tp > 8) != (S == 1):
                            mv.append(i | t << 7)
                        break
                    t += d
    return mv


CM = [15] * 128
CM[116] = 12; CM[112] = 13; CM[119] = 14; CM[4] = 3; CM[0] = 7; CM[7] = 11


def mk(m):
    global S, C, EP, HM, Z
    f = m & 127
    t = (m >> 7) & 127
    pr = (m >> 14) & 7
    pc = B[f]
    cap = B[t]
    ec = -1
    if (pc & 7) == 1 and t == EP and not cap and (f & 7) != (t & 7):
        ec = t + 16 if S == 0 else t - 16
        cap = B[ec]
    U.append((m, cap, C, EP, HM, Z))
    Z ^= ZC[C]
    if ec >= 0:
        B[ec] = 0
        Z ^= ZP[cap][ec]
    elif cap:
        Z ^= ZP[cap][t]
    B[f] = 0
    Z ^= ZP[pc][f]
    placed = pr + (8 if S else 0) if pr else pc
    B[t] = placed
    Z ^= ZP[placed][t]
    if (pc & 7) == 6:
        KQ[S] = t
        if t - f == 2:
            rf, rt = f + 3, f + 1
        elif f - t == 2:
            rf, rt = f - 4, f - 1
        else:
            rf = -1
        if rf >= 0:
            rook = B[rf]
            B[rf] = 0
            B[rt] = rook
            Z ^= ZP[rook][rf] ^ ZP[rook][rt]
    C &= CM[f] & CM[t]
    Z ^= ZC[C]
    EP = -1
    if (pc & 7) == 1 and abs(t - f) == 32:
        EP = (f + t) // 2
    HM = 0 if (pc & 7) == 1 or cap else HM + 1
    S = 1 - S
    Z ^= ZS


def un():
    global S, C, EP, HM, Z
    m, cap, C, EP, HM, Z = U.pop()
    S = 1 - S
    f = m & 127
    t = (m >> 7) & 127
    pr = (m >> 14) & 7
    placed = B[t]
    pc = (1 if S == 0 else 9) if pr else placed
    if (pc & 7) == 6:
        KQ[S] = f
        if t - f == 2:
            rf, rt = f + 3, f + 1
        elif f - t == 2:
            rf, rt = f - 4, f - 1
        else:
            rf = -1
        if rf >= 0:
            B[rf] = B[rt]
            B[rt] = 0
    B[f] = pc
    B[t] = 0
    if cap:
        if (pc & 7) == 1 and (f & 7) != (t & 7) and t == EP:
            B[t + 16 if S == 0 else t - 16] = cap
        else:
            B[t] = cap





MATE = 100000
INF = 200000


def ev():
    mg = eg = ph = 0
    p0, p1 = P[0], P[1]
    for i in SQ:
        pc = B[i]
        if not pc:
            continue
        ph += (0,0,1,1,2,4,0)[pc & 7]
        if pc < 8:
            mg += V[pc] + p0[pc][i]
            eg += V[pc] + p1[pc][i]
        else:
            mg -= V[pc] + p0[pc][i]
            eg -= V[pc] + p1[pc][i]
    sc = (mg * ph + eg * (24 - ph)) // 24
    return sc if S == 0 else -sc


ND = BG = 0
TT = {}
KL = [0] * 128
HS = [[0] * 128 for _ in range(15)]
PH = set()
GK = set()


class Abort(Exception):
    pass


def msc(m, tm, ply):
    f = m & 127
    t = (m >> 7) & 127
    if m == tm:
        return 1 << 30
    cap = B[t]
    if cap:
        return (1 << 29) + V[cap] * 16 - (B[f] & 7)
    if (B[f] & 7) == 1 and t == EP and (f & 7) != (t & 7):
        return (1 << 29) + 1599
    pr = (m >> 14) & 7
    if pr:
        return (1 << 28) + pr
    if m == KL[ply]:
        return 1 << 27
    return HS[B[f]][t]


def qs(a, b, ply):
    global ND
    ND += 1
    if ND > BG:
        raise Abort
    ck = at(KQ[S], 1 - S)
    if ck:
        stand = -INF
    else:
        stand = ev()
        if stand >= b:
            return b
        if stand > a:
            a = stand
    if ply >= 32 and not ck:
        return a
    mv = gen(not ck)
    mv.sort(key=lambda m: msc(m, 0, 0), reverse=True)
    seen = 0
    for m in mv:
        mk(m)
        if at(KQ[1 - S], S):
            un()
            continue
        seen += 1
        vic = U[-1][1]
        if not ck and vic and stand + V[vic] + 200 < a:
            un()
            continue
        sc = -qs(-b, -a, ply + 1)
        un()
        if sc >= b:
            return b
        if sc > a:
            a = sc
    if ck and not seen:
        return -MATE + ply
    return a


def sr(d, a, b, ply, nok):
    global ND, S, EP, Z
    ND += 1
    if ND > BG:
        raise Abort
    if Z in PH or Z in GK:
        return 0
    if HM >= 100:
        return 0
    if d <= 0:
        return qs(a, b, ply)
    ed, fl, es, tm = TT.get(Z, (0, 0, 0, 0))
    if ed >= d and ply > 0:
        if fl == 0:
            return es
        if fl == 1:
            a = max(a, es)
        else:
            b = min(b, es)
        if a >= b:
            return es
    a0 = a
    ck = at(KQ[S], 1 - S)
    if ck:
        d += 1
    stat = None
    if nok and not ck and d >= 3 and b < MATE - 1000:
        if any(B[i] and (B[i] & 7) not in (1, 6) and (B[i] > 8) == (S == 1) for i in SQ):
            stat = ev()
            if stat >= b:
                sep = EP
                EP = -1
                S = 1 - S
                Z ^= ZS
                sc = -sr(d - 3 - (d > 6), -b, -b + 1, ply + 1, False)
                S = 1 - S
                Z ^= ZS
                EP = sep
                if sc >= b:
                    return b
    if stat is None and d <= 2 and not ck:
        stat = ev()
    mv = gen()
    mv.sort(key=lambda m: msc(m, tm, ply), reverse=True)
    best = -INF
    bm = 0
    seen = 0
    PH.add(Z)
    for idx, m in enumerate(mv):
        mk(m)
        if at(KQ[1 - S], S):
            un()
            continue
        seen += 1
        quiet = not U[-1][1] and not (m >> 14)
        if stat is not None and seen > 1 and quiet and stat + 160 * d <= a:
            un()
            continue
        if idx == 0:
            sc = -sr(d - 1, -b, -a, ply + 1, True)
        else:
            red = 0
            if d >= 3 and idx >= 3 and quiet and not ck:
                red = 1 + (1 if idx >= 6 else 0)
            sc = -sr(d - 1 - red, -a - 1, -a, ply + 1, True)
            if red and sc > a:
                sc = -sr(d - 1, -a - 1, -a, ply + 1, True)
            if a < sc < b:
                sc = -sr(d - 1, -b, -a, ply + 1, True)
        un()
        if sc > best:
            best = sc
            bm = m
        if sc > a:
            a = sc
            if a >= b:
                if quiet:
                    KL[ply] = m
                    HS[B[m & 127]][(m >> 7) & 127] += d * d
                break
    PH.discard(Z)
    if not seen:
        return -MATE + ply if ck else 0
    if best > -INF:
        fl = 2 if best <= a0 else 1 if best >= b else 0
        TT[Z] = (d, fl, best, bm)
    return best


def uci(m):
    f = m & 127
    t = (m >> 7) & 127
    s = "abcdefgh"[f & 7] + str(8 - (f >> 4)) + "abcdefgh"[t & 7] + str(8 - (t >> 4))
    pr = (m >> 14) & 7
    if pr:
        s += "nbrq"[pr - 2]
    return s


def pick(fs, legal_uci, mno):
    global ND, BG, TT
    fen(fs)
    GK.add(Z)
    mv = []
    for m in gen():
        mk(m)
        if not at(KQ[1 - S], S) and uci(m) in legal_uci:
            mv.append(m)
        un()
    if not mv:
        return next(iter(legal_uci))
    if len(mv) == 1:
        return uci(mv[0])
    BG = 190000 if mno < 40 else 130000
    ND = 0
    if len(TT) > 300000:
        TT = {}
    best = mv[0]
    d = 1
    try:
        while d <= 64:
            a = -INF
            cur = best
            ordered = [best] + [m for m in mv if m != best] if d > 1 else mv
            for idx, m in enumerate(ordered):
                mk(m)
                if idx == 0:
                    sc = -sr(d - 1, -INF, INF, 1, True)
                else:
                    sc = -sr(d - 1, -a - 1, -a, 1, True)
                    if sc > a:
                        sc = -sr(d - 1, -INF, -a, 1, True)
                un()
                if sc > a:
                    a = sc
                    cur = m
            best = cur
            if a > MATE - 1000:
                break
            d += 1
    except Abort:
        pass
    return uci(best)


URL = os.environ.get("MAKEFUN_ENV_URL", "")


def post(path, body):
    req = ur.Request(URL + path, data=json.dumps(body).encode(), headers={"content-type": "application/json"})
    return json.load(ur.urlopen(req))


def main():
    if not URL:
        return
    cur = None
    mno = 0
    while True:
        g = post("/game", {})
        if g["status"] == "done":
            print(g["wins"], g["draws"], g["losses"])
            return
        while g["status"] == "your_move":
            if g["game"] != cur:
                cur = g["game"]
                GK.clear()
                mno = 0
            mno += 1
            mv = pick(g["fen"], set(g["legal_moves"]), mno)
            g = post("/move", {"game": g["game"], "move": mv})
        print(g["game"], g["outcome"], g["reason"])


if __name__ == "__main__":
    main()
