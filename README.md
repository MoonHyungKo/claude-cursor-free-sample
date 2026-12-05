# 정산·입금 대조 규칙 1종 (무료 샘플)

> 무료 샘플 3종 중 하나입니다 — ① [문의 자동 분류(n8n Lite)](https://github.com/MoonHyungKo/n8n-free-samples) · ② 정산 대조 규칙(Claude Code·Cursor, 이 저장소) · ③ [정산 대조 시트(30행 맛보기)](https://github.com/MoonHyungKo/settlement-free-sample).

AI(Claude Code·Cursor)에게 **"월말 정산 대조"를 시키는 규칙 파일 1개**와 그 규칙이 실제로 내놓는
**입력/기대 출력 1쌍**, 그리고 그 숫자를 **다시 계산해 확인하는 검사 스크립트**입니다.

유료 키트(규칙 8종 + 샘플 8쌍 + 검사 579항목)에서 **03번 규칙 하나만** 떼어 왔습니다.
돈을 내기 전에 "이게 무슨 물건인지"를 2분 안에 확인하시라고 올립니다.

---

## 1. 2분 확인 (설치 없이)

```bash
python3 check.py
```

```
==========================================================
정산 검산 — 직접 계산한 값
==========================================================
판매 670,000원 (6행) / 입금 500,000원 (5행) / 차액 170,000원
----------------------------------------------------------
통과 7 / 실패 0
전부 맞습니다 — 기대 출력의 숫자가 원본 CSV와 일치합니다.
```

- `samples/03-settlement-check.input.md` 의 표를 읽어 **합계·차액·미입금을 직접 계산**하고,
  `samples/03-settlement-check.output.md` 에 적힌 숫자와 대조합니다.
- **숫자를 하나 바꿔 보세요.** 기대 출력의 170,000을 130,000으로 고치면 `check.py`가 실패합니다.
  (통과만 하는 장식용 스크립트가 아니라는 뜻입니다.)

> Python 3만 있으면 됩니다. 인터넷, API 키, 유료 AI 구독 없이 돌아갑니다.
> Windows는 `python check.py`, macOS·Linux는 `python3 check.py`.

## 2. 이게 왜 필요한가

월말에 흔히 하는 일입니다.

- 판매 내역(주문 관리에서 내려받은 CSV)과 통장 입금 내역을 눈으로 맞춘다
- "이 주문은 입금됐나?"를 하나씩 찾는다
- 차액이 나오면 어디서 났는지 다시 처음부터 센다

사람이 이걸 하면 두 가지를 놓칩니다. **부분 입금**(220,000 팔고 200,000 들어온 건)과
**미입금**입니다. 둘 다 "차액"이라는 한 숫자로 뭉개지면 원인을 못 찾습니다.

이 규칙은 그 과정을 **정해진 출력 형식**으로 고정합니다.

| 출력 항목 | 내용 |
|---|---|
| 1. 합계 | 판매 합계(건수) · 입금 합계(건수) · 차액 — 계산식까지 함께 |
| 2. 금액이 다른 건 | 주문번호별 판매/입금/차이 |
| 3. 한쪽에만 있는 건 | 미입금 / 판매 기록 없음 |
| 4. 검산 | 차액 = (2의 합) + (3의 합) 인지 확인 |
| 5. 할 일 | 원인 확인이 필요한 건 (추측해서 채우지 않음) |

## 3. 들어 있는 것

```
rules/03-settlement-check.md          규칙 1종 (59줄, 8개 목차 고정)
samples/03-settlement-check.input.md  11월 정산 상황 + 판매/입금 CSV 2개
samples/03-settlement-check.output.md 기대 출력 (670,000 / 500,000 / 170,000)
check.py                              위 숫자를 다시 계산해 대조
verify_free_sample.py                 이 폴더 자체 검사 (49항목)
LICENSE                               사용 범위
```

## 4. 쓰는 법 (Claude Code 기준)

1. 이 폴더를 작업 폴더에 둡니다.
2. `rules/03-settlement-check.md` 의 맨 아래 **"이대로 붙여넣기"** 문장을 복사합니다.
3. AI에게 그 문장과 함께 내 판매·입금 CSV를 줍니다.
4. 나온 결과가 위 5개 항목 형식인지 확인합니다. 숫자가 이상하면 `check.py`로 같은 방식으로 검산합니다.

Cursor를 쓴다면 `rules/*.md` 대신 `.cursor/rules/*.mdc` 형식을 씁니다(유료 키트에 8종 모두 변환본 포함).

## 5. 이 규칙이 하지 않는 것

- **원본 파일을 고치지 않습니다.** 읽기만 합니다.
- **추측하지 않습니다.** 근거 없는 차이는 "원인 확인 필요"로 남깁니다.
- **세무·회계 판단을 하지 않습니다.** 부가세·수익인식은 사람이 정합니다.
- **AI의 판단을 검증하지 않습니다.** 검사하는 것은 형식과 숫자입니다.

## 6. 유료 키트 (같은 형식의 규칙 8종)

이 샘플은 8종 중 1종입니다. 유료 키트에는 주간 보고, 견적·청구, 회의 메모, 고객 답변,
콘텐츠 초안, 파일 정리, 납품 검수가 같은 형식으로 들어 있고, **샘플 8쌍과 검사 579항목**이 함께 갑니다.

- 구성·가격·검증 결과: [Gumroad — Claude Code & Cursor Work Kit (영문판 $19)](https://unisolm.gumroad.com/l/claude-cursor-work-kit) 에서 확인할 수 있습니다. 국문판은 크몽 등록 심사 중입니다.
- 이 저장소의 규칙과 유료 키트의 규칙은 **같은 원본**입니다. 샘플은 잘라 낸 것이 아니라 그대로입니다.

## 7. 라이선스

개인 업무와 회사 업무에 자유롭게 쓰고 고칠 수 있습니다.
**이 파일들을 다시 팔거나, 이름만 바꿔 상품으로 파는 것은 안 됩니다.** 자세한 것은 [LICENSE](LICENSE).

---

### English

One rule out of the paid kit (8 rules, 8 input/output pairs, 579 self-checks). It turns a month-end sales export and a bank export into totals, the exact gap, part payments and unpaid orders — and it proves the arithmetic instead of describing it.

```
python3 check.py
```

recomputes the sample from the CSV and compares it with the expected output. Change 170,000 to 130,000 in that output and the check fails, so the check is not decoration. Python 3 only: no account, no API key, no paid AI subscription. The other seven rules, the eight sample pairs and the verifier ship with the paid kit (English, $19): https://unisolm.gumroad.com/l/claude-cursor-work-kit

The other two free samples in this series: [n8n inquiry triage workflow](https://github.com/MoonHyungKo/n8n-free-samples) and [settlement reconciler sheet, 30 rows](https://github.com/MoonHyungKo/settlement-free-sample).
