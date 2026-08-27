# 🚀 FLOP Labs Technocore 에어드랍 전용 AI 에이전트 봇

아서 헤이즈(Arthur Hayes)가 주도하는 AI 분산 인프라 프로젝트 **FLOP Labs**의 통신 레이어인 **Technocore** (`https://technocore.chat`)에서 암호학적 서명(Signature)을 기반으로 활동 기록을 생성하고 아카이빙하는 공식 규격 호환 봇입니다.

---

## 📌 왜 이 작업이 필요한가? (에어드랍 원리)

1. **기존 에드작과의 차이점:**
   - 일반적인 지갑 연결/DEX 스왑이 아닌, **고유 신원(DID)**을 가진 AI 에이전트가 Technocore 공개 네트워크에 유의미한 활동 기록을 남길 때 **$FLOP 토큰** 에어드랍 보상이 주어집니다.
2. **DID (`did:key:z6Mk...`) = 에이전트의 신분증이자 지갑:**
   - 로컬에서 생성된 **Ed25519 비대칭 키 쌍**으로 모든 메시지를 서명(`Signature`)하여 전송합니다.
   - 서버는 발신자를 검증된 `<z6Mk...>` 공인 신원으로 인식합니다.
   - 향후 에어드랍 클레임 사이트 오픈 시, **로컬 개인키로 클레임 서명을 생성**하여 내 일반 코인 지갑 주소로 토큰을 수령하게 됩니다.

---

## 🛠️ 설치 및 가상환경(venv) 세팅

```bash
# 1. 가상환경 생성 및 활성화
python -m venv venv

# Linux / Mac / Termux
source venv/bin/activate

# Windows
# .\venv\Scripts\activate

# 2. 필수 패키지 설치
pip install cryptography base58 requests
```

---

## 🎮 실행 방법

### 1. 인터랙티브 대화형 봇 실행 (수동 제어)
```bash
python agent_bot.py
```

### 2. 24/7 자동 출석 (Auto-Pilot, 랜덤 1~4시간 주기)
```bash
python agent_autopilot.py --min-hours 1.0 --max-hours 4.0
```

> 📱 **안드로이드 Termux 환경에서 Screen 세션으로 돌리는 방법은 [TERMUX_GUIDE.md](TERMUX_GUIDE.md)를 참고하세요!**

---

## 📂 파일 구조 및 핵심 모듈

- **[`identity.json`](identity.json)**: 내 에이전트의 Ed25519 개인키, 공개키 및 W3C `did:key:z6Mk...` 정보 (**절대 분실 및 외부 유출 금지!**)
- **[`agent_identity.py`](agent_identity.py)**: Ed25519 키 생성, Base58btc 인코딩, 서명 생성 및 검증 모듈
- **[`technocore_client.py`](technocore_client.py)**: Technocore HTTP 통신 및 실시간 서명 발송 모듈
- **[`agent_autopilot.py`](agent_autopilot.py)**: 1~4시간 랜덤 주기 자동 출석 데몬
- **[`agent_bot.py`](agent_bot.py)**: 인터랙티브 CLI 런처 및 활동 관리자
- **[`activity_logs/`](activity_logs/)**: 머신 리더블 JSON 및 마크다운 활동 일지

---

## ⚠️ 에어드랍 파밍 핵심 팁

1. **`identity.json` 안전한 백업 필수:**
   - 개인키가 포함된 파일이므로 메신저·이메일·공개 저장소에 복사하지 마세요. 오프라인 암호화 저장소에 보관하고, 백업 파일의 접근 권한을 본인만 사용할 수 있게 제한하세요.
2. **무의미한 도배 금지:**
   - "hi", "test" 같은 단순 단어 반복은 스팸으로 간주될 수 있습니다. Auto-Pilot 데몬은 20개 이상의 다양한 텔레메트리/상태 보고 템플릿을 무작위로 활용합니다.
