# -*- coding: utf-8 -*-
"""무료 샘플 자체 검사.

A. 폴더 구성: README.md, LICENSE, rules/, samples/, check.py
B. 유료 키트와 동기화: rules/03 이 키트의 rules/03 과 **본문까지 같은가**
C. 검사 스크립트가 실제로 통과하는가 (subprocess)
D. README 의 숫자가 실제 계산값과 같은가 (670,000 / 500,000 / 170,000)
E. 공개해도 되는가: 개인정보·로컬 경로·키 패턴·과장 표현이 없는가

실행: python3 verify_free_sample.py
실패가 있으면 종료 코드 1.
"""
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(os.path.dirname(BASE), "2026-12-02-r4-claude-cursor-work-kit")

ok_count = 0
fails = []


def check(cond, label, detail=""):
    global ok_count
    if cond:
        ok_count += 1
    else:
        fails.append("%s%s" % (label, (" — " + detail) if detail else ""))


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def frontmatter(raw):
    m = re.match(r"^---\n(.*?)\n---\n", raw, re.S)
    if not m:
        return {}, raw
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, raw[m.end():]


def main():
    # ---------------------------------------------------------- A. 구성
    for rel in ("README.md", "LICENSE", "rules/03-settlement-check.md",
                "samples/03-settlement-check.input.md",
                "samples/03-settlement-check.output.md", "check.py"):
        check(os.path.isfile(os.path.join(BASE, rel)), "A 구성: %s" % rel)

    readme = read(os.path.join(BASE, "README.md"))
    check(readme.splitlines()[0].startswith("# "), "A README 첫 줄이 제목")
    check(len(readme.splitlines()) >= 40, "A README 분량", "%d줄" % len(readme.splitlines()))

    # 2분 확인 블록: 실제 출력과 같은 숫자를 보여야 한다
    check("python3 check.py" in readme, "A README 실행 명령")

    # ---------------------------------------------------------- B. 키트와 동기화
    # 공개 저장소로 clone 하면 유료 키트 폴더가 없다. 그때는 동기화 확인을 건너뛴다
    # (실패로 처리하면 구매자가 처음 실행할 때 빨간 글씨를 본다 — R3 와 같은 방식).
    src = os.path.join(KIT, "rules", "03-settlement-check.md")
    if not os.path.isdir(KIT):
        print("  · 유료 키트 폴더가 없어 동기화 확인은 건너뜁니다")
    if os.path.isfile(src):
        _, kit_body = frontmatter(read(src))
        _, sample_body = frontmatter(read(os.path.join(BASE, "rules", "03-settlement-check.md")))
        check(kit_body.strip() == sample_body.strip(), "B 규칙 본문이 유료 키트와 같음",
              "유료 키트 규칙을 고쳤으면 샘플도 다시 복사해야 합니다")
    elif os.path.isdir(KIT):
        check(False, "B 유료 키트를 찾음", "경로: %s" % KIT)

    inp = os.path.join(KIT, "samples", "03-settlement-check.input.md")
    if os.path.isfile(inp):
        check(read(inp) == read(os.path.join(BASE, "samples", "03-settlement-check.input.md")),
              "B 샘플 입력이 유료 키트와 같음")
    outp = os.path.join(KIT, "samples", "03-settlement-check.output.md")
    if os.path.isfile(outp):
        check(read(outp) == read(os.path.join(BASE, "samples", "03-settlement-check.output.md")),
              "B 샘플 출력이 유료 키트와 같음")

    # ---------------------------------------------------------- C. check.py 실행
    r = subprocess.run([sys.executable, "check.py"], cwd=BASE, capture_output=True, text=True)
    check(r.returncode == 0, "C check.py 통과", (r.stdout or "").strip().splitlines()[-1] if r.stdout.strip() else "")
    check("통과 7 / 실패 0" in r.stdout, "C check.py 항목 수 7", r.stdout[-80:])

    # ---------------------------------------------------------- D. README 숫자
    text = read(os.path.join(BASE, "samples", "03-settlement-check.output.md"))
    blocks = re.findall(r"```csv\n(.*?)```", read(os.path.join(BASE, "samples", "03-settlement-check.input.md")), re.S)
    totals = []
    for b in blocks:
        rows = [l for l in b.strip().splitlines()[1:] if l.strip()]
        totals.append(sum(int(l.split(",")[-1].strip().replace("\u2212", "-")) for l in rows))
    check(len(totals) == 2, "D csv 표 2개", "%d" % len(totals))
    if len(totals) == 2:
        s, d = totals
        for n in (s, d, s - d):
            shown = "{:,}".format(n)
            check(shown in text, "D 기대 출력에 %s" % shown)
            check(shown in readme, "D README에 %s" % shown)

    # ---------------------------------------------------------- E. 공개 가능성
    all_files = []
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [x for x in dirs if x != "__pycache__"]
        for f in files:
            if f.endswith((".md", ".py", ".txt")) or f == "LICENSE":
                all_files.append(os.path.join(root, f))
    check(len(all_files) >= 6, "E 파일 수", "%d" % len(all_files))

    bad_paths = re.compile(r"(/Users/[^\s]+|[A-Z]:\\\\Users\\\\|/home/[a-z]+/)")
    email = re.compile(r"[A-Za-z0-9._%+-]+@(?!example\.com)[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    phone = re.compile(r"01[016789][-.\s]?\d{3,4}[-.\s]?\d{4}")
    keyish = re.compile(r"(AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,})")
    overclaim = ["100%", "완벽", "보장", "무조건", "최고의", "업계 1위"]
    for p in all_files:
        t = read(p)
        rel = os.path.relpath(p, BASE)
        if rel == "verify_free_sample.py":
            continue
        check(not bad_paths.search(t), "E 로컬 경로: %s" % rel)
        check(not email.search(t), "E 이메일 의심: %s" % rel)
        check(not phone.search(t), "E 전화번호: %s" % rel)
        check(not keyish.search(t), "E 키 패턴: %s" % rel)
        hits = [w for w in overclaim if w in t] if rel != "check.py" else []
        # "보장하지 않습니다" 처럼 부정하는 문장은 통과시킨다(한 줄 단위로 본다)
        bad_lines = []
        for line in t.splitlines():
            for w in hits:
                if w in line and not any(k in line for k in ("않", "없", "금지", "안 됩")):
                    bad_lines.append(line.strip()[:50])
                    break
        check(not bad_lines, "E 과장 표현: %s" % rel, "; ".join(bad_lines[:2]))

    # ---------------------------------------------------------- 결과
    print("=" * 58)
    print("무료 샘플 검사 — 정산·입금 대조 규칙 1종")
    print("=" * 58)
    print("파일 %d개 · 통과 %d / 실패 %d" % (len(all_files), ok_count, len(fails)))
    if fails:
        for f in fails:
            print("  x " + f)
        return 1
    print("전 항목 통과")
    return 0


if __name__ == "__main__":
    sys.exit(main())
