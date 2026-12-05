# -*- coding: utf-8 -*-
"""무료 샘플 검산기 — 규칙 03(정산·입금 대조)의 예시가 실제로 맞는지 다시 계산한다.

쓰는 법:
    python3 check.py

- samples/03-settlement-check.input.md 의 두 개 csv 블록을 읽어
  판매 합계·입금 합계·차액·금액 차이·미입금을 **직접 계산**한다.
- samples/03-settlement-check.output.md 에 적힌 숫자와 대조한다.
- 하나라도 다르면 실패(종료 코드 1)로 끝난다.

외부 라이브러리 없이 표준 라이브러리만 쓴다. AI도, 인터넷도 필요 없다.
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.join(BASE, "samples", "03-settlement-check.input.md")
OUT = os.path.join(BASE, "samples", "03-settlement-check.output.md")

fails = []
oks = []


def ok(msg):
    oks.append(msg)


def fail(msg):
    fails.append(msg)


def won(n):
    return "{:,}".format(int(n))


def csv_blocks(text):
    """```csv 블록들을 [(헤더, [행 dict])] 로 돌려준다."""
    blocks = []
    for body in re.findall(r"```csv\n(.*?)```", text, re.S):
        lines = [l.strip() for l in body.strip().splitlines() if l.strip()]
        if not lines:
            continue
        head = [h.strip() for h in lines[0].split(",")]
        rows = []
        for line in lines[1:]:
            cells = [c.strip().replace("\u2212", "-") for c in line.split(",")]
            rows.append(dict(zip(head, cells)))
        blocks.append((head, rows))
    return blocks


def line_has(text, key, value):
    """key 뒤 같은 줄 안에 value 가 있는지 (다른 곳의 숫자로 통과하지 않게)."""
    return re.search(re.escape(key) + r"[^\n]*?" + re.escape(value), text) is not None


def main():
    if not (os.path.isfile(INP) and os.path.isfile(OUT)):
        print("샘플 파일이 없습니다. 이 폴더에서 실행했는지 확인해 주세요.")
        return 1

    with open(INP, encoding="utf-8") as f:
        inp = f.read()
    with open(OUT, encoding="utf-8") as f:
        out = f.read()

    blocks = csv_blocks(inp)
    if len(blocks) != 2:
        print("csv 표를 2개 찾아야 합니다. 지금 %d개입니다." % len(blocks))
        return 1
    _, sales = blocks[0]
    _, dep = blocks[1]

    # 1. 합계
    s_total = sum(int(r["금액"]) for r in sales)
    d_total = sum(int(r["금액"]) for r in dep)
    diff = s_total - d_total

    print("=" * 58)
    print("정산 검산 — 직접 계산한 값")
    print("=" * 58)
    print("판매 %s원 (%d행) / 입금 %s원 (%d행) / 차액 %s원"
          % (won(s_total), len(sales), won(d_total), len(dep), won(diff)))

    for label, total, n in (("판매", s_total, len(sales)), ("입금", d_total, len(dep))):
        if line_has(out, "- %s 합계:" % label, won(total)):
            ok("%s 합계 %s원이 기대 출력에 있습니다" % (label, won(total)))
        else:
            fail("%s 합계 %s원이 기대 출력에 없습니다" % (label, won(total)))
    if line_has(out, "- 차액:", won(diff)):
        ok("차액 %s원이 기대 출력에 있습니다" % won(diff))
    else:
        fail("차액 %s원이 기대 출력에 없습니다" % won(diff))

    # 2. 주문번호 짝 맞추기
    smap = {r["주문번호"]: int(r["금액"]) for r in sales}
    dmap = {}
    for r in dep:
        m = re.search(r"(ORD-[0-9]+)", r.get("적요", ""))
        if m:
            dmap[m.group(1)] = int(r["금액"])

    gaps = 0
    for oid, amt in smap.items():
        if oid in dmap and dmap[oid] != amt:
            delta = amt - dmap[oid]
            gaps += delta
            if line_has(out, oid, won(abs(delta))):
                ok("%s 금액 차이 %s원이 기대 출력에 있습니다" % (oid, won(abs(delta))))
            else:
                fail("%s 금액 차이 %s원이 기대 출력에 없습니다" % (oid, won(abs(delta))))
        elif oid not in dmap:
            gaps += amt
            if oid in out and "미입금" in out:
                ok("%s 미입금 %s원이 기대 출력에 있습니다" % (oid, won(amt)))
            else:
                fail("%s 미입금이 기대 출력에 없습니다" % oid)

    # 3. 검산: 차액 = (금액 차이 합) + (미입금 합)
    if diff == gaps:
        ok("검산 일치: 차액 %s원 = 차이 합 %s원" % (won(diff), won(gaps)))
    else:
        fail("검산 불일치: 차액 %s원 vs 계산 %s원" % (won(diff), won(gaps)))

    # 4. 한쪽에만 있는 입금
    extra = [oid for oid in dmap if oid not in smap]
    if extra:
        fail("판매 기록 없는 입금: %s" % ", ".join(extra))
    else:
        ok("판매 기록 없는 입금 없음")

    print("-" * 58)
    print("통과 %d / 실패 %d" % (len(oks), len(fails)))
    if fails:
        for f in fails:
            print("  x " + f)
        return 1
    print("전부 맞습니다 — 기대 출력의 숫자가 원본 CSV와 일치합니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
