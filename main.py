import os


def main():
    g = os.environ.get
    id_ = g("MAKEFUN_INPUT_DIR") or "/input"
    od = g("MAKEFUN_OUTPUT_DIR") or "/output"
    fn = os.listdir(id_)[0]
    ob = getattr(os, "O_BINARY", 0)

    fd = os.open(id_ + "/" + fn, os.O_RDONLY | ob)
    data = os.read(fd, 65536)
    os.close(fd)
    if data and data[-1] != 10:
        data += b"\n"

    # Map {U,U2,U',R,R2,R',F,F2,F'} to bytes 0..8 and strip counts/spaces in C.
    lines = (
        data[data.index(10) + 1:]
        .replace(b"U2", b"\x01").replace(b"U'", b"\x02")
        .replace(b"R2", b"\x04").replace(b"R'", b"\x05")
        .replace(b"F2", b"\x07").replace(b"F'", b"\x08")
        .translate(bytes.maketrans(b"URF", b"\x00\x03\x06"), b" 01234567")
        .splitlines()
    )

    # Unified 10x9 table: st[pm * 9 + m] is 0..5 (base-6 relative step digit) for
    # different faces, 10+merged_move (10..18) or 19 (cancel) for same face; row 9
    # is the empty-stack sentinel (all 0 -> append).
    st = (
        b"\x0b\x0c\x13\x00\x01\x02\x03\x04\x05"
        b"\x0c\x13\x0a\x00\x01\x02\x03\x04\x05"
        b"\x13\x0a\x0b\x00\x01\x02\x03\x04\x05"
        b"\x03\x04\x05\x0e\x0f\x13\x00\x01\x02"
        b"\x03\x04\x05\x0f\x13\x0d\x00\x01\x02"
        b"\x03\x04\x05\x13\x0d\x0e\x00\x01\x02"
        b"\x00\x01\x02\x03\x04\x05\x11\x12\x13"
        b"\x00\x01\x02\x03\x04\x05\x12\x13\x10"
        b"\x00\x01\x02\x03\x04\x05\x13\x10\x11"
        b"\x00\x00\x00\x00\x00\x00\x00\x00\x00"
    )
    bas = (0, 0, 0, 0, 0, 648, 4536, 27864)
    out = bytearray(b"0\n" * len(lines))
    tbl = None
    oi = 0

    for s in lines:
        while s:
            pm = s[0]
            v = pm % 3
            for m in s[1:]:
                d = st[pm * 9 + m]
                if d > 5:
                    stk = [9]
                    for x in s:
                        r = st[stk[-1] * 9 + x]
                        if r < 6:
                            stk.append(x)
                        elif r == 19:
                            stk.pop()
                        else:
                            stk[-1] = r - 10
                    s = stk[1:]
                    break
                v = v * 6 + d
                pm = m
            else:
                ln = len(s)
                if ln <= 3:
                    out[oi] = 48 + ln
                else:
                    if tbl is None:
                        tp = (g("MAKEFUN_BOT_DIR") or os.path.dirname(os.path.abspath(__file__))) + "/d.txt"
                        tfd = os.open(tp, os.O_RDONLY | ob)
                        tbl = os.read(tfd, 167832)
                        while len(tbl) < 167832:
                            tbl += os.read(tfd, 167832 - len(tbl))
                        os.close(tfd)
                    out[oi] = tbl[bas[ln] + v]
                break
        oi += 2

    ofd = os.open(od + "/" + fn[:-3] + ".out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC | ob, 0o644)
    os.write(ofd, out)
    os.close(ofd)


main()
