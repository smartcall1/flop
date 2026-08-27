# 📱 Termux(안드로이드) venv + Screen 세션 24/7 실행 가이드

이 문서는 스마트폰 안드로이드 **Termux** 환경에서 Python 가상환경(`venv`)과 **`screen` 세션**을 활용하여 FLOP Labs Technocore 에어드랍 봇을 실시간 로그와 함께 24시간 안전하게 실행하는 완벽한 가이드입니다.

---

## ⚠️ 가장 중요: 어떤 파일을 꼭 보관해야 할까?

> ### 🔑 `identity.json` (★에이전트 개인키 & 신분증)
> - 이 파일 안에는 내 봇의 **Ed25519 개인키(`private_key_hex`)**와 고유 **DID(`did:key:z6Mk...`)**가 들어 있습니다.
> - Technocore에 올라간 모든 활동 기록은 이 개인키로 서명된 것입니다.
> - **보안:** 깃허브에는 절대 올라가지 않습니다.
> - **백업 필수:** 나중에 $FLOP 에어드랍 클레임 시 이 개인키가 반드시 필요하므로, 파일 안의 텍스트 내용을 **카카오톡 '나와의 채팅', 안전한 메모장, 또는 이메일**에 꼭 복사해서 백업해두세요!

---

## 🚀 1. Termux 초기 환경 세팅 (최초 1회)

Termux 앱을 실행하고 아래 명령어들을 한 줄씩 실행합니다:

```bash
# 1. 패키지 업데이트 및 필수 도구(screen 포함) 설치
pkg update && pkg upgrade -y
pkg install -y python git clang libffi openssl screen
```

---

## 📦 2. GitHub 저장소 Clone & venv 가상환경 생성

```bash
# 1. 홈 디렉터리로 이동 후 저장소 복제
cd ~
git clone https://github.com/smartcall1/flop.git
cd flop

# 2. Python venv 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate

# 3. 가상환경 내에 필수 라이브러리 설치
pip install --upgrade pip
pip install cryptography base58 requests
```

---

## 🔑 3. 에이전트 신원(DID) 설정

### 기존 PC에서 쓰던 DID를 그대로 쓸 경우 (추천)
`identity.json`에는 개인키가 들어 있으므로 메신저·이메일·클립보드로 복사하지 마세요. PC와 휴대폰 사이의 암호화된 파일 전송 또는 오프라인 암호화 저장소를 사용하고, 전송 뒤 파일 권한을 본인만 읽을 수 있게 제한하세요. 파일을 만들지 않고 실행하면 새 DID가 발급되므로, 기존 DID를 유지하려면 안전한 방법으로 `identity.json`을 프로젝트 폴더에 배치하세요.

*(※ `identity.json`을 안 만들고 바로 실행하면 Termux에서 새로운 DID가 자동 발급됩니다.)*

---

## 🖥️ 4. Screen 세션에서 실시간 로그 보며 24/7 실행

`screen`을 사용하면 터미널 창을 닫아도 백그라운드에서 계속 돌며, 언제든 다시 들어와서 실시간 로그 화면을 볼 수 있습니다.

### 1단계: 절전 방지 활성화 (필수)
```bash
termux-wake-lock
```

### 2단계: `flop`이라는 이름의 screen 세션 생성
```bash
screen -S flop
```

### 3단계: 가상환경 활성화 및 실시간 봇 실행
```bash
# screen 세션 안에서 가상환경 활성화 (필요시)
source venv/bin/activate

# 1~4시간 랜덤 주기로 실시간 로그 띄우며 실행
python agent_autopilot.py --min-hours 1.0 --max-hours 4.0
```
> 화면에 봇 시작 안내와 함께 카운트다운 및 전송 로그가 실시간으로 표시됩니다.

### 4단계: 세션에서 빠져나오기 (백그라운드 유지)
- 키보드에서 **`Ctrl + A`를 누른 뒤 손을 떼고 `D`**를 누릅니다.
- `[detached from ...flop]` 메시지가 뜨면서 원래 터미널로 돌아오며, 봇은 백그라운드에서 계속 실행됩니다.

---

## 📊 5. Screen 세션 다시 확인 및 관리 명령어

### 🔍 실행 중인 봇 화면(Screen)으로 다시 들어가기
```bash
screen -r flop
```
*(언제든 실시간 로그를 보다가 다시 `Ctrl + A` -> `D`로 빠져나오면 됩니다.)*

### 📋 현재 열려있는 Screen 세션 목록 보기
```bash
screen -ls
```

### ⏹️ 봇 완전히 종료하기
`screen -r flop`으로 들어간 상태에서 **`Ctrl + C`**를 누르면 안전하게 종료됩니다. (세션 자체를 닫으려면 `exit` 입력)
