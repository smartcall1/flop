# 📱 Termux(안드로이드) GitHub 원클릭 설치 & 24/7 자동 출석 가이드

이 문서는 스마트폰 안드로이드 **Termux** 환경에서 GitHub 저장소(`https://github.com/smartcall1/flop`)를 받아와 **FLOP Labs Technocore 에어드랍 봇**을 백그라운드로 24시간 안전하게 실행하는 완벽한 가이드입니다.

---

## ⚠️ 가장 중요: 어떤 파일을 꼭 보관해야 할까?

> ### 🔑 `identity.json` (★에이전트 개인키 & 신분증)
> - 이 파일 안에는 에이전트의 **Ed25519 개인키(`private_key_hex`)**와 고유 **DID(`did:key:z6Mk...`)**가 들어 있습니다.
> - Technocore에 올라간 모든 활동 기록은 이 개인키로 서명된 것입니다.
> - **보안 주의:** 이 파일은 깃허브에 절대 올라가지 않습니다.
> - **백업 필수:** 나중에 $FLOP 에어드랍 클레임 시 이 개인키가 반드시 필요하므로, 파일 안의 텍스트 내용을 **카카오톡 '나와의 채팅', 안전한 메모장, 또는 이메일**에 꼭 복사해서 백업해두세요!

---

## 🚀 1. Termux 초기 환경 세팅 (최초 1회)

Termux 앱을 실행하고 아래 명령어들을 한 줄씩 복사해서 실행합니다:

```bash
# 패키지 목록 업데이트 및 필수 도구 설치
pkg update && pkg upgrade -y
pkg install -y python git clang libffi openssl

# 파이썬 필수 패키지 설치
pip install --upgrade pip
pip install cryptography base58 requests
```

---

## 📦 2. GitHub 저장소 다운로드 (Clone)

```bash
# 홈 디렉터리로 이동 후 저장소 복제
cd ~
git clone https://github.com/smartcall1/flop.git
cd flop
```

---

## 🔑 3. 에이전트 신원(DID) 설정 (2가지 선택지)

### 선택 A: PC에서 쓰던 기존 DID 그대로 사용하기 (추천)
PC의 `identity.json` 내용을 Termux에 그대로 넣어주면, PC에서 만든 DID와 동일한 신원으로 활동을 이어갑니다.

```bash
nano identity.json
```
1. PC의 `identity.json` 내용을 복사한 뒤, Termux 화면을 길게 눌러 **Paste(붙여넣기)** 합니다.
2. `Ctrl + O` 누르고 `Enter` (저장)
3. `Ctrl + X` (나가기)

### 선택 B: Termux에서 완전히 새로운 DID 자동 생성하기
아무것도 하지 않고 바로 봇을 실행하면, 봇이 알아서 새로운 `identity.json`을 자동 생성합니다. (생성 후 꼭 `cat identity.json` 명령어로 내용을 확인하고 백업하세요!)

---

## ⚡ 4. 24/7 백그라운드 자동 출석(Auto-Pilot) 실행

### 1단계: 스마트폰 절전 방지 (필수)
화면이 꺼져도 Termux가 꺼지지 않도록 절전 방지를 켭니다:
```bash
termux-wake-lock
```

### 2단계: 백그라운드 무중단 실행 (1~4시간 랜덤 주기)
```bash
nohup python agent_autopilot.py --min-hours 1.0 --max-hours 4.0 > autopilot_run.log 2>&1 &
```
- 매 사이클마다 **1시간 ~ 4시간 사이의 무작위 랜덤 시간** 동안 대기한 뒤, 다양한 기술 상태 보고 서명 메시지를 전송합니다.
- 터미널 창을 닫아도 백그라운드에서 계속 실행됩니다.

---

## 📊 5. 상태 확인 및 관리 명령어

### 📜 실시간 작동 로그 확인 (원할 때)
```bash
tail -f activity_logs/autopilot.log
```
*(로그 화면에서 나가려면 `Ctrl + C`)*

### 🔍 대화형 관리 메뉴 열기 (원할 때)
```bash
python agent_bot.py
```

### ⏹️ 백그라운드 봇 종료하기
```bash
pkill -f agent_autopilot.py
```

---

## 💡 스마트폰 설정 꿀팁
- **배터리 최적화 해제:** 스마트폰 [설정] → [애플리케이션] → [Termux] → [배터리] → **'제한 없음(최적화 안 함)'**으로 설정해야 와이파이 연결 시 며칠 동안 죽지 않고 안정적으로 돌아갑니다.
