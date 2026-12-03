# TANOS 300 K retention: 1차 시간 적분(BDF1) 테스트 (실행 안 함)

생성: `atlas/RET/make_ret_bdf.py`. 덱: `TANOS_RET_BDF20_300K.in`, `TANOS_RET_BDF80_300K.in`.

## 목적
DTT 결과(`results/atlas/RET_TANOS_DTT/README.md`): ATLAS 기본 시간 적분(TR-BDF2, 자동 스텝)은 300 K에서
"트랩 방출 속도 × 스텝"이 0.01을 넘으면 전하를 추가로 잃습니다. 그 조건을 지키며 3e8 s까지 가려면 1e7 스텝 이상이 필요합니다.
매뉴얼(METHOD): `^2ndorder`는 1차 BDF1 방식(A-stable, L-stable)이고, 1차 방식에서는 자동 스텝(TAUTO)을 쓸 수 없어서 SOLVE의
TSTEP이 고정 스텝이 됩니다. ATLAS가 트랩 식도 같은 BDF1로 푼다면 큰 스텝에서도 전하가 보존되어야 합니다.
트랩 식을 어떻게 푸는지는 매뉴얼에 없어서 실행해서 확인합니다.

## PFK 덱(`../TANOS_RET_PFK_300K.in`) 대비 변경
1. retention METHOD 줄에 `^2ndorder ^tauto` 추가
2. `solve tstep=1e-6 tfinal=@Retime proj` → 고정 스텝 SOLVE 146줄: 0 → 1e-6 s, 그 뒤 1e-6 s → 3e8 s를 decade당 10구간
   (3e3 s, 3e4 s 경계 추가), 구간마다 같은 크기 스텝 2개(BDF20) / 8개(BDF80). 스텝 수 292 / 1168, dt/t 약 0.12 / 0.03
3. 1e4 s, 3e4 s에서 .str 저장(sonos.rates, DTT와 비교용)
4. 출력 이름 `TANOS_RET_BDF20_*` / `TANOS_RET_BDF80_*` (서로 다르므로 같은 폴더에서 동시에 실행 가능)

part 1의 나머지(NIT.N 주입, PGM 상태)와 part 2(read 3개)는 PFK와 같습니다. check_deck: PFK와 같은 1개 표시(line 204,
solve init sonos with PF on, 팀 덱 그대로)만 있음.

## 출력 (올려주실 파일)
- `TANOS_RET_BDF<N>_TRNS_Retention_..._300K.log`
- `TANOS_RET_BDF<N>_RET1e4s_..._300K.str`, `..._RET3e4s_...str`, `..._RETEN_...str`
- read 로그 3개: `TANOS_RET_BDF<N>_{initial,PGM,RETEN}_..._300K.log`

## 판정
- 통과: (1) 3e4 s까지 Q/Q0가 DTT와 같음 (DTT: 1e3 s 0.8420, 1e4 s 0.7578, 3e4 s 0.7535),
  (2) 모든 구간에서 전하 균형(터널 전류 적분 / 전하 감소)이 약 1, (3) BDF20과 BDF80의 결과가 같음.
  통과하면 BDF80의 3e8 s 값이 300 K 10년 값이 됩니다(1차 오차 추정 = (BDF20 - BDF80)/3).
- 실패: PFK처럼 1e3 s 이후 추가 손실 → ATLAS가 트랩 식을 BDF1과 일치하게 풀지 않음 → ATLAS 덱으로는 방법 없음.

## 예상 시간 (추정, 확인 안 됨)
- part 1 약 5분, read 약 5-10분
- retention: TR-BDF2는 스텝당 6.5 s(DTT 측정, 스텝마다 두 번 풂). BDF1은 스텝당 한 번 풀지만 큰 스텝에서 Newton 반복이 늘 수 있음.
  스텝당 3-7 s로 보면 BDF20 약 15-35분, BDF80 약 1-2.3시간.
- 두 덱을 동시에 돌리면 전체 약 1.2-2.5시간.
