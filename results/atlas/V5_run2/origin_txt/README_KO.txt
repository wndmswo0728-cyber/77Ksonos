Origin용 MW 그래프 데이터 (V5 run 2, ATLAS-only, SONOS / TANOS / TANS, 300 K / 77 K)

출처: 2026-12-02에 올리신 6개 zip의 로그와 .str. 만든 스크립트: make_origin_txt.py
형식: 탭 구분 txt, 첫 줄 = 열 이름(단위). 열 길이가 다르거나 값이 정의되지 않은 곳은 빈칸.
Origin: File > Import > Single ASCII (또는 Multiple ASCII). 첫 줄을 Long Name으로 쓰면 됩니다.

공통 단위
- 전류 A, 전하 C: 소자 폭 1 um (덱의 mesh width=1)
- y (nm): 게이트 중앙(x = 1.5 um) 세로선. 0 = Si/SiO2 계면, 음수 = 게이트 쪽, 양수 = Si 안쪽
  층 위치: SONOS, TANOS  blocking -18 ~ -10, nitride -10 ~ -3, tunnel oxide -3 ~ 0 nm
           TANS          blocking -16 ~ -8,  nitride -8 ~ -1,  tunnel oxide -1 ~ 0 nm
- 에너지 (eV): 0 = 기판(Si) 페르미 준위. 게이트 페르미 준위 = -Vg (Program 펄스 -16 eV, Erase 펄스 +12 eV)

1. <소자>_IdVg_<T>K.txt (6개)
   Vg_initial, |Id|_initial, Vg_PGM, |Id|_PGM, Vg_ERS, |Id|_ERS. VD = 0.1 V. 세 상태의 Vg 범위가 달라서 Vg 열이 각각 있음.

2. <소자>_PGM_transient.txt, <소자>_ERS_transient.txt (각 3개)
   300 K 6열 + 77 K 6열: 시간, Vg, nitride 전하 Q, |터널 전자 전류|, |터널 정공 전류|, |blocking 전자 전류|
   - 전류는 절대값입니다. 방향: Program은 전자가 채널 -> nitride (e_in), Erase는 nitride -> 채널 (e_out).
   - Program: 0 ~ 1 ns 상승, 100 us 유지, 1 ns 하강, 0 V 1 us (끝 101.001 us).
   - Erase: Program에 이어서 계산한 것이라 Erase 시작을 t = 0으로 옮겼습니다 (끝 501.001 us).
   - 로그 축으로 그릴 때 0 근처의 매우 작은 값(1e-50 등)은 축 범위에서 잘라서 보시면 됩니다.

3. <소자>_nt_y.txt (3개)
   nitride 안의 트랩된 전자 농도 nt (cm-3) vs y. 상태 4개 x 온도 2개:
   PGM_pulse (Program 끝, +16 V 인가 중), PGM (0 V로 내린 뒤 1 us, Id-Vg read 상태),
   ERS_pulse (Erase 끝, -12 V 인가 중), ERS (0 V, read 상태)
   - SONOS, TANOS는 pulse 끝과 0 V 상태가 거의 같습니다.
   - TANS는 0 V 1 us 동안 터널 역방향으로 약 20 % 빠집니다 (PGM 300 K 2.82e13 -> 2.25e13 cm-2, 77 K 2.17e13 -> 1.69e13 cm-2).
     VT (Id-Vg)는 0 V 상태에서 읽은 값입니다.

4. <소자>_band_PGMpulse.txt, <소자>_band_ERSpulse.txt (6개)
   펄스 끝 상태 (팀 원본 덱의 PGM/ERS .str과 같은 시점). 300 K와 77 K: Ec, Ev, Efn, Efp
   - nitride/산화막 경계는 같은 y가 두 번 나옵니다 (경계 양쪽 값). 밴드 오프셋이 수직선으로 그려지게 하려는 것입니다.
   - Efn, Efp (준페르미 준위)는 Si 안에서만 넣었습니다. 산화막/nitride 안에서는 캐리어가 거의 없어 ATLAS 값이 의미 없습니다
     (예: nitride에서 Efp +20 eV).

5. <소자>_field_PGMpulse.txt, <소자>_field_ERSpulse.txt (6개)
   같은 상태의 전기장. |E| (MV/cm, TonyPlot 기본 표시)와 Ey (MV/cm, 부호 있음: 방향 표시).

6. MW_summary.txt
   VT (|Id| = 1e-9 A) initial / PGM / ERS 와 MW = VT_PGM - VT_ERS, 6개 경우.
