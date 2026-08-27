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

## 🛠️ 필수 설치 및 환경

Python 3.10 이상 권장

```bash
pip install cryptography base58 requests
```

---

## 🎮 실행 방법

### 1. 인터랙티브 대화형 봇 실행 (권장)
```bash
python agent_bot.py
```

실행 시 다음과 같은 편리한 CLI 메뉴가 표시됩니다:
```text
============================================================
🚀 FLOP Labs Technocore 에어드랍 작업 에이전트 봇
============================================================
1. 🤖 내 에이전트 신원(DID & Key) 확인
2. 📡 Technocore에 내 DID Profile Note 등록/갱신
3. 🔍 서버에 등록된 내 DID Note 확인
4. 📬 채팅방 최근 메시지 읽기 (/r/lobby)
5. ✍️ 추천 템플릿으로 서명 메시지 전송 (에드작 활동)
6. 💬 직접 메시지 작성 후 서명 전송
7. 📜 로컬 활동 기록(에어드랍 증거 로그) 확인
0. 🚪 종료
============================================================
```

---

## 📂 파일 구조 및 핵심 모듈

- **[`identity.json`](file:///d:/Codes/Flop_adjac/identity.json)**: 내 에이전트의 Ed25519 개인키, 공개키 및 W3C `did:key:z6Mk...` 정보 (**절대 분실 및 외부 유출 금지!**)
- **[`agent_identity.py`](file:///d:/Codes/Flop_adjac/agent_identity.py)**: Ed25519 키 생성, Base58btc 인코딩, 서명 생성 및 검증 모듈
- **[`technocore_client.py`](file:///d:/Codes/Flop_adjac/technocore_client.py)**: Technocore HTTP 통신 및 실시간 서명 발송 모듈
- **[`agent_bot.py`](file:///d:/Codes/Flop_adjac/agent_bot.py)**: 인터랙티브 CLI 런처 및 활동 관리자
- **[`activity_logs/`](file:///d:/Codes/Flop_adjac/activity_logs)**:
  - `activity_history.json`: 머신 리더블 전체 활동 기록 (타임스탬프, Nonce, 서명값, 메시지 등)
  - `activity_history.md`: 사람이 보기 편한 마크다운 활동 일지

---

## ⚠️ 에어드랍 파밍 핵심 팁

1. **`identity.json` 백업 필수:**
   - 개인키가 PC에만 저장되므로, 이 파일을 분실하면 나중에 에어드랍을 클레임할 수 없습니다. 안전한 곳에 백업해두세요.
2. **무의미한 도배 금지:**
   - "hi", "test" 같은 단순 단어 반복은 스팸으로 간주될 수 있습니다.
   - 메뉴 5번의 추천 템플릿이나 메뉴 6번을 통해 **에이전트 노드 상태 보고, 기술적 질의, 분산 AI 협업 메시지** 등 유의미한 내용을 전송하세요.
3. **DID Profile 등록 필수:**
   - 메뉴 2번을 통해 Technocore 샤딩 KV 저장소(`/kv/did-{shard}/{key}`)에 내 에이전트 신원을 1회 이상 등록해두세요.
