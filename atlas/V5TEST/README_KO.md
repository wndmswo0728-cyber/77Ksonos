# V5 준비 시험 (V5TEST)

작성 2026-11-30. 아직 실행하지 않은 덱이다.
문제 번호(1–8)와 용어는 `atlas/PE_ISSUES_TEAM_KO.md`를 따른다.

## 0. 전제 (잠정 결정)

- Program/Erase 펄스 중에는 **열 방출을 뺀다.** 펄스 구간 MODELS를 `^pf.nitride`로 하고, NITRIDECHARGE에서 `tau.n`/`tau.p`를 지운다.
- retention(0 V)은 지금처럼 PF를 켠다.
- 여기 있는 시험은 두 가지 목적을 가진다.
  - 이 결정의 약한 근거를 보충한다.
  - 남은 문제(3, 4, 5, 6, 8)를 같이 확인한다.

모든 P/E 시험 덱은 V4 덱에서 아래만 바꿨다(V5 후보 물리).
- 모든 MODELS 줄에 `fermidirac` 추가 (문제 1)
- `tau.n`/`tau.p` 삭제, 펄스 구간 `^pf.nitride` (E_REF_ON만 예외)
- 펄스 유지 구간의 시간 간격 설정 (아래 표). V4의 강제 최소 간격(dt.min 1e-8/1e-7/1e-6 s)은 쓰지 않는다.
- 로그에 `sonos.curr`(터널 산화막·블로킹 층 전류), .str에 `sonos.rates`(포획·방출 속도) 추가

300 K 덱과 77 K 덱은 `set temp` 한 줄만 다르다.
덱은 `atlas/V5TEST/make_v5test.py`로 생성했다.

## 1. 시간 간격 설정 세 가지

시간을 10배 단위 구간(1–10 ns, 10–100 ns, …)으로 나누고, 구간마다 최대 간격(dt.max)을 정했다.

| 이름 | 구간별 dt.max | 1–10 ns | 0.1–1 µs | 10–100 µs | 용도 |
|---|---|---|---|---|---|
| REF | 1e-11 / 1e-10 / 1e-9 s 고정 | 1e-11 s | 1e-9 s | — | 정답(기준값) |
| DTS | 구간 끝 시간 / 200 | 5e-11 s | 5e-9 s | 5e-7 s | V5 후보 |
| DTS2 | 구간 끝 시간 / 400 | 2.5e-11 s | 2.5e-9 s | 2.5e-7 s | DTS가 충분히 작은지 확인 |

- DTS와 DTS2는 펄스 뒤 0 V 1 µs 구간도 dt.max 1e-8 s로 제한한다(V4는 1e-3 s).
- 펄스 상승(1 ns)은 V4와 같다.

## 2. 시험 목록

예상 시간은 1 step에 300 K 약 13 s, 77 K 약 21 s로 잡은 추정이다(앞선 FD 실행과 V4 실행 기준).

| 순위 | 덱 (`atlas/V5TEST/…`) | 내용 | 확인할 문제 | step 수 | 예상 시간 |
|---|---|---|---|---|---|
| 1 | `TANOS/300/V5T_P_REF_TANOS_300K.in` | 새 소자 Program +16 V, REF, 1 µs까지 | 4, 5 | ~2900 | ~10 h |
| 1 | `TANOS/300/V5T_P_DTS_TANOS_300K.in` | Program, DTS, 100 µs까지 | 4, 5 | ~1100 | ~4 h |
| 1 | `TANOS/300/V5T_P_DTS2_TANOS_300K.in` | Program, DTS2, 100 µs까지 | 5 | ~2000 | ~7 h |
| 1 | `TANOS/300/V5T_E_REF_OFF_TANOS_300K.in` | Erase −12 V, PF 끔, REF, 2 µs까지 | 4, 5, 6 | ~3900 | ~14 h |
| 1 | `TANOS/300/V5T_E_REF_ON_TANOS_300K.in` | 위와 같고 Erase 중 PF만 켬 | 6 (PF 제거 근거), 4 | ~3900 | ~14 h |
| 1 | `TANOS/300/V5T_E_DTS_TANOS_300K.in` | Erase, PF 끔, DTS, 500 µs까지 | 4, 5 | ~1200 | ~4 h |
| 1 | `SONOS/300/V5T_R2GO_SONOS_300K.in` | 한 파일 안 2·3번째 `go atlas`로 읽기 | 3 | — | ~1 h |
| 1 | `SONOS/77/V5T_R2GO_SONOS_77K.in` | 같은 시험 77 K | 3 | — | ~2 h |
| 2 | `TANOS/77/V5T_P_REF_TANOS_77K.in` | Program, REF, 1 µs까지 | 4, 5 | ~2900 | ~17 h |
| 2 | `TANOS/77/V5T_P_DTS_TANOS_77K.in` | Program, DTS, 100 µs까지 | 4, 5 | ~1100 | ~6 h |
| 2 | `TANOS/77/V5T_P_DTS2_TANOS_77K.in` | Program, DTS2, 100 µs까지 | 5 | ~2000 | ~12 h |
| 2 | `TANOS/77/V5T_E_REF_OFF_TANOS_77K.in` | Erase, PF 끔, REF, 1 µs까지 | 4, 5 | ~2900 | ~17 h |
| 2 | `TANOS/77/V5T_E_DTS_TANOS_77K.in` | Erase, PF 끔, DTS, 500 µs까지 | 4, 5 | ~1200 | ~7 h |
| 3 | `TANS/300/V5T_PE_DTS_TANS_300K.in` | TANS Program + Erase 전체, DTS | 8, 4 | ~2500 | ~9 h |
| 3 | `TANS/77/V5T_PE_DTS_TANS_77K.in` | 같은 시험 77 K | 8, 4 | ~2500 | ~15 h |

- 1순위만으로 300 K에서 V5 덱을 정할 수 있다.
- 2순위는 77 K 확인용이다. 문제 5는 77 K에서도 측정해야 하므로 꼭 필요하다.
- 같은 순위 안의 덱은 서로 독립이라 동시에 돌려도 된다.

## 3. 실행 위치

| 덱 | 필요한 파일 | 실행 방법 |
|---|---|---|
| `V5T_P_*`, `V5T_PE_DTS_TANS_*` | 없음 (소자를 새로 만듦) | 아무 폴더 |
| `V5T_E_*_TANOS_<T>K` | V4 TANOS `<T>` 폴더의 `TANOS_PGM_…_temp_<T>|.str` | 이 파일을 시험 폴더에 복사하거나, V4 TANOS `<T>` 폴더에서 실행 |
| `V5T_R2GO_SONOS_<T>K` | V4 SONOS `<T>` 폴더의 `SONOS_{initial,PGM,ERS}_…_temp_<T>|.str` 세 개 | 위와 같음 |

E 시험의 시작 상태(V4 Program 상태)는 FD가 없고 PF 오류가 섞인 상태다. 여기서는 같은 시작 상태끼리 비교(PF 켬/끔, 간격 설정)하는 용도로만 쓴다. E 시험의 Erase 값 자체는 V5 결과가 아니다.

## 4. 문제별로 확인하는 것과 합격 기준

**문제 4 (FD 정공 폭주)** — 모든 P/E 시험
- 확인할 것: 로그의 터널 산화막 정공 전류(sonos.curr)가 커지지 않는지, NaN 중단이 없는지, .str의 Si 표면 정공 준페르미 준위가 0 근처인지.
- PF를 끈 시험에서도 폭주하면, 원인이 PF가 아니라는 뜻이므로 원인 진단 시험을 따로 만든다.
- E_REF_ON에서만 폭주하면 PF와 관련된 문제다(어차피 펄스 중 PF는 끈다).

**문제 5 (시간 간격 오차)** — 300 K와 77 K 각각
- **합격:** 포획 전하 기준으로 두 조건을 모두 만족하면 V5에 DTS를 쓴다.
  - DTS와 REF의 차이가 공통 구간(Program 1 µs까지, Erase 2 µs / 1 µs까지)에서 1 % 이내
  - DTS와 DTS2의 차이가 100 µs(Program) / 500 µs(Erase)에서 1 % 이내
- DTS가 안 되고 DTS2가 되면 DTS2를 쓴다(비용 2배).

**문제 6 (Erase 중 PF 효과) = PF 제거 근거 보충** — 300 K
- E_REF_ON과 E_REF_OFF를 2 µs까지 비교한다: 지워진 전하의 차이, 전하 분포 차이, 이를 1-D로 계산한 VT 차이.
- Program에서 이미 측정한 값(2 µs에서 전하 1.3 %)과 함께 "펄스 중 PF를 빼면 300 K에서 달라지는 크기"로 보고한다.

**문제 3 (한 파일 안에서 읽기)**
- 2번째 `go atlas` 부분(로그 `V5T_R2GO_*`)은 검증된 V3 정적 읽기(`STATIC_SONOS_*`)를 그대로 옮긴 것이다. 따라서 결과가 같아야 한다.
  - 300 K VT(1e-9 A) 0.2458 / 3.0681 / 1.3148 V
  - 77 K 0.6557 / 2.2745 / 1.6588 V
- 같으면 V5 파일 하나 안에서 "P/E 계산 → 2번째 `go atlas`로 읽기"를 쓸 수 있다.
- 3번째 부분(로그 `V5T_R2GOFD_*`)은 읽기에도 FD를 넣은 것이다. 세 상태 모두 끝까지 읽히는지, FD 때문에 VT가 얼마나 바뀌는지 본다.

**문제 8 (TANS)**
- 끝까지 오류 없이 도는지, 정공 폭주가 없는지 본다.
- 이 결과는 FD를 넣고 PF를 뺀 첫 TANS Program/Erase 결과가 된다. 읽기는 넣지 않았다.

## 5. 결과로 보내줄 것

- 모든 `.log`와 `.str` 파일
- 오류로 끝난 실행이 있으면 ATLAS 출력(`.<덱 이름>/deckbuild/rto.xml` 또는 화면 출력)
- 실행 시간 (step 시간 추정을 고치는 데 씀)
