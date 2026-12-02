# 방출 하한값(floor) 시험 덱 (77 K, 2026-12-03)

`atlas/RET/make_ret_floortest.py`로 `SONOS_RET_P160_77K.in`(-160)에서 만듦. 아직 돌리지 않음.

| 덱 | NITRIDECHARGE tau | retention MODELS | 목적 |
|---|---|---|---|
| SONOS_FLT_PFtau_77K.in | 있음 (1e-4 s) | pf.nitride | 지금 RET 덱과 같은 조건 (기준) |
| SONOS_FLT_PF_77K.in | 없음 | pf.nitride | PF는 켠 채 tau만 제거: 하한값이 tau에서 오는지 |
| SONOS_FLT_noPF_77K.in | 없음 | ^pf.nitride | 대조군 (방출 항 없음). 결과로는 쓰지 않음 |

RET 덱과 다른 점: retention을 1 s까지만 계산하고, 1 ms와 1 s에 .str 저장(`output ... sonos.rates` 추가). 읽기(part 2)는 없음.
noPF는 retention 직전 `solve init sonos`도 PF 없이 풀림(77 K에서는 정적 풀이의 PF가 결과를 바꾸지 않음, diag B1).

판정 (1 s .str의 nitride 안쪽 줄):
- PFtau = PF (자유전자 0.1~1e3 cm^-3, 갇힌 전자에 비례) 이고 noPF만 열평형(~1e-110) → 하한값은 pf.nitride에 붙어 있음, tau와 무관.
- PF에서 하한값이 사라짐 → tau 때문. PF는 유지하고 tau만 빼면 하한값 없이 온도 의존 PF로 retention 계산 가능.
