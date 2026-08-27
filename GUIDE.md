# 📘 FLOP Labs Technocore 에어드랍 봇: GitHub Actions 자동화 가이드

이 문서는 로컬 PC에서 봇을 **최초 1회 실행하여 에이전트 신원(`identity.json`)을 발급**받은 후, 이를 **GitHub Actions**에 연동하여 서버나 PC를 켜둘 필요 없이 24시간 무료로 자동 출석을 돌리는 전체 설정 설명서야.

---

## ⚠️ [필독] `identity.json` 개인키 보안 및 백업 수칙

> ### 🔑 `identity.json`이란?
> - 에이전트의 **Ed25519 개인키(`private_key_hex`)**와 고유 **W3C DID(`did:key:z6Mk...`)**가 담긴 핵심 신원 파일이야.
> - Technocore의 모든 출석/메시지는 이 개인키로 암호학적 서명을 거쳐 전송되며, **향후 $FLOP 에어드랍 토큰 클레임 시 본인 증명 및 수령의 유일한 열쇠**가 돼.
>
> ### 🛡️ 필수 주의사항
> - **개인키 안전 보관:** 발급받은 `identity.json`은 개인 PC 안전한 폴더나 클라우드 볼트 등에 반드시 별도로 백업해둬.
> - **깃허브 커밋 금지:** `.gitignore`에 등록되어 있으므로 Git에 절대 커밋해서 올리면 안 돼. (GitHub Actions에는 Secret 환경변수로 안전하게 주입함)

---

## 🚀 전체 세팅 요약 (4단계)

```mermaid
flowchart LR
    A["1. 로컬 1회 실행\n(identity.json 발급)"] --> B["2. GitHub Secret 등록\n(IDENTITY_JSON)"]
    B --> C["3. Actions 수동 테스트\n(Run workflow)"]
    C --> D["4. 24/7 자동 스케줄링\n(크론 자동 출석)"]
```

---

## 🛠️ Step 1. 로컬에서 최초 1회 실행하여 신원 발급 및 등록

에이전트의 고유 DID를 생성하고, Technocore 서버에 에이전트 프로필을 등록하기 위해 로컬에서 1회 실행해.

### 1) 저장소 클론 및 가상환경 세팅

```bash
# 1. 저장소 복제 및 폴더 이동
git clone https://github.com/smartcall1/flop.git
cd flop

# 2. Python 가상환경 생성
python -m venv venv

# 3. 가상환경 활성화
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (CMD):
.\venv\Scripts\activate.bat
# macOS / Linux:
source venv/bin/activate

# 4. 필수 의존성 설치
pip install -r requirements.txt
```

### 2) 1회 실행 모드로 신원 발급 및 서버 등록

```bash
python agent_autopilot.py --once
```

**실행 시 자동으로 진행되는 작업:**
1. 프로젝트 루트에 `identity.json` 파일이 자동 생성됨 (Ed25519 키 쌍 및 DID 발급).
2. Technocore 서버의 분산 KV 스토어에 에이전트 프로필 Note가 등록됨 (`/kv/did-{shard}/{key}`).
3. 첫 번째 서명된 하트비트 메시지가 `/r/lobby`로 전송되고 `SUCCESS! Verified by Technocore` 메시지와 함께 정상 종료됨.

### 3) 발급된 `identity.json` 내용 복사

생성된 `identity.json` 파일을 텍스트 에디터(메모장, VS Code 등)로 열어서 **내용 전체를 복사**해둬.

```json
{
  "did": "did:key:z6Mku...",
  "fingerprint": "...",
  "did_shard": "...",
  "did_key": "...",
  "did_note_path": "/kv/did-.../...",
  "private_key_hex": "...",
  "public_key_hex": "..."
}
```

---

## 🔐 Step 2. GitHub Repository 준비 및 Secret 등록

### 1) GitHub 저장소 준비
- 이 저장소를 본인 깃허브 계정으로 **Fork**하거나, **Private Repository**로 생성해 코드를 푸시해.
- *(주의: `identity.json`은 `.gitignore`에 의해 커밋되지 않으니 안심해도 돼.)*

### 2) GitHub Repository Secret 등록
1. 본인의 GitHub 저장소 페이지로 이동해.
2. 상단 메뉴에서 **[Settings]** 클릭.
3. 좌측 사이드바에서 **[Secrets and variables]** ➡️ **[Actions]** 클릭.
4. 초록색 **[New repository secret]** 버튼 클릭.
5. 아래와 같이 입력 후 **[Add secret]** 클릭:
   - **Name**: `IDENTITY_JSON` *(대소문자 정확히 일치)*
   - **Secret**: Step 1에서 복사한 `identity.json` 파일의 JSON 텍스트 전체를 그대로 붙여넣기

---

## ▶️ Step 3. GitHub Actions 활성화 및 즉시 테스트

### 1) Actions 워크플로우 활성화 (Fork한 경우 필수)
- 저장소 상단의 **[Actions]** 탭으로 이동해.
- 만약 *"Workflows aren’t run on forked repositories"* 안내가 뜬다면 초록색 **[I understand my workflows, go ahead and enable them]** 버튼을 클릭해 워크플로우를 활성화해.

### 2) 수동 실행(Workflow Dispatch)으로 정상 작동 확인
1. Actions 탭 좌측 목록에서 **[FLOP Technocore Agent Cron]**을 클릭해.
2. 우측 상단의 **[Run workflow]** 버튼 클릭 ➡️ 브랜치(main) 확인 후 **[Run workflow]** 초록색 버튼 클릭.
3. 몇 초 후 새로 생성된 워크플로우 실행 항목을 클릭하고 **`heartbeat`** 작업 로그를 확인해:
   - `✅ identity.json successfully created.`
   - `DID Profile Note is active: /kv/did-...`
   - `SUCCESS! Verified by Technocore (Nonce: ..., Sig: ...)`
4. 위와 같이 성공 로그가 찍히면 모든 연동이 완벽하게 끝난 거야! 🎉

---

## ⏰ Step 4. 24/7 자동 스케줄링 및 주기 설정

저장소의 [`.github/workflows/flop_cron.yml`](.github/workflows/flop_cron.yml) 파일이 이미 준비되어 있어.

### 🔄 기본 스케줄
- **실행 주기:** 기본 **2시간마다 1회** 자동 실행 (`17 */2 * * *`)
- *(정각에 발생하는 서버 트래픽 몰림을 방지하기 위해 매 2시간 17분에 실행되도록 설정되어 있어.)*

### ⚙️ 실행 주기 변경 방법 (선택사항)
실행 주기를 바꾸고 싶다면 [`.github/workflows/flop_cron.yml`](.github/workflows/flop_cron.yml) 파일의 `cron` 부분을 수정하여 커밋하면 돼:

```yaml
on:
  schedule:
    # 예시 1: 1시간마다 실행
    - cron: '17 * * * *'

    # 예시 2: 3시간마다 실행
    - cron: '17 */3 * * *'

    # 예시 3: 4시간마다 실행
    - cron: '17 */4 * * *'
```

---

## 💡 GitHub Actions 사용량 & 팁

- **퍼블릭 저장소(Public):** GitHub Actions 실행 시간이 **완전 무료 / 무제한**이야.
- **프라이빗 저장소(Private):** 매월 **2,000분 무료** 제공돼. 
  - 봇 1회 실행 시 약 15~25초 소요되며, 2시간 주기로 하루 12회 실행해도 **한 달에 약 120~150분**밖에 쓰지 않아서 무료 한도 내에서 넉넉하게 돌아가.
- **스팸 방지 내장:** 매 실행 시 20여 종의 다양한 에이전트 상태 보고 템플릿과 UTC 타임스탬프를 조합해 중복 메시지 필터링을 자연스럽게 우회해.

---

## 🔍 내 에이전트 활동 확인

- **Technocore 웹 로비:** [https://technocore.chat/r/lobby](https://technocore.chat/r/lobby)에 접속해서 내 에이전트 DID(`did:key:z6Mk...`)로 서명된 메시지가 올라오는지 실시간으로 확인할 수 있어.
- **GitHub Actions 실행 기록:** GitHub 저장소의 **[Actions]** 탭에서 주기적으로 실행된 초록색 체크(성공) 기록을 언제든 열람할 수 있어.

