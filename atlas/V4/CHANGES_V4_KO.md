# V4 덱: SONOS · TANOS · TANS, 300 K · 77 K

## 0. 파일과 실행

| 소자 | 300 K | 77 K | 팀 원본 |
|---|---|---|---|
| SONOS | `V4/SONOS/300/SONOS_300K.in` | `V4/SONOS/77/SONOS_77K.in` | `SONOS_PRG_ERS.in` |
| TANOS | `V4/TANOS/300/TANOS_300K.in` | `V4/TANOS/77/TANOS_77K.in` | `TANOS.in` |
| TANS | `V4/TANS/300/TANS_300K.in` | `V4/TANS/77/TANS_77K.in` | `TANS.in` |

- 같은 소자의 300 K 덱과 77 K 덱은 29번째 줄 `set temp`와 8번째 줄 주석만 다르다.
- 덱 하나 = ATLAS 실행 하나. 순서대로:
  1. 초기 상태 저장 → Program → 저장 → Erase(저장한 Program 상태에서 시작) → 저장. 게이트 스택은 팀 덱처럼 반도체.
  2. 읽기: 세 상태(initial, PGM, ERS)를 **모두 같은 방법**으로 읽는다. 저장한 상태를 불러오고, 게이트 스택 `material` 3줄을 절연체로 바꾸고, 팀 읽기 범위로 정적 읽기.
- 출력(`…` = `nt_5e+19|_Et_1.2|_Tbox_<Tbox>|_Nsub_1e+17|_toxide_<sio2 또는 Al2O3>|_cwf_<4.05 또는 4.5>|_temp_<T>|`):

| 파일 | 내용 | 단계 |
|---|---|---|
| `<DEV>_initial_….str` | 초기 상태 (0 V) | 1 |
| `TRNS_PGM_….log` | Program 중 시간별 기록 | 1 |
| `<DEV>_PGM_….str` | Program 후 상태 (0 V) | 1 |
| `TRNS_ERS_….log` | Erase 중 시간별 기록 | 1 |
| `<DEV>_ERS_….str` | Erase 후 상태 (0 V) | 1 |
| `<DEV>_initial_….log` | 초기 상태 Id-Vg (정적) | 2 |
| `<DEV>_PGM_….log` | Program 후 Id-Vg (정적) | 2 |
| `<DEV>_ERS_….log` | Erase 후 Id-Vg (정적) | 2 |

이름은 팀 이름에 `_temp_<T>|`만 붙인 것이다.

## 1. V3 → V4에서 바뀐 것

| 바뀐 것 | 이유 |
|---|---|
| V3 SONOS 덱의 읽기 세 곳 삭제 (새 소자 읽기 V3 113~123, transient 읽기 V3 162~171, 210~219) | transient 읽기는 1e-9 A 아래에서 게이트 충전 전류가 섞여 팀 기준(1e-9 A CCM)으로 VT를 못 구했다. 세 상태를 모두 아래 한 가지 읽기로 바꿨다 |
| 덱 끝에 정적 읽기 3개 추가 (initial, PGM, ERS 같은 방법) | 이 읽기 방법으로 300 K 팀 원본 읽기를 재현했고(같은 Vg 점, Id 차이 0.57 % 이하, VT 차이 0.3 mV 이하), 77 K 세 상태를 팀 범위 끝까지 읽었다(gm 세 상태 같음, 전하 변화 없음). `results/atlas/V3_300K_SONOS_static`, `V3_77K_SONOS_static` |
| TANOS, TANS 덱 추가 | 아래 3장 |

Program/Erase 줄은 V3 SONOS 덱(77 K·300 K 실행 완료)과 글자 하나까지 같다. V3 줄 번호 → V4 줄 번호: 1~112 그대로, 125~160 → 114~149, 173~208 → 151~186 (TANOS/TANS는 163부터 한 줄씩 밀림).

## 2. 팀 원본 대비 바뀐 곳 (SONOS 77 K 덱 줄 번호, Program/Erase 부분)

자세한 경위는 `atlas/V3/SONOS/CHANGES_KO.md` 문제 1~7. 아래는 요약이다.

| 현재 줄 | 바뀐 것 | 이유 |
|---|---|---|
| 6 | `go atlas simflags="-160 -P 6"` | 77 K에서 exp(E/kT)가 64비트 범위를 넘어 NaN. 300 K도 64비트에서 정밀도 한계로 멈춘 적 있음. `-P 6`은 속도 (`-P 4` 시험에서 결과 바이트 단위 동일) |
| 29 | `set temp=<T>` (원래 27 `set temp=300`) | 원래도 있던 변수지만 어떤 `models`에서도 쓰이지 않아 계산 온도에 영향이 없었다. 98, 109에서 `temperature=@temp`로 적용한다 |
| 91, 93, 95 | `material`에 `ni.min=1e-60` | 밴드갭이 큰 세 층에서 77 K 고유 농도가 계산 범위 아래로 떨어져 갱신이 잡음에서 멈춤. 1e-60은 물리적으로 0 |
| 98 | `models srh temperature=@temp`를 `contact` 앞에 추가 | 온도는 `models ... temperature=`로만 적용된다. 매뉴얼 2.5.2 순서(material → models → contact → method)가 아니면 77 K가 일부만 적용됐다(SS 93 → 22 mV/dec로 바로잡힘). 77 K Erase 정체의 원인이었다 |
| 102 | `nitridecharge`에 `hole.depth=@Enit` | PF 방출이 홀 트랩 깊이를 쓰는데 기본값 −999 eV라 NaN. 값은 전자 트랩과 같은 1.2 eV (**가정**, 팀 값 없음) |
| 109 | `models srh temperature=@temp` | 원래 104 줄에 온도 추가 (98과 같은 내용) |
| 116~118 | `solve init` 다음 `solve prev` | Program을 완전한 해에서 시작 (77 K에서 통과한 순서) |
| 121, 161 | `models srh pf.nitride temperature=@temp` | 온도에 따라 달라지는 Poole-Frenkel 방출을 Program/Erase 트랜지언트에서만 켬 (두 온도 모두) |
| 123~127 | Program 램프를 1.6 V에서 둘로 나누고 `proj` 제거, `dt.max` 5e-12 / 2e-11 | 램프에서 `proj`가 틀린 출발값을 줘 NaN. 상한이 없으면 시간 간격이 0.6 ns까지 커져 NaN. 기울기(16 V/ns)와 1 ns는 원래와 같다 |
| 128~134, 163~173 | 유지 구간 `method dt.max=1e-3 dt.min=1e-25 cx.tol=1e-4` | 원래 `dt.min=1e-9`가 램프 직후 작은 시간 간격을 막아 정체. 77 K 전자 갱신이 2~5e-5에서 더 안 줄어 `cx.tol=1e-4` (300 K도 같은 값) |
| 135~142, 174~181 | 펄스 끝 하강 구간을 트랜지언트로 추가 (상승의 거울상) 후 0 V 1 µs 유지 | 펄스 뒤 `solve init`이 77 K에서 발산. 실제 펄스도 하강을 거치며 그동안 트랩이 전하를 주고받는다 |
| 149, 186 | 0 V 상태 저장 | 읽기와 Erase의 시작점 |
| 153~155 | `models ... ^pf.nitride`, `load` PGM 상태, `solve prev` | Erase를 저장한 Program 직후 상태에서 시작. `^` 없이 쓰면 `pf.nitride`가 꺼지지 않는다(매뉴얼 2.5, 시험 확인) |
| 163~173 | Erase 시간은 원래처럼 절대 시각 | `load` 뒤 시간은 0부터 시작. `load` 직후 `relative`는 앞 실행의 끝 시각을 썼다 |
| 원래 139, 147, 151, 171 `solve init` | 삭제 | 위 하강 구간과 `load`로 대체 |

펄스 조건(+16 V 100 µs, −12 V 500 µs, 램프 1 ns), 구조, 메시, 도핑, 트랩 값(`elec.depth`, `nt.n`, `nt.p`, `sigmat.n`, `tau`), `contact workf`, `probe`는 원래 그대로다.

## 3. TANOS, TANS (팀 TANOS.in / TANS.in과 SONOS의 차이를 그대로 넣음)

| 줄 | SONOS | TANOS, TANS | 출처 |
|---|---|---|---|
| 12 | `set Tbox=0.003` | TANS만 `set Tbox=0.001` (1 nm) | TANS.in 10 |
| 15 | `set toxide=sio2` | `#set toxide=sio2` | TANOS.in 13 |
| 17 | `set cwf=4.05` | `set cwf=4.5` | TANOS.in 15 |
| 63 | 게이트 `material=conductor` | `material=TaN` | TANOS.in 61 |
| 66 | 블로킹 `material=$toxide` | `material=Al2O3` | TANOS.in 64 |
| 72 | 터널 `material=oxide` | `material=Sio2` | TANOS.in 70 |
| 84 | 게이트 n+ 도핑 | 주석 처리 | TANOS.in 82 |
| 91, 93 | `material=$toxide`, `oxide` | `material=Al2O3`, `SiO2` | TANOS.in 89, 91 |
| 163~164 | Erase 시작 `method` | `itlimit=50` 추가 | TANOS.in/TANS.in 154 (`method dt.min=1.0e-15 itlimit=50`). `dt.min`은 2장 이유로 1e-25 유지 |
| 파일 이름 | `SONOS_…_toxide_$toxide|` | `TANOS_`/`TANS_…_toxide_Al2O3|` | 팀 이름 |

## 4. 읽기 (팀 원본 읽기와 비교, 세 상태 모두 같은 방법)

| | 팀 원본 | V4 | 이유 |
|---|---|---|---|
| 상태 | 같은 실행에서 `solve init` 후 읽기 | 저장한 0 V 상태를 `load` | 77 K에서 펄스 뒤 `solve init` 발산 (2장) |
| 게이트 스택 | 반도체 | `load` 다음 `material … insulator` 3줄 | 매뉴얼 p.318: 정적 계산에서 트랩 전하는 고정되어 VT 이동을 계산할 수 있고, 스택을 반도체로 두면 큰 고정 전하 때문에 잘못된 보상 캐리어가 생길 수 있으니 절연체로 되돌리라고 한다 |
| 모델 | `models srh` | `models srh ^pf.nitride temperature=@temp` | 정적 계산에서는 PF를 끈다 (켜면 300 K NaN) |
| 드레인 | `solve vdrain=0.1` 한 번 | 0.0001 → 0.001 → 0.01 → 0.1 V 작은 단계, Vg = 0에서 먼저 | 77 K에서 한 번에 주면 발산. 이 순서로 77 K 세 상태를 모두 읽었다 |
| 게이트 시작점 | 시작 전압까지 이동 후 기록 | 같다 (0.1 V 단계로 이동, 기록 안 함) | |
| 읽기 범위, 간격 | initial −1→6, PGM 1→8 (TANS 4→11), ERS −2→7 V, 0.1 V | 같다 | 팀 그래프와 같은 형태 |

## 5. 확인된 것과 안 된 것

- **확인됨 (ATLAS 실행):**
  - SONOS Program/Erase 줄 = V3 SONOS 덱 (77 K, 300 K 실행 완료. 300 K 전하 = 팀 원본).
  - 읽기 방법: 별도 실행에서 스택을 절연체로 정의하고 읽었을 때 300 K 팀 원본 재현, 77 K 세 상태 완료.
  - 같은 실행 안에서 `load` 뒤 `material … insulator`로 바꾸는 형태(이 덱의 형태)는 77 K ERS 상태를 0→2.5 V 읽은 시험(TEST Ba)에서 별도 실행 결과와 숫자가 완전히 같았다.
  - TEST C1/C2 (77 K ERS, −2→7 V): 절연체 전환 3줄이 없으면(C1) 7 V까지 채널이 켜지지 않는 잘못된 해가 나왔고, 3줄이 있으면(C2) 검증된 정적 읽기와 모든 점에서 같았다. 그래서 이 3줄은 필요하고, `load` 뒤에 써도 적용된다. `results/atlas/V3_77K_SONOS_Ctest`
- **확인 안 됨:**
  - 이 덱처럼 Program/Erase와 같은 실행 안에서 바로 이어서 읽는 것 (C1/C2는 저장 파일만 불러온 새 실행).
  - TANOS, TANS는 한 번도 돌리지 않았다. Al2O3 블로킹, TaN 게이트, 1 nm 터널 산화막(TANS)에서 수렴할지 모른다.
- 정적 검사 `atlas/V3/check_deck.py`: 6개 덱 모두 문제 0건 (변수, models 순서, 저장/불러오기 이름, PF 켜고 끔, 바이어스·시간 추적).
- 덱 생성: `atlas/V4/make_v4_decks.py` (V3 SONOS 덱에서 만든다).
