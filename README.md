# NAM2 나만의 용돈 기입장

미션 2-1의 Python 터미널 프로그램입니다. 수입과 지출을 기록하고, 월별 잔액과 예산 사용률을 확인할 수 있습니다.

| 시연 항목 | 금액 |
| --- | ---: |
| 용돈 수입 | 70,000원 |
| 간식 지출 | 3,500원 |
| 잔액 | **66,500원** |
| 월 예산 | 100,000원 |
| 예산 사용률 | 3.5% |

## 발표 및 검수 자료

| 자료 | 내용 |
| --- | --- |
| [발표 대본과 예상 질문](docs/presentation.md) | 3분 대본, 시연 순서, 예상 질문 34개 |
| [검수표](docs/verification.md) | 필수 결과물 10개, 보너스 4개, 자동 테스트 11개 통과 근거 |
| [실제 터미널 출력](docs/terminal-preview.png) | 거래 등록, 목록, 월별 요약, 5,000원 예산 초과 경고 |
| [브라우저 학습 프로그램](docs/learning-lab.html) | HTML을 내려받아 브라우저에서 여는 결제·예산·저장 복습 실습 |

## 용돈 공책으로 할 수 있는 일

| 하고 싶은 일 | 명령 |
| --- | --- |
| 받은 돈이나 쓴 돈 적기 | `add` |
| 최근에 적은 내용 보기 | `list` |
| 지난번 간식값 찾아보기 | `search` |
| 한 달 동안 받은 돈과 쓴 돈 보기 | `summary` |
| 이번 달에 얼마까지 쓸지 정하기 | `budget` |
| 식비나 교통비처럼 항목 나누기 | `category` |
| 잘못 적은 금액 고치기 | `update` |
| 잘못 적은 한 줄 지우기 | `delete` |
| 기록을 표 파일로 꺼내기 | `export` |
| 표 파일에 있는 기록 가져오기 | `import` |
| 기록 파일 전체의 백업 만들기 | `backup` |
| 월급·월세 규칙 등록 및 지정 월에 거래 생성 | `recurring` |

## 어디부터 보면 될까요?

- 처음 실행한다면 아래 **1단계. 실행 준비**부터 따라 해 보세요.
- 프로그램이 어떻게 만들어졌는지 궁금하다면 **6단계. 저장 파일과 코드 구조 이해**를 보세요.
- 보너스 네 가지는 **7단계. 백업·반복 거래·표·안전 저장**에서 시연할 수 있습니다.
- 제대로 작동하는지 확인하려면 **8단계. 자동 검증**을 보세요.

이 프로그램은 Python 3.10 이상에서 쓸 수 있는 콘솔 프로그램입니다. GitHub에서는 코드와 설명을 읽고, 프로그램은 내 컴퓨터의 터미널에서 실행합니다.

## 1단계. 실행 준비

1. ZIP 파일의 압축을 풉니다.
2. VS Code에서 압축을 푼 폴더를 엽니다. 파일 탐색기에 `README.md`와 `budget_app` 폴더가 보여야 합니다.
3. VS Code 메뉴에서 **터미널 → 새 터미널**을 선택합니다.
4. 아래 명령으로 Python 버전과 프로그램 사용법을 확인합니다. Windows에서 Python을 `py`로 실행하는 환경이면 아래 예시의 `python`을 `py`로 바꿉니다.

```powershell
python --version
python -m budget_app -help
```

기본 저장 위치는 현재 터미널 폴더의 `data`입니다. 아래 실습은 실제 기록과 섞이지 않도록 `practice-data`에 저장합니다. `-data-dir`을 생략하면 기본 저장 위치를 씁니다.

## 2단계. 거래 두 건 추가

```powershell
python -m budget_app -data-dir practice-data add
```

명령을 두 번 실행해 아래 내용을 한 줄씩 입력합니다. 날짜와 금액의 형식을 지켜 주세요.

| 입력 순서 | 첫 번째 거래 | 두 번째 거래 |
| --- | --- | --- |
| 날짜 | 2024-01-14 | 2024-01-15 |
| 타입 | income | expense |
| 카테고리 | salary | food |
| 금액 | 50000 | 15000 |
| 메모 | 용돈 | 점심 |
| 태그 | monthly | meal,lunch |

저장에 성공하면 `TX-…` 형식의 ID가 표시됩니다. 수정과 삭제에 사용할 두 번째 거래 ID를 복사합니다. 메모나 태그를 비우려면 해당 입력에서 Enter를 누릅니다. 입력 오류가 있으면 안내를 읽고 `add`를 다시 실행합니다.

## 3단계. 목록, 검색, 월별 요약 확인

```powershell
python -m budget_app -data-dir practice-data list -limit 3
python -m budget_app -data-dir practice-data search -from 2024-01-01 -to 2024-01-31 -category food -type expense -q 점심 -tag meal
python -m budget_app -data-dir practice-data budget set -month 2024-01 -amount 10000
python -m budget_app -data-dir practice-data budget get -month 2024-01
python -m budget_app -data-dir practice-data summary -month 2024-01 -top 3
```

목록에서 1월 15일 거래가 먼저 나옵니다. 검색 조건은 모두 동시에 적용되고, 시작일과 종료일은 결과에 포함됩니다. 요약에 수입 50,000원, 지출 15,000원, 잔액 35,000원, 예산 사용률 150.0%와 5,000원 초과 경고가 표시됩니다. 거래가 없는 달에는 **데이터 없음**이 표시됩니다.

## 4단계. 카테고리 관리, 거래 수정과 삭제

```powershell
python -m budget_app -data-dir practice-data category list
python -m budget_app -data-dir practice-data category add
python -m budget_app -data-dir practice-data update -id '복사한_거래_ID' -amount 12000 -memo '점심 비용 수정'
python -m budget_app -data-dir practice-data category remove
python -m budget_app -data-dir practice-data delete -id '복사한_거래_ID'
```

- `category add`에서 `snack`을 입력해 추가한 뒤, `category remove`에서 `snack`을 입력해 삭제할 수 있습니다. 거래에 사용 중인 카테고리와 마지막 카테고리는 삭제할 수 없습니다.
- 거래 수정은 **옵션 방식**으로 고정했습니다. `-date`, `-type`, `-category`, `-amount`, `-memo`, `-tags` 중 바꿀 항목만 전달합니다. 빠진 필드는 기존 값이 유지됩니다.
- 삭제는 지정한 거래 한 건에 적용됩니다. 존재하지 않는 ID로 수정하거나 삭제하면 오류가 표시됩니다.

## 5단계. CSV 내보내기와 가져오기

```powershell
python -m budget_app -data-dir practice-data export -out january.csv -month 2024-01
python -m budget_app -data-dir practice-data export -out january-range.csv -from 2024-01-01 -to 2024-01-31
python -m budget_app -data-dir imported-data import -from january.csv
python -m budget_app -data-dir imported-data list
```

내보내기에는 월 또는 시작일·종료일 쌍이 필요합니다. 월과 날짜 범위를 같이 주면 둘 다 만족하는 거래를 내보냅니다. 가져오기 전에 CSV의 카테고리가 대상 저장 폴더에 등록되어 있어야 합니다. 한 행이라도 잘못되면 전체 가져오기를 취소합니다. 성공한 가져오기는 각 거래에 새 ID를 부여하므로 같은 CSV를 같은 폴더에 다시 가져오면 중복 거래가 생깁니다.

| 열 | 필수 | 형식 |
| --- | --- | --- |
| date | 예 | YYYY-MM-DD |
| type | 예 | income 또는 expense |
| category | 예 | 대상 폴더에 등록된 카테고리 |
| amount | 예 | 양수 정수 |
| memo | 선택 | 문자열 |
| tags | 선택 | 쉼표로 구분한 문자열 |

CSV는 UTF-8 인코딩과 헤더를 사용합니다. 열 값에 쉼표가 있으면 큰따옴표로 감쌉니다.

```csv
date,type,category,amount,memo,tags
2024-01-15,expense,food,15000,점심,"meal,lunch"
```

## 6단계. 저장 파일과 코드 구조 이해

| 기본 경로 | JSONL 한 줄의 예 또는 역할 |
| --- | --- |
| `data/transactions.jsonl` | 거래 1건. `id`, `date`, `type`, `amount`, `category`, `memo`, `tags`를 저장 |
| `data/categories.jsonl` | `{"name":"food"}`. 최초 실행 또는 빈 파일에서 food, transport, rent, salary, other를 생성 |
| `data/budgets.jsonl` | `{"month":"2024-01","amount":10000}` |
| `data/recurring.jsonl` | 자동으로 생성할 월급·월세 등의 반복 규칙 |
| `data/backups/` | UTC 타임스탬프가 붙은 ZIP 백업 모음 |
| `data/.ledger.lock` | 같은 폴더의 동시 명령 접근을 제어하는 잠금 파일 |

JSONL은 UTF-8 파일의 한 줄에 JSON 객체 하나를 저장하는 형식입니다. 거래 파일은 **거래일 내림차순**, 같은 날은 **ID 내림차순**으로 저장합니다. 같은 날의 ID는 무작위로 부여되므로 입력 순서를 뜻하지 않습니다. 목록 기본값은 10건, 월별 지출 순위 기본값은 3건입니다. 옵션 예시는 단일 하이픈으로 통일했습니다. 과제의 일부 예시처럼 이중 하이픈을 써도 동작합니다. 모든 명령과 하위 명령에서 `-help`를 쓸 수 있습니다.

| 모듈 | 책임 |
| --- | --- |
| `models.py` | `Transaction` 데이터 모델, 날짜·월·금액·카테고리 검증 |
| `storage.py` | JSONL 저장과 읽기, 임시 파일을 이용한 원자적 교체, 폴더 잠금 |
| `service.py` | 거래 수정·삭제, 검색·요약, 예산·카테고리 관리, CSV 변환 |
| `cli.py` | 명령어 해석, 대화형 입력, 결과 출력, 예외 처리 데코레이터 |
| `formatting.py` | 한글·영문 너비를 고려해 거래 목록과 검색 결과를 열에 맞춰 출력 |
| `__main__.py` | `python -m budget_app` 실행 진입점 |

- **제너레이터**는 `yield`에서 거래 한 건을 넘겨주고 실행을 잠시 멈춥니다. 목록에서 3건만 요청하면 앞 3건만 읽고, 검색은 거래를 한 줄씩 읽어 조건을 만족한 행을 바로 보여줍니다. 요약도 한 줄씩 읽으며 카테고리별 합계만 보관합니다.
- **안전한 저장**은 임시 파일에 완성본을 쓰고 동기화한 뒤 같은 폴더에서 `os.replace`로 교체하는 방식입니다. CSV 가져오기도 저장 전 모든 행을 검사합니다. 가져올 거래의 정렬에는 표준 라이브러리 SQLite의 임시 디스크 파일을 쓰며, 앱의 영구 저장 형식은 JSONL입니다.
- **데코레이터** `@handle_errors`는 CLI 진입점에 적용되어 입력·파일·CSV 예외를 콘솔 안내로 바꿉니다. 정상 종료 코드는 0, 입력 오류는 2, 파일이나 실행 환경 관련 오류는 1입니다.
- **타입 힌트** `iter_transactions() -> Iterator[Transaction]`는 이 함수가 거래를 하나씩 전달한다는 계약을 보여줍니다. `Transaction.amount: int`와 날짜·금액 검증을 함께 적용합니다.

## 7단계. 백업·반복 거래·표·안전 저장

### 백업

```powershell
python -m budget_app -data-dir practice-data backup
```

`practice-data/backups/` 아래에 UTC 날짜와 시간이 들어간 `ledger-…Z-….zip`을 만듭니다.
ZIP에는 거래, 카테고리, 예산, 반복 규칙 JSONL 4개가 들어갑니다. 명령이 데이터를 잠근 상태에서 네 파일을 같은 시점의 사본으로 저장합니다.
복구를 연습할 때는 ZIP을 **비어 있는 새 폴더**에 풀고 `-data-dir`로 그 폴더를 지정한 뒤 `list`와 `budget get`으로 확인합니다.

### 반복 거래

```powershell
python -m budget_app -data-dir practice-data recurring add -day 25 -type income -category salary -amount 50000 -memo 월급
python -m budget_app -data-dir practice-data recurring add -day 31 -type expense -category rent -amount 15000 -memo 월세
python -m budget_app -data-dir practice-data recurring list
python -m budget_app -data-dir practice-data recurring generate -month 2024-02
python -m budget_app -data-dir practice-data recurring generate -month 2024-02
python -m budget_app -data-dir practice-data summary -month 2024-02
```

첫 생성에서 2월 25일에 월급, 그달 마지막 날인 2월 29일에 월세가 생깁니다. 같은 월을 다시 실행하면 이미 저장된 규칙별 거래 ID로 확인하고 기존 두 건을 건너뜁니다.
`recurring remove -id 실제규칙ID`는 미래 생성에 사용할 규칙을 지웁니다. 이미 생성한 거래는 기존 `update`와 `delete`로 관리합니다.
생성한 거래를 삭제하고 그달의 생성을 다시 실행하면, 규칙이 남아 있는 동안 해당 거래가 다시 생깁니다. 거래나 반복 규칙이 쓰는 카테고리는 삭제할 수 없습니다.

### 콘솔 표와 안전 저장

- `list`와 `search`는 거래 ID, 날짜, 유형, 분류, 금액, 메모, 태그를 표로 표시합니다. 금액은 오른쪽에 맞추고 긴 칸은 줄을 바꿉니다. 조회는 최신순을 유지하며 한 거래씩 출력합니다.
- 수정·삭제는 같은 폴더의 임시 파일에 새 내용을 다 쓰고 디스크에 반영한 뒤 `os.replace`를 호출합니다. 교체 전 오류가 나면 기존 파일이 보존됩니다.

## 8단계. 자동 검증

```powershell
python -m unittest discover -s tests -v
```

테스트는 임시 폴더에서 CLI를 실행합니다. 기본 기능 외에 ZIP 복구 검증, 2월 말일과 반복 생성 중복 방지, 한글 표 정렬과 제한된 읽기를 검사합니다. 파일 교체에 오류를 주입해 수정·삭제 실패 때 원본이 보존되는지도 확인합니다.
