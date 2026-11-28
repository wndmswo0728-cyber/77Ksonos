# TANOS P/E 덱 (V3)

- 덱: `V3/TANOS/77/TANOS_PE_77K.in`, `V3/TANOS/300/TANOS_PE_300K.in` (30번째 줄 `set temp=`만 다름)
- 만든 방법: V3 SONOS 덱(`../SONOS/77/SONOS_PE_77K.in`, 검증됨)에, 팀의 `TANOS.in`이 팀의 `SONOS_PRG_ERS.in`과
  다른 부분을 그대로 옮김. SONOS에서 고친 것(`../SONOS/CHANGES_KO.md`)은 모두 유지.

## 팀 TANOS.in에서 옮긴 것 (SONOS 덱 → TANOS 덱)

| 줄 | SONOS | TANOS | 이유 |
|---|---|---|---|
| 16 | `set toxide=sio2` | `#set toxide=sio2` | 팀 TANOS.in과 같음. 막는 산화막 물질을 이름으로 직접 씀 |
| 18 | `set cwf=4.05` | `set cwf=4.5` | 게이트 일함수 (TaN 4.5 eV, 팀 고정 파라미터) |
| 64 | `region 2 ... material=conductor` | `material=TaN` | 게이트 물질 TaN |
| 67 | `region 3 ... material=$toxide` | `material=Al2O3` | 막는 산화막 8 nm Al2O3 (팀 고정 파라미터) |
| 73 | `region 5 ... material=oxide` | `material=Sio2` | 터널 산화막 3 nm SiO2 (팀 TANOS.in 표기 그대로) |
| 85 | `doping uniform conc=1e21 n.type reg=2` | 주석 처리 | 게이트가 n+ 폴리가 아니라 금속(TaN) |
| 92, 94 | `material material=$toxide / oxide semiconductor ...` | `material material=Al2O3 / SiO2 semiconductor ...` | 영역 물질 이름에 맞춤. 값(`mc`, `mv`, `taun0` 등)과 `ni.min=1e-60`은 그대로 |
| 188 (Erase 램프 앞 `method`) | `dt.max=5e-12 dt.min=1e-25 cx.tol=1e-4` | 같은 줄에 `itlimit=50` 추가 | 팀 TANOS.in이 Erase 앞에 `method dt.min=1.0e-15 itlimit=50`을 넣음. `dt.min`은 이미 더 작은 1e-25라 `itlimit`만 옮김 |
| 출력 이름 | `SONOS_..._toxide_$toxide|` | `TANOS_..._toxide_Al2O3|` | 팀 TANOS.in 이름 규칙 (끝의 `_temp_$temp|`는 유지) |

## TANOS에서만 바꾼 읽기 범위

| 항목 | SONOS 덱 | TANOS 덱 | 이유 |
|---|---|---|---|
| PGM 읽기 | 0 → 6 V | 0 → 8 V | 팀 TANOS.in 읽기 범위(1 → 8 V). TANOS의 VT는 아직 모르므로 범위를 넓게 둠 |
| ERS 읽기 | 0 → 5 V | 0 → 7 V, 그리고 덱 끝에 0 → −2 V (`TANOS_ERSneg_...log`) | 팀 TANOS.in 읽기 범위(−2 → 7 V). TaN 게이트는 Erase가 더 깊게 되어 VT가 0 V 근처나 아래로 갈 수 있음. −2 V를 거치는 정적 읽기가 77 K에서 실패한 적이 있어서, 음의 방향은 따로 불러와 덱 맨 끝에서 읽음(실패해도 다른 결과에 영향 없음) |

## 확인

- `atlas/V3/check_deck.py`: 77 K, 300 K 덱 모두 문제 0개.
- SONOS 덱과 TANOS 덱의 코드 차이(주석 제외)는 위 표의 줄뿐이고, 이는 팀 SONOS_PRG_ERS.in → TANOS.in 차이와 같은 줄들.
- TANOS는 이 설정으로 돌린 적이 없음(SONOS만 검증). Al2O3는 유전율이 커서 같은 16 V에서 터널 산화막 전계가 SONOS보다 크므로
  Program/Erase가 더 빠르게 진행될 수 있다.
