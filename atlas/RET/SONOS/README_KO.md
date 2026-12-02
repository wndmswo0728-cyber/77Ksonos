# SONOS retention 덱 (팀 retention 덱 + 필수 수정만)

- 원본: `atlas/RET/team_original/SONOS_retention.in` (팀 덱, 업로드본)
- 생성: `python3 atlas/RET/make_ret_sonos.py` → `atlas/RET/SONOS/300/SONOS_RET_300K.in`, `atlas/RET/SONOS/77/SONOS_RET_77K.in`
  (두 덱은 `set temp` 두 줄만 다름: 1부 27줄, 2부 240줄)
- 출력 파일 이름: 모두 구조 이름으로 시작하고 온도로 끝남 → `SONOS_RET_<종류>_nt_…_cwf_4.05|_77K.str` / `_300K.str`
  (종류: initial, PGM, RETEN, TRNS_Retention). MW(P/E) 덱 출력과 섞이지 않음. `${temp}` 치환은 DeckBuild 매뉴얼 p.107.

## 바꾼 것 (이것만)
1. 온도: `models srh ^pf.nitride temperature=@temp`를 적층 MATERIAL 다음, CONTACT 앞에 추가(96줄). 예전 `models srh`(온도 없음) 삭제.
2. 1부에서 읽기 삭제(초기 읽기, PGM 읽기와 그 뒤 `solve init`, retention 뒤 `solve init`+읽기). 저장된 initial/PGM/RETEN 상태를
   두 번째 `go atlas`(218줄, 적층 3층 insulator)에서 LOAD해서 읽음. 드레인은 작은 단계로 0.1 V. 읽기 범위는 팀과 같음.
3. 세 읽기 모두 `models srh ^pf.nitride temperature=@temp` (mos 없음, 정적 계산 PF 끔).
4. NIT.N 66단계(1e17 → 1e19), 주입 범위는 팀과 같음.
5. `set Nnit=5e19` (올라온 SONOS 덱은 7e19).

## 그대로 둔 것
`go atlas`(64-bit), ni.min 없음, retention 줄 `models mos srh pf.nitride temperature=@temp`, `solve init sonos`, METHOD
(lte2step, dt.max 1e7), tau.n/tau.p, retention 시간 3e8 s.
- 덱 검사(`atlas/V3/check_deck.py`)는 199줄 `solve init sonos`를 "PF 켠 정적 계산"으로 표시함. 팀 300 K 실행에서 이 줄은
  문제없이 지나갔고, 77 K에서는 정적 PF가 결과를 바꾸지 않았음(진단 B1) → 필수 수정에서 제외, 그대로 둠.

## 정밀도 확인용 덱 (2026-12-02)
`atlas/RET/SONOS/{300,77}/SONOS_RET_P160_<T>K.in` = 위 덱에서 두 `go atlas` 줄에 `simflags="-160"`만 추가. 출력은 `SONOS_RET_P160_*`.
비교: 1e4 s 이후 Q(t)와 10년 VT가 64-bit 결과(results/atlas/RET_SONOS)와 같은지, 77 K 읽기의 전류 바닥(2~5e-13 A)이 사라지는지.

## PF 유지 + 방출 하한 제거 덱 (2026-12-03)
`atlas/RET/SONOS/{300,77}/SONOS_RET_PFK_<T>K.in` (생성: `python3 atlas/RET/make_ret_pfk.py`) = P160 덱 + 아래만 변경. 출력 `SONOS_RET_PFK_*`.
1. 1부 `nitridecharge`(103-104줄)에 `pf.b=1e3 pf.a=1e-5 pf.barrier=<값>` 추가. 값 = 1.2 − kT·ln(1e10): 300 K 0.6047357 eV, 77 K 1.0472155 eV.
   PF 식(Eq. 3-590)과 정상상태 식(Eq. 3-757)의 값은 그대로이고, ATLAS 방출 하한(PF.B × 1e-16)만 1e-3 → 1e-13 /s.
   근거: results/atlas/RET_SONOS_FLOORTEST/README.md 4-6절(PFB10: 하한이 PF.B에 정확히 비례).
2. RETEN 저장 앞 `output` 줄(213줄)에 `sonos.rates` 추가(3e8 s .str에 트랩 방출률 저장, 확인용).
2부(읽기)의 `nitridecharge`는 그대로(읽기는 모두 `^pf.nitride`). check_deck: P160과 같은 1건(203줄 `solve init sonos`, PF 켬).
확인할 것: 3e8 s .str에서 방출률 = PF 공식(77 K ~0, 300 K 전계 의존), blocking 쪽 끝 줄 쌓임이 사라지는지, Q/Q0·VT 77 K vs 300 K.
