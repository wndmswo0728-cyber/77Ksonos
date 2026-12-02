# 덱 수정 정리: 팀 원본 → 현재(V5)

작성 2026-12-02. 비교 대상은 팀 원본 `atlas/original_300K/SONOS_PRG_ERS.in`과 현재 `atlas/V5/SONOS/300/SONOS_300K.in`입니다.
- TANOS·TANS도 같은 수정을 했고, 팀 TANOS/TANS 덱 고유의 차이(TaN 4.5 eV, Al2O3 등)는 그대로 유지했습니다.
- 300 K 덱과 77 K 덱은 `set temp=` 한 줄만 다릅니다.
- 덱 생성 스크립트는 `atlas/V5/make_v5.py`입니다.
- 결과는 모두 ATLAS 결과입니다(Python 모델 없음).

## 한눈에 보기

| # | 바꾼 것 | 이유 | 결과 |
|---|---|---|---|
| 1 | 온도 지정, MODELS 위치, 계산 정밀도 | 77 K가 일부만 적용됨, 77 K에서 수치 넘침 | 77 K SS 93 → 22 mV/dec |
| 2 | 실리콘에 FD | 77 K Program 주입이 6배 작게 계산됨 | 77 K 주입 = 300 K 수준 |
| 3 | 적층 3층에 `ni.min` | 77 K에서 계산이 진행되지 않음 | 77 K 진행 |
| 4 | `tau` 삭제, `hole.depth` 추가 | 온도 무관 방출이 전류 없는 정공을 만듦 | 정공 사라짐 |
| 5 | 펄스 중 PF 끔 | PF를 켜면 전자가 사라지는 수치 오류 | 전하 보존 |
| 6 | 게이트 올리기 2단 분할 | 77 K에서 NaN | 두 온도 모두 16 V 도달 |
| 7 | 유지 구간 시간 간격(D50) | 간격이 커서 Program 전하 5–11 % 손실 | 오차 1 % 이내 |
| 8 | 펄스 끝 처리 | 16 V에서 바로 0 V로 내리면 NaN | 0 V 상태로 저장, 펄스 상태도 저장 |
| 9 | Erase 시작 방식 | 77 K에서 NaN, 읽기 전압이 남아 있음 | 두 온도 모두 Erase 완료 |
| 10 | 읽기 방법 | 77 K 가짜 해, VT 밀림, 1e-9 A 측정 불가 | 300 K 팀 원본과 일치 |
| 11 | 파일 이름, 로그 항목 | 온도 구분, 전하 수지 확인용 | — |

---

## 1. 온도 지정, MODELS 위치, 계산 정밀도

```
[원본]                                   [현재]
go atlas                                 go atlas simflags="-160 -P 6"
set temp=300     ← 정의만 되고 쓰이지 않음   set temp=300            ← 77 K 덱은 77
...                                      ...
contact name=cgate workf=$cwf            models srh temperature=@temp      ← CONTACT보다 앞, 온도 지정
nitridecharge ...                        models material=silicon fermidirac temperature=@temp
method carriers=2                        contact name=cgate workf=$cwf
...                                      nitridecharge ...
models srh       ← init 직전, 온도 지정 없음 method carriers=2
```
- 원본에도 `set temp=300`이 있지만, 어느 MODELS에도 `temperature=`가 없어서 계산은 ATLAS 기본값 300 K로 됩니다.
- **왜:**
  - `temperature=`가 든 MODELS가 CONTACT/METHOD 뒤에 있으면 77 K가 일부만 적용됩니다(매뉴얼 순서 2.5.2).
  - 77 K는 기본 정밀도에서 지수 계산이 넘쳐 NaN이 납니다(`-160`).
  - `-P 6`은 6스레드입니다.
- **결과:** 77 K 초기 소자 SS가 93 → 22 mV/dec로 77 K답게 나옵니다. 300 K는 변화 없습니다.

## 2. 실리콘에 Fermi-Dirac (FD)

```
[원본] 없음        [현재] models material=silicon fermidirac temperature=@temp
```
- **왜:** +16 V에서 채널 표면 전자는 축퇴 상태입니다. 기본값(Boltzmann)으로는 77 K Program 주입이 6배 작게 계산됩니다. 매뉴얼 터널링 식으로 손계산한 값(6.10배)과도 맞습니다.
- **실리콘에만 넣은 이유:** 모든 층에 넣으면 터널 산화막 정공 전류가 비정상적으로 튀었습니다.
  - SONOS 300 K: 전하가 튐
  - TANOS 300 K 진단: NaN으로 중단
  - SONOS 77 K: 시간 간격이 1e-9 s에 묶여 중단
- **결과:** Program 주입 전류의 77 K/300 K 비가 1/6 → 1.1로 바뀌었습니다.

## 3. 적층 3층에 `ni.min=1e-60`

```
[원본] material material=nitride semiconductor ... taup0=1.0
[현재] material material=nitride semiconductor ... taup0=1.0 ni.min=1e-60   (블로킹·터널 산화막도 같음)
```
- **왜:** 반도체로 정의된 넓은 밴드갭 층에서 77 K 고유 농도가 계산 범위 아래로 떨어집니다. 그러면 전자 계산이 멈춥니다. 1e-60은 물리적으로 0과 같은 값입니다.

## 4. NITRIDECHARGE: `tau` 삭제, `hole.depth` 추가

```
[원본] nitridecharge nt.p=1.0e19 nt.n=@Nnit tau.n=1.0e-4 tau.p=1.0e-4 elec.depth=@Enit ...
[현재] nitridecharge nt.p=1.0e19 nt.n=@Nnit elec.depth=@Enit hole.depth=@Enit ...
```
- **왜 `tau` 삭제:**
  - `tau.n=1e-4`는 온도와 무관하게 초당 1e4번 방출합니다. 77 K에서도 그대로 방출하므로 비물리적입니다.
  - 실제로 이 값이 남아 있던 V5 1차 실행에서, 정공 전류 없이 정공이 생겨 SONOS ERS VT가 0.7 V 틀렸습니다.
- **왜 `hole.depth` 추가:** retention에서 PF를 켤 때 이 값이 없으면 기본값 −999 eV가 쓰여 NaN이 납니다.
- **결과:** 정공이 사라졌고, SONOS 300 K ERS VT가 1.33 → 2.27 V로 바로잡혔습니다.
- 두 번째 `go atlas`(읽기 부분)의 NITRIDECHARGE에는 `tau`가 남아 있습니다. 정적 계산이라 쓰이지 않습니다.

## 5. Program/Erase 펄스 중 PF 끔

```
[원본] (펄스 전 MODELS 줄 없음, 방출은 tau만)
[현재] models srh ^pf.nitride temperature=@temp      ← Program, Erase 직전
```
- **왜:** PF를 켜면 펄스 전압에서 방출이 초당 1e2–1e6번으로 빨라서, step이 1 ns보다 크면 전자가 사라집니다. 오류 메시지는 나오지 않습니다.
  - +12 V 10 ms 진단: 터널로 들어온 전하가 148.7인데 저장된 전하 변화는 −1.4였습니다(단위 1e-15 C/µm).
  - 오류 없이 돌리려면 1 ns 간격으로 220–350시간이 걸립니다.
- **결과:**
  - 전하가 보존됩니다.
  - 촘촘한 간격으로 PF 켬/끔을 비교하면 차이가 2 µs까지 1.3 % 이하였습니다.
  - 100 µs 전체에서의 PF 효과는 모릅니다. 한계로 보고합니다.
- Retention(0 V)에서는 PF를 켭니다. 0 V에서는 1e4 s까지 전하 보존을 확인했습니다.

## 6. 게이트 올리기 (1 ns)

```
[원본] solve vcgate=$vcgate ramptime=1e-9 tstep=1e-12 tfinal=1e-9 proj
[현재] method dt.max=5e-12
       solve vcgate=$vcgate_split ramptime=1e-10 tstep=1e-12 tfinal=1e-10     ← 0 → 1.6 V
       method dt.max=2e-11
       solve vcgate=$vcgate ramptime=9e-10 tstep=2e-12 tfinal=1e-9            ← 1.6 → 16 V, proj 없음
```
- **왜:** 77 K에서 `proj`를 쓰면 2 V 근처에서 터널 전류가 NaN이 됩니다. 300 K에서는 step이 0.6 ns로 갑자기 커졌습니다.
- **결과:** 두 온도 모두 16 V에 도달합니다. TANS 테스트에서 간격을 4배 줄여도 결과가 같았습니다.

## 7. 유지 구간 시간 간격 (D50)

```
[원본] method dt.min=1.0e-9          [현재] method dt.max=2.0e-10 ...   solve tstop=1.0e-8 proj
       solve tstop=1.0e-8 proj              method dt.max=2.0e-9  ...   solve tstop=1.0e-7 proj
       ...                                  ... (각 10배 구간의 끝 시간 / 50)
       method dt.min=1.0e-7                 method dt.max=2.0e-6  ...   solve tstop=1.0e-4 proj
       solve tstop=@TPGM proj
```
- **왜:** 원본은 step 최대값을 정하지 않아 ATLAS가 경과 시간의 약 0.4배까지 step을 키웁니다. 그 결과 Program 전하가 5–11 % 적게 나왔습니다.
- **결과:** 간격을 반으로 줄인 계산(D100)과 비교해 오차가 SONOS 0.8 %, TANOS 0.4 %였습니다. TANS는 4배 줄여도 같았습니다.

## 8. 펄스 끝 처리

```
[원본] solve tstop=@TPGM proj           [현재] solve tstop=1.0e-4 proj
       save outf=SONOS_PGM_...str              save outf=SONOS_PGM_pulse_...str     ← +16 V 상태 (원본과 같은 시점)
       solve init                              solve vcgate=$vcgate_split ramptime=9e-10 ... relative   ← 16 → 1.6 V
                                               solve vcgate=0 ramptime=1e-10 ... relative               ← 1.6 → 0 V
                                               solve tstop=1e-6 relative proj                            ← 0 V 1 µs
                                               save outf=SONOS_PGM_...str           ← 읽기용 0 V 상태
```
- **왜:**
  - +16 V 상태에서 정적 계산으로 0 V까지 내리면 NaN이 납니다.
  - 77 K에서는 전하가 찬 상태에서 `solve init`가 실패합니다.
  - 읽기는 0 V 상태에서 시작해야 합니다.
  - `_pulse_` 파일은 원본처럼 펄스 중 밴드와 전류 밀도를 TonyPlot에서 보기 위한 것입니다(한동안 빠져 있던 것을 복구).
- **결과:** 두 온도 모두 진행됩니다. TANS는 이 1 µs 동안 전하가 20 % 빠집니다. 1 nm 산화막을 통한 실제 역터널링임을 확인했습니다.

## 9. Erase 시작 방식

```
[원본] (PGM 읽기 후) solve init                  [현재] (Program 끝 0 V 상태에서 그대로 이어서)
       solve vcgate=$ecgate ramptime=1e-9 ...           models srh ^pf.nitride temperature=@temp
       method dt.min=1.0e-9 ... tstop=@TERS              method dt.max=5e-12 ... itlimit=50
                                                        solve vcgate=$ecgate ramptime=1e-9 ... relative
                                                        (D50 유지, 모든 시간 relative)
```
- **왜:**
  - 읽기 뒤 `solve init`를 하면 읽기 전압이 남아 있어서, 한 번은 Erase가 8 V에서 시작했습니다.
  - 77 K에서 FD를 켠 채 저장 상태를 다시 불러와(LOAD) 정적 계산을 하면 NaN이 났습니다.
  - `itlimit=50`은 팀 TANOS/TANS 덱 설정을 따른 것입니다.
- **결과:** 여섯 실행 모두 Erase가 끝까지 진행됐습니다.

## 10. 읽기 방법

```
[원본: 같은 실행, 적층은 반도체]           [현재: 같은 .in 안의 두 번째 go atlas, 적층은 절연체]
solve init                                 go atlas simflags="-160 -P 6"
solve vcgate=0 vstep=0.1 ... vfinal=1      material material=oxide insulator ...   (적층 3층 semiconductor → insulator)
solve vdrain=0.1                           models srh ^pf.nitride temperature=@temp
log outf=SONOS_PGM_... master              load infile=SONOS_PGM_..._temp_$temp|.str master
solve vcgate=1 vstep=0.1 ... vfinal=8      solve prev
                                           solve vdrain=0.0001 → 0.001 → ... → 0.1   (작은 계단, Vg = 0)
                                           solve vcgate=0 vstep=0.1 ... vfinal=1
                                           log outf=SONOS_PGM_..._temp_$temp|.log master
                                           solve vcgate=1 vstep=0.1 ... vfinal=8     (범위는 팀과 같음)
```
- **왜:**
  - 77 K에서 적층을 반도체로 둔 채 읽으면 채널이 끝까지 안 켜지는 가짜 해가 나옵니다.
  - 같은 실행 안에서 적층을 절연체로 바꾼 뒤 불러오면, 경계 전하가 두 번 계산되어 VT가 +0.40 V 밀립니다.
  - 시간 계산으로 읽으면 1e-9 A 아래에 게이트 충전 전류가 섞여 팀 기준 VT를 구할 수 없습니다.
  - 77 K에서는 드레인을 0.1 V까지 한 번에 올리면 발산합니다.
- **결과:**
  - 300 K에서 팀 원본 읽기와 Id 0.57 % 이내, VT(1e-9 A) 0.3 mV 이내로 같습니다.
  - 77 K에서도 세 상태 모두 끝까지 읽힙니다.
  - TANOS PGM만 범위를 2→9 V로 넓혔습니다(VT가 8 V 근처라서).

## 11. 출력

- 모든 파일 이름 끝에 `_temp_$temp|`를 붙였습니다. 300 K와 77 K 파일이 섞이지 않게 하기 위해서입니다.
- TRNS 로그에 `sonos.curr`(터널 전류)를 추가했습니다. 전하 수지를 확인하는 데 씁니다.

---

## 현재 결과 (ATLAS 결과, VT는 1e-9 A 기준)

| | 초기 VT (V) | PGM VT (V) | ERS VT (V) | 메모리 윈도우 |
|---|---|---|---|---|
| SONOS 300 K | 0.246 | 4.736 | 2.266 | **2.47 V** (팀 원본 1.75 V) |
| SONOS 77 K | 0.656 | 5.240 | 3.096 | **2.14 V** |
| TANOS 300 K | 0.496 | 7.767 | 0.505 | **7.26 V** |
| TANOS 77 K | 0.852 | 7.908 | 0.975 | **6.93 V** |
| TANS 300 K | 0.410 | 5.860 | 0.409 | **5.45 V** |
| TANS 77 K | 0.743 | 4.743 | 0.745 | **4.00 V** |

- 로그와 분석은 `results/atlas/V5_run2/`에 있습니다.
- SONOS 300 K가 팀 원본(1.75 V)보다 큰 주된 이유는 FD(2번)와 시간 간격(7번)입니다.

### 77 K 윈도우가 300 K보다 작은 이유 (ATLAS 결과 분석, 새 계산 없음)

**SONOS: Program은 77 K가 6 % 많지만, Erase가 덜 됩니다.**
- 77 K에서는 전자가 질화막 더 깊이 저장됩니다(터널 산화막에서 전하 중심까지 1.71 nm, 300 K는 0.88 nm).
- 깊이 있는 전자는 Erase로 덜 빠집니다(제거율 45 %, 300 K는 54 %).
- 원인: 덱의 포획 모델(σ·v_th·n·빈 트랩)에서 온도에 따라 바뀌는 것은 열속도 v_th(∝ √T)뿐입니다(σ와 이동도는 고정).
  - 그래서 77 K 전자는 포획되기 전에 약 2배 더 멀리 갑니다.
  - 중심 거리 비 1.94와 √(300/77) = 1.97이 일치합니다.
- 이것은 σ와 이동도를 온도와 무관하게 둔 모델 가정에서 나온 결과입니다.

**TANS: Program 전하가 77 K에서 23 % 적습니다(펄스 끝 3.45 대 4.48 × 1e-14 C/µm).**
- 처음 약 3 ns: 터널 산화막 쪽 nitride 전도대가 Si 전자보다 아래(시작 −0.57 eV)라서, 두 온도 모두 빠르게 채웁니다. 1 ns에는 77 K가 17 % 더 많습니다.
- 이후: 쌓인 전자가 nitride 전도대를 밀어 올려 Si 전자보다 위로 올라갑니다. 펄스 끝 .str 값은 300 K +0.344 eV, 77 K +0.077 eV입니다(Si 페르미 준위 0 eV 기준).
  - 이때부터는 열에너지가 있는 전자만 들어갑니다. 77 K는 그런 전자가 거의 없어서 주입이 멈춥니다.
  - 10 ns–100 µs 저장 속도 비(300/77)는 4.08이고, 온도비 3.90과 같습니다. SONOS는 0.94입니다.
- TANS만 이렇게 되는 이유:
  - Si → nitride 전도대 차이는 1.57 eV입니다.
  - 1 nm 산화막에는 1.0–1.2 V만 걸려서, 이 차이를 다 내리지 못합니다.
  - SONOS(3 nm)는 2.35 V가 걸려서 nitride 전도대가 Si 전자보다 0.93 eV 아래에 있습니다.
- 그림: `results/atlas/explain/fig_simple_TANS_SONOS.png`, `fig_cause_1_band.png`, `fig_cause_2_why.png`.

**TANOS: Program 전하는 두 온도가 같고(100 µs에 4.46e-14 C/µm), 윈도우는 77 K가 0.33 V 작습니다.**
- 터널 산화막이 3 nm라서 nitride 전도대가 Si 전자보다 아래에 있습니다(−1.15 eV). SONOS와 같은 경우로, 10 µs까지는 77 K가 9–11 % 더 많이 쌓입니다.
- 10 µs 이후 77 K 전자가 블로킹 쪽 끝 줄까지 채우고, 10–100 µs 주입량의 37 %가 Al2O3를 지나 게이트로 빠집니다(300 K 0 %). 그래서 100 µs에 두 온도가 같아집니다.
- 전하가 게이트 쪽에 더 있어서 같은 전하라도 VT 이동이 작습니다(7.06 대 7.27 V).
- Erase 뒤 블로킹 쪽 끝 줄에 전자가 남습니다(97.1 % 제거, 300 K 99.8 %). 그래서 ERS VT가 초기보다 0.12 V 높습니다.
- 게이트로 빠지는 양은 Al2O3 밴드 값(팀 결정: SiO2 값 사용)에 따라 달라집니다.

## 남은 한계

- 펄스 중 PF 효과(100 µs 전체)는 모릅니다.
- Al2O3 밴드 값: 팀 결정(2026-12-02)으로 지금 값(SiO2와 같은 밴드갭 9.0 eV·전자 친화도 0.9 eV, 유전율 9.3)을 그대로 씁니다.
  - 덱에서 질화막 → Al2O3 전도대 장벽은 1.7 eV입니다(.str에서 확인).
  - TANS의 결과(1.57 eV 차이, 산화막 전압)는 이 값과 관련이 없습니다(Si/SiO2/Si3N4 쪽).
  - 77 K에서 블로킹 쪽으로 빠지는 전자량(TANOS 37 %)은 이 장벽에 따라 달라집니다. 결과는 "Al2O3에 SiO2 밴드 값 사용" 조건으로 표시합니다.
