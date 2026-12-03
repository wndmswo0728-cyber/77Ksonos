# 시간 스텝 확인 덱 (TANOS 300 K, 2026-12-03, 아직 안 돌림)

`atlas/RET/make_ret_dttest.py`로 `TANOS_RET_PFK_300K.in`에서 만듦.

질문: 300 K retention에서 1e3~1e4 s 이후 전하 수지가 안 맞는 원인이 시간 스텝 크기인가?

PFK 덱과 다른 점 (retention 부분만):
- 최대 시간 스텝: 0~3e3 s 10 s, 3e3~3e4 s 30 s (PFK 덱: 1e7 s, 실제 스텝은 t의 약 17 %)
- 끝 시간 3e4 s (PFK 3e8 s), 1e4 s와 3e4 s에 .str 저장 (sonos.rates 포함), read(part 2) 없음
- 60 s까지는 PFK run과 같은 스텝

출력: TANOS_RET_DTT_{initial,PGM,TRNS_Retention,RET1e4s,RET3e4s}_..._300K.*
스텝 약 1280개, PFK run 기준 8.3 s/스텝 -> 약 3시간 (part 1 약 4분 포함).

판정 (TRNS_Retention 로그와 PFK run 로그 비교):
- 원인 맞음: 모든 구간에서 전하 감소량 = 터널 전류 적분 (PFK run: 3e3~1e4 s 0.66, 1e4~3e4 s 0.13), 그리고 Q(1e4 s), Q(3e4 s)가 PFK run
  (Q/Q0 1e4 s 0.7411)과 다름. 이 차이가 기존 300 K 결과의 오차 크기.
- 원인 아님: 작은 스텝에서도 수지가 안 맞음.

원인이 맞을 경우 3e8 s 전체 덱: 늦은 시간 방출률 ~6.6e-5 /s라 스텝 30~100 s 이하 필요 -> 3e6~1e7 스텝, 8.3 s/스텝이면 약 0.8~2.6년.
스텝 1000 s로 타협해도 3e5 스텝, 약 1달 (그 스텝의 오차는 모름). 현실적으로 불가능.
