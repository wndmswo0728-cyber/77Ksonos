Origin용 MW 그래프 데이터 (V5 run 2, ATLAS-only, SONOS / TANOS / TANS, 300 K / 77 K)

모든 값은 ATLAS가 쓴 값 그대로입니다 (단위 변환, 절대값, 시간 이동, 값 지우기/합치기 없음).
TonyPlot에서 같은 파일(.log, .str)을 열었을 때 나오는 값과 같습니다.
출처: 2026-12-02에 올리신 6개 zip. 만든 스크립트 make_origin_txt.py, 검사 스크립트 verify_origin_txt.py.
Origin: File > Import > Single ASCII. 탭 구분, 첫 줄 = 열 이름(단위). 빈칸 = 그 열이 더 짧은 곳.

01_IdVg/IdVg_<소자>_<온도>.txt (6개)
   read 로그 (<소자>_initial / _PGM / _ERS ... .log): Vg (V), Id = drain current (A). VD = 0.1 V.
   곡선마다 Vg 범위가 달라 Vg 열이 따로 있음.

02_Program_vs_time/Program_<소자>.txt, 03_Erase_vs_time/Erase_<소자>.txt (각 3개)
   TRNS_PGM / TRNS_ERS 로그: time (s), Vg (V), charge = net charge (C), SONOS 전류 3개 (A):
   I_tunnel_electron (tunnel insulator 전자), I_tunnel_hole (tunnel insulator 정공), I_blocking_electron (blocking insulator 전자)
   - 시간은 로그 그대로. Erase는 Program에 이어서 계산해서 101.001 us부터 시작.
   - 전류 부호도 로그 그대로.

04_Trapped_electrons/TrappedElectrons_<소자>.txt (3개)
   .str의 trapped electron density (cm-3), 세로선 x = 1.5 um (게이트 중앙).
   상태 4개: after_PGM, after_ERS (<소자>_PGM / _ERS .str, 0 V로 내린 상태 = Id-Vg를 읽은 상태),
            PGM_pulse_end, ERS_pulse_end (<소자>_PGM_pulse / _ERS_pulse .str, 펄스 끝 +16 V / -12 V 인가 중)

05_Band_diagram/Band_<소자>_during_Program.txt, _during_Erase.txt (6개)
   _PGM_pulse / _ERS_pulse .str (팀 원본 덱의 PGM/ERS .str과 같은 시점), x = 1.5 um 세로선:
   Ec (conduction band), Ev (valence band), Electron_QFL, Hole_QFL (eV)
   - .str에는 준페르미 준위가 전자(qfn), 정공(qfp) 두 개로 따로 있어서 둘 다 넣었습니다.

06_Electric_field/Field_<소자>_during_Program.txt, _during_Erase.txt (6개)
   같은 .str, 같은 세로선: electric field 크기, electric field y 성분 (V/cm)

07_VT_MW_table/VT_MW_table.txt (1개)   ※ 이 파일만 계산값
   VT = Id가 1e-9 A가 되는 Vg (로그 보간), MW = VT_PGM - VT_ERS

세로선 (04, 05, 06) 공통
- y (um) = ATLAS 좌표 그대로. 0 = Si/SiO2 계면, 음수 = 게이트 쪽.
  SONOS, TANOS: blocking -0.018 ~ -0.010, nitride -0.010 ~ -0.003, tunnel oxide -0.003 ~ 0, Si 0 ~ 0.4
  TANS:         blocking -0.016 ~ -0.008, nitride -0.008 ~ -0.001, tunnel oxide -0.001 ~ 0, Si 0 ~ 0.4
- .str의 그 세로선 위 노드를 전부 넣었습니다. 두 영역의 경계 노드는 영역마다 한 번씩 (같은 y가 두 줄) 나옵니다.
- 게이트 전극(y -0.098 ~ -0.018)과 공기 영역은 .str에 값이 없어서(전부 0) 넣지 않았습니다.
- 에너지 기준 (ATLAS): 0 eV = 기판 페르미 준위.
