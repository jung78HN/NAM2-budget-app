# 미션 2-1 · 나만의 용돈 기입장

Python 3.10 이상에서 표준 라이브러리만으로 실행하는 콘솔 가계부입니다. 한 번에 명령 하나를 실행합니다. 금액 단위는 원입니다.

## 1. 실행 방법

이 README가 있는 폴더에서 터미널을 열고 다음 명령으로 사용법을 확인합니다.

```bash
python -m budget_app -help
```

## 2. 직접 기록하기

기본 명령은 `python -m budget_app <명령> [옵션]`입니다. 모든 명령과 하위 명령에서 `-help`, `--help`, `-h`를 지원합니다. 긴 옵션은 하이픈 한 개와 두 개를 모두 허용합니다.

```console
$ python -m budget_app add
날짜(YYYY-MM-DD): 2027-01-02
타입(income/expense): expense
등록 목록: allowance, education, etc, food, hobby, rent, salary, shopping, transport
카테고리: food
금액(양수): 5000
메모(선택): 떡볶이
태그(쉼표 구분, 선택): 간식,분식
```

수입은 income, 지출은 expense입니다. 금액은 쉼표 없이 양의 정수로 입력합니다. 메모와 태그는 엔터로 건너뛸 수 있습니다. 저장 후 표시되는 `TX-000001` 형식의 ID 전체를 복사하세요. 잘못된 입력은 원인과 힌트를 출력하고 종료합니다. 수정 후 다시 실행하세요.

## 3. 명령 예시

아래 명령은 기본 data 폴더를 사용합니다.

```bash
python -m budget_app list -limit 10
python -m budget_app search -from 2027-01-01 --to 2027-01-31 -category food -type expense -q 떡볶이 -tag 분식
python -m budget_app summary -month 2027-01 -top 3
python -m budget_app budget set --month 2027-01 --amount 100000
python -m budget_app budget show --month 2027-01
python -m budget_app category list
python -m budget_app category add
python -m budget_app category remove --name 간식
python -m budget_app update --id TX-000001 --amount 6000 --memo 저녁 --tags 외식,분식
python -m budget_app delete --id TX-000001
python -m budget_app export --out january.csv --month 2027-01
python -m budget_app export --out week.csv -from 2027-01-01 --to 2027-01-07
python -m budget_app import --from import.csv
python -m budget_app backup
```

- **목록과 검색**은 거래 날짜 내림차순입니다. 같은 날짜는 최근 추가하거나 수정한 항목이 앞에 옵니다. list 기본 10건, search는 모든 일치 항목을 표시합니다. 기간 양끝을 포함합니다. 검색 조건은 모두 충족해야 하며 메모는 대소문자 구분 없이 부분 일치, 태그는 한 항목 전체가 일치해야 합니다.
- **수정은 옵션 방식으로 고정**합니다. --id 이외에 --date, --type, --category, --amount, --memo, --tags 중 하나 이상을 지정합니다. 나머지는 유지합니다. 삭제는 즉시 반영하므로 ID를 먼저 확인하세요.
- **카테고리**는 add와 remove에서 --name 생략 시 직접 입력합니다. 거래 또는 반복 규칙이 쓰는 항목은 삭제할 수 없습니다. 비어 있는 카테고리 파일은 다음 실행에서 기본 목록으로 채웁니다.
- **요약**은 수입에서 지출을 뺀 잔액을 표시합니다. 지출 상위 기본 3개를 합계순으로 표시합니다. 예산 사용률은 지출 ÷ 월 예산 × 100이며 100%를 넘으면 경고합니다. 수입과 예산은 별도입니다. 거래가 없으면 데이터 없음을 표시합니다.

## 4. CSV 교환 규격

가져오기는 아래 형식으로 준비한 import.csv를 사용합니다. UTF-8, 첫 줄 헤더 필수, 쉼표 구분입니다. 아래 순서를 지키세요. 내보내기는 항상 여섯 열이며 가져오기는 선택 열을 생략할 수 있습니다.

| 열 | 필수 | 값 |
| --- | --- | --- |
| date | 예 | 실제 달력 날짜 YYYY-MM-DD |
| type | 예 | income 또는 expense |
| category | 예 | 등록된 카테고리 |
| amount | 예 | 양의 정수 |
| memo | 아니요 | 문자열 |
| tags | 아니요 | 쉼표 구분 태그 |

```csv
date,type,category,amount,memo,tags
2027-01-02,expense,food,5000,떡볶이,"간식,분식"
```

가져올 때 각 행에 새 ID를 부여합니다. 한 행이라도 잘못되면 전체 등록을 취소합니다. 내보내기는 월 또는 시작일과 종료일 쌍이 필요합니다. 두 조건을 모두 주면 교집합을 저장합니다. 기존 CSV는 덮어쓰지 않습니다. CSV에 ID와 반복 규칙은 포함되지 않으므로 전체 복구에는 ZIP 백업을 사용하세요.

## 5. 저장 위치와 복구

기본 위치는 실행 폴더의 `./data`입니다. `python -m budget_app --data-dir mydata list`처럼 변경할 수 있습니다. 처음 실행하면 폴더와 파일이 자동 생성됩니다. UTF-8 JSONL 파일 한 줄에 JSON 객체 하나를 저장합니다.

| 파일 | 내용 |
| --- | --- |
| transactions.jsonl | ID, 날짜, 유형, 카테고리, 금액, 메모, 태그, 반복 생성 식별값 |
| categories.jsonl | 카테고리 이름 |
| budgets.jsonl | 월과 예산 금액 |
| recurring.jsonl | 반복 규칙 ID, 일자와 거래 정보 |
| sequence.jsonl | 마지막으로 예약한 거래번호 |

거래번호는 저장 폴더별로 `TX-000001`부터 증가합니다. 직접 추가, CSV 가져오기, 반복 거래가 같은 번호 체계를 사용합니다. 수정 시 번호를 유지하며 삭제한 번호는 재사용하지 않습니다. 번호 예약 후 저장에 실패하면 번호가 건너뛰어질 수 있습니다. 위 예시의 ID는 list로 확인한 실제 값으로 바꾸세요.

같은 폴더에 대한 동시 실행은 .lock 파일의 운영체제 잠금으로 차단합니다. 종료되면 잠금이 풀리며 파일은 남습니다. 파일은 직접 정렬하거나 편집하지 마세요. 각 쓰기는 같은 폴더의 임시 파일에 기록하고 flush와 fsync 후 os.replace로 교체합니다. 거래 수정·삭제도 동일합니다. 파일 하나 단위의 교체이며 여러 파일을 동시에 복구하는 기능은 없습니다.

**복구 연습**은 backup 실행 후 저장 폴더의 backups/backup_날짜_시간_마이크로초.zip을 새 폴더에 풀고 `python -m budget_app --data-dir 복구폴더 list`로 확인하세요. ZIP에는 JSONL 5개가 들어 있습니다. 실제 개인 기록과 백업은 공개 저장소에 올리지 마세요.

## 6. 반복 거래와 표 정렬

```bash
python -m budget_app repeat add --day 31
python -m budget_app repeat list
python -m budget_app repeat run --month 2027-02
python -m budget_app repeat remove --id R-실제ID
```

add는 날짜를 제외한 거래 정보를 묻습니다. run을 실행하면 등록된 규칙으로 해당 월 거래를 일괄 생성합니다. 매월 31일 규칙은 2월에 말일로 조정됩니다. 같은 규칙과 월의 거래가 남아 있으면 건너뜁니다. 해당 거래를 삭제하고 run을 다시 실행하면 재생성됩니다. 규칙 삭제는 기존 거래를 유지합니다. 콘솔 표는 unicodedata로 한글 폭을 계산합니다. 긴 메모와 ID는 잘리지 않게 출력하므로 넓은 터미널을 권장합니다.

## 7. 코드 설명과 검증

모든 경로는 `budget_app/` 아래입니다. 실행 순서는 명령 해석 → 서비스 호출 → 결과 표시입니다. `service.py`의 Ledger가 하나의 저장소를 각 서비스에 연결합니다.

| 바꾸려는 내용 | 담당 파일 |
| --- | --- |
| 실행 시작, 잠금 범위와 종료 코드 | `__main__.py`, `cli.py` |
| 명령 옵션과 도움말 | `console/arguments.py` |
| 명령과 서비스 연결 | `console/commands.py` |
| 거래 입력 순서와 화면 정렬 | `console/prompts.py`, `console/output.py` |
| 공통 오류 메시지와 예외 데코레이터 | `console/errors.py` |
| 실행 로그와 시간 측정 데코레이터 | `console/execution.py` |
| 거래·반복 규칙 구조와 입력 검증 | `models.py`, `validation.py` |
| 거래 추가·수정·삭제, 최신순 목록과 검색 | `services/transactions.py` |
| 카테고리 삭제 조건 | `services/categories.py` |
| 예산 설정 및 조회 | `services/budgets.py` |
| 월별 합계, 지출 순위, 예산 초과액 | `services/reports.py` |
| 반복일 조정, 중복 방지, 규칙 삭제 | `services/recurring.py` |
| JSONL 저장 형식, 파일 잠금과 원자적 교체 | `storage.py` |
| CSV 검증·내보내기, 대량 가져오기 정렬 | `csv_io.py`, `bulk.py` |
| ZIP 백업 생성 및 검사 | `backup.py` |

**수정 예시** · 월별 잔액을 표시하는 문구는 `console/output.py`에서 변경합니다. 잔액을 계산하는 공식은 `services/reports.py`의 MonthlyReport.balance가 담당합니다. 계산 변경은 `tests/test_services.py`에서 먼저 검증하고 전체 명령 동작은 `tests/test_app.py`로 확인하세요.

서비스는 콘솔 입출력을 호출하지 않습니다. 명령 처리기는 JSONL 파일을 직접 수정하지 않습니다. Python에서 내부 클래스를 직접 호출했다면 거래 변경은 `ledger.transactions.update(id, changes)`와 `ledger.transactions.delete(id)`로 구분합니다. `ledger.summary(...)`는 계산 결과 객체를 반환하며 화면 문자열은 `format_summary`가 만듭니다.

- Store.transactions는 yield로 한 건씩 전달합니다. 최신순 파일을 유지하므로 list는 islice로 요청 건수에서 멈추고 search는 조건에 맞는 행만 전달합니다. 수정 시 파일을 다시 쓰므로 거래 수에 비례해 시간이 듭니다.
- CSV는 1,000건씩 정렬하고 임시 파일을 병합합니다. 원본과 임시 파일을 함께 둘 디스크 공간이 필요합니다.
- @guarded를 main에 적용해 예외 처리 중복을 줄입니다. 정상 및 도움말은 종료 코드 0, 오류는 1입니다. PowerShell에서 실행 직후 `$LASTEXITCODE`로 확인합니다.
- `def positive(value: str | int) -> int`는 문자열 또는 정수를 받아 정수를 돌려준다는 뜻입니다. 타입 힌트와 별도로 실제 값도 검사합니다.

프로젝트 폴더에서 `python -m unittest discover -v`를 실행하세요.

테스트는 임시 폴더에서 실행합니다. 실제 data 폴더는 수정하지 않습니다. 명령 통합 테스트와 서비스 단위 테스트를 함께 실행합니다.

## 8. 평가 항목 #12 · 예외 처리, 실행 로그, 시간 측정

[cli.py](budget_app/cli.py)에서 세 데코레이터를 실제 명령에 적용합니다. 각 함수의 역할을 분리해 시간 측정 방법이나 로그 형식이 바뀌어도 거래 계산 코드를 고칠 필요가 없습니다.

| 데코레이터 | 적용 위치 | 담당하는 일 |
| --- | --- | --- |
| [`@guarded`](budget_app/console/errors.py) | `main` | 오류 원인과 해결 힌트를 출력하고 실패 코드 1을 반환합니다. |
| [`@log_execution`](budget_app/console/execution.py) | `run_command` 바깥쪽 | 명령이 끝나면 완료 시각(UTC), 명령명, 성공·실패와 측정값을 한 줄로 남깁니다. |
| [`@measure_time`](budget_app/console/execution.py) | `run_command` 안쪽 | `time.perf_counter_ns()`로 시작과 끝의 차이를 구합니다. 예외나 입력 중단 때도 `finally`에서 측정합니다. |

**실행 순서** · `main`에서 인자를 해석하고 저장 폴더를 잠급니다. 로그 기록기가 시간 측정기를 호출하고, 시간 측정기가 저장소 초기화와 명령 처리를 실행합니다. 끝날 때는 측정값이 먼저 확정되고 로그에 밀리초로 기록됩니다. 실패하면 예외가 바깥의 `@guarded`까지 전달됩니다. 세 데코레이터 모두 `@wraps`로 원래 함수 정보를 보존합니다.

**기록 범위** · 대화형 명령은 사용자의 입력 대기 시간도 포함합니다. 도움말, 명령 인자 분석 실패, 잠금 실패는 측정 시작 전이므로 기록되지 않습니다. 로그에는 거래 금액, 메모, ID, 검색어와 예외 원문을 넣지 않습니다. 로그 쓰기에 실패하면 경고를 내고 원래 명령의 결과를 유지합니다. 기본 경로는 `data/execution.log`이며 저장 폴더를 바꾸면 로그도 그 폴더에 남습니다. 실행 로그는 Git과 거래 백업에서 제외합니다.

### 직접 확인하기

PowerShell에서 아래 세 줄을 한 줄씩 실행합니다. 두 번째 명령은 존재하지 않는 날짜를 검색해 오류 처리를 확인합니다. 거래 내역은 바뀌지 않습니다.

```powershell
python -m budget_app list --limit 1
python -m budget_app search --from 2027-02-29
Get-Content .\data\execution.log -Tail 2
```

마지막 두 줄에서 `list`는 `success`, `search`는 `error`로 표시됩니다. 두 줄 모두 `elapsed_ms`가 있어야 합니다. 실제 소요 시간은 실행마다 달라집니다.

[`tests/test_execution.py`](tests/test_execution.py)에서 측정과 로그의 독립 동작, 성공·실패 기록, 입력 중단, 로그 쓰기 실패를 검사합니다.

```powershell
python -m unittest tests.test_execution -v
```
