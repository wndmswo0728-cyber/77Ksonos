# 방출 하한값(floor) 시험 덱 (77 K, 2026-12-03)

`atlas/RET/make_ret_floortest.py`로 `SONOS_RET_P160_77K.in`(-160)에서 만듦. 아직 돌리지 않음.

| 덱 | NITRIDECHARGE tau | retention MODELS | 목적 |
|---|---|---|---|
| SONOS_FLT_PFtau_77K.in | 있음 (1e-4 s) | pf.nitride | 지금 RET 덱과 같은 조건 (기준) |
| SONOS_FLT_PF_77K.in | 없음 | pf.nitride | PF는 켠 채 tau만 제거: 하한값이 tau에서 오는지 |
| SONOS_FLT_noPF_77K.in | 없음 | ^pf.nitride | 대조군 (방출 항 없음). 결과로는 쓰지 않음 |
| SONOS_FLT_PFB10_77K.in (2026-12-03 추가, 아직 안 돌림) | 없음, pf.b=1e10 | pf.nitride | PF와 같고 PF.B만 1e13 -> 1e10: 하한값이 PF.B를 따라가는지 |

RET 덱과 다른 점: retention을 1 s까지만 계산하고, 1 ms와 1 s에 .str 저장(`output ... sonos.rates` 추가). 읽기(part 2)는 없음.
noPF는 retention 직전 `solve init sonos`도 PF 없이 풀림(77 K에서는 정적 풀이의 PF가 결과를 바꾸지 않음, diag B1).

판정 (1 s .str의 nitride 안쪽 줄):
- PFtau = PF (자유전자 0.1~1e3 cm^-3, 갇힌 전자에 비례) 이고 noPF만 열평형(~1e-110) → 하한값은 pf.nitride에 붙어 있음, tau와 무관.
- PF에서 하한값이 사라짐 → tau 때문. PF는 유지하고 tau만 빼면 하한값 없이 온도 의존 PF로 retention 계산 가능.

결과 (PFtau/PF/noPF, results/atlas/RET_SONOS_FLOORTEST): PFtau = PF (tau 무관), 하한값 1.000e-3 /s는 pf.nitride를 켤 때만 생김.

PFB10 판정 (77 K에서 PF 공식 값은 ~1e-58 /s라 PF.B는 하한값에만 영향):
- 하한값이 PF.B에 비례 -> 방출 1e-6 /s, 질화막 자유전자 0.1~0.3 cm^-3 (PF의 1/1000), blocking 쪽 끝 줄 증가 1 s에 ~5e12 cm^-3
  (PF 4.7e15), Q(1 s)는 noPF(0.920775)에 가까움. 그러면 PF.B를 1/K, PF.BARRIER를 kT ln K만큼 낮추면 PF 공식 값은 그대로, 하한값만 1/K.
- PF와 똑같음 -> 하한값은 PF.B와 무관한 고정값. ATLAS 안에서 PF를 유지하며 피할 방법 없음 (Silvaco 문의).
