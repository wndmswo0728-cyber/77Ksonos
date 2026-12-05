Origin용 MW 그래프 데이터 (V5 run 2, ATLAS-only, SONOS / TANOS / TANS, 300 K / 77 K)

Origin에서 여는 법: File > Import > Single ASCII. 탭 구분, 첫 줄 = 열 이름(단위) -> Long Name으로 사용.
빈칸 = 그 열이 더 짧거나 값이 없는 곳.

=====================================================================================================
폴더 / 파일                                   그래프                 x축              y축
=====================================================================================================
01_IdVg/IdVg_<소자>_<온도>.txt (6개)          Id-Vg                  Vg (V)           Id (A), 로그 축
   곡선 3개: initial / after_PGM / after_ERS. 곡선마다 Vg 범위가 달라 Vg 열이 따로 있음.
   VD = 0.1 V.

02_Program_vs_time/Program_<소자>.txt (3개)   Program 중 변화        time (s), 로그    charge (C) 또는 전류 (A), 로그
03_Erase_vs_time/Erase_<소자>.txt (3개)       Erase 중 변화          time (s), 로그    charge (C) 또는 전류 (A), 로그
   300 K 6열 + 77 K 6열: time, Vg, charge(nitride 전하), I_tunnel_electron, I_tunnel_hole, I_blocking_electron
   - 전류는 ATLAS 부호 그대로 (TonyPlot과 같음). 로그 축으로 그릴 때는 Origin에서 abs() 열을 추가하세요.
     전자 전류: + = 전자가 위로 (Si -> nitride, nitride -> 게이트), - = 아래로 (nitride -> Si, 게이트 -> nitride)
       예: Program 중 I_tunnel_electron +, Erase 중 -. TANS는 Program 펄스가 끝난 뒤 0 V 구간에서 - (역터널링으로 빠짐).
     정공 전류: - = 정공이 Si -> nitride로 주입 (Erase). 대부분 매우 작음 (TANS Erase만 ~1e-8 A).
   - 확인: (터널 전자 전류 - blocking 전자 전류)의 시간 적분 = 전하 변화의 95~102 %.
     예외 TANS 300 K Program 122 %: 1 ns 상승 구간의 큰 시간 스텝 때문에 전류 적분이 커진 것
     (스텝을 4배 줄인 테스트에서 전하 값은 같았음).
   - Program: 0~1 ns 상승, 100 us 유지, 1 ns 하강, 0 V 1 us.
   - Erase: Program에 이어서 계산해서 Erase 시작을 time = 0으로 옮김.

04_Trapped_electrons/TrappedElectrons_<소자>.txt (3개)
                                              nitride 안 트랩 전자    y (nm)           nt (cm-3)
   열: after_PGM, after_ERS (0 V 상태 = Id-Vg를 읽은 상태), PGM_pulse_end, ERS_pulse_end (펄스 끝), 각각 300 K / 77 K
   - SONOS, TANOS는 0 V 상태와 펄스 끝이 거의 같음.
   - TANS는 0 V로 내린 뒤 1 us 동안 약 20 %가 빠져서 다름.
   - 게이트 중앙 세로선의 값입니다. TANOS, TANS의 Erase 후 남은 전자는 대부분 게이트 한쪽 끝(x = 1.0 um)에 있어서
     중앙에서는 거의 0으로 보입니다 (예: TANS 300 K 중앙 8.6e8, 끝 1.4e13 cm-2). 전체 합은 Id-Vg read의 전하와 일치.

05_Band_diagram/Band_<소자>_during_Program.txt, _during_Erase.txt (6개)
                                              밴드 다이어그램         y (nm)           에너지 (eV)
   펄스 끝 상태 (Program +16 V, Erase -12 V 인가 중). 팀 원본 덱의 PGM/ERS .str과 같은 시점.
   열: Ec (conduction band), Ev (valence band), QFL (준페르미 준위) - TonyPlot의 cond / val / qfl - 300 K / 77 K
   - QFL은 Si 안에서, 그 위치에 실제로 있는 캐리어의 준페르미 준위입니다 (반전층은 전자, 나머지는 정공).
     값은 모든 경우 0 eV (기판 페르미 준위와 같음, 차이 < 1e-9 eV).
   - 산화막/nitride 안은 비워 둠: 캐리어가 없어서 ATLAS 값이 의미 없음 (예: nitride에서 정공 QFL +20 eV).
   - 캐리어가 거의 없는 쪽의 QFL은 쓰지 않음: 77 K Erase에서 전자 QFL이 Si 안에서 0.6~1.1 eV로 나오는데
     전자 농도가 1e-16~1e-2 cm-3이라 계산 잡음입니다 (물리적으로는 0 eV).
   - 게이트 페르미 준위는 -Vg (Program -16 eV, Erase +12 eV): 필요하면 수평선으로 추가.
   - nitride/산화막 경계는 같은 y가 두 번 (경계 양쪽 값) -> 밴드 오프셋이 수직선으로 그려짐.

06_Electric_field/Field_<소자>_during_Program.txt, _during_Erase.txt (6개)
                                              전기장 분포             y (nm)           E (MV/cm)
   열: E_magnitude (크기, TonyPlot 기본), Ey (부호 있음, 방향), 300 K / 77 K. 상태는 05와 같음.

07_VT_MW_table/VT_MW_table.txt (1개)          VT, MW 표 (AI로 그림 만들 때 입력용)
   VT (Id = 1e-9 A) initial / PGM / ERS, MW = VT_PGM - VT_ERS
=====================================================================================================

공통
- 전류 A, 전하 C: 소자 폭 1 um (덱의 mesh width=1)
- y (nm): 게이트 중앙(x = 1.5 um) 세로선. 0 = Si/SiO2 계면, 음수 = 게이트 쪽, 양수 = Si 안쪽
  층 위치: SONOS, TANOS  blocking -18 ~ -10, nitride -10 ~ -3, tunnel oxide -3 ~ 0 nm
           TANS          blocking -16 ~ -8,  nitride -8 ~ -1,  tunnel oxide -1 ~ 0 nm
- 에너지 0 eV = 기판(Si) 페르미 준위. 게이트 페르미 준위 = -Vg (Program 중 -16 eV, Erase 중 +12 eV)
- 만든 스크립트: make_origin_txt.py (저장소 results/atlas/V5_run2/origin_txt/)
