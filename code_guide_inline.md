# 미션 2-1 · 나만의 용돈 기입장 코드 안내서

**점심값 5,000원을 입력하면 어느 함수가 검사하고, 언제 거래번호가 생기며, 무엇이 파일에 남을까?** 이 질문을 따라가며 프로그램을 읽는다.

| 원하는 내용 | 찾아갈 곳 |
| --- | --- |
| 처음 읽는다면 | [기본 문법과 변수](#basics) → [한 건의 전체 이동 경로](#journey) |
| 평가에서 명령별 실행 순서를 설명한다면 | [명령별 실행 지도](#routes) → [실제 실행 순서 기록](#runtime) |
| 특정 함수나 줄을 찾는다면 | [파일·함수 찾아보기](#directory) → 각 파일의 원문과 줄별 설명 |
| 외부에서 가져온 이름이 궁금하다면 | [표준 라이브러리와 내장 기능](#stdlib) |
| 오류와 테스트를 이해하려면 | [장애가 생겼을 때](#safety) · [명령 통합 테스트](#f23) · [서비스 테스트](#f24) |

**읽는 요령** · VS Code에서 이 파일을 열고 Ctrl+Shift+V로 미리보기를 연다. 원본 파일에서 Ctrl+G를 누르고 숫자를 입력하면 해당 줄로 간다. 줄 번호는 이 문서를 작성할 때의 소스 기준이다. 함수 이름은 Ctrl+F로 찾을 수 있다. 실제 사용자의 거래 내역은 싣지 않았다.

<a id="basics"></a>

## 1. 먼저 알아둘 말과 코드 읽는 법

| 이름과 읽는 법 | 역할과 이 프로그램의 사용 예 |
| --- | --- |
| Python · 파이썬 | 소스 파일의 문장을 읽어 실행한다. 이 프로젝트는 3.10 이상을 대상으로 한다. |
| CLI · 씨엘아이 | 터미널에서 명령어와 값을 주고받는 화면이다. 입력과 출력은 console 폴더에서 담당한다. |
| 모듈 · module | 함께 쓰는 코드를 모은 파일이다. validation.py의 positive를 여러 곳에서 재사용한다. |
| 패키지 · package | 모듈을 이름으로 묶는 단위다. budget_app 안에 console과 services가 있다. |
| 함수 · function | 값을 받아 정해진 일을 한다. positive("5000")은 정수 5000을 돌려준다. |
| 클래스 · class | 무엇을 저장하고 무슨 일을 할 수 있는지 정의한다. Transaction은 거래 한 건의 양식이다. |
| 객체 · object | 클래스를 바탕으로 실제로 만든 값이다. 점심 한 건과 교통비 한 건은 서로 다른 객체다. |
| 메서드 · method | 클래스 안에 정의한 함수다. book.transactions.add(fields)는 그 거래 서비스의 저장소를 사용한다. |
| 속성 · attribute | 점 뒤에 붙여 객체의 정보를 읽는다. t.amount는 현재 거래의 금액이다. |
| 변수 · variable | 값을 다시 쓰기 위한 이름이다. income은 거래를 읽을 때마다 갱신되는 수입 누계다. |
| 매개변수와 인자 | def positive(value)에서 value가 받을 자리다. positive("5000")에서 "5000"이 실제로 넘긴 인자다. |
| 반환 · return | 작업을 끝내고 호출한 쪽으로 값을 보낸다. print는 사용자 화면에 쓰는 동작이다. |
| 제너레이터 · generator | yield에서 한 건을 넘겨주고 멈춘다. 다음 요청 때 이어서 실행하므로 읽지 않아도 되는 뒷줄을 피할 수 있다. |
| 데코레이터 · decorator | 정의한 함수를 다른 함수로 감싸거나 클래스에 동작을 더한다. @guarded는 명령마다 똑같은 예외 처리문을 반복할 필요를 줄인다. |
| 타입 힌트 · type hint | 입력과 반환 값의 예상 종류를 표시한다. 실행 중에 양수인지 확인하는 일은 positive 본문에서 맡는다. |
| JSONL · 제이슨 엘 | 한 줄에 JSON 객체 하나를 저장한다. 한 줄을 읽어 거래 하나만 복원할 수 있다. |
| CSV · 씨에스브이 | 열 이름과 값으로 자료를 교환한다. 태그에 쉼표가 있으면 한 셀로 읽히도록 따옴표가 필요하다. |

### 문장을 해석하는 작은 규칙

- **정의와 호출** · def를 읽을 때 함수가 만들어진다. 본문은 함수 이름 뒤에 괄호를 붙여 호출할 때 실행된다. yield가 있는 함수는 호출하면 반복자를 주고 첫 값을 요구할 때 본문을 시작한다.
- **들여쓰기** · 같은 깊이는 같은 묶음이다. if 아래는 조건이 참일 때, for 아래는 원소 하나마다 실행된다. else는 앞 조건이 맞지 않았을 때 들어간다. match와 case는 명령 이름에 맞는 한 갈래를 고른다.
- **이름의 범위** · self는 지금 메서드를 실행하는 객체다. cls는 클래스 메서드에서 받은 클래스다. self.db는 호출 뒤에도 남는 속성이다. 함수 안의 item이나 row는 해당 호출에서 쓰는 지역 이름이다. 서로 다른 함수에서 t를 사용해도 같은 변수를 공유한다는 뜻은 아니다.
- **값의 구분** · "5000"은 문자, 5000은 정수, 0.05는 실수다. 참·거짓은 True와 False다. None은 값이 지정되지 않았다는 표시다. 수정 시 None은 원래 값을 두고 빈 문자열은 메모를 비우는 데 쓴다.
- **자료를 묶는 방식** · list는 순서가 있는 목록, tuple은 원소 교체가 안 되는 순서 묶음, set은 중복 없이 포함 여부를 확인하는 집합, dict는 키로 값을 찾는 사전이다. fields["amount"]는 필수 키를 읽고 fields.get("memo", "")는 키가 없으면 빈 문자열을 쓴다.
- **기호** · =는 이름에 값을 연결한다. ==는 값 비교, !=는 다름, is None은 미지정 검사, +=는 기존 값에 더하기다. :=는 값을 저장하면서 조건 검사에도 그 값을 사용한다. and와 or는 앞에서 결과가 정해지면 뒤를 실행하지 않는다.
- **별표** · 함수 정의의 *args는 위치 인자를 묶고 **kwargs는 이름 인자를 사전으로 묶는다. 호출할 때는 반대로 펼친다. Transaction(**row)는 row의 date와 amount 같은 키를 생성자 이름 인자로 전달한다.
- **대괄호와 반복식** · [0]은 첫 원소, [-1]은 마지막, [:4]는 처음 네 개다. [x for x in items]는 지금 목록을 만들고 (x for x in items)는 요청받을 때 값을 만든다. {k: v for ...}는 사전, {x for ...}는 집합이다.
- **표시 형식** · f 문자열의 중괄호는 값을 끼워 넣는다. 06d는 12를 000012로, 쉼표 지정은 5000을 5,000으로, .1%는 0.05를 5.0%로 표시한다. 숫자 자체는 바뀌지 않는다.
- **타입 표기** · str은 문자열, int는 정수, float는 실수, list[str]은 문자열 목록이다. 세로선은 허용하는 여러 타입을 잇는다. 화살표 뒤는 반환 타입이다. None 반환은 저장이나 출력처럼 동작이 주목적인 경우에 쓴다.

<a id="journey"></a>

## 2. 점심 한 건을 처음부터 끝까지 추적하기

터미널에서 아래 한 줄을 실행한다. 직접 따라 하면 현재 저장 폴더에 거래가 한 건 추가된다. 여기서는 별도 임시 폴더가 비어 있다고 가정한다.

```powershell
python -m budget_app add
```

**시작 순서** · python이 실행기를 고르고 -m이 패키지를 찾아 실행한다. budget_app/__init__.py를 읽고 __main__.py를 실행한다. 이때 cli를 불러오면서 필요한 모듈과 클래스를 정의하고 @guarded가 main을 감싼다. 이미 불러온 모듈은 같은 프로세스에서 보통 다시 실행하지 않는다.

| 차례 | 어디에서 | 실제로 일어나는 일 |
| --- | --- | --- |
| 1 | [__main__ 3–4](#f1) → [errors 9–10](#f8) | main() 호출이 wrapper로 들어간 뒤 원래 main이 실행된다. SystemExit는 main이 결과를 돌려준 다음에 발생한다. |
| 2 | [cli 13–14](#f4) → [arguments 27–73](#f6) | 문법을 만들고 add를 명령 이름으로 읽는다. 여러 명령을 등록하는 과정에서 backup이나 delete가 실행되지는 않는다. |
| 3 | [cli 15–16](#f4) → [storage 30–54](#f20) | 폴더 잠금부터 얻는다. Store 생성 때 저장 파일과 기본 카테고리를 준비한다. |
| 4 | [service 15–21](#f13) → [commands 11–14](#f7) | Ledger가 같은 저장소를 사용하는 서비스들을 만들고 execute가 add 갈래를 선택한다. |
| 5 | [categories 9–11](#f16) → [prompts 4–18](#f10) | 허용 이름을 구해 날짜, 타입, 분류, 금액, 메모, 태그를 차례대로 묻는다. |
| 6 | [transactions 41–43](#f19) → [models 42–48, 30–40](#f12) | 입력 사전을 거래 객체로 바꾼다. 자동 생성자가 필드를 채우고 __post_init__이 유효성을 다시 확인한다. |
| 7 | [transactions 29–36](#f19) → [storage 77–88](#f20) | 번호 파일과 기존 거래를 확인해 다음 번호를 예약한다. 비어 있을 때 이번 last는 1이다. |
| 8 | [storage 116–117, 72–75](#f20) | save가 write에 반복자를 넘긴다. write가 다음 값을 요청하면 그때 merge와 replace가 작동해 임시 ID가 정식 번호로 바뀐다. |
| 9 | [storage 16–27](#f20) | 임시 파일에 쓴 뒤 flush, fsync, 닫기, os.replace 순으로 원본을 교체한다. 번호 파일과 거래 파일은 각각 이 절차를 거친다. |
| 10 | [commands 14](#f7) → [cli 17](#f4) → [__main__ 4](#f1) | 성공한 번호를 출력한다. 잠금을 해제하고 0을 반환한다. 운영체제가 종료 코드를 받는다. |

### 같은 금액이 단계마다 어떻게 달라질까?

| 단계 | 그때의 값 | 용도 |
| --- | --- | --- |
| 입력 | `"5000"` | input은 숫자를 적어도 문자열을 준다. |
| prompt | `positive("5000") → 5000 → str(5000)` | 양수인지 먼저 확인한 후 다른 입력과 같은 문자열 사전에 넣는다. |
| create | `amount=5000`, `tags=["간식", "분식"]`, `id="pending"` | 계산과 검색에 맞는 자료형으로 변환한다. |
| 번호 예약 | `last=1`, `range(1, 0, -1)` | 한 건이므로 번호 1만 제공한다. 기존 마지막 번호가 301이면 같은 과정에서 302가 된다. |
| 변경 복사 | `replace(item, id="TX-000001")` | 원래 객체를 직접 수정하지 않고 검사를 다시 통과한 거래를 만든다. |
| 저장 | `asdict(t) → json.dumps(...) → stream.write(...)` | 객체를 사전으로, 사전을 문자열로 바꿔 한 줄을 쓴다. |
| 다시 조회 | `json.loads(line) → Transaction(**row) → table` | 파일에서 객체를 복원하고 화면에서만 5,000으로 표시한다. |

이 입력을 저장하면 transactions.jsonl에 다음 형태의 한 줄이 남는다.

```json
{"date": "2027-01-10", "type": "expense", "category": "food", "amount": 5000, "memo": "점심", "tags": ["간식", "분식"], "id": "TX-000001", "rule": ""}
```

### 가장 헷갈리는 한 줄을 나눠 읽기

```python
print("[저장 완료] id=" + book.transactions.add(prompt(book.categories.names)))
```

같은 순서를 학습용으로 풀어 쓴 아래 네 줄에서 첫 번째와 두 번째는 자료 준비, 세 번째는 저장, 마지막은 결과 표시다. 중간에 예외가 생기면 성공 문구는 나오지 않는다.

```python
names = book.categories.names
fields = prompt(names)
uid = book.transactions.add(fields)
print("[저장 완료] id=" + uid)
```

<a id="routes"></a>

## 3. 명령별 실행 지도

아래 표는 [commands.py](#f7)의 갈림길부터 읽는다. 앞뒤에는 2장의 공통 시작과 종료가 붙는다. 화살표는 호출 또는 값의 이동을 뜻한다. 반복자는 값을 꺼내는 시점에 본문이 실행된다.

| 명령과 분기 줄 | 호출과 데이터 이동 | 무엇을 확인할까 |
| --- | --- | --- |
| add 13–14 | prompt → Transactions.add → Transaction.create → insert_sorted → reserve_ids → save | 거래 파일과 번호 파일이 따로 바뀐다. |
| list 15–16 | latest → islice 준비 → table이 반복 → Store.transactions → rows → yield → line → cell | 제한이 1이면 두 번째 행은 읽을 필요가 없다. |
| search 17–18 | search 준비 → table이 요청 → 날짜 검사 → 분류·유형 → 메모·태그 → yield | continue는 한 건만 제외하고 break는 검색을 끝낸다. |
| summary 19–20 | Ledger.summary → 검색 반복자 준비 → Budgets.get → summarize → MonthlyReport → format_summary | 월 전체를 합산한 후 표시할 순위 수만 제한한다. |
| budget set / show 21–27 | month → set이면 기존 사전 읽기·수정·저장 → 두 동작 모두 get → 출력 | 월 한도와 실제 수입은 별개다. |
| category list / add / remove 28–34 | names → 목록 출력 또는 change → 사용 여부 검사 → save_categories | 이미 쓰는 이름은 거래와 규칙을 모두 확인한다. |
| update 35–38 | 지정된 키 추출 → update → _find → 변환·replace → _without → merge → save | 원래 ID를 유지한다. 날짜가 바뀌면 정렬 위치를 다시 정한다. |
| delete 39–41 | delete → _find → _without → save | 없는 ID이면 쓰기 전에 멈춘다. 번호 파일을 되돌리지 않는다. |
| export 42–43 | CsvExchange.export → 경로 검사 → atomic → 헤더 → search → writerow | 태그는 쉼표가 들어간 한 열이다. 거래번호는 내보내지 않는다. |
| import 44–45 | load → import_sorted가 csv_items를 소비 → 묶음 정렬 → merge → insert_sorted | 같은 CSV를 다시 읽으면 새 번호의 거래가 또 생긴다. |
| backup 46–47 | Ledger.backup → backup → ZIP 쓰기 → testzip → replace | 최종 백업은 다섯 JSONL을 담는다. |
| repeat add / list 48–50, 56–61 | 날짜를 뺀 prompt → register → save_rules 또는 rules → 출력 | R-로 시작하는 규칙번호가 생긴다. 이때 거래번호는 쓰지 않는다. |
| repeat run 51–52 | generate → monthrange → generated → 후보 제거 → create → insert_sorted | 지정 월에 명령을 실행할 때 생성한다. 배경에서 매달 저절로 실행되지는 않는다. |
| repeat remove 53–55 | remove → 기존 규칙 읽기 → 번호 제외 → save_rules | 규칙만 지워진다. 이미 생성된 거래는 그대로 남는다. |
| -help | parse_args → 도움말 출력 → SystemExit(0) | 명령을 실행하지 않아 저장 폴더도 만들 필요가 없다. |

### 반복자, 정렬과 월별 계산을 예로 확인하기

**목록 한 건** · table이 첫 값을 요구하면 islice가 transactions를 깨운다. transactions는 rows에 요청하고 rows가 첫 줄을 사전으로 내보낸다. transactions가 거래로 바꾸어 다시 넘기면 table이 출력한다. 한 건 제한에 도달하면 islice가 다음 원본 행을 요구하지 않는다. [손상된 두 번째 줄을 둔 테스트](#f23) 171–178행에서 이 동작을 검증한다.

**대량 가져오기** · 4,030건은 1,000건 네 묶음과 30건 한 묶음이다. 앞의 두 묶음을 합쳐 2,000건, 다음 둘도 2,000건으로 만든 뒤 두 흐름을 합쳐 4,000건을 만든다. 마지막 30건과 다시 합치며 기존 파일에 반영한다. 동시에 모든 거래를 목록으로 보관할 필요는 없지만 임시 디스크 공간은 든다.

**월 요약** · 수입 70,000원, 식비 3,000원 두 건, 월세 5,000원, 한도 10,000원이라면 총지출은 11,000원이다. 잔액 59,000원, 사용률 110%, 초과액 1,000원이 된다. 상위 1개만 출력해도 식비 6,000원만 순위에 남을 뿐 총지출은 같다. [계산 테스트](#f24) 20–28행의 사례다.

<a id="safety"></a>

## 4. 실패했을 때 어디까지 진행될까?

| 상황 | 멈추는 곳과 결과 |
| --- | --- |
| 2027-02-29 입력 | validation.day가 실제 날짜 변환에 실패한다. prompt에서 거래 입력이 멈추고 wrapper가 힌트와 종료 코드 1을 준다. 첫 실행의 폴더와 기본 파일은 이미 만들어질 수 있다. |
| 없는 ID 삭제 | _find가 None을 확인한 뒤 예외를 발생시킨다. _without과 save는 실행되지 않는다. |
| 마지막 CSV 행의 금액이 음수 | csv_items에서 행 번호를 붙여 오류를 올린다. 앞의 임시 묶음은 정리되고 최종 거래 병합에 도달하지 않는다. |
| 거래 교체 실패 | atomic의 finally가 임시 파일을 정리한다. 기존 거래 파일이 남는다. 이미 번호를 예약한 추가 작업이었다면 번호에 빈칸이 생길 수 있다. |
| 반복 거래 중복 | 규칙 ID와 대상 월을 함께 키로 사용한다. 해당 거래를 지우고 다시 생성하면 그 키도 사라져 재생성된다. |
| 같은 폴더 동시 실행 | exclusive가 먼저 잠근 쪽만 진입한다. .lock 파일이 남아 있어도 파일이 열려 잠긴 상태와는 다르다. |

**속도와 안전성의 범위** · 최신순 파일을 유지하므로 제한 조회는 빠르다. 대신 거래 추가는 번호 확인과 병합을 위해 기존 파일을 읽는다. 수정·삭제도 파일을 다시 쓴다. 원자적 교체는 파일 하나에 적용된다. 전원 장애 때 모든 파일을 일괄 복구하는 데이터베이스 기능은 없다. CSV는 교환용이고 번호·규칙까지 복구하려면 백업을 사용한다.

<a id="stdlib"></a>

## 5. 라이브러리의 역할과 사용처

파이썬에 포함된 표준 라이브러리만 사용한다. 각 줄의 import는 그 기능을 쓸 이름을 준비한다. 점 하나로 시작하는 가져오기는 현재 패키지, 점 두 개는 상위 패키지에서 찾는다. 테스트의 budget_app은 이 프로젝트를 바깥에서 부르는 이름이다.


<a id="lib-argparse"></a>

### `argparse`

명령을 분석한다. ArgumentParser가 list와 -limit를 구분하고 parse_args가 옵션 값을 Namespace의 속성으로 넣는다. type=number는 입력을 정수로 검사하며 required는 누락을 막는다. 도움말은 SystemExit(0)으로 끝난다.

사용 파일 · [arguments.py](#f6) · [commands.py](#f7)

<a id="lib-os"></a>

### `os`

운영체제 기능에 연결한다. name은 Windows라면 nt다. fsync는 파일 기록의 동기화를 요청하고 replace는 같은 파일 시스템의 임시 파일을 완성본 위치로 교체한다. 여러 파일을 묶어 되돌리지는 않는다.

사용 파일 · [backup.py](#f2) · [storage.py](#f20)

<a id="lib-sys"></a>

### `sys`

프로그램의 표준 입출력과 실행 환경을 제공한다. 오류는 stderr에 보낸다. 테스트에서는 stdin을 가짜 키보드로 바꾼다.

사용 파일 · [errors.py](#f8)

<a id="lib-pathlib"></a>

### `pathlib`

Path로 파일 위치를 다룬다. / 연산자는 경로 조각을 잇고 parent는 상위 폴더, name은 마지막 이름이다. open은 파일 열기, mkdir은 폴더 생성, unlink는 파일 삭제를 담당한다.

사용 파일 · [backup.py](#f2) · [bulk.py](#f3) · [cli.py](#f4) · [arguments.py](#f6) · [csv_io.py](#f11) · [service.py](#f13) · [storage.py](#f20) · [test_app.py](#f23) · [test_services.py](#f24)

<a id="lib-datetime"></a>

### `datetime`

date.fromisoformat은 달력 날짜를 해석하고 isoformat은 표준 문자열로 되돌린다. datetime.now는 현재 시각을 얻고 strftime은 이를 백업 파일명에 쓸 숫자로 변환한다.

사용 파일 · [backup.py](#f2) · [validation.py](#f21)

<a id="lib-calendar"></a>

### `calendar`

monthrange(연도, 월)은 첫날의 요일 번호와 해당 월 일수를 준다. [1]로 두 번째 값을 골라 2028년 2월의 말일 29일을 찾는다.

사용 파일 · [recurring.py](#f17)

<a id="lib-re"></a>

### `re`

정규식은 글자의 모양을 검사하는 규칙이다. fullmatch는 문자열 전체가 숫자인지 본다. 테스트의 search는 첫 일치, findall은 일치한 모든 문자열을 찾는다.

사용 파일 · [validation.py](#f21) · [test_app.py](#f23)

<a id="lib-uuid"></a>

### `uuid`

uuid4는 임의의 식별자를 만든다. hex 속성은 이를 붙임표 없는 32자리 16진 문자열로 제공한다. 반복 규칙 R-에 사용하며 일반 거래 TX-는 sequence 파일로 순서대로 부여한다.

사용 파일 · [recurring.py](#f17)

<a id="lib-typing"></a>

### `typing`

타입을 문서화한다. Iterable은 반복할 수 있는 값, Iterator는 다음 값을 꺼내는 객체, TextIO는 문자 읽기·쓰기 통로, Callable은 부를 수 있는 함수, TypedDict는 키가 정해진 사전의 모양이다. 실행 중 값 검사는 별도로 한다.

사용 파일 · [bulk.py](#f3) · [errors.py](#f8) · [output.py](#f9) · [csv_io.py](#f11) · [models.py](#f12) · [reports.py](#f18) · [transactions.py](#f19) · [storage.py](#f20)

<a id="lib-dataclasses"></a>

### `dataclasses`

dataclass는 필드 선언으로 생성자와 비교 동작을 만든다. replace는 일부만 바꾼 새 객체를 만들어 검사를 다시 거친다. asdict는 거래를 저장 가능한 중첩 사전 형태로 바꾼다.

사용 파일 · [models.py](#f12) · [reports.py](#f18) · [transactions.py](#f19) · [storage.py](#f20)

<a id="lib-collections"></a>

### `collections`

Counter는 키별 누계를 기록한다. 처음 보는 food의 값도 0으로 읽을 수 있다. most_common(3)은 합계가 큰 세 항목을 (이름, 금액) 쌍으로 준다. 동점은 처음 들어온 순서다.

사용 파일 · [reports.py](#f18)

<a id="lib-itertools"></a>

### `itertools`

islice는 원본에서 정해진 개수까지만 꺼내는 반복자다. 목록에선 출력 수를 제한하고 CSV에선 한 번에 정렬할 묶음 크기를 제한한다. 함수 호출만으로 원본 전체를 복사하지 않는다.

사용 파일 · [bulk.py](#f3) · [transactions.py](#f19)

<a id="lib-heapq"></a>

### `heapq`

merge는 미리 정렬된 여러 입력에서 다음에 나올 항목을 고르며 하나씩 전달한다. reverse=True일 때 모든 입력도 큰 값부터 나와야 한다. 원본 자체가 섞여 있다면 이 함수만으로는 바로잡을 수 없다.

사용 파일 · [transactions.py](#f19)

<a id="lib-json"></a>

### `json`

loads는 JSON 문자열 하나를 파이썬 값으로 바꾸고 dumps는 반대 방향으로 바꾼다. ensure_ascii=False 덕분에 한글 메모를 파일에서 직접 읽을 수 있다. 줄바꿈은 앱이 추가한다.

사용 파일 · [storage.py](#f20)

<a id="lib-csv"></a>

### `csv`

DictReader는 헤더 이름과 셀을 연결한다. writer.writerow는 한 행을 쓰며 값 안의 쉼표와 따옴표를 처리한다. reader는 테스트에서 내보낸 열을 다시 읽는다.

사용 파일 · [csv_io.py](#f11) · [test_app.py](#f23)

<a id="lib-tempfile"></a>

### `tempfile`

NamedTemporaryFile은 다른 파일과 이름이 겹치지 않는 작업 파일을 만든다. TemporaryDirectory는 작업 종료 때 폴더 안을 함께 정리한다. 거래를 준비하다 실패해도 원본을 보존하기 위한 도구다.

사용 파일 · [backup.py](#f2) · [bulk.py](#f3) · [storage.py](#f20) · [test_app.py](#f23) · [test_services.py](#f24)

<a id="lib-zipfile"></a>

### `zipfile`

ZipFile은 압축 파일을 작성하거나 읽는다. ZIP_DEFLATED는 압축 방식이다. testzip은 내부 파일의 검사값을 확인한다. 거래 합계가 올바른지는 별도 검증이 필요하다.

사용 파일 · [backup.py](#f2) · [test_app.py](#f23)

<a id="lib-contextlib"></a>

### `contextlib`

contextmanager는 yield 앞을 준비, 뒤를 정리 단계로 쓸 수 있게 한다. redirect_stdout과 redirect_stderr는 테스트 동안 출력 대상을 화면에서 메모리로 바꾼다.

사용 파일 · [storage.py](#f20) · [test_app.py](#f23)

<a id="lib-functools"></a>

### `functools`

wraps가 감싼 함수의 이름과 설명 등 메타데이터를 보존한다. 예외 처리 자체는 프로젝트가 정의한 guarded의 역할이다.

사용 파일 · [errors.py](#f8)

<a id="lib-unicodedata"></a>

### `unicodedata`

east_asian_width는 문자 너비의 분류를 준다. W와 F를 두 칸으로 잡아 한글과 영문을 함께 맞춘다. 결합 문자나 이모지, 아주 긴 메모의 실제 화면 폭까지 보장하지 않는다.

사용 파일 · [output.py](#f9)

<a id="lib-msvcrt"></a>

### `msvcrt`

Windows에서 locking으로 파일 일부를 잠근다. LK_NBLCK는 잠금이 불가능하면 기다리지 않고 오류를 낸다. 잠금이 유지되는 동안 같은 앱의 다른 명령은 같은 폴더를 동시에 사용하지 못한다.

사용 파일 · [storage.py](#f20)

<a id="lib-fcntl"></a>

### `fcntl`

Windows 이외의 지원되는 유닉스 계열에서 flock을 사용한다. LOCK_EX는 단독 사용, LOCK_NB는 즉시 실패 옵션이다. 해당 분기에 들어갈 때만 불러 Windows에서 설치할 필요가 없다.

사용 파일 · [storage.py](#f20)

<a id="lib-io"></a>

### `io`

StringIO는 문자열을 메모리 속 텍스트 파일처럼 다룬다. 입력에는 읽을 답변을 넣고 출력은 getvalue로 수집해 실제 메시지와 기대값을 비교한다.

사용 파일 · [test_app.py](#f23)

<a id="lib-unittest"></a>

### `unittest`

TestCase가 테스트와 비교 도구를 제공한다. test_로 시작하는 메서드를 발견하면 각 사례에 setUp을 먼저 실행하고 본문 뒤에 등록한 정리 작업을 수행한다. assertRaises는 지정한 예외가 발생해야 통과한다.

사용 파일 · [test_app.py](#f23) · [test_services.py](#f24)

<a id="lib-unittest-mock"></a>

### `unittest.mock`

patch는 with 내부에서만 기존 함수나 입력을 대체한다. patch.object는 특정 객체의 메서드에 적용한다. side_effect로 OSError를 발생시켜 실제 디스크를 망가뜨리지 않고 저장 실패를 재현한다.

사용 파일 · [test_app.py](#f23) · [test_services.py](#f24)

### 별도로 import하지 않는 내장 기능

| 표현 | 현재 코드에서 하는 일 |
| --- | --- |
| input / print|질문과 답변을 주고받는다. input은 줄 끝을 제외한 문자열을 반환한다. print의 sep은 항목 사이 구분자이고 file은 출력 위치다. |
| len / range / enumerate|건수를 세고, 끝값을 제외한 수열을 만들고, 순위나 줄 번호를 붙인다. |
| iter / next / zip|반복자를 만들고, 다음 한 건을 요청하고, 값과 번호를 나란히 묶는다. 내장 zip은 압축 파일 모듈 zipfile과 별개다. |
| any / all|하나라도 만족하거나 모두 만족하는지 본다. 결과가 결정되면 뒷부분을 읽지 않는다. |
| sorted / min / max / sum|날짜와 분류명을 정렬하고, 말일을 선택하고, 최대 번호를 찾고, 지출을 합한다. |
| getattr / vars / isinstance / type|기본 경로를 안전하게 찾고, 옵션을 사전으로 보고, 값의 자료형을 검사한다. |
| str / int / bool / dict / set / list / tuple|문자·숫자·참거짓이나 여러 자료 구조로 바꾼다. 예를 들어 int(True)는 1이며 테스트의 실패 코드 비교에 쓰인다. |
| strip / split / join / casefold|앞뒤 공백 제거, 구분자 기준 분리, 문자열 연결, 대소문자 차이를 줄이는 변환이다. 이들은 문자열의 메서드다. |
| append / extend / get / pop|append는 원소 하나를, extend는 여러 원소를 추가한다. 사전 get은 누락 시 기본값을 쓰고 pop은 가져오면서 지운다. |
| with / try / except / finally|자원을 사용하고 닫는 범위와 오류 경로를 정하는 문법이다. 예외가 발생해도 finally에서 정리한다. |
| ValueError / TypeError / OSError / SystemExit|각각 잘못된 값, 잘못된 자료형이나 호출, 운영체제 작업 실패, 프로그램 종료를 나타낸다. SystemExit는 일반 Exception에 포함되지 않는다. |

<a id="directory"></a>

## 6. 파일·함수 찾아보기

프로그램 22개와 테스트 3개를 포함한다. 클래스 14개와 함수·메서드 99개를 정의한다. 내부 함수도 세고 자동 생성 메서드는 제외했다. 아래 표의 번호는 해당 파일의 정의 줄이다.

| 파일 | 역할 | 원본 줄 수 |
| --- | --- | ---: |
| [`budget_app/__init__.py`](#f0) | 패키지 소개 | 1 |
| [`budget_app/__main__.py`](#f1) | 프로그램 진입점 | 4 |
| [`budget_app/cli.py`](#f4) | 명령 시작과 종료 | 17 |
| [`budget_app/console/__init__.py`](#f5) | 화면 패키지 | 1 |
| [`budget_app/console/arguments.py`](#f6) | 명령어와 옵션 등록 | 73 |
| [`budget_app/console/errors.py`](#f8) | 공통 오류 처리 | 15 |
| [`budget_app/console/commands.py`](#f7) | 명령별 분기 | 61 |
| [`budget_app/console/prompts.py`](#f10) | 대화형 입력 | 18 |
| [`budget_app/console/output.py`](#f9) | 통계와 표 출력 | 41 |
| [`budget_app/models.py`](#f12) | 거래와 반복 규칙의 구조 | 48 |
| [`budget_app/validation.py`](#f21) | 값 검증 | 30 |
| [`budget_app/service.py`](#f13) | 서비스 연결 | 27 |
| [`budget_app/services/__init__.py`](#f14) | 서비스 패키지 | 1 |
| [`budget_app/services/transactions.py`](#f19) | 거래 처리와 검색 | 94 |
| [`budget_app/services/budgets.py`](#f15) | 예산 저장과 조회 | 16 |
| [`budget_app/services/categories.py`](#f16) | 카테고리 보호 | 30 |
| [`budget_app/services/reports.py`](#f18) | 월별 계산 | 47 |
| [`budget_app/services/recurring.py`](#f17) | 반복 거래 | 51 |
| [`budget_app/storage.py`](#f20) | 파일 저장과 잠금 | 117 |
| [`budget_app/csv_io.py`](#f11) | CSV 교환 | 46 |
| [`budget_app/bulk.py`](#f3) | 대량 자료 정렬 | 41 |
| [`budget_app/backup.py`](#f2) | 다섯 파일 백업 | 27 |
| [`tests/__init__.py`](#f22) | 테스트 패키지 | 1 |
| [`tests/test_app.py`](#f23) | 사용자 명령 통합 검사 | 187 |
| [`tests/test_services.py`](#f24) | 화면을 거치지 않는 검사 | 81 |

### 이름으로 찾기

- **명령 시작과 종료** · [`main` 12](#f4l12)
- **명령어와 옵션 등록** · [`Parser` 7](#f6l7) · [`__init__` 8](#f6l8) · [`opt` 13](#f6l13) · [`error` 16](#f6l16) · [`number` 20](#f6l20) · [`parser` 27](#f6l27) · [`cmd` 31](#f6l31)
- **공통 오류 처리** · [`guarded` 6](#f8l6) · [`wrapper` 8](#f8l8)
- **명령별 분기** · [`execute` 11](#f7l11)
- **대화형 입력** · [`prompt` 4](#f10l4)
- **통계와 표 출력** · [`format_summary` 8](#f9l8) · [`table` 26](#f9l26) · [`cell` 27](#f9l27) · [`line` 32](#f9l32)
- **거래와 반복 규칙의 구조** · [`Rule` 9](#f12l9) · [`Transaction` 20](#f12l20) · [`__post_init__` 30](#f12l30) · [`create` 43](#f12l43)
- **값 검증** · [`day` 6](#f21l6) · [`month` 15](#f21l15) · [`positive` 23](#f21l23) · [`tags` 29](#f21l29)
- **서비스 연결** · [`Ledger` 14](#f13l14) · [`__init__` 15](#f13l15) · [`summary` 23](#f13l23) · [`backup` 26](#f13l26)
- **거래 처리와 검색** · [`key` 13](#f19l13) · [`merge` 17](#f19l17) · [`Transactions` 21](#f19l21) · [`__init__` 22](#f19l22) · [`latest` 26](#f19l26) · [`insert_sorted` 29](#f19l29) · [`generated` 38](#f19l38) · [`add` 41](#f19l41) · [`_find` 45](#f19l45) · [`_without` 51](#f19l51) · [`delete` 54](#f19l54) · [`update` 58](#f19l58) · [`search` 74](#f19l74)
- **예산 저장과 조회** · [`Budgets` 6](#f15l6) · [`__init__` 7](#f15l7) · [`get` 10](#f15l10) · [`set` 13](#f15l13)
- **카테고리 보호** · [`Categories` 5](#f16l5) · [`__init__` 6](#f16l6) · [`names` 10](#f16l10) · [`change` 13](#f16l13)
- **월별 계산** · [`MonthlyReport` 11](#f18l11) · [`balance` 20](#f18l20) · [`usage` 24](#f18l24) · [`excess` 28](#f18l28) · [`summarize` 32](#f18l32)
- **반복 거래** · [`Recurring` 11](#f17l11) · [`__init__` 12](#f17l12) · [`rules` 16](#f17l16) · [`remove` 19](#f17l19) · [`register` 26](#f17l26) · [`generate` 35](#f17l35)
- **파일 저장과 잠금** · [`atomic` 17](#f20l17) · [`exclusive` 31](#f20l31) · [`Store` 47](#f20l47) · [`__init__` 48](#f20l48) · [`path` 56](#f20l56) · [`rows` 59](#f20l59) · [`write` 72](#f20l72) · [`reserve_ids` 77](#f20l77) · [`category_names` 90](#f20l90) · [`save_categories` 93](#f20l93) · [`budgets` 96](#f20l96) · [`save_budgets` 99](#f20l99) · [`rules` 102](#f20l102) · [`save_rules` 106](#f20l106) · [`transactions` 109](#f20l109) · [`save` 116](#f20l116)
- **CSV 교환** · [`CsvExchange` 12](#f11l12) · [`__init__` 13](#f11l13) · [`load` 17](#f11l17) · [`export` 20](#f11l20) · [`csv_items` 34](#f11l34)
- **대량 자료 정렬** · [`import_sorted` 12](#f3l12)
- **다섯 파일 백업** · [`backup` 11](#f2l11)
- **사용자 명령 통합 검사** · [`TestLedger` 17](#f23l17) · [`setUp` 18](#f23l18) · [`call` 25](#f23l25) · [`add` 37](#f23l37) · [`test_first_run` 40](#f23l40) · [`test_sequence` 46](#f23l46) · [`test_crud` 61](#f23l61) · [`test_invalid` 76](#f23l76) · [`test_search` 85](#f23l85) · [`test_summary` 94](#f23l94) · [`test_category` 107](#f23l107) · [`test_csv` 116](#f23l116) · [`test_multi_batch` 128](#f23l128) · [`test_atomic` 141](#f23l141) · [`test_repeat` 150](#f23l150) · [`test_backup` 160](#f23l160) · [`test_lock` 167](#f23l167) · [`test_stream` 171](#f23l171) · [`test_help` 180](#f23l180)
- **화면을 거치지 않는 검사** · [`entry` 14](#f24l14) · [`ReportTests` 19](#f24l19) · [`test_top_does_not_limit_total` 20](#f24l20) · [`test_empty_without_budget` 30](#f24l30) · [`ServiceTests` 36](#f24l36) · [`setUp` 37](#f24l37) · [`test_identity_is_immutable` 45](#f24l45) · [`test_rule_removal_keeps_history` 53](#f24l53) · [`test_failed_write_does_not_change_active_budget` 63](#f24l63) · [`test_same_date_order_across_batches` 70](#f24l70) · [`test_services_without_console` 76](#f24l76)

## 7. 원본 코드와 줄별 해설

왼쪽 숫자는 원본의 줄 번호입니다. 각 코드 바로 아래의 ‘풀이’를 읽으면 그 줄의 역할을 알 수 있습니다.

여러 줄에 걸친 식은 닫는 괄호까지 이어서 읽으세요. 빈 줄은 생략하고 원본 번호는 유지했습니다.

<a id="f0"></a>

## 패키지 소개 · `budget_app/__init__.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""나만의 용돈 기입장."""
~~~

> **1행 풀이**　파일 설명문이다. 나만의 용돈 기입장. 설명문 자체는 별도 작업을 호출하지 않는다.

<a id="f1"></a>

## 프로그램 진입점 · `budget_app/__main__.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
from .cli import main
~~~

> **1행 풀이**　`main` · 시작과 종료 코드 관리

~~~python
if __name__ == "__main__":
~~~

> **3행 풀이**　이 파일을 실행의 출발점으로 열었을 때만 아래로 들어간다. 다른 파일이 가져오기만 하면 건너뛴다.

~~~python
    raise SystemExit(main())
~~~

> **4행 풀이**　먼저 main을 실행한다. 돌려받은 0 또는 1을 SystemExit에 넣어 운영체제에 성공 여부를 알린다.

<a id="f4"></a>

## 명령 시작과 종료 · `budget_app/cli.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""CLI 시작점. 실행 중에만 저장 폴더를 잠근다."""
~~~

> **1행 풀이**　파일 설명문이다. CLI 시작점. 실행 중에만 저장 폴더를 잠근다. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
from pathlib import Path
~~~

> **2행 풀이**　`Path` 이름을 준비한다. Path로 파일 위치를 다룬다. [자세한 용도](#lib-pathlib)

~~~python
from .console.arguments import parser
~~~

> **4행 풀이**　`parser` · 명령어 규칙을 조립하는 함수

~~~python
from .console.commands import execute
~~~

> **5행 풀이**　`execute` · 명령에 맞는 서비스 선택

~~~python
from .console.errors import guarded
~~~

> **6행 풀이**　`guarded` · 오류 안내와 실패 코드 처리

~~~python
from .service import Ledger
~~~

> **7행 풀이**　`Ledger` · 서비스들을 연결하는 객체

~~~python
from .storage import Store, exclusive
~~~

> **8행 풀이**　`Store` · JSONL 파일 읽기와 쓰기 / `exclusive` · 같은 폴더 동시 사용 방지

~~~python
@guarded
~~~

> **11행 풀이**　모듈을 읽을 때 main을 guarded로 감싼다. 실행 요청은 errors.wrapper가 먼저 받는다.

<a id="f4l12"></a>

### `main` · 12–17행

~~~python
def main(argv: list[str] | None = None) -> int:
~~~

> **12행 풀이**　명령 단어 목록을 선택적으로 받는다. 생략하면 실제 터미널 인자를 읽고 결과로 종료 코드를 돌려준다.

~~~python
    args = parser().parse_args(argv)
~~~

> **13행 풀이**　parser가 명령 규칙을 만들고 parse_args가 입력을 해석해 args에 보관한다.

~~~python
    root = getattr(args, "data_dir", Path("data"))
~~~

> **14행 풀이**　저장 위치 옵션이 있으면 그 값을, 없으면 현재 작업 폴더 아래 data를 사용한다.

~~~python
    with exclusive(root):
~~~

> **15행 풀이**　폴더 잠금을 얻은 동안만 처리한다. 오류로 빠져나가도 잠금 파일이 닫힌다.

~~~python
        execute(args, Ledger(Store(root)))
~~~

> **16행 풀이**　안쪽부터 Store가 파일을 준비하고 Ledger가 서비스를 연결한 뒤 execute가 명령 하나를 실행한다.

~~~python
    return 0
~~~

> **17행 풀이**　정상적으로 잠금을 풀고 0을 돌려준다.

<a id="f5"></a>

## 화면 패키지 · `budget_app/console/__init__.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""터미널 명령 정의, 입력과 결과 표시."""
~~~

> **1행 풀이**　파일 설명문이다. 터미널 명령 정의, 입력과 결과 표시. 설명문 자체는 별도 작업을 호출하지 않는다.

<a id="f6"></a>

## 명령어와 옵션 등록 · `budget_app/console/arguments.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
import argparse
~~~

> **1행 풀이**　`argparse` 이름을 준비한다. 명령을 분석한다. [자세한 용도](#lib-argparse)

~~~python
from pathlib import Path
~~~

> **2행 풀이**　`Path` 이름을 준비한다. Path로 파일 위치를 다룬다. [자세한 용도](#lib-pathlib)

~~~python
from ..validation import positive
~~~

> **4행 풀이**　`positive` · 양의 정수 검사와 변환

<a id="f6l7"></a>

### `Parser` · 7–17행

~~~python
class Parser(argparse.ArgumentParser):
~~~

> **7행 풀이**　표준 명령 해석기를 상속해 우리 프로그램의 단축 표기와 오류 형식을 한곳에서 정한다.

<a id="f6l8"></a>

### `__init__` · 8–11행

~~~python
    def __init__(self, **kwargs):
~~~

> **8행 풀이**　Parser를 만들 때 이름 붙은 설정을 kwargs로 모아 받는다.

~~~python
        super().__init__(add_help=False, allow_abbrev=False, **kwargs)
~~~

> **9행 풀이**　부모 초기화를 부른다. 사용자 도움말을 따로 만들고 긴 옵션의 임의 축약은 막는다.

~~~python
        self.add_argument("-h", "-help", "--help", action="help", help="사용법")
~~~

> **10행 풀이**　세 가지 도움말 표기를 같은 동작으로 연결한다. 출력 후 정상 종료한다.

~~~python
        self.opt("data-dir", "저장 폴더 (기본 ./data)", type=Path, default=argparse.SUPPRESS)
~~~

> **11행 풀이**　저장 위치를 Path로 바꾼다. SUPPRESS로 생략된 하위 옵션이 상위 명령의 경로를 지우지 않게 한다.

<a id="f6l13"></a>

### `opt` · 13–14행

~~~python
    def opt(self, name: str, label: str, **kwargs) -> None:
~~~

> **13행 풀이**　옵션 이름과 도움말을 받고 나머지 규칙은 그대로 전달하는 공통 메서드다.

~~~python
        self.add_argument("-" + name, "--" + name, help=label, **kwargs)
~~~

> **14행 풀이**　예를 들어 limit 하나로 -limit와 --limit 두 표기를 동시에 등록한다.

<a id="f6l16"></a>

### `error` · 16–17행

~~~python
    def error(self, message: str) -> None:
~~~

> **16행 풀이**　부모의 오류 처리 방식을 바꾸는 메서드다.

~~~python
        raise ValueError(message)
~~~

> **17행 풀이**　분석 오류를 ValueError로 올려 공통 오류 안내에서 처리하게 한다.

<a id="f6l20"></a>

### `number` · 20–24행

~~~python
def number(value: str) -> int:
~~~

> **20행 풀이**　명령줄 숫자 문자열을 양의 정수로 바꾸는 변환기다.

~~~python
    try:
~~~

> **21행 풀이**　잘못된 숫자를 잡을 범위를 시작한다.

~~~python
        return positive(value)
~~~

> **22행 풀이**　positive가 검사해 돌려준 정수를 즉시 반환한다.

~~~python
    except ValueError as exc:
~~~

> **23행 풀이**　검사 실패 정보를 exc에 보관한다.

~~~python
        raise argparse.ArgumentTypeError(str(exc))
~~~

> **24행 풀이**　옵션 이름도 안내에 포함되도록 argparse용 변환 오류로 바꾼다.

<a id="f6l27"></a>

### `parser` · 27–73행

~~~python
def parser() -> Parser:
~~~

> **27행 풀이**　전체 명령어 문법을 조립해 Parser를 돌려준다.

~~~python
    root = Parser(prog="python -m budget_app", description="나만의 용돈 기입장")
~~~

> **28행 풀이**　사용법 맨 앞에 보일 프로그램 이름과 설명을 정한다.

~~~python
    commands = root.add_subparsers(dest="cmd", required=True)
~~~

> **29행 풀이**　명령을 하나 이상 선택하도록 하고 선택된 이름은 args.cmd로 보낸다.

<a id="f6l31"></a>

### `cmd` · 31–32행

~~~python
    def cmd(name: str, label: str) -> Parser:
~~~

> **31행 풀이**　같은 등록 작업을 줄이기 위한 내부 함수다. name은 명령어, label은 설명이다.

~~~python
        return commands.add_parser(name, help=label, description=label)
~~~

> **32행 풀이**　상위 목록과 개별 도움말에 같은 설명을 넣고 하위 해석기를 반환한다.

~~~python
    cmd("add", "대화형 거래 추가")
~~~

> **34행 풀이**　add 명령을 목록에 등록한다. 이 시점에는 아직 입력을 받지 않는다.

~~~python
    cmd("backup", "전체 JSONL 백업")
~~~

> **35행 풀이**　backup 명령의 이름과 설명을 등록한다.

~~~python
    cmd("list", "최신 거래 목록").opt("limit", "출력 개수", type=number, default=10)
~~~

> **36행 풀이**　list에 양수 제한 옵션을 붙인다. 생략 시 최근 10건이다.

~~~python
    search = cmd("search", "여러 조건을 모두 만족하는 거래 검색")
~~~

> **37행 풀이**　더 붙일 옵션이 있어 검색용 해석기를 search로 보관한다.

~~~python
    search.opt("q", "메모 일부", default="")
~~~

> **38행 풀이**　q를 생략하면 빈 문자열이므로 메모 필터가 꺼진다.

~~~python
    search.opt("tag", "태그 하나", default="")
~~~

> **39행 풀이**　tag를 생략하면 특정 태그로 제한하지 않는다.

~~~python
    out = cmd("export", "월 또는 시작일과 종료일을 지정하여 CSV 저장")
~~~

> **40행 풀이**　내보내기 명령에 날짜 조건이 필요함을 설명한다.

~~~python
    out.opt("out", "새 CSV 경로", required=True, type=Path)
~~~

> **41행 풀이**　out은 필수이며 파일명 문자열을 Path로 바꾼다.

~~~python
    out.opt("month", "YYYY-MM", default="")
~~~

> **42행 풀이**　월을 생략하면 기간으로 내보낼 수 있도록 빈 값으로 둔다.

~~~python
    for p in (search, out):
~~~

> **43행 풀이**　검색과 내보내기가 같은 기간 문법을 공유하도록 두 번 돈다.

~~~python
        p.opt("from", "시작일 YYYY-MM-DD", dest="start", default="")
~~~

> **44행 풀이**　from은 예약어라 결과 속성 이름은 start로 정한다.

~~~python
        p.opt("to", "종료일 YYYY-MM-DD", dest="end", default="")
~~~

> **45행 풀이**　to의 결과는 end로 받는다. 기간의 실제 검사는 검색할 때 한다.

~~~python
    cmd("import", "CSV 전체 검증 후 등록").opt("from", "CSV 경로", dest="source", required=True, type=Path)
~~~

> **46행 풀이**　가져오기의 from은 파일 위치로 해석해 source에 넣는다. 검색의 시작일과 구별한다.

~~~python
    summary = cmd("summary", "월별 요약")
~~~

> **47행 풀이**　월별 요약 옵션을 붙일 해석기를 만든다.

~~~python
    summary.opt("month", "YYYY-MM", required=True)
~~~

> **48행 풀이**　월을 빼면 분석 단계에서 실패한다.

~~~python
    summary.opt("top", "지출 순위 개수", type=number, default=3)
~~~

> **49행 풀이**　순위 개수를 양수로 받고 생략 시 상위 세 개를 선택한다.

~~~python
    update = cmd("update", "ID와 변경할 필드 지정")
~~~

> **50행 풀이**　수정 명령의 해석기를 만들어 두고 아래에서 필드별 옵션을 붙인다.

~~~python
    for p in (update, cmd("delete", "거래 삭제")):
~~~

> **51행 풀이**　update와 새로 등록한 delete에 각각 같은 처리를 한다.

~~~python
        p.opt("id", "거래 ID", required=True)
~~~

> **52행 풀이**　두 명령 모두 거래번호가 빠지면 거절한다.

~~~python
    for p in (search, update):
~~~

> **53행 풀이**　검색과 수정에 공통으로 필요한 조건을 등록한다.

~~~python
        p.opt("category", "카테고리명")
~~~

> **54행 풀이**　분류 이름은 선택 사항이다. 생략할 경우 기본 None이다.

~~~python
        p.opt("type", "거래 유형", choices=["income", "expense"])
~~~

> **55행 풀이**　유형은 두 영문 값 중 하나만 허용한다.

~~~python
    for name, label in [("date", "YYYY-MM-DD"), ("amount", "금액"), ("memo", "메모"), ("tags", "쉼표 구분 태그")]:
~~~

> **56행 풀이**　수정 가능한 나머지 네 필드의 이름과 안내 문구를 짝으로 꺼낸다.

~~~python
        update.opt(name, label)
~~~

> **57행 풀이**　지금 꺼낸 필드 하나를 수정 옵션으로 등록한다.

~~~python
    category = cmd("category", "카테고리 관리").add_subparsers(dest="action", required=True)
~~~

> **58행 풀이**　category 다음 동작을 필수로 받고 action에 담는다.

~~~python
    category.add_parser("list", help="목록")
~~~

> **59행 풀이**　카테고리 목록을 보여 주는 하위 명령을 등록한다.

~~~python
    for action in ("add", "remove"):
~~~

> **60행 풀이**　추가와 삭제를 같은 방식으로 등록하기 위한 반복이다.

~~~python
        category.add_parser(action, help="추가" if action == "add" else "삭제").opt("name", "생략 시 직접 입력")
~~~

> **61행 풀이**　동작에 맞는 설명을 골라 넣는다. name이 빠지면 실행할 때 직접 묻는다.

~~~python
    budget = cmd("budget", "월 예산").add_subparsers(dest="action", required=True)
~~~

> **62행 풀이**　budget 다음 동작도 action으로 받는다.

~~~python
    for action in ("set", "show"):
~~~

> **63행 풀이**　설정과 조회 두 가지를 등록한다.

~~~python
        p = budget.add_parser(action, help="설정" if action == "set" else "조회")
~~~

> **64행 풀이**　동작에 따라 설정 또는 조회 설명을 붙인다.

~~~python
        p.opt("month", "YYYY-MM", required=True)
~~~

> **65행 풀이**　예산을 저장할 때와 조회할 때 모두 월이 필요하다.

~~~python
        if action == "set":
~~~

> **66행 풀이**　금액은 설정 동작에만 필요하다.

~~~python
            p.opt("amount", "예산 금액", required=True, type=number)
~~~

> **67행 풀이**　금액을 필수 양의 정수로 받는다.

~~~python
    repeat = cmd("repeat", "월별 반복 거래").add_subparsers(dest="action", required=True)
~~~

> **68행 풀이**　repeat 뒤에 하위 명령 하나를 요구한다.

~~~python
    repeat.add_parser("add", help="대화형 규칙 등록").opt("day", "매월 1~31일", type=number, required=True)
~~~

> **69행 풀이**　규칙 추가에 매월 날짜를 받는다. 31 이하인지는 register가 검사한다.

~~~python
    repeat.add_parser("list", help="규칙 목록")
~~~

> **70행 풀이**　현재 규칙 목록을 보는 명령이다.

~~~python
    repeat.add_parser("run", help="해당 월 거래 생성").opt("month", "YYYY-MM", required=True)
~~~

> **71행 풀이**　거래를 생성할 월을 반드시 지정하게 한다.

~~~python
    repeat.add_parser("remove", help="규칙 삭제").opt("id", "규칙 ID", required=True)
~~~

> **72행 풀이**　삭제할 반복 규칙 번호를 요구한다. 거래번호와 다르다.

~~~python
    return root
~~~

> **73행 풀이**　완성한 문법 객체를 main으로 되돌려 실제 인자 해석에 사용한다.

<a id="f8"></a>

## 공통 오류 처리 · `budget_app/console/errors.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
from functools import wraps
~~~

> **1행 풀이**　`wraps` 이름을 준비한다. wraps가 감싼 함수의 이름과 설명 등 메타데이터를 보존한다. [자세한 용도](#lib-functools)

~~~python
import sys
~~~

> **2행 풀이**　`sys` 이름을 준비한다. 프로그램의 표준 입출력과 실행 환경을 제공한다. [자세한 용도](#lib-sys)

~~~python
from typing import Callable
~~~

> **3행 풀이**　`Callable` 이름을 준비한다. 타입을 문서화한다. [자세한 용도](#lib-typing)

<a id="f8l6"></a>

### `guarded` · 6–15행

~~~python
def guarded(fn: Callable[..., int]) -> Callable[..., int]:
~~~

> **6행 풀이**　fn은 감쌀 원래 함수다. 같은 방식으로 부를 수 있는 새 함수를 돌려준다.

~~~python
    @wraps(fn)
~~~

> **7행 풀이**　안쪽 함수에 원래 함수 이름과 설명을 보존해 디버깅할 때 main을 알아볼 수 있게 한다.

<a id="f8l8"></a>

### `wrapper` · 8–14행

~~~python
    def wrapper(*args, **kwargs) -> int:
~~~

> **8행 풀이**　위치 인자와 이름 붙인 인자를 따로 모아 받는 내부 함수를 만든다.

~~~python
        try:
~~~

> **9행 풀이**　실행하다 실패할 가능성이 있는 부분을 감싼다.

~~~python
            return fn(*args, **kwargs)
~~~

> **10행 풀이**　모은 인자를 원래 함수로 풀어 전달하고 정상 결과를 바꾸지 않고 넘긴다.

~~~python
        except (Exception, KeyboardInterrupt) as exc:
~~~

> **11행 풀이**　일반 오류와 Ctrl+C 중단을 exc로 받는다. 도움말의 SystemExit는 여기서 잡지 않는다.

~~~python
            reason = str(exc) or "입력이 중단되었습니다."
~~~

> **12행 풀이**　예외를 문자열로 바꾸고 비었으면 입력 중단 문구를 대신 쓴다.

~~~python
            print(f"[오류] {reason}\n[힌트] 입력값과 파일 경로를 확인하세요. 사용법은 -help로 확인하세요.", file=sys.stderr)
~~~

> **13행 풀이**　실패 원인과 재시도 힌트를 표준 오류 통로에 출력해 정상 결과와 구별한다.

~~~python
            return 1
~~~

> **14행 풀이**　실패를 뜻하는 1을 반환한다.

~~~python
    return wrapper
~~~

> **15행 풀이**　장식할 때 wrapper 자체를 돌려준다. 여기서는 아직 원래 명령을 실행하지 않는다.

<a id="f7"></a>

## 명령별 분기 · `budget_app/console/commands.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""명령을 서비스 호출과 콘솔 출력으로 연결한다."""
~~~

> **1행 풀이**　파일 설명문이다. 명령을 서비스 호출과 콘솔 출력으로 연결한다. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
import argparse
~~~

> **2행 풀이**　`argparse` 이름을 준비한다. 명령을 분석한다. [자세한 용도](#lib-argparse)

~~~python
from ..models import TRANSACTION_FIELDS
~~~

> **4행 풀이**　`TRANSACTION_FIELDS` · 수정 가능 필드와 CSV 열 순서

~~~python
from ..service import Ledger
~~~

> **5행 풀이**　`Ledger` · 서비스들을 연결하는 객체

~~~python
from ..validation import month
~~~

> **6행 풀이**　`month` · 연월 검사

~~~python
from .output import format_summary, table
~~~

> **7행 풀이**　`format_summary` · 월 집계 결과를 문장으로 변환 / `table` · 거래 목록을 정렬해 출력

~~~python
from .prompts import prompt
~~~

> **8행 풀이**　`prompt` · 대화형 입력을 사전으로 구성

<a id="f7l11"></a>

### `execute` · 11–61행

~~~python
def execute(a: argparse.Namespace, book: Ledger) -> None:
~~~

> **11행 풀이**　a는 분석된 명령과 옵션, book은 실제 일을 수행할 서비스 모음이다.

~~~python
    match a.cmd:
~~~

> **12행 풀이**　첫 명령 이름을 대조해 일치하는 가지 하나만 실행한다.

~~~python
        case "add":
~~~

> **13행 풀이**　새 거래를 요청한 경우다.

~~~python
            print("[저장 완료] id=" + book.transactions.add(prompt(book.categories.names)))
~~~

> **14행 풀이**　등록 목록을 읽고 prompt에서 여섯 값을 받은 뒤 add가 발급한 번호를 화면에 붙인다.

~~~python
        case "list":
~~~

> **15행 풀이**　최근 내역 보기로 들어간다.

~~~python
            table(book.transactions.latest(a.limit))
~~~

> **16행 풀이**　latest로 개수 제한을 건 반복자를 table에 준다. 출력할 때 필요한 만큼 읽는다.

~~~python
        case "search":
~~~

> **17행 풀이**　검색 요청으로 들어간다.

~~~python
            table(book.transactions.search(a.start, a.end, a.category, a.type, a.q, a.tag))
~~~

> **18행 풀이**　시작·끝·분류·유형·메모·태그를 차례로 전달하고 조건에 맞는 거래만 표로 쓴다.

~~~python
        case "summary":
~~~

> **19행 풀이**　월 요약을 선택한 경우다.

~~~python
            print(format_summary(book.summary(a.month, a.top)))
~~~

> **20행 풀이**　월과 순위 개수로 집계하고 format_summary가 만든 문장을 출력한다.

~~~python
        case "budget":
~~~

> **21행 풀이**　예산 설정과 조회가 공통으로 들어오는 곳이다.

~~~python
            period = month(a.month)
~~~

> **22행 풀이**　월 문자열을 먼저 검사해 잘못된 달을 차단한다.

~~~python
            if a.action == "set":
~~~

> **23행 풀이**　set을 지정했을 때만 저장한다.

~~~python
                book.budgets.set(period, a.amount)
~~~

> **24행 풀이**　그 달의 금액을 검사하고 예산 파일에 반영한다.

~~~python
                print("[저장 완료]")
~~~

> **25행 풀이**　저장이 오류 없이 끝난 경우에만 성공 문구를 보여 준다.

~~~python
            amount = book.budgets.get(period)
~~~

> **26행 풀이**　set과 show 모두 현재 저장값을 다시 읽어 확인한다.

~~~python
            print(period, "예산", f"{amount:,}원" if amount is not None else "미설정")
~~~

> **27행 풀이**　예산이 있으면 천 단위 쉼표와 원을 붙이고 없으면 미설정으로 안내한다.

~~~python
        case "category":
~~~

> **28행 풀이**　카테고리 관련 명령을 고른다.

~~~python
            if a.action == "list":
~~~

> **29행 풀이**　하위 명령이 목록인지 검사한다.

~~~python
                print(*sorted(book.categories.names), sep="\n")
~~~

> **30행 풀이**　이름을 정렬한 후 별표로 하나씩 풀고 줄바꿈으로 구분한다.

~~~python
            else:
~~~

> **31행 풀이**　추가나 삭제라면 이름을 확보해야 한다.

~~~python
                name = (a.name if a.name is not None else input("카테고리명: ")).strip()
~~~

> **32행 풀이**　옵션 이름이 있으면 사용하고 없으면 직접 물어본 뒤 양쪽 공백을 제거한다.

~~~python
                book.categories.change(a.action, name)
~~~

> **33행 풀이**　change에 동작과 이름을 보내 중복 또는 사용 중 여부를 검사한 뒤 저장한다.

~~~python
                print("[완료]", a.action, name)
~~~

> **34행 풀이**　처리가 끝난 동작과 이름을 알려준다.

~~~python
        case "update":
~~~

> **35행 풀이**　수정 명령을 선택한다.

~~~python
            changes = {k: vars(a)[k] for k in TRANSACTION_FIELDS if vars(a)[k] is not None}
~~~

> **36행 풀이**　vars로 옵션을 사전처럼 조회한다. 수정 가능 필드 중 None만 빼므로 빈 문자열로 메모를 지울 수 있다.

~~~python
            book.transactions.update(a.id, changes)
~~~

> **37행 풀이**　ID로 대상을 찾아 지정한 필드만 바꾼다.

~~~python
            print("[수정 완료]", a.id)
~~~

> **38행 풀이**　수정된 ID를 보여 준다.

~~~python
        case "delete":
~~~

> **39행 풀이**　삭제 요청을 고른다.

~~~python
            book.transactions.delete(a.id)
~~~

> **40행 풀이**　해당 ID의 존재를 확인한 뒤 그 거래를 뺀 파일을 저장한다.

~~~python
            print("[삭제 완료]", a.id)
~~~

> **41행 풀이**　성공한 거래번호를 알려준다.

~~~python
        case "export":
~~~

> **42행 풀이**　CSV를 만드는 가지다.

~~~python
            print("[완료]", a.out, book.csv.export(a.out, a.month, a.start, a.end), "건")
~~~

> **43행 풀이**　경로와 월·날짜 범위를 전달한다. 저장에 성공한 뒤 경로와 행 수를 함께 출력한다.

~~~python
        case "import":
~~~

> **44행 풀이**　CSV를 읽는 가지다.

~~~python
            print(f"[완료] imported={book.csv.load(a.source)}")
~~~

> **45행 풀이**　원본 경로를 load에 넘기고 처리된 건수를 출력한다.

~~~python
        case "backup":
~~~

> **46행 풀이**　백업 요청을 고른다.

~~~python
            print("[백업 완료]", book.backup())
~~~

> **47행 풀이**　백업을 만들고 검증한 파일 위치를 출력한다.

~~~python
        case "repeat":
~~~

> **48행 풀이**　반복 규칙의 네 가지 동작을 나눈다.

~~~python
            if a.action == "add":
~~~

> **49행 풀이**　새 반복 규칙을 등록하는 경우다.

~~~python
                print("[규칙 등록]", book.recurring.register(a.day, prompt(book.categories.names, True)))
~~~

> **50행 풀이**　날짜 입력을 생략하고 반복일과 나머지 거래 내용을 등록한 뒤 규칙 ID를 보여 준다.

~~~python
            elif a.action == "run":
~~~

> **51행 풀이**　지정 월 생성 요청을 확인한다.

~~~python
                print("[생성 완료]", book.recurring.generate(a.month), "건")
~~~

> **52행 풀이**　이미 만든 규칙을 빼고 실제 추가한 개수를 보여 준다.

~~~python
            elif a.action == "remove":
~~~

> **53행 풀이**　규칙 삭제 요청인지 확인한다.

~~~python
                book.recurring.remove(a.id)
~~~

> **54행 풀이**　규칙 ID로 앞으로의 생성을 중단한다. 과거 거래는 남는다.

~~~python
                print("[규칙 삭제]", a.id)
~~~

> **55행 풀이**　삭제한 규칙 ID를 알려준다.

~~~python
            else:
~~~

> **56행 풀이**　허용된 동작 중 남는 list에 도착한다.

~~~python
                rules = book.recurring.rules()
~~~

> **57행 풀이**　저장된 반복 규칙을 목록으로 가져온다.

~~~python
                for r in rules:
~~~

> **58행 풀이**　각 반복 규칙 하나를 r이라고 부른다.

~~~python
                    print(r["id"], r["day"], "일", r["type"], r["category"], r["amount"], r["memo"])
~~~

> **59행 풀이**　규칙번호·반복일·유형·분류·금액·메모를 한 줄에 보여 준다.

~~~python
                if not rules:
~~~

> **60행 풀이**　규칙이 하나도 없으면 빈 화면 대신 안내한다.

~~~python
                    print("데이터 없음")
~~~

> **61행 풀이**　등록된 규칙이 없다는 문장을 출력한다.

<a id="f10"></a>

## 대화형 입력 · `budget_app/console/prompts.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
from ..validation import day, positive
~~~

> **1행 풀이**　`day` · 실제 달력 날짜 검사 / `positive` · 양의 정수 검사와 변환

<a id="f10l4"></a>

### `prompt` · 4–18행

~~~python
def prompt(categories: set[str], recurring: bool = False) -> dict[str, str]:
~~~

> **4행 풀이**　등록된 이름 집합과 반복 규칙 여부를 받아 모든 값이 문자열인 사전을 만든다.

~~~python
    fields = {}
~~~

> **5행 풀이**　입력 결과를 차례로 채울 빈 사전이다.

~~~python
    if not recurring:
~~~

> **6행 풀이**　일반 거래에서만 날짜를 직접 묻는다.

~~~python
        fields["date"] = day(input("날짜(YYYY-MM-DD): ").strip())
~~~

> **7행 풀이**　날짜 문자열 양 끝 공백을 없애고 day로 검증한 뒤 date 키에 넣는다.

~~~python
    fields["type"] = input("타입(income/expense): ").strip()
~~~

> **8행 풀이**　수입과 지출 중 하나를 입력받아 type에 담는다.

~~~python
    if fields["type"] not in ("income", "expense"):
~~~

> **9행 풀이**　두 허용값에 속하지 않는지 확인한다.

~~~python
        raise ValueError("income 또는 expense를 입력하세요.")
~~~

> **10행 풀이**　유형이 틀리면 다음 질문을 멈추고 올바른 값을 안내한다.

~~~python
    print("등록 목록:", ", ".join(sorted(categories)))
~~~

> **11행 풀이**　사용자가 고를 수 있는 이름을 정렬해 쉼표로 이어 보여 준다.

~~~python
    fields["category"] = input("카테고리: ").strip()
~~~

> **12행 풀이**　분류 이름을 받아 양끝 공백을 없앤다.

~~~python
    if fields["category"] not in categories:
~~~

> **13행 풀이**　해당 이름이 미리 받은 집합에 없으면 실패한다.

~~~python
        raise ValueError("미등록 카테고리입니다. category add로 등록하세요.")
~~~

> **14행 풀이**　등록 방법을 알려 주고 저장 전에 멈춘다.

~~~python
    fields["amount"] = str(positive(input("금액(양수): ").strip()))
~~~

> **15행 풀이**　5000을 입력하면 문자열에서 양의 정수로 검사한 뒤 다시 문자열로 맞춘다. CSV와 같은 양식으로 create에 전달하기 위해서다.

~~~python
    fields["memo"] = input("메모(선택): ")
~~~

> **16행 풀이**　메모는 빈 문자열도 허용한다. 띄어쓰기는 보존한다.

~~~python
    fields["tags"] = input("태그(쉼표 구분, 선택): ")
~~~

> **17행 풀이**　태그는 이 단계에서 쉼표를 포함한 한 줄 그대로 둔다.

~~~python
    return fields
~~~

> **18행 풀이**　완성한 사전을 add 또는 register로 넘긴다.

<a id="f9"></a>

## 통계와 표 출력 · `budget_app/console/output.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
from typing import Iterable
~~~

> **1행 풀이**　`Iterable` 이름을 준비한다. 타입을 문서화한다. [자세한 용도](#lib-typing)

~~~python
from unicodedata import east_asian_width
~~~

> **2행 풀이**　`east_asian_width` 이름을 준비한다. east_asian_width는 문자 너비의 분류를 준다. [자세한 용도](#lib-unicodedata)

~~~python
from ..models import Transaction
~~~

> **4행 풀이**　`Transaction` · 거래 한 건을 담고 검사하는 클래스

~~~python
from ..services.reports import MonthlyReport
~~~

> **5행 풀이**　`MonthlyReport` · 집계 결과와 계산 속성

<a id="f9l8"></a>

### `format_summary` · 8–23행

~~~python
def format_summary(report: MonthlyReport) -> str:
~~~

> **8행 풀이**　계산이 끝난 report를 받아 여러 줄의 안내 문자열을 만든다.

~~~python
    lines = [f"[{report.period}] 월별 요약"]
~~~

> **9행 풀이**　lines의 첫 문장에 대상 월을 넣는다.

~~~python
    if not report.income and not report.spent:
~~~

> **10행 풀이**　수입도 지출도 0이면 거래가 없다고 본다. 거래 금액은 양수여야 하기 때문이다.

~~~python
        lines.append("데이터 없음")
~~~

> **11행 풀이**　빈 달임을 첫머리에 추가한다.

~~~python
    lines.extend([f"총 수입: {report.income:,}원", f"총 지출: {report.spent:,}원",
~~~

> **12행 풀이**　수입과 지출을 천 단위 쉼표로 읽기 쉽게 바꿔 여러 줄을 한꺼번에 붙이기 시작한다.

~~~python
                  f"잔액: {report.balance:,}원"])
~~~

> **13행 풀이**　balance 속성의 계산 결과까지 붙이고 extend 호출을 끝낸다.

~~~python
    if report.budget is None:
~~~

> **14행 풀이**　예산이 없는 달에 비율을 계산하지 않도록 분기한다.

~~~python
        lines.append("예산 미설정")
~~~

> **15행 풀이**　설정되지 않았음을 명시한다.

~~~python
    else:
~~~

> **16행 풀이**　예산이 설정된 경우로 들어간다.

~~~python
        lines.append(f"예산: {report.budget:,}원 (사용률 {report.usage:.1%})")
~~~

> **17행 풀이**　사용률 0.3을 30.0%처럼 소수 첫째 자리까지 표시한다.

~~~python
        lines.append(f"[경고] 예산 {report.excess:,}원 초과" if report.excess else "예산 범위 내")
~~~

> **18행 풀이**　초과액이 양수면 경고와 차액을 쓰고 0이면 범위 내로 표시한다.

~~~python
    if report.ranking:
~~~

> **19행 풀이**　지출 순위 항목이 있을 때만 제목과 목록을 넣는다.

~~~python
        lines.append(f"지출 TOP {report.top}")
~~~

> **20행 풀이**　요청한 상위 개수를 제목으로 붙인다.

~~~python
        for n, (name, total) in enumerate(report.ranking, 1):
~~~

> **21행 풀이**　enumerate가 순위를 1부터 매기고 각 쌍을 이름과 합계로 나눈다.

~~~python
            lines.append(f"{n}) {name} {total:,}원")
~~~

> **22행 풀이**　한 카테고리의 순위·이름·금액을 줄로 덧붙인다.

~~~python
    return "\n".join(lines)
~~~

> **23행 풀이**　각 문장을 줄바꿈으로 합쳐 commands의 print에 돌려준다.

<a id="f9l26"></a>

### `table` · 26–41행

~~~python
def table(items: Iterable[Transaction]) -> None:
~~~

> **26행 풀이**　거래를 하나씩 받으며 직접 표를 출력한다. 따로 돌려주는 값은 없다.

<a id="f9l27"></a>

### `cell` · 27–30행

~~~python
    def cell(value: str, width: int) -> str:
~~~

> **27행 풀이**　표 안에서만 쓰는 함수로 값과 목표 칸 너비를 받는다.

~~~python
        value = "".join(c if c.isprintable() else " " for c in value)
~~~

> **28행 풀이**　줄바꿈 같은 제어 문자는 공백으로 바꿔 한 거래가 여러 줄로 갈라지지 않게 한다.

~~~python
        size = sum(2 if east_asian_width(c) in "WF" else 1 for c in value)
~~~

> **29행 풀이**　한글처럼 넓은 문자는 두 칸, 나머지는 한 칸으로 어림해 더한다.

~~~python
        return value + " " * max(0, width-size)
~~~

> **30행 풀이**　부족한 만큼 오른쪽에 공백을 넣는다. 긴 값은 자르지 않아 뒤 열이 밀릴 수 있다.

<a id="f9l32"></a>

### `line` · 32–33행

~~~python
    def line(*fields: str) -> None:
~~~

> **32행 풀이**　여러 열을 위치 인자로 받아 한 줄을 출력하는 내부 함수다.

~~~python
        print(" | ".join(cell(v, w) for v, w in zip(fields, (9, 10, 7, 12, 13, 16, 0))))
~~~

> **33행 풀이**　zip으로 열과 너비를 짝짓고 cell로 맞춘 다음 세로선으로 연결한다. 마지막 태그는 여백을 붙이지 않는다.

~~~python
    count = 0
~~~

> **35행 풀이**　출력된 거래 수를 0으로 시작한다.

~~~python
    for t in items:
~~~

> **36행 풀이**　반복자에 다음 거래를 요청해 t에 넣는다.

~~~python
        if not count:
~~~

> **37행 풀이**　첫 거래를 받기 전에는 count가 0이다.

~~~python
            line("ID", "날짜", "유형", "카테고리", "금액(원)", "메모", "태그")
~~~

> **38행 풀이**　첫 거래가 있을 때만 제목 행을 한 번 쓴다.

~~~python
        line(t.id, t.date, t.type, t.category, f"{t.amount:,}", t.memo, ",".join(t.tags))
~~~

> **39행 풀이**　현재 거래의 필드를 표로 출력한다. 금액은 천 단위, 태그는 쉼표로 묶는다.

~~~python
        count += 1
~~~

> **40행 풀이**　한 줄을 쓸 때마다 출력 수를 올린다.

~~~python
    print(f"총 {count}건" if count else "데이터 없음")
~~~

> **41행 풀이**　반복이 끝나면 건수 또는 빈 결과 안내를 출력한다.

<a id="f12"></a>

## 거래와 반복 규칙의 구조 · `budget_app/models.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
from dataclasses import dataclass
~~~

> **1행 풀이**　`dataclass` 이름을 준비한다. dataclass는 필드 선언으로 생성자와 비교 동작을 만든다. [자세한 용도](#lib-dataclasses)

~~~python
from typing import TypedDict
~~~

> **2행 풀이**　`TypedDict` 이름을 준비한다. 타입을 문서화한다. [자세한 용도](#lib-typing)

~~~python
from .validation import day, positive, tags
~~~

> **4행 풀이**　`day` · 실제 달력 날짜 검사 / `positive` · 양의 정수 검사와 변환 / `tags` · 쉼표로 나뉜 태그 처리

~~~python
TRANSACTION_FIELDS = ("date", "type", "category", "amount", "memo", "tags")
~~~

> **6행 풀이**　순서가 고정된 여섯 필드다. CSV 헤더와 수정 허용 목록이 공유한다. id와 rule은 외부 수정에서 제외한다.

<a id="f12l9"></a>

### `Rule` · 9–16행

~~~python
class Rule(TypedDict):
~~~

> **9행 풀이**　반복 규칙 사전이 가져야 할 키와 타입을 명시한다. TypedDict 자체는 실행 중 검증기를 만들지 않는다.

~~~python
    id: str
~~~

> **10행 풀이**　반복 규칙을 찾기 위한 R-로 시작하는 식별자다.

~~~python
    day: int
~~~

> **11행 풀이**　매달 생성 희망일을 정수로 갖는다.

~~~python
    type: str
~~~

> **12행 풀이**　수입인지 지출인지 구분한다.

~~~python
    category: str
~~~

> **13행 풀이**　생성할 거래에서 쓸 등록된 분류 이름이다.

~~~python
    amount: str
~~~

> **14행 풀이**　규칙에서는 금액을 문자열로 보관하고 실제 거래를 만들 때 정수로 바꾼다.

~~~python
    memo: str
~~~

> **15행 풀이**　반복 거래에 복사되는 설명이다.

~~~python
    tags: str
~~~

> **16행 풀이**　규칙에서는 태그를 쉼표로 연결한 문자열로 갖는다.

~~~python
@dataclass(frozen=True)
~~~

> **19행 풀이**　초기화와 비교 메서드를 자동 생성하고 필드 재대입을 막는다. 내부 목록까지 얼리는 것은 아니다.

<a id="f12l20"></a>

### `Transaction` · 20–48행

~~~python
class Transaction:
~~~

> **20행 풀이**　거래 한 건의 모양을 정의한다. 필드 순서는 아래 cls 호출 순서와 같다.

~~~python
    date: str
~~~

> **21행 풀이**　날짜를 연월일 문자열로 갖는다. 고정 폭이어서 문자열 순서가 날짜 순서와 같다.

~~~python
    type: str
~~~

> **22행 풀이**　income 또는 expense를 저장한다.

~~~python
    category: str
~~~

> **23행 풀이**　집계와 검색에 사용할 분류명이다.

~~~python
    amount: int
~~~

> **24행 풀이**　계산할 수 있는 정수 원 단위 금액이다.

~~~python
    memo: str
~~~

> **25행 풀이**　사용자가 적은 설명으로 빈 문자열도 가능하다.

~~~python
    tags: list[str]
~~~

> **26행 풀이**　개별 태그를 문자열 목록으로 저장해 완전 일치 검색을 지원한다.

~~~python
    id: str
~~~

> **27행 풀이**　완성 거래의 고유 번호다. 임시 생성 중에는 pending을 사용한다.

~~~python
    rule: str = ""
~~~

> **28행 풀이**　반복 거래라면 규칙 ID와 월을 묶은 값이다. 일반 거래는 빈 문자열이다.

<a id="f12l30"></a>

### `__post_init__` · 30–40행

~~~python
    def __post_init__(self) -> None:
~~~

> **30행 풀이**　데이터 클래스의 자동 초기화가 끝날 때마다 불리는 검사 메서드다.

~~~python
        day(self.date)
~~~

> **31행 풀이**　파일에서 복원한 거래도 실제 달력 날짜인지 확인한다.

~~~python
        if self.type not in ("income", "expense"):
~~~

> **32행 풀이**　두 가지 유형 외의 값을 찾는다.

~~~python
            raise ValueError("타입은 income 또는 expense입니다.")
~~~

> **33행 풀이**　지원하는 유형을 알려 주며 거래 생성을 거절한다.

~~~python
        if type(self.amount) is not int:
~~~

> **34행 풀이**　금액이 정확히 int인지 확인해 문자열이나 True 같은 논리값을 거절한다.

~~~python
            raise ValueError("금액은 정수여야 합니다.")
~~~

> **35행 풀이**　정수 타입이 아니라면 실패를 알린다.

~~~python
        positive(self.amount)
~~~

> **36행 풀이**　정수라도 0이나 음수이면 저장할 수 없다.

~~~python
        if not all(isinstance(x, str) for x in (self.category, self.id, self.memo, self.rule)) or not self.category.strip() or not self.id:
~~~

> **37행 풀이**　분류·번호·메모·규칙이 모두 문자열인지 확인하고 빈 분류와 빈 ID를 거절한다.

~~~python
            raise ValueError("거래의 문자 필드가 잘못되었습니다.")
~~~

> **38행 풀이**　거래의 문자 정보가 손상되었다고 알린다.

~~~python
        if not isinstance(self.tags, list) or not all(isinstance(x, str) for x in self.tags):
~~~

> **39행 풀이**　태그가 목록이고 각 항목이 모두 문자열인지 확인한다.

~~~python
            raise ValueError("태그 목록을 확인하세요.")
~~~

> **40행 풀이**　잘못된 태그 구조를 거절한다.

~~~python
    @classmethod
~~~

> **42행 풀이**　인스턴스를 만들기 전에 클래스 이름으로 호출할 수 있게 한다.

<a id="f12l43"></a>

### `create` · 43–48행

~~~python
    def create(cls, fields: dict[str, str], categories: set[str], rule: str = "") -> "Transaction":
~~~

> **43행 풀이**　cls는 거래 클래스, fields는 원시 값, categories는 허용 이름, rule은 선택적인 중복 방지 키다.

~~~python
        if fields["category"] not in categories:
~~~

> **44행 풀이**　입력 분류가 등록된 목록에 포함되는지 다시 확인한다.

~~~python
            raise ValueError("미등록 카테고리입니다. category list 또는 category add를 사용하세요.")
~~~

> **45행 풀이**　화면을 통하지 않는 CSV에도 같은 등록 규칙을 적용한다.

~~~python
        return cls(day(fields["date"]), fields["type"], fields["category"],
~~~

> **46행 풀이**　날짜를 검사하고 유형과 분류를 순서대로 전달해 새 객체를 만들기 시작한다.

~~~python
                   positive(fields["amount"]), fields.get("memo", ""),
~~~

> **47행 풀이**　금액을 정수로 바꾸고 메모 키가 생략되었으면 빈 문자열을 넣는다.

~~~python
                   tags(fields.get("tags", "")), "pending", rule)
~~~

> **48행 풀이**　태그를 목록으로 바꾸고 임시 ID와 규칙 키를 넣는다. 초기화 검사를 통과한 객체를 반환한다.

<a id="f21"></a>

## 값 검증 · `budget_app/validation.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""날짜, 월, 양의 정수 및 태그의 공통 입력 규칙."""
~~~

> **1행 풀이**　파일 설명문이다. 날짜, 월, 양의 정수 및 태그의 공통 입력 규칙. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
from datetime import date
~~~

> **2행 풀이**　`date` 이름을 준비한다. date.fromisoformat은 달력 날짜를 해석하고 isoformat은 표준 문자열로 되돌린다. [자세한 용도](#lib-datetime)

~~~python
import re
~~~

> **3행 풀이**　`re` 이름을 준비한다. 정규식은 글자의 모양을 검사하는 규칙이다. [자세한 용도](#lib-re)

<a id="f21l6"></a>

### `day` · 6–12행

~~~python
def day(value: str) -> str:
~~~

> **6행 풀이**　하루 날짜 문자열을 검사하고 성공 시 같은 문자열을 돌려준다.

~~~python
    try:
~~~

> **7행 풀이**　날짜 변환 실패를 처리할 범위를 연다.

~~~python
        if date.fromisoformat(value).isoformat() == value:
~~~

> **8행 풀이**　실제 날짜로 바꾼 다음 표준 연월일 문자열로 복원해 입력과 정확히 같은지 확인한다.

~~~python
            return value
~~~

> **9행 풀이**　유효한 날짜라면 원래 문자열을 반환한다.

~~~python
    except ValueError:
~~~

> **10행 풀이**　없는 날짜나 해석할 수 없는 입력을 잡는다.

~~~python
        pass
~~~

> **11행 풀이**　여기서는 추가 처리 없이 아래의 공통 오류로 내려간다.

~~~python
    raise ValueError("날짜가 올바르지 않습니다. 예: 2027-01-15")
~~~

> **12행 풀이**　달력 오류와 표기 오류 모두 입력 예시를 곁들여 거절한다.

<a id="f21l15"></a>

### `month` · 15–20행

~~~python
def month(value: str) -> str:
~~~

> **15행 풀이**　연월 문자열 하나를 확인하는 함수다.

~~~python
    try:
~~~

> **16행 풀이**　날짜 오류를 월 입력에 맞게 설명할 준비를 한다.

~~~python
        day(value + "-01")
~~~

> **17행 풀이**　뒤에 1일을 붙여 기존 날짜 검사를 재사용한다. 예를 들어 13월은 통과하지 못한다.

~~~python
    except ValueError:
~~~

> **18행 풀이**　day에서 올라온 날짜 오류를 잡는다.

~~~python
        raise ValueError("월을 YYYY-MM 형식으로 입력하세요.")
~~~

> **19행 풀이**　사용자가 입력할 것은 월이므로 연월 형식으로 다시 안내한다.

~~~python
    return value
~~~

> **20행 풀이**　검사할 때 붙인 일자를 빼고 원래 월을 돌려준다.

<a id="f21l23"></a>

### `positive` · 23–26행

~~~python
def positive(value: str | int) -> int:
~~~

> **23행 풀이**　문자열 또는 정수를 받아 양의 정수로 정리한다.

~~~python
    if not re.fullmatch(r"[0-9]+", str(value)) or int(value) <= 0:
~~~

> **24행 풀이**　전체가 숫자인지 먼저 확인한다. 아니면 or의 오른쪽을 건너뛰어 잘못된 int 변환을 피한다. 숫자라면 0 이하인지 본다.

~~~python
        raise ValueError("금액과 개수는 0보다 큰 정수로 입력하세요.")
~~~

> **25행 풀이**　0, 음수, 소수, 쉼표가 들어간 입력에 공통 기준을 알려 준다.

~~~python
    return int(value)
~~~

> **26행 풀이**　계산할 수 있게 정수로 돌려준다.

<a id="f21l29"></a>

### `tags` · 29–30행

~~~python
def tags(value: str) -> list[str]:
~~~

> **29행 풀이**　쉼표로 나뉜 문자열을 태그 목록으로 변환한다.

~~~python
    return [x.strip() for x in value.split(",") if x.strip()]
~~~

> **30행 풀이**　쉼표마다 자른 후 양끝 공백을 제거한다. 공백만 있는 조각은 버리며 중복은 그대로 둔다.

<a id="f13"></a>

## 서비스 연결 · `budget_app/service.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""애플리케이션 구성. 모든 기능이 같은 저장소를 사용한다."""
~~~

> **1행 풀이**　파일 설명문이다. 애플리케이션 구성. 모든 기능이 같은 저장소를 사용한다. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
from pathlib import Path
~~~

> **2행 풀이**　`Path` 이름을 준비한다. Path로 파일 위치를 다룬다. [자세한 용도](#lib-pathlib)

~~~python
from .backup import backup
~~~

> **4행 풀이**　`backup` · 백업 ZIP 생성과 확인

~~~python
from .csv_io import CsvExchange
~~~

> **5행 풀이**　`CsvExchange` · CSV 읽기와 쓰기

~~~python
from .services.budgets import Budgets
~~~

> **6행 풀이**　`Budgets` · 월별 예산 설정과 조회

~~~python
from .services.categories import Categories
~~~

> **7행 풀이**　`Categories` · 분류 조회와 사용 여부 검사

~~~python
from .services.recurring import Recurring
~~~

> **8행 풀이**　`Recurring` · 반복 규칙 등록과 월별 생성

~~~python
from .services.reports import MonthlyReport, summarize
~~~

> **9행 풀이**　`MonthlyReport` · 집계 결과와 계산 속성 / `summarize` · 월별 수입·지출과 순위 계산

~~~python
from .services.transactions import Transactions
~~~

> **10행 풀이**　`Transactions` · 여러 거래를 검색하고 변경하는 서비스

~~~python
from .storage import Store
~~~

> **11행 풀이**　`Store` · JSONL 파일 읽기와 쓰기

<a id="f13l14"></a>

### `Ledger` · 14–27행

~~~python
class Ledger:
~~~

> **14행 풀이**　한 번의 명령 실행에 필요한 서비스들을 모으는 클래스다.

<a id="f13l15"></a>

### `__init__` · 15–21행

~~~python
    def __init__(self, store: Store):
~~~

> **15행 풀이**　준비된 저장소 하나를 외부에서 받는다.

~~~python
        self._store = store
~~~

> **16행 풀이**　백업에서 다시 쓸 저장소를 내부 속성에 보관한다.

~~~python
        self.categories = Categories(store)
~~~

> **17행 풀이**　같은 저장소에 연결된 분류 서비스를 만든다.

~~~python
        self.budgets = Budgets(store)
~~~

> **18행 풀이**　월 예산을 다루는 객체를 만든다.

~~~python
        self.transactions = Transactions(store, self.categories)
~~~

> **19행 풀이**　거래 서비스에 저장소와 앞서 만든 분류 서비스를 전달한다.

~~~python
        self.recurring = Recurring(store, self.transactions)
~~~

> **20행 풀이**　반복 규칙이 일반 거래와 같은 번호·저장 방식을 쓰도록 거래 서비스를 공유한다.

~~~python
        self.csv = CsvExchange(self.transactions, store.root)
~~~

> **21행 풀이**　CSV도 같은 거래 처리 방식과 저장 위치를 사용한다.

<a id="f13l23"></a>

### `summary` · 23–24행

~~~python
    def summary(self, period: str, top: int) -> MonthlyReport:
~~~

> **23행 풀이**　월과 지출 순위 개수를 받아 계산 결과 객체를 돌려준다.

~~~python
        return summarize(self.transactions.search(), period, top, self.budgets.get(period))
~~~

> **24행 풀이**　검색 반복자와 월 예산을 summarize에 넘긴다. 이 호출에서는 집계 함수가 해당 월을 골라낸다.

<a id="f13l26"></a>

### `backup` · 26–27행

~~~python
    def backup(self) -> Path:
~~~

> **26행 풀이**　화면에서 경로만 요청할 수 있는 백업 메서드다.

~~~python
        return backup(self._store)
~~~

> **27행 풀이**　같은 이름의 외부 함수를 저장소와 함께 부른다. self.backup을 다시 부르지 않는다.

<a id="f14"></a>

## 서비스 패키지 · `budget_app/services/__init__.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""거래, 예산, 분류, 보고서와 반복 거래 처리."""
~~~

> **1행 풀이**　파일 설명문이다. 거래, 예산, 분류, 보고서와 반복 거래 처리. 설명문 자체는 별도 작업을 호출하지 않는다.

<a id="f19"></a>

## 거래 처리와 검색 · `budget_app/services/transactions.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""거래 변경과 최신순 스트리밍 검색."""
~~~

> **1행 풀이**　파일 설명문이다. 거래 변경과 최신순 스트리밍 검색. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
from dataclasses import replace
~~~

> **2행 풀이**　`replace` 이름을 준비한다. dataclass는 필드 선언으로 생성자와 비교 동작을 만든다. [자세한 용도](#lib-dataclasses)

~~~python
import heapq
~~~

> **3행 풀이**　`heapq` 이름을 준비한다. merge는 미리 정렬된 여러 입력에서 다음에 나올 항목을 고르며 하나씩 전달한다. [자세한 용도](#lib-heapq)

~~~python
from itertools import islice
~~~

> **4행 풀이**　`islice` 이름을 준비한다. islice는 원본에서 정해진 개수까지만 꺼내는 반복자다. [자세한 용도](#lib-itertools)

~~~python
from typing import Iterable, Iterator
~~~

> **5행 풀이**　`Iterable, Iterator` 이름을 준비한다. 타입을 문서화한다. [자세한 용도](#lib-typing)

~~~python
from ..models import TRANSACTION_FIELDS, Transaction
~~~

> **7행 풀이**　`TRANSACTION_FIELDS` · 수정 가능 필드와 CSV 열 순서 / `Transaction` · 거래 한 건을 담고 검사하는 클래스

~~~python
from ..storage import Store
~~~

> **8행 풀이**　`Store` · JSONL 파일 읽기와 쓰기

~~~python
from ..validation import day, month, positive, tags
~~~

> **9행 풀이**　`day` · 실제 달력 날짜 검사 / `month` · 연월 검사 / `positive` · 양의 정수 검사와 변환 / `tags` · 쉼표로 나뉜 태그 처리

~~~python
from .categories import Categories
~~~

> **10행 풀이**　`Categories` · 분류 조회와 사용 여부 검사

<a id="f19l13"></a>

### `key` · 13–14행

~~~python
def key(t: Transaction) -> str:
~~~

> **13행 풀이**　정렬할 때 거래 한 건에서 비교 기준을 꺼내는 함수다.

~~~python
    return t.date
~~~

> **14행 풀이**　고정 폭의 연월일을 돌려준다. 앞의 연도부터 비교하면 날짜순이 된다.

<a id="f19l17"></a>

### `merge` · 17–18행

~~~python
def merge(*sources: Iterable[Transaction]) -> Iterator[Transaction]:
~~~

> **17행 풀이**　별표로 정렬된 거래 흐름을 여러 개 받아 하나의 반복자로 돌려준다.

~~~python
    return heapq.merge(*sources, key=key, reverse=True)
~~~

> **18행 풀이**　각 흐름의 맨 앞을 비교해 큰 날짜부터 하나씩 꺼낸다. 같은 날짜면 먼저 전달한 흐름이 우선이다.

<a id="f19l21"></a>

### `Transactions` · 21–94행

~~~python
class Transactions:
~~~

> **21행 풀이**　거래 추가·조회·검색·수정·삭제의 규칙을 관리한다.

<a id="f19l22"></a>

### `__init__` · 22–24행

~~~python
    def __init__(self, store: Store, categories: Categories):
~~~

> **22행 풀이**　저장소와 분류 서비스를 밖에서 받는다.

~~~python
        self.db = store
~~~

> **23행 풀이**　파일을 읽고 쓰는 책임은 db에 맡긴다.

~~~python
        self.categories = categories
~~~

> **24행 풀이**　이름 검사는 같은 분류 서비스의 현재 명단을 사용한다.

<a id="f19l26"></a>

### `latest` · 26–27행

~~~python
    def latest(self, limit: int) -> Iterator[Transaction]:
~~~

> **26행 풀이**　최근 limit건을 읽는 반복자를 만든다.

~~~python
        return islice(self.db.transactions(), positive(limit))
~~~

> **27행 풀이**　양수인지 검사하고 islice로 요청 수만큼만 꺼내도록 제한한다. 전체 목록을 만들지 않는다.

<a id="f19l29"></a>

### `insert_sorted` · 29–36행

~~~python
    def insert_sorted(self, items: Iterable[Transaction], count: int) -> str:
~~~

> **29행 풀이**　날짜순 거래 묶음과 정확한 개수를 받아 새 번호를 붙여 저장한다.

~~~python
        """입력은 날짜 내림차순이어야 한다. 같은 날짜는 새 거래가 먼저다."""
~~~

> **30행 풀이**　바로 위 메서드가 전제로 하는 조건을 기록한다. 입력은 날짜 내림차순이어야 한다. 같은 날짜는 새 거래가 먼저다. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
        last = self.db.reserve_ids(count)
~~~

> **31행 풀이**　기존 번호와 겹치지 않는 구간을 먼저 예약한다. last는 이번 묶음의 가장 큰 번호다.

~~~python
        numbers = range(last, last - count, -1)
~~~

> **32행 풀이**　last가 12이고 count가 3이면 12, 11, 10을 차례로 준다. 끝값 9는 제외한다.

~~~python
        numbered = (replace(item, id=f"TX-{number:06d}")
~~~

> **33행 풀이**　원래 거래를 복사하며 번호를 바꾼다. 06d는 최소 여섯 자리로 왼쪽에 0을 채우므로 12는 TX-000012가 된다.

~~~python
                    for item, number in zip(items, numbers, strict=True))
~~~

> **34행 풀이**　zip이 거래와 번호를 하나씩 짝짓는다. strict는 실제 개수가 다르면 저장 중 오류를 낸다.

~~~python
        self.db.save(merge(numbered, self.db.transactions()))
~~~

> **35행 풀이**　새 거래 흐름을 기존 최신순 파일과 합쳐 임시 파일에 쓰고 완성되면 교체한다.

~~~python
        return f"TX-{last:06d}"
~~~

> **36행 풀이**　저장 성공 후 이번 가장 큰 번호를 문자열로 돌려준다. 단건 추가에서는 방금 발급한 ID다.

<a id="f19l38"></a>

### `generated` · 38–39행

~~~python
    def generated(self, tokens: set[str]) -> set[str]:
~~~

> **38행 풀이**　이번에 생성할 후보 키 집합을 받는다.

~~~python
        return {t.rule for t in self.db.transactions() if t.rule in tokens}
~~~

> **39행 풀이**　기존 거래를 읽고 규칙과 월이 후보에 일치하는 키만 모아 중복을 막는다.

<a id="f19l41"></a>

### `add` · 41–43행

~~~python
    def add(self, fields: dict[str, str]) -> str:
~~~

> **41행 풀이**　입력 사전 한 건을 정식 거래로 등록하는 메서드다.

~~~python
        item = Transaction.create(fields, self.categories.names)
~~~

> **42행 풀이**　분류 목록을 불러와 입력을 검사하고 임시 ID를 가진 객체를 만든다.

~~~python
        return self.insert_sorted([item], 1)
~~~

> **43행 풀이**　한 건짜리 목록과 개수 1을 넘겨 일괄 처리와 동일한 번호 체계를 쓴다.

<a id="f19l45"></a>

### `_find` · 45–49행

~~~python
    def _find(self, uid: str) -> Transaction:
~~~

> **45행 풀이**　내부 메서드로 uid에 맞는 거래 한 건을 찾는다.

~~~python
        target = next((t for t in self.db.transactions() if t.id == uid), None)
~~~

> **46행 풀이**　next가 일치하는 첫 거래에서 멈춘다. 끝까지 없으면 기본값 None을 준다.

~~~python
        if target is None:
~~~

> **47행 풀이**　조회 결과가 없는 경우를 가른다.

~~~python
            raise ValueError("없는 데이터입니다. list에서 id를 확인하세요.")
~~~

> **48행 풀이**　번호를 다시 확인하도록 안내한다. 아직 새 파일을 쓰지 않았다.

~~~python
        return target
~~~

> **49행 풀이**　찾은 거래 객체를 수정 또는 삭제 절차로 돌려준다.

<a id="f19l51"></a>

### `_without` · 51–52행

~~~python
    def _without(self, uid: str) -> Iterator[Transaction]:
~~~

> **51행 풀이**　특정 번호 한 건을 제외할 반복자를 만든다.

~~~python
        return (t for t in self.db.transactions() if t.id != uid)
~~~

> **52행 풀이**　조건에 맞는 다른 거래만 요청받을 때마다 전달한다. 호출만 해서는 원본이 바뀌지 않는다.

<a id="f19l54"></a>

### `delete` · 54–56행

~~~python
    def delete(self, uid: str) -> None:
~~~

> **54행 풀이**　거래번호를 받아 삭제를 수행한다.

~~~python
        self._find(uid)
~~~

> **55행 풀이**　먼저 실제 존재하는지 확인한다. 없다면 다음 줄까지 가지 않는다.

~~~python
        self.db.save(self._without(uid))
~~~

> **56행 풀이**　대상을 제외한 전체 거래를 순서대로 다시 써서 삭제 효과를 낸다.

<a id="f19l58"></a>

### `update` · 58–72행

~~~python
    def update(self, uid: str, changes: dict[str, str]) -> None:
~~~

> **58행 풀이**　거래번호와 변경할 키·값 사전을 받는다.

~~~python
        if not changes:
~~~

> **59행 풀이**　바꿀 내용 없이 ID만 입력했는지 본다.

~~~python
            raise ValueError("수정할 항목을 지정하세요. 예: --amount 5000")
~~~

> **60행 풀이**　최소 하나의 수정 옵션을 요구한다.

~~~python
        if changes.keys() - set(TRANSACTION_FIELDS):
~~~

> **61행 풀이**　요청 키에서 허용 키 집합을 뺀다. 남는 키는 id나 rule처럼 수정하면 안 되는 항목이다.

~~~python
            raise ValueError("수정할 수 없는 거래 필드입니다.")
~~~

> **62행 풀이**　허용되지 않은 필드가 있으면 전체 수정을 중지한다.

~~~python
        target = self._find(uid)
~~~

> **63행 풀이**　기존 값을 살리기 위해 먼저 원본 한 건을 찾는다.

~~~python
        data: dict = dict(changes)
~~~

> **64행 풀이**　호출자가 준 사전을 직접 바꾸지 않도록 얕은 복사본을 만든다.

~~~python
        if "amount" in data:
~~~

> **65행 풀이**　금액을 지정한 경우만 변환한다.

~~~python
            data["amount"] = positive(data["amount"])
~~~

> **66행 풀이**　양수 검사를 거쳐 문자열 금액을 정수로 바꾼다.

~~~python
        if "tags" in data:
~~~

> **67행 풀이**　태그를 수정하겠다고 지정한 경우다.

~~~python
            data["tags"] = tags(data["tags"])
~~~

> **68행 풀이**　쉼표 문자열을 목록으로 바꾼다. 빈 문자열이면 빈 목록이 된다.

~~~python
        item = replace(target, **data)
~~~

> **69행 풀이**　변경 키를 이름 붙인 인자로 풀어 새 거래를 만든다. 기존 ID와 미지정 값은 유지되고 초기화 검사가 다시 돈다.

~~~python
        if item.category not in self.categories.names:
~~~

> **70행 풀이**　새 분류가 현재 명단에 있는지 확인한다.

~~~python
            raise ValueError("미등록 카테고리입니다. category list를 확인하세요.")
~~~

> **71행 풀이**　분류가 없다면 원본을 교체하기 전에 중단한다.

~~~python
        self.db.save(merge([item], self._without(uid)))
~~~

> **72행 풀이**　이전 거래를 뺀 흐름과 수정본 한 건을 날짜순으로 합친다. 날짜를 바꿔도 위치가 맞는다.

<a id="f19l74"></a>

### `search` · 74–94행

~~~python
    def search(self, start: str = "", end: str = "", category: str | None = None,
~~~

> **74행 풀이**　기간 시작·끝과 카테고리 옵션을 받는 검색 제너레이터의 선언을 시작한다.

~~~python
               kind: str | None = None, query: str = "", tag: str = "",
~~~

> **75행 풀이**　유형·메모 검색어·태그를 추가로 받는다. 비어 있는 조건은 필터링하지 않는다.

~~~python
               period: str = "") -> Iterator[Transaction]:
~~~

> **76행 풀이**　내보내기에도 쓰는 월 조건까지 받는다. 본문은 첫 거래를 요청할 때 시작된다.

~~~python
        if start:
~~~

> **77행 풀이**　시작일을 전달했는지 본다.

~~~python
            day(start)
~~~

> **78행 풀이**　전달한 시작일이 형식과 달력에 맞는지 검사한다.

~~~python
        if end and day(end) < start:
~~~

> **79행 풀이**　종료일이 있으면 먼저 검사하고 시작일보다 이른지 비교한다.

~~~python
            raise ValueError("시작일은 종료일보다 늦을 수 없습니다.")
~~~

> **80행 풀이**　거꾸로 지정된 기간을 거절한다.

~~~python
        if period:
~~~

> **81행 풀이**　월 조건이 있는지 본다.

~~~python
            month(period)
~~~

> **82행 풀이**　YYYY-MM 형식과 실제 월을 확인한다.

~~~python
        if category and category not in self.categories.names:
~~~

> **83행 풀이**　분류를 지정했는데 등록되어 있지 않은 경우를 찾는다.

~~~python
            raise ValueError("미등록 카테고리입니다. category list를 확인하세요.")
~~~

> **84행 풀이**　무조건 빈 결과를 주는 대신 명단을 확인하도록 알린다.

~~~python
        for t in self.db.transactions():
~~~

> **85행 풀이**　최신순 거래 파일에서 한 건씩 꺼낸다.

~~~python
            if t.date < start:
~~~

> **86행 풀이**　날짜가 시작일보다 과거인지 검사한다. 같은 날은 포함한다.

~~~python
                break
~~~

> **87행 풀이**　이후 데이터도 더 오래됐으므로 파일 읽기를 끝낸다. 정렬을 유지하는 이유다.

~~~python
            if end and t.date > end or not t.date.startswith(period):
~~~

> **88행 풀이**　종료일이 지나거나 월 접두사가 맞지 않으면 제외한다. 빈 접두사는 모든 문자열에 맞는다.

~~~python
                continue
~~~

> **89행 풀이**　파일 전체를 멈추지 않고 다음 거래로 간다.

~~~python
            if category and category != t.category or kind and kind != t.type:
~~~

> **90행 풀이**　분류 또는 유형이 지정됐는데 그중 하나라도 다르면 제외한다.

~~~python
                continue
~~~

> **91행 풀이**　다음 거래를 요청한다.

~~~python
            if query.casefold() not in t.memo.casefold() or tag and tag not in t.tags:
~~~

> **92행 풀이**　메모는 대소문자를 무시한 부분 일치, 태그는 목록 원소 전체 일치를 요구한다.

~~~python
                continue
~~~

> **93행 풀이**　검색어 또는 태그 조건이 어긋난 거래를 건너뛴다.

~~~python
            yield t
~~~

> **94행 풀이**　통과한 한 건을 표나 CSV 기록기에 보내고 다음 요청까지 이 위치에서 멈춘다.

<a id="f15"></a>

## 예산 저장과 조회 · `budget_app/services/budgets.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""월별 예산의 조회와 저장."""
~~~

> **1행 풀이**　파일 설명문이다. 월별 예산의 조회와 저장. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
from ..storage import Store
~~~

> **2행 풀이**　`Store` · JSONL 파일 읽기와 쓰기

~~~python
from ..validation import month, positive
~~~

> **3행 풀이**　`month` · 연월 검사 / `positive` · 양의 정수 검사와 변환

<a id="f15l6"></a>

### `Budgets` · 6–16행

~~~python
class Budgets:
~~~

> **6행 풀이**　예산 조회와 설정의 담당 클래스다.

<a id="f15l7"></a>

### `__init__` · 7–8행

~~~python
    def __init__(self, store: Store):
~~~

> **7행 풀이**　저장소를 전달받는다.

~~~python
        self.db = store
~~~

> **8행 풀이**　메서드들이 공통으로 쓰게 db에 저장한다.

<a id="f15l10"></a>

### `get` · 10–11행

~~~python
    def get(self, period: str) -> int | None:
~~~

> **10행 풀이**　특정 월의 금액 또는 미설정을 뜻하는 None을 돌려준다.

~~~python
        return self.db.budgets().get(month(period))
~~~

> **11행 풀이**　저장된 예산 사전에서 검증한 월 키를 찾는다. 없으면 None이다.

<a id="f15l13"></a>

### `set` · 13–16행

~~~python
    def set(self, period: str, amount: int) -> None:
~~~

> **13행 풀이**　월과 새 예산을 받아 저장하는 메서드다.

~~~python
        values = self.db.budgets()
~~~

> **14행 풀이**　기존 월들이 사라지지 않도록 전체 예산 사전을 읽는다.

~~~python
        values[month(period)] = positive(amount)
~~~

> **15행 풀이**　유효한 양수 금액을 검증된 월 위치에 등록하거나 덮어쓴다.

~~~python
        self.db.save_budgets(values)
~~~

> **16행 풀이**　수정한 월별 사전을 파일에 저장한다. 저장 실패 시 다음 조회는 기존 파일을 읽는다.

<a id="f16"></a>

## 카테고리 보호 · `budget_app/services/categories.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""카테고리 등록과 참조 중인 항목 보호."""
~~~

> **1행 풀이**　파일 설명문이다. 카테고리 등록과 참조 중인 항목 보호. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
from ..storage import Store
~~~

> **2행 풀이**　`Store` · JSONL 파일 읽기와 쓰기

<a id="f16l5"></a>

### `Categories` · 5–30행

~~~python
class Categories:
~~~

> **5행 풀이**　분류가 존재하는지와 삭제할 수 있는지를 관리한다.

<a id="f16l6"></a>

### `__init__` · 6–7행

~~~python
    def __init__(self, store: Store):
~~~

> **6행 풀이**　저장소를 인자로 받아 초기화한다.

~~~python
        self.db = store
~~~

> **7행 풀이**　공통 파일 접근 객체를 보관한다.

~~~python
    @property
~~~

> **9행 풀이**　괄호 없이 names로 읽어도 아래 메서드가 호출되게 한다.

<a id="f16l10"></a>

### `names` · 10–11행

~~~python
    def names(self) -> set[str]:
~~~

> **10행 풀이**　현재 등록된 이름을 중복 없는 집합으로 돌려준다.

~~~python
        return self.db.category_names()
~~~

> **11행 풀이**　접근할 때마다 저장소에서 현재 명단을 불러온다.

<a id="f16l13"></a>

### `change` · 13–30행

~~~python
    def change(self, action: str, name: str) -> None:
~~~

> **13행 풀이**　요청한 작업과 이름을 받아 명단을 변경한다.

~~~python
        names = self.names
~~~

> **14행 풀이**　작업할 현재 명단을 한 번 읽는다.

~~~python
        if not name or not name.isprintable():
~~~

> **15행 풀이**　빈 이름이나 줄바꿈 같은 제어 문자가 들어간 이름을 검사한다.

~~~python
            raise ValueError("카테고리명을 입력하세요.")
~~~

> **16행 풀이**　올바른 이름을 요청하고 중단한다.

~~~python
        if action == "add":
~~~

> **17행 풀이**　추가 요청이면 이 경로를 따른다.

~~~python
            if name in names:
~~~

> **18행 풀이**　이미 등록된 이름인지 집합에서 찾는다.

~~~python
                raise ValueError("이미 등록된 카테고리입니다.")
~~~

> **19행 풀이**　중복 등록을 알리고 저장하지 않는다.

~~~python
            names.add(name)
~~~

> **20행 풀이**　메모리 안의 집합에 이름을 넣는다.

~~~python
        elif action == "remove":
~~~

> **21행 풀이**　삭제 요청이면 이 경로를 따른다.

~~~python
            if name not in names:
~~~

> **22행 풀이**　목록에서 찾을 수 없는 이름을 먼저 거른다.

~~~python
                raise ValueError("없는 카테고리입니다.")
~~~

> **23행 풀이**　등록되지 않은 이름이어서 삭제할 수 없음을 알린다.

~~~python
            if any(t.category == name for t in self.db.transactions()) or any(
~~~

> **24행 풀이**　거래 중 하나라도 이 이름을 사용하는지 찾는다. 발견 즉시 추가 탐색을 중단한다.

~~~python
                    r["category"] == name for r in self.db.rules()):
~~~

> **25행 풀이**　거래에 없더라도 앞으로 쓸 반복 규칙에서 참조하는지 검사한다.

~~~python
                raise ValueError("사용 중인 카테고리입니다. 거래와 반복 규칙을 확인하세요.")
~~~

> **26행 풀이**　사용 중인 분류를 지워 연결이 깨지는 상황을 막는다.

~~~python
            names.remove(name)
~~~

> **27행 풀이**　안전한 경우에만 집합에서 제거한다.

~~~python
        else:
~~~

> **28행 풀이**　추가도 삭제도 아닌 동작을 처리한다.

~~~python
            raise ValueError("알 수 없는 카테고리 명령입니다.")
~~~

> **29행 풀이**　내부 호출 실수도 명시적으로 거절한다.

~~~python
        self.db.save_categories(names)
~~~

> **30행 풀이**　성공한 변경만 저장소에 한 번 전달한다.

<a id="f18"></a>

## 월별 계산 · `budget_app/services/reports.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""월별 집계. 파일과 콘솔에 의존하지 않는다."""
~~~

> **1행 풀이**　파일 설명문이다. 월별 집계. 파일과 콘솔에 의존하지 않는다. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
from collections import Counter
~~~

> **2행 풀이**　`Counter` 이름을 준비한다. Counter는 키별 누계를 기록한다. [자세한 용도](#lib-collections)

~~~python
from dataclasses import dataclass
~~~

> **3행 풀이**　`dataclass` 이름을 준비한다. dataclass는 필드 선언으로 생성자와 비교 동작을 만든다. [자세한 용도](#lib-dataclasses)

~~~python
from typing import Iterable
~~~

> **4행 풀이**　`Iterable` 이름을 준비한다. 타입을 문서화한다. [자세한 용도](#lib-typing)

~~~python
from ..models import Transaction
~~~

> **6행 풀이**　`Transaction` · 거래 한 건을 담고 검사하는 클래스

~~~python
from ..validation import month, positive
~~~

> **7행 풀이**　`month` · 연월 검사 / `positive` · 양의 정수 검사와 변환

~~~python
@dataclass(frozen=True)
~~~

> **10행 풀이**　계산 결과를 하나로 묶고 만든 뒤 필드가 바뀌지 않도록 한다.

<a id="f18l11"></a>

### `MonthlyReport` · 11–29행

~~~python
class MonthlyReport:
~~~

> **11행 풀이**　월별 요약 한 건의 데이터 구조와 계산식을 정의한다.

~~~python
    period: str
~~~

> **12행 풀이**　요약 대상인 연월이다.

~~~python
    income: int
~~~

> **13행 풀이**　해당 월 전체 수입 합계다.

~~~python
    spent: int
~~~

> **14행 풀이**　순위 밖 항목까지 포함한 지출 합계다.

~~~python
    budget: int | None
~~~

> **15행 풀이**　월 한도이며 미설정일 때는 None이다.

~~~python
    top: int
~~~

> **16행 풀이**　사용자가 요청한 최대 순위 수다.

~~~python
    ranking: tuple[tuple[str, int], ...]
~~~

> **17행 풀이**　분류명과 지출 합계 쌍을 순위대로 담은 튜플이다.

~~~python
    @property
~~~

> **19행 풀이**　balance를 값처럼 읽으면 계산되도록 한다.

<a id="f18l20"></a>

### `balance` · 20–21행

~~~python
    def balance(self) -> int:
~~~

> **20행 풀이**　잔액을 정수로 돌려주는 속성이다.

~~~python
        return self.income - self.spent
~~~

> **21행 풀이**　전체 수입에서 지출을 뺀다. 지출이 더 크면 음수도 가능하다.

~~~python
    @property
~~~

> **23행 풀이**　usage도 속성처럼 읽게 한다.

<a id="f18l24"></a>

### `usage` · 24–25행

~~~python
    def usage(self) -> float | None:
~~~

> **24행 풀이**　비율은 소수로 계산하고 예산이 없으면 None을 돌려준다.

~~~python
        return self.spent / self.budget if self.budget is not None else None
~~~

> **25행 풀이**　예산이 있을 때만 지출을 한도로 나눈다. 30000÷100000은 0.3이다.

~~~python
    @property
~~~

> **27행 풀이**　excess를 읽을 때 즉시 계산하게 한다.

<a id="f18l28"></a>

### `excess` · 28–29행

~~~python
    def excess(self) -> int:
~~~

> **28행 풀이**　초과 금액을 원 단위 정수로 제공한다.

~~~python
        return max(0, self.spent - self.budget) if self.budget is not None else 0
~~~

> **29행 풀이**　지출에서 예산을 빼되 음수는 0으로 막는다. 예산이 없을 때도 0이다.

<a id="f18l32"></a>

### `summarize` · 32–47행

~~~python
def summarize(items: Iterable[Transaction], period: str, top: int, budget: int | None) -> MonthlyReport:
~~~

> **32행 풀이**　거래 흐름·대상 월·순위 개수·예산을 받아 집계 객체를 만든다.

~~~python
    month(period)
~~~

> **33행 풀이**　집계 전에 월이 실제 달인지 확인한다.

~~~python
    positive(top)
~~~

> **34행 풀이**　표시할 순위가 양수인지 검사한다.

~~~python
    if budget is not None:
~~~

> **35행 풀이**　미설정 값에 숫자 검사를 하지 않도록 분기한다.

~~~python
        positive(budget)
~~~

> **36행 풀이**　예산이 있으면 0보다 큰지 먼저 확인해 0으로 나누기를 막는다.

~~~python
    income = 0
~~~

> **37행 풀이**　수입 누계의 시작값이다.

~~~python
    expenses: Counter[str] = Counter()
~~~

> **38행 풀이**　카테고리 이름별 지출 합계를 쌓는다. 처음 등장한 이름의 기본 합계는 0이다.

~~~python
    for t in items:
~~~

> **39행 풀이**　다음 거래 한 건을 요청한다.

~~~python
        if not t.date.startswith(period):
~~~

> **40행 풀이**　날짜 앞부분이 요청 연월과 다른지 검사한다.

~~~python
            continue
~~~

> **41행 풀이**　다른 달이면 이번 거래를 건너뛰고 다음 거래를 요청한다.

~~~python
        if t.type == "income":
~~~

> **42행 풀이**　수입인 경우를 고른다.

~~~python
            income += t.amount
~~~

> **43행 풀이**　이전 수입에 이번 금액을 더한다.

~~~python
        else:
~~~

> **44행 풀이**　유형 검사를 거친 나머지 거래는 지출이다.

~~~python
            expenses[t.category] += t.amount
~~~

> **45행 풀이**　같은 분류의 지출 누계에 현재 거래 금액을 더한다.

~~~python
    return MonthlyReport(period, income, sum(expenses.values()), budget, top,
~~~

> **46행 풀이**　모든 분류 금액을 먼저 더해 총지출을 만들고 보고서에 담는다.

~~~python
                         tuple(expenses.most_common(top)))
~~~

> **47행 풀이**　큰 합계 순서로 top개만 뽑아 튜플로 고정한다. 위에서 구한 총지출에는 영향을 주지 않는다.

<a id="f17"></a>

## 반복 거래 · `budget_app/services/recurring.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""반복 규칙의 수명 주기와 월별 중복 방지."""
~~~

> **1행 풀이**　파일 설명문이다. 반복 규칙의 수명 주기와 월별 중복 방지. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
import calendar
~~~

> **2행 풀이**　`calendar` 이름을 준비한다. monthrange(연도, 월)은 첫날의 요일 번호와 해당 월 일수를 준다. [자세한 용도](#lib-calendar)

~~~python
from uuid import uuid4
~~~

> **3행 풀이**　`uuid4` 이름을 준비한다. uuid4는 임의의 식별자를 만든다. [자세한 용도](#lib-uuid)

~~~python
from ..models import Rule, Transaction
~~~

> **5행 풀이**　`Rule` · 반복 규칙 사전의 타입 정의 / `Transaction` · 거래 한 건을 담고 검사하는 클래스

~~~python
from ..storage import Store
~~~

> **6행 풀이**　`Store` · JSONL 파일 읽기와 쓰기

~~~python
from ..validation import month
~~~

> **7행 풀이**　`month` · 연월 검사

~~~python
from .transactions import Transactions, key
~~~

> **8행 풀이**　`Transactions` · 여러 거래를 검색하고 변경하는 서비스 / `key` · 날짜 정렬 기준을 꺼내는 함수

<a id="f17l11"></a>

### `Recurring` · 11–51행

~~~python
class Recurring:
~~~

> **11행 풀이**　월별로 반복할 거래의 규칙을 관리한다.

<a id="f17l12"></a>

### `__init__` · 12–14행

~~~python
    def __init__(self, store: Store, transactions: Transactions):
~~~

> **12행 풀이**　규칙을 보관할 저장소와 거래를 만들 서비스를 함께 받는다.

~~~python
        self.db = store
~~~

> **13행 풀이**　규칙 파일 읽기와 쓰기를 맡을 객체를 보관한다.

~~~python
        self.transactions = transactions
~~~

> **14행 풀이**　거래 생성·중복 확인에 사용할 서비스를 보관한다.

<a id="f17l16"></a>

### `rules` · 16–17행

~~~python
    def rules(self) -> list[Rule]:
~~~

> **16행 풀이**　현재 등록 규칙을 목록으로 돌려준다.

~~~python
        return list(self.db.rules())
~~~

> **17행 풀이**　저장소가 건네는 규칙을 끝까지 읽어 한 목록으로 만든다.

<a id="f17l19"></a>

### `remove` · 19–24행

~~~python
    def remove(self, uid: str) -> None:
~~~

> **19행 풀이**　규칙 ID로 다음 달부터의 자동 생성을 중지한다.

~~~python
        rules = self.rules()
~~~

> **20행 풀이**　삭제 전 전체 규칙을 읽는다.

~~~python
        remaining = [r for r in rules if r["id"] != uid]
~~~

> **21행 풀이**　대상 ID를 제외한 규칙만 새 목록에 남긴다.

~~~python
        if len(remaining) == len(rules):
~~~

> **22행 풀이**　길이가 같다면 하나도 제거되지 않은 것이다.

~~~python
            raise ValueError("없는 규칙입니다. repeat list를 확인하세요.")
~~~

> **23행 풀이**　규칙 목록에서 번호를 확인하도록 안내한다.

~~~python
        self.db.save_rules(remaining)
~~~

> **24행 풀이**　남은 규칙만 저장한다. 이미 만든 거래 파일은 건드리지 않는다.

<a id="f17l26"></a>

### `register` · 26–33행

~~~python
    def register(self, number: int, fields: dict[str, str]) -> str:
~~~

> **26행 풀이**　반복 날짜와 입력값을 받아 새 규칙 ID를 돌려준다.

~~~python
        if not 1 <= number <= 31:
~~~

> **27행 풀이**　1일부터 31일까지로 제한한다.

~~~python
            raise ValueError("반복일은 1~31입니다.")
~~~

> **28행 풀이**　범위 바깥이면 안내하고 등록을 멈춘다.

~~~python
        t = Transaction.create(dict(fields, date="2000-01-01"), self.transactions.categories.names)
~~~

> **29행 풀이**　검사용 날짜를 임시로 넣어 일반 거래와 같은 입력 검사를 거친다. 그 날짜의 거래는 저장하지 않는다.

~~~python
        rule = Rule(id="R-" + uuid4().hex, day=number, type=t.type, category=t.category,
~~~

> **30행 풀이**　규칙을 구별할 임의 ID에 R-을 붙이고 요청한 반복일과 검증된 유형·분류를 담는다.

~~~python
                    amount=str(t.amount), memo=t.memo, tags=",".join(t.tags))
~~~

> **31행 풀이**　금액과 태그를 규칙 저장용 문자열로 바꾸고 메모를 복사한다.

~~~python
        self.db.save_rules([*self.rules(), rule])
~~~

> **32행 풀이**　기존 규칙을 별표로 펼친 뒤 새 규칙을 맨 뒤에 넣어 저장한다.

~~~python
        return rule["id"]
~~~

> **33행 풀이**　사용자가 삭제 등에 쓸 규칙번호를 돌려준다.

<a id="f17l35"></a>

### `generate` · 35–51행

~~~python
    def generate(self, period: str) -> int:
~~~

> **35행 풀이**　원하는 월에 빠진 반복 거래를 만들고 새 건수를 돌려준다.

~~~python
        last = calendar.monthrange(*map(int, month(period).split("-")))[1]
~~~

> **36행 풀이**　연월을 숫자 둘로 나누고 monthrange 결과의 두 번째 값인 마지막 날을 얻는다.

~~~python
        pending = {r["id"] + "/" + period: r for r in self.rules()}
~~~

> **37행 풀이**　규칙번호/연월을 키로 삼아 이번에 만들 후보를 정리한다.

~~~python
        for token in self.transactions.generated(set(pending)):
~~~

> **38행 풀이**　이미 거래에 사용된 후보 키만 찾아 차례대로 받는다.

~~~python
            del pending[token]
~~~

> **39행 풀이**　이미 만든 항목을 후보에서 빼 같은 달 중복 생성을 막는다.

~~~python
        names = self.transactions.categories.names
~~~

> **40행 풀이**　생성할 거래에 허용되는 분류명을 한 번 읽는다.

~~~python
        batch = []
~~~

> **41행 풀이**　이번에 만들 거래를 임시 목록에 모은다.

~~~python
        for token, rule in pending.items():
~~~

> **42행 풀이**　아직 생성하지 않은 키와 해당 규칙을 한 쌍씩 받는다.

~~~python
            when = f"{period}-{min(last, rule['day']):02d}"
~~~

> **43행 풀이**　요청 일과 말일 중 이른 날을 고른다. 2월 31일은 28일 또는 29일이 된다.

~~~python
            fields = {
~~~

> **44행 풀이**　일반 거래 생성기에 넘길 입력 사전을 시작한다.

~~~python
                "date": when, "type": rule["type"], "category": rule["category"],
~~~

> **45행 풀이**　실제 날짜와 규칙의 유형·분류를 연결한다.

~~~python
                "amount": rule["amount"], "memo": rule["memo"], "tags": rule["tags"],
~~~

> **46행 풀이**　금액·메모·태그를 규칙에서 가져온다.

~~~python
            }
~~~

> **47행 풀이**　사전을 닫는다. 이제 일반 add와 같은 키 구성이 되었다.

~~~python
            batch.append(Transaction.create(fields, names, token))
~~~

> **48행 풀이**　중복 확인용 token을 포함해 거래를 검증한 뒤 임시 목록에 담는다.

~~~python
        if batch:
~~~

> **49행 풀이**　생성할 거래가 있을 때만 파일을 다시 쓴다.

~~~python
            self.transactions.insert_sorted(sorted(batch, key=key, reverse=True), len(batch))
~~~

> **50행 풀이**　날짜 내림차순으로 정렬한 뒤 전체 개수만큼 거래번호를 받아 한 번에 저장한다.

~~~python
        return len(batch)
~~~

> **51행 풀이**　이미 만들어진 거래를 제외하고 새로 만든 개수만 반환한다.

<a id="f20"></a>

## 파일 저장과 잠금 · `budget_app/storage.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
import json
~~~

> **1행 풀이**　`json` 이름을 준비한다. loads는 JSON 문자열 하나를 파이썬 값으로 바꾸고 dumps는 반대 방향으로 바꾼다. [자세한 용도](#lib-json)

~~~python
import os
~~~

> **2행 풀이**　`os` 이름을 준비한다. 운영체제 기능에 연결한다. [자세한 용도](#lib-os)

~~~python
from contextlib import contextmanager
~~~

> **3행 풀이**　`contextmanager` 이름을 준비한다. contextmanager는 yield 앞을 준비, 뒤를 정리 단계로 쓸 수 있게 한다. [자세한 용도](#lib-contextlib)

~~~python
from pathlib import Path
~~~

> **4행 풀이**　`Path` 이름을 준비한다. Path로 파일 위치를 다룬다. [자세한 용도](#lib-pathlib)

~~~python
from tempfile import NamedTemporaryFile
~~~

> **5행 풀이**　`NamedTemporaryFile` 이름을 준비한다. NamedTemporaryFile은 다른 파일과 이름이 겹치지 않는 작업 파일을 만든다. [자세한 용도](#lib-tempfile)

~~~python
from typing import Iterable, Iterator, TextIO
~~~

> **6행 풀이**　`Iterable, Iterator, TextIO` 이름을 준비한다. 타입을 문서화한다. [자세한 용도](#lib-typing)

~~~python
from dataclasses import asdict
~~~

> **7행 풀이**　`asdict` 이름을 준비한다. dataclass는 필드 선언으로 생성자와 비교 동작을 만든다. [자세한 용도](#lib-dataclasses)

~~~python
from .models import Rule, Transaction
~~~

> **9행 풀이**　`Rule` · 반복 규칙 사전의 타입 정의 / `Transaction` · 거래 한 건을 담고 검사하는 클래스

~~~python
from .validation import month, positive
~~~

> **10행 풀이**　`month` · 연월 검사 / `positive` · 양의 정수 검사와 변환

~~~python
FILES = ("transactions", "categories", "budgets", "recurring", "sequence")
~~~

> **12행 풀이**　초기 생성과 백업이 같은 다섯 파일 목록을 공유한다. 확장자는 path에서 붙인다.

~~~python
DEFAULTS = "food transport rent etc allowance salary education shopping hobby".split()
~~~

> **13행 풀이**　공백으로 나눠 첫 실행 때 제공할 아홉 분류 이름을 만든다.

~~~python
@contextmanager
~~~

> **16행 풀이**　제너레이터를 with 문으로 쓸 수 있도록 변환한다.

<a id="f20l17"></a>

### `atomic` · 17–27행

~~~python
def atomic(path: Path) -> Iterator[TextIO]:
~~~

> **17행 풀이**　완성할 파일의 경로를 받아 임시 쓰기 통로를 한 번 제공한다.

~~~python
    temp = NamedTemporaryFile("w", encoding="utf-8", newline="", delete=False,
~~~

> **18행 풀이**　UTF-8 텍스트 임시 파일을 연다. 줄바꿈은 호출자가 정하며 닫은 뒤에도 파일을 남긴다.

~~~python
                              dir=path.parent, suffix=".tmp")
~~~

> **19행 풀이**　대상과 같은 폴더에 .tmp를 만들어 같은 파일 시스템 안에서 교체할 수 있게 한다.

~~~python
    try:
~~~

> **20행 풀이**　실패하더라도 임시 파일을 정리할 범위를 연다.

~~~python
        with temp:
~~~

> **21행 풀이**　블록을 나가면 파일이 닫히도록 한다.

~~~python
            yield temp
~~~

> **22행 풀이**　호출자의 with 블록에 temp를 넘긴다. 쓰기가 정상 종료돼야 다음 줄을 실행한다.

~~~python
            temp.flush()
~~~

> **23행 풀이**　파이썬이 모아 둔 기록을 운영체제에 보낸다.

~~~python
            os.fsync(temp.fileno())
~~~

> **24행 풀이**　파일 번호로 운영체제에 디스크 동기화를 요청한다.

~~~python
        os.replace(temp.name, path)
~~~

> **25행 풀이**　임시 파일을 닫은 뒤 원래 이름으로 한 번에 교체한다. 이 시점 전에는 옛 파일이 그대로 있다.

~~~python
    finally:
~~~

> **26행 풀이**　정상 완료와 예외 모두 이 정리 절차를 거친다.

~~~python
        Path(temp.name).unlink(missing_ok=True)
~~~

> **27행 풀이**　임시 파일이 남았을 때만 지운다. 이미 이동된 경우 오류를 내지 않는다.

~~~python
@contextmanager
~~~

> **30행 풀이**　함수 앞뒤를 폴더 사용 시작과 종료로 연결하는 장식이다.

<a id="f20l31"></a>

### `exclusive` · 31–44행

~~~python
def exclusive(root: Path) -> Iterator[None]:
~~~

> **31행 풀이**　동시에 두 실행이 같은 파일을 바꾸지 않도록 한 번에 하나만 진입하게 한다.

~~~python
    root.mkdir(parents=True, exist_ok=True)
~~~

> **32행 풀이**　필요한 상위 폴더까지 만들고 기존 폴더면 유지한다.

~~~python
    with (root / ".lock").open("a+b") as lock:
~~~

> **33행 풀이**　잠금 표시 파일을 지우지 않고 바이너리 읽기·추가 모드로 열어 사용한다.

~~~python
        lock.seek(0)
~~~

> **34행 풀이**　모든 실행이 같은 첫 바이트를 대상으로 삼게 커서를 맨 앞으로 보낸다.

~~~python
        try:
~~~

> **35행 풀이**　잠금 확보 오류를 따로 처리한다.

~~~python
            if os.name == "nt":
~~~

> **36행 풀이**　Windows에서 실행 중인지 확인한다.

~~~python
                import msvcrt
~~~

> **37행 풀이**　`msvcrt` 이름을 준비한다. Windows에서 locking으로 파일 일부를 잠근다. [자세한 용도](#lib-msvcrt)

~~~python
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
~~~

> **38행 풀이**　현재 파일 위치의 한 바이트를 기다리지 않고 잠근다. 이미 잠겼으면 실패한다.

~~~python
            else:
~~~

> **39행 풀이**　Windows 외 환경에 맞는 방법으로 진행한다.

~~~python
                import fcntl
~~~

> **40행 풀이**　`fcntl` 이름을 준비한다. Windows 이외의 지원되는 유닉스 계열에서 flock을 사용한다. [자세한 용도](#lib-fcntl)

~~~python
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
~~~

> **41행 풀이**　배타 잠금과 기다리지 않는 옵션을 비트 OR로 합쳐 파일을 잠근다.

~~~python
        except OSError:
~~~

> **42행 풀이**　잠금 단계에서 난 운영체제 오류를 받는다.

~~~python
            raise ValueError("저장 폴더가 사용 중입니다. 다른 실행을 마친 후 다시 시도하세요.")
~~~

> **43행 풀이**　동시 실행을 끝낸 뒤 재시도하도록 알린다. 권한 등 다른 잠금 오류도 같은 안내를 받을 수 있다.

~~~python
        yield
~~~

> **44행 풀이**　잠근 동안 호출자 코드를 실행하고 끝나면 바깥 with가 파일을 닫아 잠금이 풀린다.

<a id="f20l47"></a>

### `Store` · 47–117행

~~~python
class Store:
~~~

> **47행 풀이**　JSONL 파일과 파이썬 객체 사이의 변환 및 저장 책임을 모은다.

<a id="f20l48"></a>

### `__init__` · 48–54행

~~~python
    def __init__(self, root: Path):
~~~

> **48행 풀이**　저장 폴더를 받아 준비 작업을 실행한다.

~~~python
        self.root = root
~~~

> **49행 풀이**　다른 메서드들이 사용할 기준 경로를 기억한다.

~~~python
        for name in FILES:
~~~

> **50행 풀이**　관리하는 다섯 파일의 이름을 순회한다.

~~~python
            if not self.path(name).exists():
~~~

> **51행 풀이**　해당 파일이 아직 없는지 확인한다.

~~~python
                self.write(name, ())
~~~

> **52행 풀이**　빈 튜플을 넘겨 내용이 없는 파일을 안전하게 만든다.

~~~python
        if not any(self.rows("categories")):
~~~

> **53행 풀이**　카테고리에서 참인 행을 하나라도 읽을 수 있는지 확인한다. 빈 파일이면 기본 명단이 필요하다.

~~~python
            self.write("categories", ({"name": x} for x in DEFAULTS))
~~~

> **54행 풀이**　기본 이름마다 name 키가 붙은 한 행을 만들어 저장한다.

<a id="f20l56"></a>

### `path` · 56–57행

~~~python
    def path(self, name: str) -> Path:
~~~

> **56행 풀이**　논리 이름을 실제 파일 위치로 바꾸는 메서드다.

~~~python
        return self.root / (name + ".jsonl")
~~~

> **57행 풀이**　예를 들어 transactions를 data/transactions.jsonl로 만든다. 경로 조립만 한다.

<a id="f20l59"></a>

### `rows` · 59–70행

~~~python
    def rows(self, name: str) -> Iterator[dict]:
~~~

> **59행 풀이**　일반 JSONL 한 줄을 사전 한 개로 변환하는 제너레이터다.

~~~python
        with self.path(name).open(encoding="utf-8") as stream:
~~~

> **60행 풀이**　해당 경로를 UTF-8 읽기 모드로 열고 끝날 때 닫는다.

~~~python
            for n, line in enumerate(stream, 1):
~~~

> **61행 풀이**　첫 줄을 1번으로 세며 줄 번호와 문자열을 차례로 받는다.

~~~python
                if name == "categories" and not line.strip():
~~~

> **62행 풀이**　분류 파일에서만 공백 줄을 허용한다.

~~~python
                    continue
~~~

> **63행 풀이**　그 빈 줄은 해석하지 않고 다음 줄로 이동한다.

~~~python
                try:
~~~

> **64행 풀이**　문법 오류와 잘못된 자료형을 잡을 구간이다.

~~~python
                    row = json.loads(line)
~~~

> **65행 풀이**　JSON 문자열을 파이썬 자료형으로 해석한다.

~~~python
                    if not isinstance(row, dict):
~~~

> **66행 풀이**　객체 한 건에 해당하는 사전인지 확인한다.

~~~python
                        raise ValueError
~~~

> **67행 풀이**　배열이나 숫자만 있으면 아래의 손상 처리로 보낸다.

~~~python
                    yield row
~~~

> **68행 풀이**　검사한 사전 하나를 전달한다. 요청이 올 때까지 나머지는 읽지 않는다.

~~~python
                except ValueError:
~~~

> **69행 풀이**　문법 또는 구조가 맞지 않을 때의 처리다.

~~~python
                    raise ValueError(f"{name}.jsonl {n}행 손상. 백업을 확인하세요.")
~~~

> **70행 풀이**　파일명과 물리적인 줄 번호를 알려 주어 손상 부분을 찾게 한다.

<a id="f20l72"></a>

### `write` · 72–75행

~~~python
    def write(self, name: str, rows: Iterable[dict]) -> None:
~~~

> **72행 풀이**　여러 사전을 JSONL로 쓰는 공통 저장 메서드다.

~~~python
        with atomic(self.path(name)) as stream:
~~~

> **73행 풀이**　목표 경로용 임시 쓰기 통로를 얻는다. 이 블록 종료 시 atomic이 교체한다.

~~~python
            for row in rows:
~~~

> **74행 풀이**　전달된 반복자에서 현재 행만 꺼낸다.

~~~python
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
~~~

> **75행 풀이**　사전을 JSON 문자열로 바꾸고 실제 한글을 유지하며 맨 끝에 줄바꿈을 붙인다.

<a id="f20l77"></a>

### `reserve_ids` · 77–88행

~~~python
    def reserve_ids(self, count: int) -> int:
~~~

> **77행 풀이**　필요한 개수만큼 번호를 예약하고 마지막 번호를 반환한다.

~~~python
        """폴더 잠금 안에서 번호 범위를 먼저 확보하고 마지막 번호를 반환한다."""
~~~

> **78행 풀이**　바로 위 메서드가 전제로 하는 조건을 기록한다. 폴더 잠금 안에서 번호 범위를 먼저 확보하고 마지막 번호를 반환한다. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
        last = 0
~~~

> **79행 풀이**　번호 파일과 기존 거래가 모두 비었을 때를 위해 최대 번호를 0으로 시작한다.

~~~python
        for row in self.rows("sequence"):
~~~

> **80행 풀이**　마지막 예약 번호가 들어 있는 파일을 읽는다.

~~~python
            last = max(last, positive(row["last"]))
~~~

> **81행 풀이**　저장된 번호를 양수로 검사하고 지금까지 가장 큰 값을 보관한다.

~~~python
        for item in self.transactions():
~~~

> **82행 풀이**　기존 거래도 한 줄씩 읽어 번호 파일이 뒤처져 있는지 확인한다.

~~~python
            suffix = item.id.removeprefix("TX-")
~~~

> **83행 풀이**　거래번호 앞의 TX-를 떼어 숫자 부분만 비교할 준비를 한다.

~~~python
            if item.id.startswith("TX-") and suffix.isdecimal() and len(suffix) != 32:
~~~

> **84행 풀이**　정상 접두사와 숫자 여부를 검사한다. 예전 긴 식별자와 혼동하지 않도록 32자리도 제외한다.

~~~python
                last = max(last, int(suffix))
~~~

> **85행 풀이**　기존 거래번호가 예약 기록보다 크면 그 번호로 기준을 올린다.

~~~python
        last += positive(count)
~~~

> **86행 풀이**　추가할 양수 건수만큼 마지막 번호를 앞으로 이동한다.

~~~python
        self.write("sequence", [{"last": last}])
~~~

> **87행 풀이**　새 마지막 번호 한 줄을 거래 파일보다 먼저 저장해 중복 발급을 피한다.

~~~python
        return last
~~~

> **88행 풀이**　호출자가 번호 범위를 만들 수 있도록 최댓값을 돌려준다.

<a id="f20l90"></a>

### `category_names` · 90–91행

~~~python
    def category_names(self) -> set[str]:
~~~

> **90행 풀이**　현재 분류명을 중복 없는 집합으로 돌려준다.

~~~python
        return {r["name"] for r in self.rows("categories")}
~~~

> **91행 풀이**　분류 파일에서 각 name 값만 꺼내 집합을 만든다.

<a id="f20l93"></a>

### `save_categories` · 93–94행

~~~python
    def save_categories(self, names: set[str]) -> None:
~~~

> **93행 풀이**　변경한 이름 집합을 저장한다.

~~~python
        self.write("categories", ({"name": x} for x in sorted(names)))
~~~

> **94행 풀이**　글자순으로 정리해 이름별 사전 하나를 쓰므로 파일의 순서가 일정하다.

<a id="f20l96"></a>

### `budgets` · 96–97행

~~~python
    def budgets(self) -> dict[str, int]:
~~~

> **96행 풀이**　월을 키로, 예산 금액을 값으로 쓰는 사전을 돌려준다.

~~~python
        return {month(r["month"]): positive(r["amount"]) for r in self.rows("budgets")}
~~~

> **97행 풀이**　각 행의 월과 금액을 검증해 사전에 담는다. 같은 달이 여러 번 나오면 뒤의 값이 남는다.

<a id="f20l99"></a>

### `save_budgets` · 99–100행

~~~python
    def save_budgets(self, values: dict[str, int]) -> None:
~~~

> **99행 풀이**　월별 사전을 파일에 기록하는 메서드다.

~~~python
        self.write("budgets", ({"month": k, "amount": v} for k, v in values.items()))
~~~

> **100행 풀이**　각 월 k와 금액 v를 두 필드로 바꿔 한 행씩 쓴다.

<a id="f20l102"></a>

### `rules` · 102–104행

~~~python
    def rules(self) -> Iterator[Rule]:
~~~

> **102행 풀이**　반복 규칙을 한 건씩 읽는 통로다.

~~~python
        for row in self.rows("recurring"):
~~~

> **103행 풀이**　recurring 파일에서 사전을 하나씩 받는다.

~~~python
            yield Rule(**row)
~~~

> **104행 풀이**　사전 키를 이름 인자로 풀어 Rule 모양으로 넘긴다. TypedDict가 실행 시 모든 키를 검사하지는 않는다.

<a id="f20l106"></a>

### `save_rules` · 106–107행

~~~python
    def save_rules(self, rules: Iterable[Rule]) -> None:
~~~

> **106행 풀이**　규칙 여러 건을 보관하는 메서드다.

~~~python
        self.write("recurring", (dict(rule) for rule in rules))
~~~

> **107행 풀이**　규칙을 일반 사전으로 바꿔 공통 쓰기 절차에 보낸다.

<a id="f20l109"></a>

### `transactions` · 109–114행

~~~python
    def transactions(self) -> Iterator[Transaction]:
~~~

> **109행 풀이**　거래 파일을 읽어 검증된 객체를 하나씩 공급한다.

~~~python
        for n, row in enumerate(self.rows("transactions"), 1):
~~~

> **110행 풀이**　일반 읽기 함수로 받은 각 사전에 1부터 번호를 붙인다.

~~~python
            try:
~~~

> **111행 풀이**　거래 객체로 변환할 때의 오류를 찾는다.

~~~python
                yield Transaction(**row)
~~~

> **112행 풀이**　사전 키를 생성자 인자로 펼쳐 초기화 검사를 거친 뒤 거래 한 건을 넘긴다.

~~~python
            except (ValueError, TypeError, AttributeError) as exc:
~~~

> **113행 풀이**　값·자료형·속성 관련 오류를 한곳에서 받는다.

~~~python
                raise ValueError(f"거래 파일 {n}행을 확인하세요. {exc}")
~~~

> **114행 풀이**　몇 번째 거래에서 왜 실패했는지 덧붙여 호출자에게 보낸다.

<a id="f20l116"></a>

### `save` · 116–117행

~~~python
    def save(self, items: Iterable[Transaction]) -> None:
~~~

> **116행 풀이**　거래 객체 흐름을 새 파일에 저장하는 메서드다.

~~~python
        self.write("transactions", (asdict(t) for t in items))
~~~

> **117행 풀이**　asdict로 객체 한 건씩을 사전으로 바꾼 후 write에 전달한다. 리스트 전체를 만들지 않는다.

<a id="f11"></a>

## CSV 교환 · `budget_app/csv_io.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""CSV 열 규격, 읽기 검증과 내보내기."""
~~~

> **1행 풀이**　파일 설명문이다. CSV 열 규격, 읽기 검증과 내보내기. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
import csv
~~~

> **2행 풀이**　`csv` 이름을 준비한다. DictReader는 헤더 이름과 셀을 연결한다. [자세한 용도](#lib-csv)

~~~python
from pathlib import Path
~~~

> **3행 풀이**　`Path` 이름을 준비한다. Path로 파일 위치를 다룬다. [자세한 용도](#lib-pathlib)

~~~python
from typing import Iterator
~~~

> **4행 풀이**　`Iterator` 이름을 준비한다. 타입을 문서화한다. [자세한 용도](#lib-typing)

~~~python
from .bulk import import_sorted
~~~

> **6행 풀이**　`import_sorted` · 대량 CSV 묶음 정렬과 저장

~~~python
from .models import TRANSACTION_FIELDS as COLUMNS, Transaction
~~~

> **7행 풀이**　`TRANSACTION_FIELDS as COLUMNS` · 수정 가능 필드와 CSV 열 순서에 COLUMNS라는 별칭을 붙인다 / `Transaction` · 거래 한 건을 담고 검사하는 클래스

~~~python
from .services.transactions import Transactions
~~~

> **8행 풀이**　`Transactions` · 여러 거래를 검색하고 변경하는 서비스

~~~python
from .storage import atomic
~~~

> **9행 풀이**　`atomic` · 임시 파일 쓰기와 교체

<a id="f11l12"></a>

### `CsvExchange` · 12–46행

~~~python
class CsvExchange:
~~~

> **12행 풀이**　가계부의 거래와 외부 CSV를 주고받는 객체다.

<a id="f11l13"></a>

### `__init__` · 13–15행

~~~python
    def __init__(self, transactions: Transactions, root: Path):
~~~

> **13행 풀이**　거래 서비스와 임시 작업의 기준 경로를 받는다.

~~~python
        self.transactions = transactions
~~~

> **14행 풀이**　검색과 일괄 추가에 사용할 서비스를 보관한다.

~~~python
        self.root = root
~~~

> **15행 풀이**　대량 정렬을 어느 폴더 아래에서 할지 보관한다.

<a id="f11l17"></a>

### `load` · 17–18행

~~~python
    def load(self, path: Path) -> int:
~~~

> **17행 풀이**　CSV 경로를 받아 성공한 행 수를 돌려주는 진입점이다.

~~~python
        return import_sorted(self.csv_items(path), self.transactions, self.root)
~~~

> **18행 풀이**　csv_items 반복자를 넘긴다. import_sorted가 행을 요구할 때 읽기와 검증이 진행된다.

<a id="f11l20"></a>

### `export` · 20–32행

~~~python
    def export(self, path: Path, period: str, start: str, end: str) -> int:
~~~

> **20행 풀이**　대상 경로와 월, 시작일, 종료일을 받아 내보낸 행 수를 돌려준다.

~~~python
        if not (period or (start and end)) or bool(start) != bool(end):
~~~

> **21행 풀이**　월도 완전한 기간도 없거나 기간 한쪽만 지정했는지 검사한다.

~~~python
            raise ValueError("--month 또는 --from과 --to를 함께 지정하세요.")
~~~

> **22행 풀이**　필요한 기간 옵션을 알려 주며 파일을 쓰기 전에 중단한다.

~~~python
        if path.suffix.lower() != ".csv" or path.exists() or path.is_symlink():
~~~

> **23행 풀이**　확장자가 csv가 아니거나 이미 존재하거나 심볼릭 링크인 경로를 거절한다.

~~~python
            raise ValueError("새 .csv 파일명을 지정하세요. 기존 파일은 보호됩니다.")
~~~

> **24행 풀이**　사용자에게 다른 파일명을 요구해 기존 파일을 보호한다.

~~~python
        count = 0
~~~

> **25행 풀이**　헤더를 제외한 행 수를 0으로 시작한다.

~~~python
        with atomic(path) as stream:
~~~

> **26행 풀이**　임시 경로에 쓰고 성공하면 대상 경로로 교체한다.

~~~python
            writer = csv.writer(stream)
~~~

> **27행 풀이**　쉼표와 따옴표를 CSV 규칙대로 처리하는 기록기를 연결한다.

~~~python
            writer.writerow(COLUMNS)
~~~

> **28행 풀이**　열 이름 여섯 개를 첫 행에 쓴다.

~~~python
            for t in self.transactions.search(start, end, period=period):
~~~

> **29행 풀이**　월과 기간에 동시에 맞는 거래를 하나씩 꺼낸다.

~~~python
                writer.writerow([t.date, t.type, t.category, t.amount, t.memo, ",".join(t.tags)])
~~~

> **30행 풀이**　열 순서대로 값을 쓰고 태그 목록은 쉼표로 묶는다. writer가 필요한 따옴표를 붙인다.

~~~python
                count += 1
~~~

> **31행 풀이**　기록한 데이터 행 수를 올린다.

~~~python
        return count
~~~

> **32행 풀이**　교체가 성공한 뒤 숫자를 돌려준다. 빈 결과면 헤더만 쓰고 0이다.

<a id="f11l34"></a>

### `csv_items` · 34–46행

~~~python
    def csv_items(self, path: Path) -> Iterator[Transaction]:
~~~

> **34행 풀이**　한 행씩 Transaction을 제공하는 제너레이터다.

~~~python
        categories = self.transactions.categories.names
~~~

> **35행 풀이**　분류 목록을 한 번만 읽어 모든 행의 검사에 재사용한다.

~~~python
        with path.open(encoding="utf-8-sig", newline="") as stream:
~~~

> **36행 풀이**　UTF-8 파일의 선택적인 BOM을 처리하며 줄바꿈 해석은 CSV 모듈에 맡긴다.

~~~python
            reader = csv.DictReader(stream, strict=True)
~~~

> **37행 풀이**　헤더를 키로 사용해 행을 사전으로 읽고 잘못된 인용 문법을 엄격하게 검사한다.

~~~python
            if reader.fieldnames not in [list(COLUMNS[:n]) for n in (4, 5, 6)] + [list(COLUMNS[:4]) + ["tags"]]:
~~~

> **38행 풀이**　앞 네 열을 고정하고 memo만, tags만, 둘 다 또는 둘 다 생략한 순서를 허용한다.

~~~python
                raise ValueError("CSV 헤더를 확인하세요. " + ",".join(COLUMNS))
~~~

> **39행 풀이**　헤더가 다르면 올바른 열 이름과 순서를 안내한다.

~~~python
            for row in reader:
~~~

> **40행 풀이**　현재 데이터 행 하나를 row에 받는다.

~~~python
                try:
~~~

> **41행 풀이**　현재 행의 값 오류에 실제 줄 번호를 덧붙이기 위해 감싼다.

~~~python
                    if None in row or any(v is None for v in row.values()):
~~~

> **42행 풀이**　열이 넘치면 None 키, 부족하면 None 값이 생기는 DictReader의 특성을 이용한다.

~~~python
                        raise ValueError("열 수가 헤더와 다릅니다.")
~~~

> **43행 풀이**　열 수가 다르면 잘못 읽힌 값을 저장하지 않는다.

~~~python
                    yield Transaction.create(row, categories)
~~~

> **44행 풀이**　검사가 끝난 거래를 한 건 넘기고 다음 요청까지 여기서 멈춘다.

~~~python
                except ValueError as exc:
~~~

> **45행 풀이**　거래 생성 또는 열 검사 중 생긴 값 오류를 받는다.

~~~python
                    raise ValueError(f"CSV {reader.line_num}행: {exc}")
~~~

> **46행 풀이**　CSV의 현재 물리적 줄 번호와 원인을 합쳐 전체 가져오기를 중단한다.

<a id="f3"></a>

## 대량 자료 정렬 · `budget_app/bulk.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""한 번에 한 묶음씩 정렬하고 임시 JSONL을 병합한다."""
~~~

> **1행 풀이**　파일 설명문이다. 한 번에 한 묶음씩 정렬하고 임시 JSONL을 병합한다. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
from itertools import islice
~~~

> **2행 풀이**　`islice` 이름을 준비한다. islice는 원본에서 정해진 개수까지만 꺼내는 반복자다. [자세한 용도](#lib-itertools)

~~~python
from pathlib import Path
~~~

> **3행 풀이**　`Path` 이름을 준비한다. Path로 파일 위치를 다룬다. [자세한 용도](#lib-pathlib)

~~~python
from tempfile import TemporaryDirectory
~~~

> **4행 풀이**　`TemporaryDirectory` 이름을 준비한다. NamedTemporaryFile은 다른 파일과 이름이 겹치지 않는 작업 파일을 만든다. [자세한 용도](#lib-tempfile)

~~~python
from typing import Iterable, Iterator
~~~

> **5행 풀이**　`Iterable, Iterator` 이름을 준비한다. 타입을 문서화한다. [자세한 용도](#lib-typing)

~~~python
from .models import Transaction
~~~

> **7행 풀이**　`Transaction` · 거래 한 건을 담고 검사하는 클래스

~~~python
from .services.transactions import Transactions, key, merge
~~~

> **8행 풀이**　`Transactions` · 여러 거래를 검색하고 변경하는 서비스 / `key` · 날짜 정렬 기준을 꺼내는 함수 / `merge` · 정렬된 거래 흐름을 합치는 함수

~~~python
from .storage import Store
~~~

> **9행 풀이**　`Store` · JSONL 파일 읽기와 쓰기

<a id="f3l12"></a>

### `import_sorted` · 12–41행

~~~python
def import_sorted(source: Iterator[Transaction], target: Transactions, root_dir: Path,
~~~

> **12행 풀이**　CSV에서 한 건씩 받는 source, 결과를 저장할 target, 임시 폴더의 부모 root_dir를 받는다.

~~~python
                  batch_size: int = 1000) -> int:
~~~

> **13행 풀이**　윗줄의 함수 선언을 마친다. 한 묶음은 기본 1000건이며 결과는 입력된 총 행 수다.

~~~python
    if batch_size < 1:
~~~

> **14행 풀이**　묶음 크기가 0이면 읽기도 전에 끝나므로 검사한다.

~~~python
        raise ValueError("묶음 크기는 양수여야 합니다.")
~~~

> **15행 풀이**　잘못된 크기를 알리고 작업을 중단한다.

~~~python
    # 임시 JSONL 묶음을 이진 병합해 한 번에 여는 파일 수를 제한한다.
~~~

> **16행 풀이**　설계 메모다. 같은 크기 단계의 두 묶음을 만나면 합쳐서 한 단계 올린다.

~~~python
    with TemporaryDirectory(dir=root_dir) as folder:
~~~

> **17행 풀이**　원본 옆에 작업 폴더를 임시로 만들고 함수가 끝나면 정리한다.

~~~python
        runs: dict[int, Store] = {}
~~~

> **18행 풀이**　runs는 단계 번호와 정렬된 임시 저장소를 연결한다. 0단계는 한 묶음이다.

~~~python
        count = 0
~~~

> **19행 풀이**　지금까지 읽은 거래 건수를 0으로 시작한다.

~~~python
        while batch := list(islice(source, batch_size)):
~~~

> **20행 풀이**　islice가 최대 batch_size건만 꺼낸다. :=로 batch에 담는 즉시 검사하고 빈 목록이면 멈춘다.

~~~python
            count += len(batch)
~~~

> **21행 풀이**　마지막 묶음이 작더라도 실제 길이만 더한다.

~~~python
            level = 0
~~~

> **22행 풀이**　새 묶음은 가장 낮은 0단계에서 시작한다.

~~~python
            batch.reverse()
~~~

> **23행 풀이**　입력 순서를 뒤집어 같은 날짜에는 CSV 아래쪽 거래가 앞서게 한다.

~~~python
            items: Iterable[Transaction] = sorted(batch, key=key, reverse=True)
~~~

> **24행 풀이**　날짜 내림차순으로 정렬한다. 날짜가 같으면 바로 앞에서 만든 순서를 지킨다.

~~~python
            consumed = []
~~~

> **25행 풀이**　병합 후에 지워도 되는 옛 묶음을 표시할 빈 목록이다.

~~~python
            while level in runs:
~~~

> **26행 풀이**　같은 단계에 이전 묶음이 남아 있다면 둘을 합친다.

~~~python
                older = runs.pop(level)
~~~

> **27행 풀이**　그 단계에서 기존 저장소를 꺼내 중복 사용을 막는다.

~~~python
                consumed.append(older)
~~~

> **28행 풀이**　아직 읽을 데이터가 있어 즉시 지우지 않고 정리 대상에 넣는다.

~~~python
                items = merge(items, older.transactions())
~~~

> **29행 풀이**　새 묶음과 옛 묶음을 순서대로 꺼낼 반복자를 만든다. 실제 읽기는 save 때 진행된다.

~~~python
                level += 1
~~~

> **30행 풀이**　두 묶음을 합쳤으므로 다음 단계에서 충돌이 있는지 다시 살핀다.

~~~python
            root = Path(folder) / str(count)
~~~

> **31행 풀이**　누적 건수를 하위 폴더 이름으로 써 앞선 묶음과 구분한다.

~~~python
            root.mkdir()
~~~

> **32행 풀이**　정한 경로에 디렉터리를 만든다.

~~~python
            run = Store(root)
~~~

> **33행 풀이**　해당 디렉터리에 임시 Store를 준비한다.

~~~python
            run.save(items)
~~~

> **34행 풀이**　정렬된 반복자를 끝까지 읽어 임시 거래 파일에 쓴다.

~~~python
            for older in consumed:
~~~

> **35행 풀이**　새 임시 파일이 완성된 뒤 이전 묶음을 하나씩 찾는다.

~~~python
                older.path("transactions").unlink()
~~~

> **36행 풀이**　병합에 쓰인 거래 파일만 지워 작업 공간을 돌려받는다.

~~~python
            runs[level] = run
~~~

> **37행 풀이**　완성된 묶음을 최종 단계 번호에 보관하고 다음 입력으로 돌아간다.

~~~python
        if count:
~~~

> **38행 풀이**　거래가 한 건 이상 있을 때만 본 저장소를 변경한다.

~~~python
            sources = [runs[i].transactions() for i in sorted(runs)]
~~~

> **39행 풀이**　작은 단계부터 반복자를 모은다. 뒤에 도착한 묶음이 날짜 동률에서 앞선다.

~~~python
            target.insert_sorted(merge(*sources), count)
~~~

> **40행 풀이**　남은 묶음을 한 흐름으로 합치고 전체 건수에 맞춰 번호를 예약한 뒤 기존 거래와 합친다.

~~~python
        return count
~~~

> **41행 풀이**　가져온 개수를 호출자에게 돌려준다. 임시 폴더도 자동으로 정리된다.

<a id="f2"></a>

## 다섯 파일 백업 · `budget_app/backup.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""저장 파일의 복사와 ZIP 무결성 검증."""
~~~

> **1행 풀이**　파일 설명문이다. 저장 파일의 복사와 ZIP 무결성 검증. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
from datetime import datetime
~~~

> **2행 풀이**　`datetime` 이름을 준비한다. date.fromisoformat은 달력 날짜를 해석하고 isoformat은 표준 문자열로 되돌린다. [자세한 용도](#lib-datetime)

~~~python
import os
~~~

> **3행 풀이**　`os` 이름을 준비한다. 운영체제 기능에 연결한다. [자세한 용도](#lib-os)

~~~python
from pathlib import Path
~~~

> **4행 풀이**　`Path` 이름을 준비한다. Path로 파일 위치를 다룬다. [자세한 용도](#lib-pathlib)

~~~python
from tempfile import NamedTemporaryFile
~~~

> **5행 풀이**　`NamedTemporaryFile` 이름을 준비한다. NamedTemporaryFile은 다른 파일과 이름이 겹치지 않는 작업 파일을 만든다. [자세한 용도](#lib-tempfile)

~~~python
from zipfile import ZIP_DEFLATED, ZipFile
~~~

> **6행 풀이**　`ZIP_DEFLATED, ZipFile` 이름을 준비한다. ZipFile은 압축 파일을 작성하거나 읽는다. [자세한 용도](#lib-zipfile)

~~~python
from .storage import FILES, Store
~~~

> **8행 풀이**　`FILES` · 백업할 다섯 파일의 기준 이름 / `Store` · JSONL 파일 읽기와 쓰기

<a id="f2l11"></a>

### `backup` · 11–27행

~~~python
def backup(store: Store) -> Path:
~~~

> **11행 풀이**　저장소 store를 받아 검사가 끝난 백업 파일의 경로를 돌려주는 함수다.

~~~python
    folder = store.root / "backups"
~~~

> **12행 풀이**　저장 폴더 밑에 backups라는 하위 경로를 조립한다. 아직 파일은 없다.

~~~python
    folder.mkdir(exist_ok=True)
~~~

> **13행 풀이**　폴더를 실제로 만든다. 이미 있으면 그대로 사용한다.

~~~python
    path = folder / datetime.now().strftime("backup_%Y%m%d_%H%M%S_%f.zip")
~~~

> **14행 풀이**　현재 시각을 연월일·시분초·마이크로초 순으로 붙여 같은 날 만든 백업을 구별한다.

~~~python
    with NamedTemporaryFile(dir=folder, delete=False) as temp:
~~~

> **15행 풀이**　같은 폴더에 임시 파일을 확보한다. 닫은 뒤 ZIP으로 다시 열 수 있도록 자동 삭제를 끈다.

~~~python
        tmp = Path(temp.name)
~~~

> **16행 풀이**　임시 이름을 Path로 바꾼 뒤 블록을 나가 파일 손잡이를 닫는다.

~~~python
    try:
~~~

> **17행 풀이**　압축 또는 검사 중 예외가 나도 마지막 정리 단계로 가도록 한다.

~~~python
        with ZipFile(tmp, "w", ZIP_DEFLATED) as archive:
~~~

> **18행 풀이**　쓰기 모드 w로 임시 파일을 열고 DEFLATE 방식으로 압축한다.

~~~python
            for name in FILES:
~~~

> **19행 풀이**　FILES의 거래·분류·예산·반복 규칙·번호 순서로 돈다.

~~~python
                archive.write(store.path(name), store.path(name).name)
~~~

> **20행 풀이**　첫 인자는 원본 위치, 둘째는 ZIP 안의 파일명이다. PC의 전체 경로는 넣지 않는다.

~~~python
        with ZipFile(tmp) as archive:
~~~

> **21행 풀이**　완성된 임시 ZIP을 읽기 모드로 다시 연다.

~~~python
            if archive.testzip():
~~~

> **22행 풀이**　파일별 검사값과 헤더를 확인한다. 첫 손상 파일명이 나오면 참, 모두 정상일 때 None이다.

~~~python
                raise ValueError("백업 검증 실패")
~~~

> **23행 풀이**　손상된 백업을 완성본으로 게시하지 않고 호출자에 실패를 알린다.

~~~python
        os.replace(tmp, path)
~~~

> **24행 풀이**　검사가 끝난 임시 파일을 시간 이름의 최종 경로로 교체한다.

~~~python
    finally:
~~~

> **25행 풀이**　성공·실패에 관계없이 이 부분을 실행한다.

~~~python
        tmp.unlink(missing_ok=True)
~~~

> **26행 풀이**　실패 시 남은 임시 파일을 지운다. 성공으로 이미 옮겨졌으면 넘어간다.

~~~python
    return path
~~~

> **27행 풀이**　최종 Path를 commands로 보내 화면에 표시한다.

<a id="f22"></a>

## 테스트 패키지 · `tests/__init__.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""통합 테스트."""
~~~

> **1행 풀이**　파일 설명문이다. 통합 테스트. 설명문 자체는 별도 작업을 호출하지 않는다.

<a id="f23"></a>

## 사용자 명령 통합 검사 · `tests/test_app.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
import csv
~~~

> **1행 풀이**　`csv` 이름을 준비한다. DictReader는 헤더 이름과 셀을 연결한다. [자세한 용도](#lib-csv)

~~~python
import io
~~~

> **2행 풀이**　`io` 이름을 준비한다. StringIO는 문자열을 메모리 속 텍스트 파일처럼 다룬다. [자세한 용도](#lib-io)

~~~python
import re
~~~

> **3행 풀이**　`re` 이름을 준비한다. 정규식은 글자의 모양을 검사하는 규칙이다. [자세한 용도](#lib-re)

~~~python
import tempfile
~~~

> **4행 풀이**　`tempfile` 이름을 준비한다. NamedTemporaryFile은 다른 파일과 이름이 겹치지 않는 작업 파일을 만든다. [자세한 용도](#lib-tempfile)

~~~python
import unittest
~~~

> **5행 풀이**　`unittest` 이름을 준비한다. TestCase가 테스트와 비교 도구를 제공한다. [자세한 용도](#lib-unittest)

~~~python
from contextlib import redirect_stdout, redirect_stderr
~~~

> **6행 풀이**　`redirect_stdout, redirect_stderr` 이름을 준비한다. contextmanager는 yield 앞을 준비, 뒤를 정리 단계로 쓸 수 있게 한다. [자세한 용도](#lib-contextlib)

~~~python
from pathlib import Path
~~~

> **7행 풀이**　`Path` 이름을 준비한다. Path로 파일 위치를 다룬다. [자세한 용도](#lib-pathlib)

~~~python
from unittest.mock import patch
~~~

> **8행 풀이**　`patch` 이름을 준비한다. patch는 with 내부에서만 기존 함수나 입력을 대체한다. [자세한 용도](#lib-unittest-mock)

~~~python
from zipfile import ZipFile
~~~

> **9행 풀이**　`ZipFile` 이름을 준비한다. ZipFile은 압축 파일을 작성하거나 읽는다. [자세한 용도](#lib-zipfile)

~~~python
from budget_app.cli import main
~~~

> **10행 풀이**　`main` · 시작과 종료 코드 관리

~~~python
from budget_app.storage import Store, exclusive
~~~

> **11행 풀이**　`Store` · JSONL 파일 읽기와 쓰기 / `exclusive` · 같은 폴더 동시 사용 방지

~~~python
HEADER = "date,type,category,amount,memo,tags\n"
~~~

> **13행 풀이**　여러 CSV 테스트에서 재사용할 헤더다. 마지막 줄바꿈으로 첫 거래와 구별한다.

~~~python
FOOD = "2027-01-10 expense food 5000 점심 간식,분식"
~~~

> **14행 풀이**　날짜부터 태그까지 여섯 대답의 표준 예시다. 아래 call이 공백을 엔터로 바꾼다.

<a id="f23l17"></a>

### `TestLedger` · 17–187행

~~~python
class TestLedger(unittest.TestCase):
~~~

> **17행 풀이**　터미널 입력부터 파일과 출력까지 묶어서 검증하는 테스트 클래스다.

<a id="f23l18"></a>

### `setUp` · 18–23행

~~~python
    def setUp(self):
~~~

> **18행 풀이**　각 테스트가 시작될 때 자동으로 한 번씩 호출되는 준비 메서드다.

~~~python
        tmp = tempfile.TemporaryDirectory()
~~~

> **19행 풀이**　임시 폴더를 새로 만들어 실제 가계부에 영향이 없게 한다.

~~~python
        self.addCleanup(tmp.cleanup)
~~~

> **20행 풀이**　검사가 실패해도 폴더를 치우도록 정리 함수를 등록한다.

~~~python
        self.root = Path(tmp.name)
~~~

> **21행 풀이**　임시 폴더 이름을 Path 객체로 바꾼다.

~~~python
        self.data = self.root / "my data"
~~~

> **22행 풀이**　공백이 있는 하위 경로도 정상 처리되는지 함께 시험한다.

~~~python
        self.file = self.data / "transactions.jsonl"
~~~

> **23행 풀이**　거래 원본 바이트를 비교하기 위해 파일 위치를 기억한다.

<a id="f23l25"></a>

### `call` · 25–35행

~~~python
    def call(self, cmd, answers="", fail=False):
~~~

> **25행 풀이**　cmd는 실행할 명령, answers는 가짜 키보드 입력, fail은 오류를 기대하는지 나타낸다.

~~~python
        output = io.StringIO()
~~~

> **26행 풀이**　프로그램이 쓴 문자를 모을 메모리 안의 통로다.

~~~python
        with patch("sys.stdin", io.StringIO(answers.replace(" ", "\n") + "\n")), redirect_stdout(output), redirect_stderr(output):
~~~

> **27행 풀이**　표준 입력을 한 줄씩 읽을 모의 답변으로 바꾸고 표준 출력과 오류를 같은 통로에 담는다.

~~~python
            args = cmd.split() if isinstance(cmd, str) else cmd
~~~

> **28행 풀이**　문자열 명령은 단어 단위로 나누고 경로가 담긴 인자 목록은 그대로 둔다.

~~~python
            code = main(["--data-dir", str(self.data)] + args)
~~~

> **29행 풀이**　실제 main을 부르되 저장 위치만 테스트 폴더로 정한다. 결과는 종료 코드다.

~~~python
        text = output.getvalue()
~~~

> **30행 풀이**　수집한 출력 전체를 문자열로 꺼낸다.

~~~python
        self.assertEqual(code, int(fail), text)
~~~

> **31행 풀이**　False는 0, True는 1로 바꿔 기대 종료 코드와 비교한다. 다르면 전체 출력도 보여 준다.

~~~python
        self.assertNotIn("Traceback", text)
~~~

> **32행 풀이**　사용자에게 내부 오류 추적문이 노출되지 않았는지 확인한다.

~~~python
        if fail:
~~~

> **33행 풀이**　실패를 기대하는 사례에만 추가 조건을 검사한다.

~~~python
            self.assertIn("[힌트]", text)
~~~

> **34행 풀이**　오류 화면에 해결 힌트가 있어야 통과한다.

~~~python
        return text
~~~

> **35행 풀이**　다른 테스트가 상세 문구를 확인할 수 있게 결과를 반환한다.

<a id="f23l37"></a>

### `add` · 37–38행

~~~python
    def add(self, answers=FOOD):
~~~

> **37행 풀이**　반복되는 입력을 줄이기 위해 기본 거래를 추가하는 도우미를 정의한다.

~~~python
        return re.search(r"TX-\w+", self.call("add", answers))[0]
~~~

> **38행 풀이**　add 출력에서 TX- 뒤의 문자나 숫자를 찾아 전체 일치 문자열을 거래번호로 돌려준다.

<a id="f23l40"></a>

### `test_first_run` · 40–44행

~~~python
    def test_first_run(self):
~~~

> **40행 풀이**　처음 실행할 때 저장 폴더와 기본 자료가 준비되는지 시험한다.

~~~python
        self.assertIn("데이터 없음", self.call("list"))
~~~

> **41행 풀이**　첫 목록에 데이터 없음이 나와야 한다.

~~~python
        self.assertEqual(len(list(self.data.glob("*.jsonl"))), 5)
~~~

> **42행 풀이**　자동 생성된 JSONL이 다섯 개여야 한다.

~~~python
        self.assertIn("food", self.call("category list"))
~~~

> **43행 풀이**　기본 분류에 food가 있어야 한다.

~~~python
        self.assertIn("데이터 없음", self.call("summary -month 2027-02"))
~~~

> **44행 풀이**　거래가 없는 월에도 안내가 나와야 한다.

<a id="f23l46"></a>

### `test_sequence` · 46–59행

~~~python
    def test_sequence(self):
~~~

> **46행 풀이**　여러 종류의 등록이 거래번호를 어떻게 공유하는지 시험한다.

~~~python
        first = self.add()
~~~

> **47행 풀이**　첫 거래를 등록해 번호를 기억한다.

~~~python
        self.assertEqual(first, "TX-000001")
~~~

> **48행 풀이**　비어 있는 새 폴더의 첫 번호는 TX-000001이다.

~~~python
        self.call(f"delete --id {first}")
~~~

> **49행 풀이**　첫 거래를 삭제한다.

~~~python
        self.assertEqual(self.add(), "TX-000002")
~~~

> **50행 풀이**　삭제했던 1번을 재사용하지 않고 2번을 발급하는지 확인한다.

~~~python
        self.call("repeat add -day 1", "expense rent 500 월세 정기")
~~~

> **51행 풀이**　매월 1일의 월세 규칙을 등록한다.

~~~python
        self.call("repeat run -month 2027-01")
~~~

> **52행 풀이**　1월의 반복 거래를 생성한다.

~~~python
        self.assertIn("TX-000003", self.call("list"))
~~~

> **53행 풀이**　반복 거래도 이어서 3번을 받는지 확인한다.

~~~python
        path = self.root / "batch.csv"
~~~

> **54행 풀이**　일괄 등록할 임시 파일의 위치다.

~~~python
        path.write_text(HEADER + "2027-01-01,expense,food,10,x,y\n" * 2, encoding="utf8")
~~~

> **55행 풀이**　헤더 한 줄과 같은 거래 두 줄을 작성한다. 동일 거래도 별도 번호를 받아야 한다.

~~~python
        self.call(["import", "--from", str(path)])
~~~

> **56행 풀이**　CSV 경로를 분할하지 않고 가져오기에 넘긴다.

~~~python
        self.assertEqual(set(re.findall(r"TX-\w+", self.call("list"))),
~~~

> **57행 풀이**　목록 속 모든 거래번호를 찾아 집합으로 만든 뒤 기대 집합과 비교한다.

~~~python
                         {f"TX-{i:06d}" for i in range(2, 6)})
~~~

> **58행 풀이**　2부터 5까지 숫자를 여섯 자리로 채워 기대하는 네 ID를 만든다.

~~~python
        self.assertEqual(self.add(), "TX-000006")
~~~

> **59행 풀이**　이어서 직접 추가하면 다음 번호는 6번이다.

<a id="f23l61"></a>

### `test_crud` · 61–74행

~~~python
    def test_crud(self):
~~~

> **61행 풀이**　한 거래의 생성·조회·수정·삭제가 연결되는지 확인한다.

~~~python
        uid = self.add()
~~~

> **62행 풀이**　기본 점심 거래의 번호를 보관한다.

~~~python
        other = self.add("2027-01-11 income allowance 70000 용돈 월초")
~~~

> **63행 풀이**　하루 뒤 용돈 7만 원을 추가하고 다른 번호를 기억한다.

~~~python
        self.assertIn(other, self.call("list -limit 1"))
~~~

> **64행 풀이**　최근 한 건은 나중 날짜의 용돈이어야 한다.

~~~python
        self.call(f"update -id {uid} --date 2027-02-01 -amount 6000 -tags 새태그")
~~~

> **65행 풀이**　첫 거래의 날짜를 2월로 옮기며 금액과 태그도 변경한다.

~~~python
        text = self.call("list --limit 1")
~~~

> **66행 풀이**　변경 뒤 최신 한 건의 출력만 가져온다.

~~~python
        for expected in (uid, "6,000", "점심", "새태그"):
~~~

> **67행 풀이**　번호 유지, 금액 변경, 메모 보존, 태그 변경을 동시에 시험할 값을 순회한다.

~~~python
            self.assertIn(expected, text)
~~~

> **68행 풀이**　각 항목이 실제 출력에 있는지 확인한다.

~~~python
        self.assertNotIn(other, text)
~~~

> **69행 풀이**　이제 용돈은 최신 한 건에 없어야 한다.

~~~python
        self.call(f"delete --id {uid}")
~~~

> **70행 풀이**　수정했던 거래를 삭제한다.

~~~python
        self.assertNotIn(uid, self.call("list"))
~~~

> **71행 풀이**　삭제된 ID가 목록에 남지 않아야 한다.

~~~python
        self.assertIn(other, self.call("list"))
~~~

> **72행 풀이**　다른 거래는 보존되어야 한다.

~~~python
        self.call(f"delete --id {uid}", fail=True)
~~~

> **73행 풀이**　같은 ID를 다시 삭제하면 정상적인 오류 안내가 나와야 한다.

~~~python
        self.call(f"update --id {uid} -memo x", fail=True)
~~~

> **74행 풀이**　없는 거래를 수정할 때도 실패해야 한다.

<a id="f23l76"></a>

### `test_invalid` · 76–83행

~~~python
    def test_invalid(self):
~~~

> **76행 풀이**　유효하지 않은 입력이 저장되거나 무시되지 않는지 검사한다.

~~~python
        for value in ("2027-02-29", "2027-01-01 other", "2027-01-01 income xxx",
~~~

> **77행 풀이**　윤년이 아닌 2월 29일, 잘못된 유형, 미등록 분류를 준비한다.

~~~python
                      FOOD.replace("5000", "0"), FOOD.replace("5000", "-1"), FOOD.replace("5000", "1.5")):
~~~

> **78행 풀이**　금액만 0, 음수, 소수로 바꾼 경우를 추가한다.

~~~python
            self.call("add", value, True)
~~~

> **79행 풀이**　각 입력으로 등록을 시도하며 실패 코드와 안내를 기대한다.

~~~python
        self.assertEqual(self.file.stat().st_size, 0)
~~~

> **80행 풀이**　실패한 입력이 한 줄도 기록되지 않아 파일 크기가 0이어야 한다.

~~~python
        for cmd in ("list --limit 0", "summary -month 2027-13", "summary -month 2027-01 -top -1",
~~~

> **81행 풀이**　목록 제한 0, 잘못된 월, 음수 순위 옵션도 시험한다.

~~~python
                    "search -from 2027-03-10 --to 2027-03-01", "budget set --month 2027-01 --amount 0"):
~~~

> **82행 풀이**　시작일이 더 늦거나 예산이 0인 경우도 포함한다.

~~~python
            self.call(cmd, fail=True)
~~~

> **83행 풀이**　각 잘못된 명령이 실패해야 한다.

<a id="f23l85"></a>

### `test_search` · 85–92행

~~~python
    def test_search(self):
~~~

> **85행 풀이**　여러 조건을 동시에 적용한 검색을 시험한다.

~~~python
        uid = self.add()
~~~

> **86행 풀이**　모든 조건에 맞는 기준 거래를 저장한다.

~~~python
        self.add(FOOD.replace("01-10", "01-09"))
~~~

> **87행 풀이**　날짜만 다른 거래를 넣는다.

~~~python
        self.add(FOOD.replace("점심", "저녁"))
~~~

> **88행 풀이**　메모만 다른 거래도 넣는다.

~~~python
        text = self.call("search -from 2027-01-10 --to 2027-01-10 -type expense -category food -q 점 -tag 분식")
~~~

> **89행 풀이**　시작과 끝을 같은 날짜로 두고 유형·분류·부분 메모·태그를 조합해 검색한다.

~~~python
        self.assertIn(uid, text)
~~~

> **90행 풀이**　기준 거래번호가 검색돼야 한다.

~~~python
        self.assertIn("총 1건", text)
~~~

> **91행 풀이**　다른 두 거래가 걸러져 정확히 한 건이어야 한다.

~~~python
        self.assertIn("데이터 없음", self.call("search -tag 분"))
~~~

> **92행 풀이**　분은 분식의 일부일 뿐이므로 태그 완전 일치 검색에 실패해야 한다.

<a id="f23l94"></a>

### `test_summary` · 94–105행

~~~python
    def test_summary(self):
~~~

> **94행 풀이**　월 합계와 예산 경계 및 순위 제한을 시험한다.

~~~python
        self.add("2027-01-01 income allowance 70000 용돈 월초")
~~~

> **95행 풀이**　수입 7만 원을 만든다.

~~~python
        self.add()
~~~

> **96행 풀이**　지출 5천 원을 넣는다.

~~~python
        self.add(FOOD.replace("food 5000", "transport 95000"))
~~~

> **97행 풀이**　교통비 9만 5천 원으로 총지출을 10만 원에 맞춘다.

~~~python
        self.call("budget set --month 2027-01 --amount 100000")
~~~

> **98행 풀이**　월 예산도 10만 원으로 한다.

~~~python
        self.assertIn("100,000", self.call("budget show -month 2027-01"))
~~~

> **99행 풀이**　다음 명령에서 예산을 다시 읽어 저장이 유지되는지 확인한다.

~~~python
        self.assertNotIn("경고", self.call("summary --month 2027-01"))
~~~

> **100행 풀이**　사용률이 정확히 100%면 초과 경고가 없어야 한다.

~~~python
        self.add()
~~~

> **101행 풀이**　5천 원을 더 써서 한도를 넘긴다.

~~~python
        text = self.call("summary -month 2027-01 --top 1")
~~~

> **102행 풀이**　지출 순위 하나만 보이도록 요약한다.

~~~python
        for word in ("70,000", "105,000", "-35,000", "105.0%", "경고", "transport"):
~~~

> **103행 풀이**　수입·지출·잔액·비율·경고·1위의 예상 문구를 차례로 고른다.

~~~python
            self.assertIn(word, text)
~~~

> **104행 풀이**　각 결과를 실제 화면 문자열과 비교한다.

~~~python
        self.assertNotIn("food", text)
~~~

> **105행 풀이**　2위인 식비는 합계에는 들어가지만 순위에는 나타나지 않아야 한다.

<a id="f23l107"></a>

### `test_category` · 107–114행

~~~python
    def test_category(self):
~~~

> **107행 풀이**　카테고리 사용 여부에 따른 삭제 보호를 시험한다.

~~~python
        self.call("category add", "간식")
~~~

> **108행 풀이**　대화형으로 간식 분류를 만든다.

~~~python
        self.call("category add -name 간식", fail=True)
~~~

> **109행 풀이**　옵션으로 같은 이름을 또 만들면 실패해야 한다.

~~~python
        uid = self.add(FOOD.replace("food", "간식"))
~~~

> **110행 풀이**　간식을 실제로 사용하는 거래를 추가해 번호를 얻는다.

~~~python
        self.call("category remove -name 간식", fail=True)
~~~

> **111행 풀이**　사용하는 거래가 있으므로 분류 삭제가 거절되어야 한다.

~~~python
        self.call(f"delete -id {uid}")
~~~

> **112행 풀이**　그 거래를 먼저 삭제한다.

~~~python
        self.call("category remove", "간식")
~~~

> **113행 풀이**　이번에는 직접 이름을 입력해 분류를 삭제한다.

~~~python
        self.assertNotIn("간식", self.call("category list"))
~~~

> **114행 풀이**　현재 목록에서 간식이 없어야 한다.

<a id="f23l116"></a>

### `test_csv` · 116–126행

~~~python
    def test_csv(self):
~~~

> **116행 풀이**　내보낸 CSV가 다시 읽히고 조건 검사도 되는지 확인한다.

~~~python
        self.add()
~~~

> **117행 풀이**　태그가 두 개인 기본 거래를 만든다.

~~~python
        out = str(self.root / "export.csv")
~~~

> **118행 풀이**　임시 파일의 전체 경로를 문자열로 준비한다.

~~~python
        self.call(["export", "--out", out], fail=True)
~~~

> **119행 풀이**　월이나 기간 없이 내보내면 거절돼야 한다.

~~~python
        self.call(["export", "--out", out, "-month", "2027-01"])
~~~

> **120행 풀이**　월 조건을 주고 정상적으로 내보낸다.

~~~python
        with open(out, encoding="utf8") as stream:
~~~

> **121행 풀이**　결과 파일을 다시 읽어 프로그램 출력만으로 판정하지 않는다.

~~~python
            self.assertEqual(list(csv.reader(stream))[1][-1], "간식,분식")
~~~

> **122행 풀이**　헤더 다음 첫 거래의 마지막 열이 쉼표가 포함된 한 값인지 확인한다.

~~~python
        self.assertIn("imported=1", self.call(["import", "-from", out]))
~~~

> **123행 풀이**　동일 파일을 가져오고 추가 건수 1을 확인한다.

~~~python
        self.assertIn("총 2건", self.call("list"))
~~~

> **124행 풀이**　원본과 새로 읽은 복사본까지 두 건이어야 한다.

~~~python
        self.call(["export", "--out", out, "-month", "2027-01"], fail=True)
~~~

> **125행 풀이**　같은 파일명으로 덮어쓰려 하면 거부해야 한다.

~~~python
        self.call(["export", "--out", out+"2.csv", "-from", "2027-01-10", "-to", "2027-01-10"])
~~~

> **126행 풀이**　다른 경로를 주고 하루 범위로도 출력 가능한지 본다.

<a id="f23l128"></a>

### `test_multi_batch` · 128–139행

~~~python
    def test_multi_batch(self):
~~~

> **128행 풀이**　기본 묶음 크기 1000을 여러 번 넘기는 자료를 검사한다.

~~~python
        path = self.root / "big.csv"
~~~

> **129행 풀이**　대량 CSV를 쓸 임시 경로다.

~~~python
        rows = "".join(f"2027-01-{i%28+1:02},expense,food,10,x,y\n" for i in range(4030))
~~~

> **130행 풀이**　1일부터 28일까지 되풀이하는 정렬되지 않은 데이터 4030건을 만든다.

~~~python
        path.write_text(HEADER + rows, encoding="utf8")
~~~

> **131행 풀이**　헤더와 자료를 UTF-8로 쓴다.

~~~python
        self.assertIn("4030", self.call(["import", "--from", str(path)]))
~~~

> **132행 풀이**　가져오기 결과에 4030이 있는지 본다.

~~~python
        dates = [t.date for t in Store(self.data).transactions()]
~~~

> **133행 풀이**　검사용으로 저장된 날짜 전체를 모은다. 실제 목록 명령의 읽기 방식과 구별한다.

~~~python
        self.assertEqual(dates, sorted(dates, reverse=True))
~~~

> **134행 풀이**　실제 날짜 순서가 내림차순 정답과 같은지 비교한다.

~~~python
        self.assertEqual(len(dates), 4030)
~~~

> **135행 풀이**　정렬 과정에서 행이 없어지지 않았는지 개수를 확인한다.

~~~python
        before = self.file.read_bytes()
~~~

> **136행 풀이**　오류 전 거래 파일을 바이트 그대로 보관한다.

~~~python
        path.write_text(HEADER + rows + "2027-02-01,expense,food,-1,x,y\n", encoding="utf8")
~~~

> **137행 풀이**　앞선 정상 자료 맨 끝에 음수 금액 행을 추가한다.

~~~python
        self.call(["import", "--from", str(path)], fail=True)
~~~

> **138행 풀이**　오류가 마지막에 있어도 가져오기 전체가 실패해야 한다.

~~~python
        self.assertEqual(before, self.file.read_bytes())
~~~

> **139행 풀이**　처리 전후 거래 파일이 한 바이트도 달라지지 않았는지 확인한다.

<a id="f23l141"></a>

### `test_atomic` · 141–148행

~~~python
    def test_atomic(self):
~~~

> **141행 풀이**　원본 파일을 바꾸는 단계가 실패하는 상황을 재현한다.

~~~python
        uid = self.add()
~~~

> **142행 풀이**　수정하고 삭제할 거래 하나를 추가한다.

~~~python
        before = self.file.read_bytes()
~~~

> **143행 풀이**　교체 전 원본을 통째로 기억한다.

~~~python
        with patch("budget_app.storage.os.replace", side_effect=OSError("실패")):
~~~

> **144행 풀이**　블록 안에서 os.replace가 의도적으로 OSError를 내도록 바꾼다.

~~~python
            self.call(f"delete -id {uid}", fail=True)
~~~

> **145행 풀이**　삭제가 성공을 보고하지 않는지 확인한다.

~~~python
            self.call(f"update -id {uid} -amount 100", fail=True)
~~~

> **146행 풀이**　수정도 같은 환경에서 실패해야 한다.

~~~python
        self.assertEqual(before, self.file.read_bytes())
~~~

> **147행 풀이**　모의 장애가 끝난 뒤 파일이 원본과 같은지 비교한다.

~~~python
        self.assertFalse(list(self.data.glob("*.tmp")))
~~~

> **148행 풀이**　버려진 임시 파일이 없어야 한다.

<a id="f23l150"></a>

### `test_repeat` · 150–158행

~~~python
    def test_repeat(self):
~~~

> **150행 풀이**　월말 조정과 반복 규칙의 중복 방지를 검증한다.

~~~python
        rid = re.search("R-\\w+", self.call("repeat add -day 31", "expense rent 30000 월세 정기"))[0]
~~~

> **151행 풀이**　31일 월세 규칙을 만들고 출력에서 R- 규칙번호를 찾는다.

~~~python
        self.assertIn(rid, self.call("repeat list"))
~~~

> **152행 풀이**　조회한 규칙 목록에 번호가 있는지 확인한다.

~~~python
        self.call("category remove --name rent", fail=True)
~~~

> **153행 풀이**　아직 거래가 없어도 규칙에서 쓰는 rent는 지울 수 없다.

~~~python
        self.call("repeat run --month 2028-02")
~~~

> **154행 풀이**　윤년인 2028년 2월의 거래를 만든다.

~~~python
        self.assertIn("0 건", self.call("repeat run -month 2028-02"))
~~~

> **155행 풀이**　같은 달 재실행은 0건이어야 한다.

~~~python
        self.assertIn("2028-02-29", self.call("list"))
~~~

> **156행 풀이**　31일 대신 실제 마지막 날인 29일이 기록돼야 한다.

~~~python
        self.call("repeat remove -id " + rid)
~~~

> **157행 풀이**　규칙을 삭제한다.

~~~python
        self.assertIn("0 건", self.call("repeat run -month 2028-03"))
~~~

> **158행 풀이**　다음 달에는 더 이상 자동 추가되지 않아야 한다.

<a id="f23l160"></a>

### `test_backup` · 160–165행

~~~python
    def test_backup(self):
~~~

> **160행 풀이**　백업 파일 수와 거래 바이트의 일치를 검사한다.

~~~python
        self.add()
~~~

> **161행 풀이**　비어 있지 않은 거래 파일을 준비한다.

~~~python
        self.call("backup")
~~~

> **162행 풀이**　백업 명령을 실행한다.

~~~python
        with ZipFile(next(self.data.glob("backups/backup_*.zip"))) as z:
~~~

> **163행 풀이**　시간이 붙은 ZIP을 찾아 읽기용으로 연다.

~~~python
            self.assertEqual(len(z.namelist()), 5)
~~~

> **164행 풀이**　내부에 다섯 파일이 있는지 확인한다.

~~~python
            self.assertEqual(z.read(self.file.name), self.file.read_bytes())
~~~

> **165행 풀이**　압축 안 거래 내용이 원본과 바이트 단위로 같아야 한다.

<a id="f23l167"></a>

### `test_lock` · 167–169행

~~~python
    def test_lock(self):
~~~

> **167행 풀이**　동시 접근을 막는 잠금을 시험한다.

~~~python
        with exclusive(self.data):
~~~

> **168행 풀이**　테스트가 저장 폴더를 먼저 잠근다.

~~~python
            self.call("list", fail=True)
~~~

> **169행 풀이**　잠긴 동안 다른 목록 실행이 실패해야 한다.

<a id="f23l171"></a>

### `test_stream` · 171–178행

~~~python
    def test_stream(self):
~~~

> **171행 풀이**　제한 조회가 뒤의 손상 행까지 읽는지 검사한다.

~~~python
        self.add()
~~~

> **172행 풀이**　첫 행에 정상 점심 거래를 넣는다.

~~~python
        with self.file.open("a") as f:
~~~

> **173행 풀이**　뒤에 이어 쓰기 모드로 거래 파일을 연다.

~~~python
            f.write("bad json\n")
~~~

> **174행 풀이**　두 번째 행에 잘못된 JSON을 의도적으로 쓴다.

~~~python
        self.assertIn("점심", self.call("list -limit 1"))
~~~

> **175행 풀이**　한 건만 요청했을 때 손상된 뒷줄에 도달하지 않아야 한다.

~~~python
        before = self.file.read_bytes()
~~~

> **176행 풀이**　손상 상태를 포함한 원본을 보존한다.

~~~python
        self.call("add", FOOD, True)
~~~

> **177행 풀이**　파일 전체 확인이 필요한 추가 작업은 실패해야 한다.

~~~python
        self.assertEqual(before, self.file.read_bytes())
~~~

> **178행 풀이**　손상 행을 임의로 없애거나 새 거래를 끼우지 않았는지 본다.

<a id="f23l180"></a>

### `test_help` · 180–187행

~~~python
    def test_help(self):
~~~

> **180행 풀이**　도움말 옵션 두 표기가 명령별로 작동하는지 시험한다.

~~~python
        for name in ("", "list", "add", "search", "category list", "category add", "category remove",
~~~

> **181행 풀이**　최상위와 기본 명령, 카테고리 하위 명령을 열거한다.

~~~python
                     "budget set", "budget show", "summary", "export", "import", "update", "delete",
~~~

> **182행 풀이**　예산·요약·파일 교환·수정·삭제를 이어서 넣는다.

~~~python
                     "backup", "repeat run", "repeat add", "repeat list", "repeat remove", "category", "repeat", "budget"):
~~~

> **183행 풀이**　백업과 반복 규칙 및 하위 명령의 부모도 포함한다.

~~~python
            for flag in ("-help", "--help"):
~~~

> **184행 풀이**　각 명령마다 한 줄표와 두 줄표 도움말을 모두 시험한다.

~~~python
                with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as result:
~~~

> **185행 풀이**　화면 출력은 메모리로 보내고 도움말이 SystemExit로 끝나야 통과하게 한다.

~~~python
                    main(name.split()+[flag])
~~~

> **186행 풀이**　명령어를 단어로 나눈 후 선택한 도움말 옵션을 붙여 실행한다.

~~~python
                self.assertEqual(result.exception.code, 0)
~~~

> **187행 풀이**　잡힌 종료 코드가 정상 종료를 뜻하는 0인지 확인한다.

<a id="f24"></a>

## 화면을 거치지 않는 검사 · `tests/test_services.py`

[파일 목록](#directory) · [실행 지도](#routes) · [실행 기록](#runtime)

~~~python
"""콘솔 없이 개별 기능의 계산과 저장 규칙을 검증한다."""
~~~

> **1행 풀이**　파일 설명문이다. 콘솔 없이 개별 기능의 계산과 저장 규칙을 검증한다. 설명문 자체는 별도 작업을 호출하지 않는다.

~~~python
from pathlib import Path
~~~

> **2행 풀이**　`Path` 이름을 준비한다. Path로 파일 위치를 다룬다. [자세한 용도](#lib-pathlib)

~~~python
from tempfile import TemporaryDirectory
~~~

> **3행 풀이**　`TemporaryDirectory` 이름을 준비한다. NamedTemporaryFile은 다른 파일과 이름이 겹치지 않는 작업 파일을 만든다. [자세한 용도](#lib-tempfile)

~~~python
import unittest
~~~

> **4행 풀이**　`unittest` 이름을 준비한다. TestCase가 테스트와 비교 도구를 제공한다. [자세한 용도](#lib-unittest)

~~~python
from unittest.mock import patch
~~~

> **5행 풀이**　`patch` 이름을 준비한다. patch는 with 내부에서만 기존 함수나 입력을 대체한다. [자세한 용도](#lib-unittest-mock)

~~~python
from budget_app.bulk import import_sorted
~~~

> **7행 풀이**　`import_sorted` · 대량 CSV 묶음 정렬과 저장

~~~python
from budget_app.models import Transaction
~~~

> **8행 풀이**　`Transaction` · 거래 한 건을 담고 검사하는 클래스

~~~python
from budget_app.service import Ledger
~~~

> **9행 풀이**　`Ledger` · 서비스들을 연결하는 객체

~~~python
from budget_app.services.reports import summarize
~~~

> **10행 풀이**　`summarize` · 월별 수입·지출과 순위 계산

~~~python
from budget_app.storage import Store
~~~

> **11행 풀이**　`Store` · JSONL 파일 읽기와 쓰기

<a id="f24l14"></a>

### `entry` · 14–16행

~~~python
def entry(uid: str, amount: int, category: str, date: str = "2027-01-01") -> Transaction:
~~~

> **14행 풀이**　테스트용 ID와 금액·분류를 받아 지정한 날짜로 거래를 빠르게 만든다.

~~~python
    kind = "income" if category == "salary" else "expense"
~~~

> **15행 풀이**　이 도우미만의 규칙으로 salary만 수입이고 나머지는 지출이다.

~~~python
    return Transaction(date, kind, category, amount, "", [], uid)
~~~

> **16행 풀이**　빈 메모와 빈 태그를 넣은 거래를 반환한다.

<a id="f24l19"></a>

### `ReportTests` · 19–33행

~~~python
class ReportTests(unittest.TestCase):
~~~

> **19행 풀이**　파일 생성 없이 계산 함수만 독립적으로 검사한다.

<a id="f24l20"></a>

### `test_top_does_not_limit_total` · 20–28행

~~~python
    def test_top_does_not_limit_total(self):
~~~

> **20행 풀이**　순위 표시 개수가 총지출을 줄이지 않는지 검사한다.

~~~python
        rows = iter([entry("a", 70000, "salary"), entry("b", 3000, "food"),
~~~

> **21행 풀이**　7만 원 수입과 3천 원 식비를 준비하고 한 번씩 읽을 반복자로 만들기 시작한다.

~~~python
                     entry("c", 5000, "rent"), entry("d", 3000, "food"),
~~~

> **22행 풀이**　월세 5천 원과 식비 3천 원을 추가한다.

~~~python
                     entry("e", 8000, "food", "2027-02-01")])
~~~

> **23행 풀이**　다른 달 식비 8천 원은 계산에서 빠져야 한다.

~~~python
        result = summarize(rows, "2027-01", 1, 10000)
~~~

> **24행 풀이**　1월·상위 1개·한도 1만 원을 전달한다.

~~~python
        self.assertEqual(result.ranking, (("food", 6000),))
~~~

> **25행 풀이**　식비 두 건을 합친 6천 원이 단독 1위여야 한다. 마지막 쉼표는 원소 하나짜리 튜플을 뜻한다.

~~~python
        self.assertEqual(result.balance, 59000)
~~~

> **26행 풀이**　월세까지 뺀 5만 9천 원이 잔액이어야 한다.

~~~python
        self.assertEqual(result.excess, 1000)
~~~

> **27행 풀이**　지출 11000원에서 예산 10000원을 뺀 1000원을 검사한다.

~~~python
        self.assertAlmostEqual(result.usage, 1.1)
~~~

> **28행 풀이**　소수 계산 오차를 허용해 1.1 즉 110%인지 확인한다.

<a id="f24l30"></a>

### `test_empty_without_budget` · 30–33행

~~~python
    def test_empty_without_budget(self):
~~~

> **30행 풀이**　예산과 거래가 모두 없을 때의 결과를 검사한다.

~~~python
        report = summarize([], "2027-01", 3, None)
~~~

> **31행 풀이**　빈 거래 목록과 미설정 예산을 전달한다.

~~~python
        self.assertIsNone(report.usage)
~~~

> **32행 풀이**　계산할 기준이 없으므로 사용률은 0이 아니라 None이어야 한다.

~~~python
        self.assertEqual((report.balance, report.excess, report.ranking), (0, 0, ()))
~~~

> **33행 풀이**　잔액과 초과액은 0이고 순위는 빈 튜플이어야 한다.

<a id="f24l36"></a>

### `ServiceTests` · 36–81행

~~~python
class ServiceTests(unittest.TestCase):
~~~

> **36행 풀이**　CLI를 거치지 않고 서비스 사이의 연결을 점검한다.

<a id="f24l37"></a>

### `setUp` · 37–43행

~~~python
    def setUp(self):
~~~

> **37행 풀이**　각 사례가 독립된 환경으로 시작하도록 준비한다.

~~~python
        folder = TemporaryDirectory()
~~~

> **38행 풀이**　새 테스트 폴더를 만든다.

~~~python
        self.addCleanup(folder.cleanup)
~~~

> **39행 풀이**　실패하더라도 임시 자료를 정리하도록 등록한다.

~~~python
        self.root = Path(folder.name)
~~~

> **40행 풀이**　폴더 이름을 경로 객체로 바꾼다.

~~~python
        self.store = Store(self.root)
~~~

> **41행 풀이**　실제 저장소를 임시 경로에 초기화한다.

~~~python
        self.book = Ledger(self.store)
~~~

> **42행 풀이**　저장소 하나로 서비스들을 조립한다.

~~~python
        self.fields = dict(type="expense", amount="5000", category="food", date="2027-01-01")
~~~

> **43행 풀이**　공통 테스트 입력으로 1월 1일 식비 5천 원을 준비한다.

<a id="f24l45"></a>

### `test_identity_is_immutable` · 45–51행

~~~python
    def test_identity_is_immutable(self):
~~~

> **45행 풀이**　내부 식별 필드 수정을 막는지 확인한다.

~~~python
        tx = self.book.transactions
~~~

> **46행 풀이**　거래 서비스의 짧은 별칭으로 tx를 사용한다.

~~~python
        uid = tx.add(self.fields)
~~~

> **47행 풀이**　한 건 넣어 실제 발급 번호를 기억한다.

~~~python
        for field in ("id", "rule"):
~~~

> **48행 풀이**　거래번호와 반복 식별값을 각각 검사한다.

~~~python
            with self.assertRaises(ValueError):
~~~

> **49행 풀이**　다음 코드가 ValueError를 발생시켜야 성공이다.

~~~python
                tx.update(uid, {field: "changed"})
~~~

> **50행 풀이**　보호 필드의 값을 바꾸려고 시도한다.

~~~python
        self.assertEqual(next(tx.latest(1)).id, uid)
~~~

> **51행 풀이**　가장 최근 거래가 원래 ID를 유지하는지 확인한다.

<a id="f24l53"></a>

### `test_rule_removal_keeps_history` · 53–61행

~~~python
    def test_rule_removal_keeps_history(self):
~~~

> **53행 풀이**　규칙을 없애도 과거 내역이 남는지 검사한다.

~~~python
        rules = self.book.recurring
~~~

> **54행 풀이**　반복 서비스를 rules로 부른다.

~~~python
        uid = rules.register(31, self.fields)
~~~

> **55행 풀이**　31일 반복 규칙을 등록해 번호를 얻는다.

~~~python
        self.assertEqual(rules.generate("2027-02"), 1)
~~~

> **56행 풀이**　평년 2월에 1건이 생성돼야 한다.

~~~python
        rules.remove(uid)
~~~

> **57행 풀이**　반복 규칙만 지운다.

~~~python
        self.assertEqual(rules.generate("2027-03"), 0)
~~~

> **58행 풀이**　3월 생성 결과가 0건인지 확인한다.

~~~python
        self.assertEqual(next(self.book.transactions.latest(1)).date, "2027-02-28")
~~~

> **59행 풀이**　기존 2월 거래가 28일로 조정되어 남았는지 확인한다.

~~~python
        with self.assertRaises(ValueError):
~~~

> **60행 풀이**　사용 중 분류의 삭제가 예외를 내야 성공이다.

~~~python
            self.book.categories.change("remove", "food")
~~~

> **61행 풀이**　규칙은 없어졌지만 거래가 쓰는 food를 지우려 시도한다.

<a id="f24l63"></a>

### `test_failed_write_does_not_change_active_budget` · 63–68행

~~~python
    def test_failed_write_does_not_change_active_budget(self):
~~~

> **63행 풀이**　파일 쓰기 실패 후에도 원래 예산이 유지되는지 확인한다.

~~~python
        self.book.budgets.set("2027-01", 100000)
~~~

> **64행 풀이**　정상 예산 10만 원을 저장한다.

~~~python
        with patch.object(self.store, "save_budgets", side_effect=OSError("disk full")):
~~~

> **65행 풀이**　이 저장소에서만 예산 쓰기 중 디스크 부족을 흉내 낸다.

~~~python
            with self.assertRaises(OSError):
~~~

> **66행 풀이**　실패가 서비스 밖으로 알려져야 한다.

~~~python
                self.book.budgets.set("2027-01", 1)
~~~

> **67행 풀이**　예산을 1원으로 바꾸려 시도한다.

~~~python
        self.assertEqual(self.book.budgets.get("2027-01"), 100000)
~~~

> **68행 풀이**　실패 후 다시 조회하면 10만 원이어야 한다.

<a id="f24l70"></a>

### `test_same_date_order_across_batches` · 70–74행

~~~python
    def test_same_date_order_across_batches(self):
~~~

> **70행 풀이**　여러 묶음에서 같은 날짜의 순서가 유지되는지 검사한다.

~~~python
        tx = self.book.transactions
~~~

> **71행 풀이**　대상 거래 서비스 참조를 얻는다.

~~~python
        rows = (entry(str(i), i + 1, "food") for i in range(9))
~~~

> **72행 풀이**　같은 날짜에 금액 1부터 9까지를 넣어 입력 순서를 구분한다.

~~~python
        self.assertEqual(import_sorted(rows, tx, self.root, batch_size=2), 9)
~~~

> **73행 풀이**　두 건씩 나눠 정렬해 마지막 홀수 묶음까지 9건인지 확인한다.

~~~python
        self.assertEqual([t.amount for t in tx.latest(9)], list(range(9, 0, -1)))
~~~

> **74행 풀이**　날짜가 같으면 뒤에 입력한 값부터 나오므로 9부터 1까지여야 한다.

<a id="f24l76"></a>

### `test_services_without_console` · 76–81행

~~~python
    def test_services_without_console(self):
~~~

> **76행 풀이**　화면과 계산 코드가 분리돼 있는지 시험한다.

~~~python
        with patch("builtins.input", side_effect=AssertionError), patch("builtins.print", side_effect=AssertionError):
~~~

> **77행 풀이**　서비스가 input 또는 print를 부르면 즉시 실패하도록 둘을 임시로 바꾼다.

~~~python
            self.book.transactions.add(self.fields)
~~~

> **78행 풀이**　화면 요청 없이 5천 원을 저장한다.

~~~python
            self.book.budgets.set("2027-01", 4000)
~~~

> **79행 풀이**　예산 4천 원을 직접 설정한다.

~~~python
            result = self.book.summary("2027-01", 3)
~~~

> **80행 풀이**　문자열 출력 없이 월별 결과 객체를 받는다.

~~~python
        self.assertEqual(result.excess, 1000)
~~~

> **81행 풀이**　계산된 초과액이 1000원인지 비교한다.

<a id="runtime"></a>

## 8. 실제 실행 순서 기록

**측정 방법** · 별도의 빈 임시 저장소 한 곳을 공유하며 아래 순서대로 Python 3.15에서 main에 인자 목록을 전달했다. 각 실행의 표준 입력은 미리 준비하고 출력은 메모리에 받았다. 정상 19회와 의도한 오류 2회다. 임시 폴더는 실험 후 정리했다. 아래 명령은 관찰 기록이며 실제 거래 폴더에서 차례로 따라 할 필요가 없다.

**기록 해석** · sys.settrace로 수집한 프로젝트의 줄 실행 이벤트를 사용했다. 각 파일의 함수명 다음에 나오는 숫자는 소스 줄이다. 같은 번호가 여러 번 나오는 것은 반복·재개·정리 과정일 수 있다. 실행 횟수와 소스 줄 수는 서로 다르다. 표준 라이브러리 내부, 자동 생성 코드와 이름이 꺾쇠로 시작하는 별도 프레임은 제외했다. 이미 main을 불러온 상태라 __main__과 최초 모듈 로딩은 2장에서 따로 설명했다.

**기록의 범위** · 첫 실행은 wrapper부터 기록했다. 이후 실행은 매번 반복되는 옵션 등록과 폴더 준비를 접고 execute 진입부터 표시한다. 각 항목의 상세 기록을 펼치면 호출받은 함수로 건너갔다가 원래 함수로 돌아오는 순서를 확인할 수 있다. RID는 실제로 발급된 규칙번호, out.csv는 임시 폴더의 파일명을 짧게 적은 것이다.

| 순서 | 명령의 뒷부분 | 종료 코드 | 관찰한 결과 |
| ---: | --- | ---: | --- |
| 1 | [`add`](#run0) | 0 | 빈 폴더에 점심 지출 5,000원 한 건을 기록해 TX-000001을 발급했다. |
| 2 | [`list --limit 1`](#run1) | 0 | 가장 최근 한 건을 출력했다. |
| 3 | [`search -q 점`](#run2) | 0 | 메모 점심에서 점이 일치해 한 건을 찾았다. |
| 4 | [`budget set -month 2027-01 -amount 100000`](#run3) | 0 | 1월 예산 100,000원을 저장했다. |
| 5 | [`budget show -month 2027-01`](#run4) | 0 | 다음 호출에서 같은 예산을 다시 읽었다. |
| 6 | [`summary -month 2027-01`](#run5) | 0 | 수입 0원, 지출 5,000원, 잔액 −5,000원, 사용률 5.0%가 나왔다. |
| 7 | [`update -id TX-000001 -amount 6000`](#run6) | 0 | 기존 거래번호를 유지하며 금액을 6,000원으로 바꿨다. |
| 8 | [`category add -name 간식`](#run7) | 0 | 간식 분류를 추가했다. |
| 9 | [`category list`](#run8) | 0 | 간식이 목록에 나타났다. |
| 10 | [`category remove -name 간식`](#run9) | 0 | 사용하지 않은 분류를 제거했다. 거래의 간식 태그는 별개다. |
| 11 | [`export -month 2027-01 -out out.csv`](#run10) | 0 | 거래 한 건을 여섯 열의 CSV로 내보냈다. |
| 12 | [`import -from out.csv`](#run11) | 0 | 같은 내용이 새 거래 한 건으로 추가됐다. |
| 13 | [`repeat add -day 31`](#run12) | 0 | 매월 31일, 월세 30,000원 규칙을 등록했다. |
| 14 | [`repeat list`](#run13) | 0 | 등록한 규칙 1개가 나타났다. |
| 15 | [`repeat run -month 2027-02`](#run14) | 0 | 평년 2월에 맞춰 28일 거래 한 건을 만들었다. |
| 16 | [`repeat run -month 2027-02`](#run15) | 0 | 두 번째 실행에서는 이미 생성한 월이어서 추가 0건이었다. |
| 17 | [`repeat remove -id RID`](#run16) | 0 | 규칙만 삭제하고 만들어 둔 거래는 남겼다. |
| 18 | [`backup`](#run17) | 0 | 검사한 ZIP이 임시 폴더에 만들어졌다. |
| 19 | [`delete -id TX-000001`](#run18) | 0 | 첫 거래번호를 삭제했다. |
| 20 | [`delete -id TX-000001`](#run19) | 1 | 같은 번호를 다시 지우려 하자 없는 데이터 안내와 힌트를 출력했다. |
| 21 | [`add`](#run20) | 1 | 2027년 2월 29일은 없어 금액 입력 전에 날짜 오류가 발생했다. |

<a id="run0"></a>

### 1. `add`

빈 폴더에 점심 지출 5,000원 한 건을 기록해 TX-000001을 발급했다. 입력 순서는 `2027-01-10 → expense → food → 5000 → 점심 → 간식,분식`였다.

관련 원문 · [errors.py](#f8) · [cli.py](#f4) · [arguments.py](#f6) · [storage.py](#f20) · [service.py](#f13) · [categories.py](#f16) · [budgets.py](#f15) · [transactions.py](#f19) · [recurring.py](#f17) · [csv_io.py](#f11) · [commands.py](#f7) · [prompts.py](#f10) · [validation.py](#f21) · [models.py](#f12)

<details>
<summary>실행 순서 펼치기 · 639개 줄 이벤트</summary>

~~~text
  1  errors.py  wrapper  9 → 10
  2  cli.py  main  13
  3  arguments.py  parser  28
  4  arguments.py  __init__  9 → 10 → 11
  5  arguments.py  opt  14
  6  arguments.py  parser  29 → 31 → 34
  7  arguments.py  cmd  32
  8  arguments.py  __init__  9 → 10 → 11
  9  arguments.py  opt  14
 10  arguments.py  parser  35
 11  arguments.py  cmd  32
 12  arguments.py  __init__  9 → 10 → 11
 13  arguments.py  opt  14
 14  arguments.py  parser  36
 15  arguments.py  cmd  32
 16  arguments.py  __init__  9 → 10 → 11
 17  arguments.py  opt  14 → 14
 18  arguments.py  parser  37
 19  arguments.py  cmd  32
 20  arguments.py  __init__  9 → 10 → 11
 21  arguments.py  opt  14
 22  arguments.py  parser  38
 23  arguments.py  opt  14
 24  arguments.py  parser  39
 25  arguments.py  opt  14
 26  arguments.py  parser  40
 27  arguments.py  cmd  32
 28  arguments.py  __init__  9 → 10 → 11
 29  arguments.py  opt  14
 30  arguments.py  parser  41
 31  arguments.py  opt  14
 32  arguments.py  parser  42
 33  arguments.py  opt  14
 34  arguments.py  parser  43 → 44
 35  arguments.py  opt  14
 36  arguments.py  parser  45
 37  arguments.py  opt  14
 38  arguments.py  parser  43 → 44
 39  arguments.py  opt  14
 40  arguments.py  parser  45
 41  arguments.py  opt  14
 42  arguments.py  parser  43 → 46
 43  arguments.py  cmd  32
 44  arguments.py  __init__  9 → 10 → 11
 45  arguments.py  opt  14 → 14
 46  arguments.py  parser  47
 47  arguments.py  cmd  32
 48  arguments.py  __init__  9 → 10 → 11
 49  arguments.py  opt  14
 50  arguments.py  parser  48
 51  arguments.py  opt  14
 52  arguments.py  parser  49
 53  arguments.py  opt  14
 54  arguments.py  parser  50
 55  arguments.py  cmd  32
 56  arguments.py  __init__  9 → 10 → 11
 57  arguments.py  opt  14
 58  arguments.py  parser  51
 59  arguments.py  cmd  32
 60  arguments.py  __init__  9 → 10 → 11
 61  arguments.py  opt  14
 62  arguments.py  parser  52
 63  arguments.py  opt  14
 64  arguments.py  parser  51 → 52
 65  arguments.py  opt  14
 66  arguments.py  parser  51 → 53 → 54
 67  arguments.py  opt  14
 68  arguments.py  parser  55
 69  arguments.py  opt  14
 70  arguments.py  parser  53 → 54
 71  arguments.py  opt  14
 72  arguments.py  parser  55
 73  arguments.py  opt  14
 74  arguments.py  parser  53 → 56 → 57
 75  arguments.py  opt  14
 76  arguments.py  parser  56 → 57
 77  arguments.py  opt  14
 78  arguments.py  parser  56 → 57
 79  arguments.py  opt  14
 80  arguments.py  parser  56 → 57
 81  arguments.py  opt  14
 82  arguments.py  parser  56 → 58
 83  arguments.py  cmd  32
 84  arguments.py  __init__  9 → 10 → 11
 85  arguments.py  opt  14
 86  arguments.py  parser  59
 87  arguments.py  __init__  9 → 10 → 11
 88  arguments.py  opt  14
 89  arguments.py  parser  60 → 61
 90  arguments.py  __init__  9 → 10 → 11
 91  arguments.py  opt  14 → 14
 92  arguments.py  parser  60 → 61
 93  arguments.py  __init__  9 → 10 → 11
 94  arguments.py  opt  14 → 14
 95  arguments.py  parser  60 → 62
 96  arguments.py  cmd  32
 97  arguments.py  __init__  9 → 10 → 11
 98  arguments.py  opt  14
 99  arguments.py  parser  63 → 64
100  arguments.py  __init__  9 → 10 → 11
101  arguments.py  opt  14
102  arguments.py  parser  65
103  arguments.py  opt  14
104  arguments.py  parser  66 → 67
105  arguments.py  opt  14
106  arguments.py  parser  63 → 64
107  arguments.py  __init__  9 → 10 → 11
108  arguments.py  opt  14
109  arguments.py  parser  65
110  arguments.py  opt  14
111  arguments.py  parser  66 → 63 → 68
112  arguments.py  cmd  32
113  arguments.py  __init__  9 → 10 → 11
114  arguments.py  opt  14
115  arguments.py  parser  69
116  arguments.py  __init__  9 → 10 → 11
117  arguments.py  opt  14 → 14
118  arguments.py  parser  70
119  arguments.py  __init__  9 → 10 → 11
120  arguments.py  opt  14
121  arguments.py  parser  71
122  arguments.py  __init__  9 → 10 → 11
123  arguments.py  opt  14 → 14
124  arguments.py  parser  72
125  arguments.py  __init__  9 → 10 → 11
126  arguments.py  opt  14 → 14
127  arguments.py  parser  73
128  cli.py  main  14 → 15
129  storage.py  exclusive  32 → 33 → 34 → 35 → 36 → 37 → 38 → 44
130  cli.py  main  16
131  storage.py  __init__  49 → 50 → 51
132  storage.py  path  57
133  storage.py  __init__  52
134  storage.py  write  73
135  storage.py  path  57
136  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
137  storage.py  write  74 → 73
138  storage.py  atomic  23 → 24 → 21 → 25 → 27
139  storage.py  __init__  50 → 51
140  storage.py  path  57
141  storage.py  __init__  52
142  storage.py  write  73
143  storage.py  path  57
144  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
145  storage.py  write  74 → 73
146  storage.py  atomic  23 → 24 → 21 → 25 → 27
147  storage.py  __init__  50 → 51
148  storage.py  path  57
149  storage.py  __init__  52
150  storage.py  write  73
151  storage.py  path  57
152  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
153  storage.py  write  74 → 73
154  storage.py  atomic  23 → 24 → 21 → 25 → 27
155  storage.py  __init__  50 → 51
156  storage.py  path  57
157  storage.py  __init__  52
158  storage.py  write  73
159  storage.py  path  57
160  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
161  storage.py  write  74 → 73
162  storage.py  atomic  23 → 24 → 21 → 25 → 27
163  storage.py  __init__  50 → 51
164  storage.py  path  57
165  storage.py  __init__  52
166  storage.py  write  73
167  storage.py  path  57
168  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
169  storage.py  write  74 → 73
170  storage.py  atomic  23 → 24 → 21 → 25 → 27
171  storage.py  __init__  50 → 53
172  storage.py  rows  60
173  storage.py  path  57
174  storage.py  rows  61 → 60
175  storage.py  __init__  54
176  storage.py  write  73
177  storage.py  path  57
178  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
179  storage.py  write  74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 73
180  storage.py  atomic  23 → 24 → 21 → 25 → 27
181  service.py  __init__  16 → 17
182  categories.py  __init__  7
183  service.py  __init__  18
184  budgets.py  __init__  8
185  service.py  __init__  19
186  transactions.py  __init__  23 → 24
187  service.py  __init__  20
188  recurring.py  __init__  13 → 14
189  service.py  __init__  21
190  csv_io.py  __init__  14 → 15
191  commands.py  execute  12 → 13 → 14
192  categories.py  names  11
193  storage.py  category_names  91
194  storage.py  rows  60
195  storage.py  path  57
196  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
197  storage.py  category_names  91
198  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
199  storage.py  category_names  91
200  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
201  storage.py  category_names  91
202  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
203  storage.py  category_names  91
204  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
205  storage.py  category_names  91
206  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
207  storage.py  category_names  91
208  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
209  storage.py  category_names  91
210  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
211  storage.py  category_names  91
212  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
213  storage.py  category_names  91
214  storage.py  rows  61 → 60
215  prompts.py  prompt  5 → 6 → 7
216  validation.py  day  7 → 8 → 9
217  prompts.py  prompt  8 → 9 → 11 → 12 → 13 → 15
218  validation.py  positive  24 → 26
219  prompts.py  prompt  16 → 17 → 18
220  transactions.py  add  42
221  categories.py  names  11
222  storage.py  category_names  91
223  storage.py  rows  60
224  storage.py  path  57
225  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
226  storage.py  category_names  91
227  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
228  storage.py  category_names  91
229  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
230  storage.py  category_names  91
231  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
232  storage.py  category_names  91
233  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
234  storage.py  category_names  91
235  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
236  storage.py  category_names  91
237  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
238  storage.py  category_names  91
239  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
240  storage.py  category_names  91
241  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
242  storage.py  category_names  91
243  storage.py  rows  61 → 60
244  models.py  create  44 → 46
245  validation.py  day  7 → 8 → 9
246  models.py  create  47
247  validation.py  positive  24 → 26
248  models.py  create  48
249  validation.py  tags  30 → 30 → 30
250  models.py  create  46
251  models.py  __post_init__  31
252  validation.py  day  7 → 8 → 9
253  models.py  __post_init__  32 → 34 → 36
254  validation.py  positive  24 → 26
255  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
256  transactions.py  add  43
257  transactions.py  insert_sorted  31
258  storage.py  reserve_ids  79 → 80
259  storage.py  rows  60
260  storage.py  path  57
261  storage.py  rows  61 → 60
262  storage.py  reserve_ids  82
263  storage.py  transactions  110
264  storage.py  rows  60
265  storage.py  path  57
266  storage.py  rows  61 → 60
267  storage.py  reserve_ids  86
268  validation.py  positive  24 → 26
269  storage.py  reserve_ids  87
270  storage.py  write  73
271  storage.py  path  57
272  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
273  storage.py  write  74 → 75 → 74 → 73
274  storage.py  atomic  23 → 24 → 21 → 25 → 27
275  storage.py  reserve_ids  88
276  transactions.py  insert_sorted  32 → 33 → 34 → 33 → 35
277  transactions.py  merge  18
278  storage.py  save  117
279  storage.py  write  73
280  storage.py  path  57
281  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
282  storage.py  write  74
283  models.py  __post_init__  31
284  validation.py  day  7 → 8 → 9
285  models.py  __post_init__  32 → 34 → 36
286  validation.py  positive  24 → 26
287  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
288  transactions.py  key  14
289  storage.py  transactions  110
290  storage.py  rows  60
291  storage.py  path  57
292  storage.py  rows  61 → 60
293  storage.py  write  75 → 74 → 73
294  storage.py  atomic  23 → 24 → 21 → 25 → 27
295  transactions.py  insert_sorted  36
296  cli.py  main  15
297  storage.py  exclusive  33
298  cli.py  main  17
~~~

</details>

<a id="run1"></a>

### 2. `list --limit 1`

가장 최근 한 건을 출력했다.

관련 원문 · [commands.py](#f7) · [transactions.py](#f19) · [validation.py](#f21) · [output.py](#f9) · [storage.py](#f20) · [models.py](#f12) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 95개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 16
  2  transactions.py  latest  27
  3  validation.py  positive  24 → 26
  4  output.py  table  27 → 32 → 35 → 36
  5  storage.py  transactions  110
  6  storage.py  rows  60
  7  storage.py  path  57
  8  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  9  storage.py  transactions  111 → 112
 10  models.py  __post_init__  31
 11  validation.py  day  7 → 8 → 9
 12  models.py  __post_init__  32 → 34 → 36
 13  validation.py  positive  24 → 26
 14  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 15  output.py  table  37 → 38
 16  output.py  line  33
 17  output.py  cell  28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30
 18  output.py  table  39
 19  output.py  line  33
 20  output.py  cell  28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30
 21  output.py  table  40 → 36
 22  storage.py  transactions  113
 23  storage.py  rows  69 → 60
 24  output.py  table  41
 25  cli.py  main  15
 26  storage.py  exclusive  33
 27  cli.py  main  17
~~~

</details>

<a id="run2"></a>

### 3. `search -q 점`

메모 점심에서 점이 일치해 한 건을 찾았다.

관련 원문 · [commands.py](#f7) · [output.py](#f9) · [transactions.py](#f19) · [storage.py](#f20) · [models.py](#f12) · [validation.py](#f21) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 104개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 18
  2  output.py  table  27 → 32 → 35 → 36
  3  transactions.py  search  77 → 79 → 81 → 83 → 85
  4  storage.py  transactions  110
  5  storage.py  rows  60
  6  storage.py  path  57
  7  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  8  storage.py  transactions  111 → 112
  9  models.py  __post_init__  31
 10  validation.py  day  7 → 8 → 9
 11  models.py  __post_init__  32 → 34 → 36
 12  validation.py  positive  24 → 26
 13  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 14  transactions.py  search  86 → 88 → 90 → 92 → 94
 15  output.py  table  37 → 38
 16  output.py  line  33
 17  output.py  cell  28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30
 18  output.py  table  39
 19  output.py  line  33
 20  output.py  cell  28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30 → 28 → 29 → 30
 21  output.py  table  40 → 36
 22  transactions.py  search  85
 23  storage.py  transactions  110
 24  storage.py  rows  61 → 60
 25  output.py  table  41
 26  cli.py  main  15
 27  storage.py  exclusive  33
 28  cli.py  main  17
~~~

</details>

<a id="run3"></a>

### 4. `budget set -month 2027-01 -amount 100000`

1월 예산 100,000원을 저장했다.

관련 원문 · [commands.py](#f7) · [validation.py](#f21) · [budgets.py](#f15) · [storage.py](#f20) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 82개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 22
  2  validation.py  month  16 → 17
  3  validation.py  day  7 → 8 → 9
  4  validation.py  month  20
  5  commands.py  execute  23 → 24
  6  budgets.py  set  14
  7  storage.py  budgets  97
  8  storage.py  rows  60
  9  storage.py  path  57
 10  storage.py  rows  61 → 60
 11  budgets.py  set  15
 12  validation.py  positive  24 → 26
 13  validation.py  month  16 → 17
 14  validation.py  day  7 → 8 → 9
 15  validation.py  month  20
 16  budgets.py  set  16
 17  storage.py  save_budgets  100
 18  storage.py  write  73
 19  storage.py  path  57
 20  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 21  storage.py  write  74 → 75 → 74 → 73
 22  storage.py  atomic  23 → 24 → 21 → 25 → 27
 23  commands.py  execute  25 → 26
 24  budgets.py  get  11
 25  storage.py  budgets  97
 26  storage.py  rows  60
 27  storage.py  path  57
 28  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 29  validation.py  month  16 → 17
 30  validation.py  day  7 → 8 → 9
 31  validation.py  month  20
 32  validation.py  positive  24 → 26
 33  storage.py  budgets  97
 34  storage.py  rows  61 → 60
 35  validation.py  month  16 → 17
 36  validation.py  day  7 → 8 → 9
 37  validation.py  month  20
 38  commands.py  execute  27
 39  cli.py  main  15
 40  storage.py  exclusive  33
 41  cli.py  main  17
~~~

</details>

<a id="run4"></a>

### 5. `budget show -month 2027-01`

다음 호출에서 같은 예산을 다시 읽었다.

관련 원문 · [commands.py](#f7) · [validation.py](#f21) · [budgets.py](#f15) · [storage.py](#f20) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 46개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 22
  2  validation.py  month  16 → 17
  3  validation.py  day  7 → 8 → 9
  4  validation.py  month  20
  5  commands.py  execute  23 → 26
  6  budgets.py  get  11
  7  storage.py  budgets  97
  8  storage.py  rows  60
  9  storage.py  path  57
 10  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 11  validation.py  month  16 → 17
 12  validation.py  day  7 → 8 → 9
 13  validation.py  month  20
 14  validation.py  positive  24 → 26
 15  storage.py  budgets  97
 16  storage.py  rows  61 → 60
 17  validation.py  month  16 → 17
 18  validation.py  day  7 → 8 → 9
 19  validation.py  month  20
 20  commands.py  execute  27
 21  cli.py  main  15
 22  storage.py  exclusive  33
 23  cli.py  main  17
~~~

</details>

<a id="run5"></a>

### 6. `summary -month 2027-01`

수입 0원, 지출 5,000원, 잔액 −5,000원, 사용률 5.0%가 나왔다.

관련 원문 · [commands.py](#f7) · [service.py](#f13) · [budgets.py](#f15) · [storage.py](#f20) · [validation.py](#f21) · [reports.py](#f18) · [transactions.py](#f19) · [models.py](#f12) · [output.py](#f9) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 120개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 20
  2  service.py  summary  24
  3  budgets.py  get  11
  4  storage.py  budgets  97
  5  storage.py  rows  60
  6  storage.py  path  57
  7  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  8  validation.py  month  16 → 17
  9  validation.py  day  7 → 8 → 9
 10  validation.py  month  20
 11  validation.py  positive  24 → 26
 12  storage.py  budgets  97
 13  storage.py  rows  61 → 60
 14  validation.py  month  16 → 17
 15  validation.py  day  7 → 8 → 9
 16  validation.py  month  20
 17  reports.py  summarize  33
 18  validation.py  month  16 → 17
 19  validation.py  day  7 → 8 → 9
 20  validation.py  month  20
 21  reports.py  summarize  34
 22  validation.py  positive  24 → 26
 23  reports.py  summarize  35 → 36
 24  validation.py  positive  24 → 26
 25  reports.py  summarize  37 → 38 → 39
 26  transactions.py  search  77 → 79 → 81 → 83 → 85
 27  storage.py  transactions  110
 28  storage.py  rows  60
 29  storage.py  path  57
 30  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 31  storage.py  transactions  111 → 112
 32  models.py  __post_init__  31
 33  validation.py  day  7 → 8 → 9
 34  models.py  __post_init__  32 → 34 → 36
 35  validation.py  positive  24 → 26
 36  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 37  transactions.py  search  86 → 88 → 90 → 92 → 94
 38  reports.py  summarize  40 → 42 → 45 → 39
 39  transactions.py  search  85
 40  storage.py  transactions  110
 41  storage.py  rows  61 → 60
 42  reports.py  summarize  46 → 47 → 46
 43  output.py  format_summary  9 → 10 → 12 → 13
 44  reports.py  balance  21
 45  output.py  format_summary  12 → 14 → 17
 46  reports.py  usage  25
 47  output.py  format_summary  18
 48  reports.py  excess  29
 49  output.py  format_summary  19 → 20 → 21 → 22 → 21 → 23
 50  cli.py  main  15
 51  storage.py  exclusive  33
 52  cli.py  main  17
~~~

</details>

<a id="run6"></a>

### 7. `update -id TX-000001 -amount 6000`

기존 거래번호를 유지하며 금액을 6,000원으로 바꿨다.

관련 원문 · [commands.py](#f7) · [transactions.py](#f19) · [storage.py](#f20) · [models.py](#f12) · [validation.py](#f21) · [categories.py](#f16) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 204개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 35 → 36 → 36 → 36 → 36 → 36 → 36 → 36 → 37
  2  transactions.py  update  59 → 61 → 63
  3  transactions.py  _find  46
  4  storage.py  transactions  110
  5  storage.py  rows  60
  6  storage.py  path  57
  7  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  8  storage.py  transactions  111 → 112
  9  models.py  __post_init__  31
 10  validation.py  day  7 → 8 → 9
 11  models.py  __post_init__  32 → 34 → 36
 12  validation.py  positive  24 → 26
 13  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 14  storage.py  transactions  113
 15  storage.py  rows  69 → 60
 16  transactions.py  _find  47 → 49
 17  transactions.py  update  64 → 65 → 66
 18  validation.py  positive  24 → 26
 19  transactions.py  update  67 → 69
 20  models.py  __post_init__  31
 21  validation.py  day  7 → 8 → 9
 22  models.py  __post_init__  32 → 34 → 36
 23  validation.py  positive  24 → 26
 24  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 25  transactions.py  update  70
 26  categories.py  names  11
 27  storage.py  category_names  91
 28  storage.py  rows  60
 29  storage.py  path  57
 30  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 31  storage.py  category_names  91
 32  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 33  storage.py  category_names  91
 34  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 35  storage.py  category_names  91
 36  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 37  storage.py  category_names  91
 38  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 39  storage.py  category_names  91
 40  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 41  storage.py  category_names  91
 42  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 43  storage.py  category_names  91
 44  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 45  storage.py  category_names  91
 46  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 47  storage.py  category_names  91
 48  storage.py  rows  61 → 60
 49  transactions.py  update  72
 50  transactions.py  _without  52
 51  transactions.py  merge  18
 52  storage.py  save  117
 53  storage.py  write  73
 54  storage.py  path  57
 55  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 56  storage.py  write  74
 57  transactions.py  key  14
 58  storage.py  transactions  110
 59  storage.py  rows  60
 60  storage.py  path  57
 61  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 62  storage.py  transactions  111 → 112
 63  models.py  __post_init__  31
 64  validation.py  day  7 → 8 → 9
 65  models.py  __post_init__  32 → 34 → 36
 66  validation.py  positive  24 → 26
 67  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 68  storage.py  transactions  110
 69  storage.py  rows  61 → 60
 70  storage.py  write  75 → 74 → 73
 71  storage.py  atomic  23 → 24 → 21 → 25 → 27
 72  commands.py  execute  38
 73  cli.py  main  15
 74  storage.py  exclusive  33
 75  cli.py  main  17
~~~

</details>

<a id="run7"></a>

### 8. `category add -name 간식`

간식 분류를 추가했다.

관련 원문 · [commands.py](#f7) · [categories.py](#f16) · [storage.py](#f20) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 125개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 29 → 32 → 33
  2  categories.py  change  14
  3  categories.py  names  11
  4  storage.py  category_names  91
  5  storage.py  rows  60
  6  storage.py  path  57
  7  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  8  storage.py  category_names  91
  9  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 10  storage.py  category_names  91
 11  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 12  storage.py  category_names  91
 13  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 14  storage.py  category_names  91
 15  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 16  storage.py  category_names  91
 17  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 18  storage.py  category_names  91
 19  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 20  storage.py  category_names  91
 21  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 22  storage.py  category_names  91
 23  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 24  storage.py  category_names  91
 25  storage.py  rows  61 → 60
 26  categories.py  change  15 → 17 → 18 → 20 → 30
 27  storage.py  save_categories  94
 28  storage.py  write  73
 29  storage.py  path  57
 30  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 31  storage.py  write  74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 73
 32  storage.py  atomic  23 → 24 → 21 → 25 → 27
 33  commands.py  execute  34
 34  cli.py  main  15
 35  storage.py  exclusive  33
 36  cli.py  main  17
~~~

</details>

<a id="run8"></a>

### 9. `category list`

간식이 목록에 나타났다.

관련 원문 · [commands.py](#f7) · [categories.py](#f16) · [storage.py](#f20) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 88개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 29 → 30
  2  categories.py  names  11
  3  storage.py  category_names  91
  4  storage.py  rows  60
  5  storage.py  path  57
  6  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  7  storage.py  category_names  91
  8  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  9  storage.py  category_names  91
 10  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 11  storage.py  category_names  91
 12  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 13  storage.py  category_names  91
 14  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 15  storage.py  category_names  91
 16  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 17  storage.py  category_names  91
 18  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 19  storage.py  category_names  91
 20  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 21  storage.py  category_names  91
 22  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 23  storage.py  category_names  91
 24  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 25  storage.py  category_names  91
 26  storage.py  rows  61 → 60
 27  cli.py  main  15
 28  storage.py  exclusive  33
 29  cli.py  main  17
~~~

</details>

<a id="run9"></a>

### 10. `category remove -name 간식`

사용하지 않은 분류를 제거했다. 거래의 간식 태그는 별개다.

관련 원문 · [commands.py](#f7) · [categories.py](#f16) · [storage.py](#f20) · [models.py](#f12) · [validation.py](#f21) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 171개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 29 → 32 → 33
  2  categories.py  change  14
  3  categories.py  names  11
  4  storage.py  category_names  91
  5  storage.py  rows  60
  6  storage.py  path  57
  7  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  8  storage.py  category_names  91
  9  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 10  storage.py  category_names  91
 11  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 12  storage.py  category_names  91
 13  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 14  storage.py  category_names  91
 15  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 16  storage.py  category_names  91
 17  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 18  storage.py  category_names  91
 19  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 20  storage.py  category_names  91
 21  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 22  storage.py  category_names  91
 23  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 24  storage.py  category_names  91
 25  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 26  storage.py  category_names  91
 27  storage.py  rows  61 → 60
 28  categories.py  change  15 → 17 → 21 → 22 → 24
 29  storage.py  transactions  110
 30  storage.py  rows  60
 31  storage.py  path  57
 32  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 33  storage.py  transactions  111 → 112
 34  models.py  __post_init__  31
 35  validation.py  day  7 → 8 → 9
 36  models.py  __post_init__  32 → 34 → 36
 37  validation.py  positive  24 → 26
 38  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 39  categories.py  change  24
 40  storage.py  transactions  110
 41  storage.py  rows  61 → 60
 42  categories.py  change  25 → 24
 43  storage.py  rules  103
 44  storage.py  rows  60
 45  storage.py  path  57
 46  storage.py  rows  61 → 60
 47  categories.py  change  27 → 30
 48  storage.py  save_categories  94
 49  storage.py  write  73
 50  storage.py  path  57
 51  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 52  storage.py  write  74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 73
 53  storage.py  atomic  23 → 24 → 21 → 25 → 27
 54  commands.py  execute  34
 55  cli.py  main  15
 56  storage.py  exclusive  33
 57  cli.py  main  17
~~~

</details>

<a id="run10"></a>

### 11. `export -month 2027-01 -out out.csv`

거래 한 건을 여섯 열의 CSV로 내보냈다.

관련 원문 · [commands.py](#f7) · [csv_io.py](#f11) · [storage.py](#f20) · [transactions.py](#f19) · [validation.py](#f21) · [models.py](#f12) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 86개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 35 → 39 → 42 → 43
  2  csv_io.py  export  21 → 23 → 25 → 26
  3  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
  4  csv_io.py  export  27 → 28 → 29
  5  transactions.py  search  77 → 79 → 81 → 82
  6  validation.py  month  16 → 17
  7  validation.py  day  7 → 8 → 9
  8  validation.py  month  20
  9  transactions.py  search  83 → 85
 10  storage.py  transactions  110
 11  storage.py  rows  60
 12  storage.py  path  57
 13  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 14  storage.py  transactions  111 → 112
 15  models.py  __post_init__  31
 16  validation.py  day  7 → 8 → 9
 17  models.py  __post_init__  32 → 34 → 36
 18  validation.py  positive  24 → 26
 19  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 20  transactions.py  search  86 → 88 → 90 → 92 → 94
 21  csv_io.py  export  30 → 31 → 29
 22  transactions.py  search  85
 23  storage.py  transactions  110
 24  storage.py  rows  61 → 60
 25  csv_io.py  export  26
 26  storage.py  atomic  23 → 24 → 21 → 25 → 27
 27  csv_io.py  export  32
 28  cli.py  main  15
 29  storage.py  exclusive  33
 30  cli.py  main  17
~~~

</details>

<a id="run11"></a>

### 12. `import -from out.csv`

같은 내용이 새 거래 한 건으로 추가됐다.

관련 원문 · [commands.py](#f7) · [csv_io.py](#f11) · [bulk.py](#f3) · [categories.py](#f16) · [storage.py](#f20) · [models.py](#f12) · [validation.py](#f21) · [transactions.py](#f19) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 498개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 35 → 39 → 42 → 44 → 45
  2  csv_io.py  load  18
  3  bulk.py  import_sorted  14 → 17 → 18 → 19 → 20
  4  csv_io.py  csv_items  35
  5  categories.py  names  11
  6  storage.py  category_names  91
  7  storage.py  rows  60
  8  storage.py  path  57
  9  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 10  storage.py  category_names  91
 11  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 12  storage.py  category_names  91
 13  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 14  storage.py  category_names  91
 15  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 16  storage.py  category_names  91
 17  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 18  storage.py  category_names  91
 19  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 20  storage.py  category_names  91
 21  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 22  storage.py  category_names  91
 23  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 24  storage.py  category_names  91
 25  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 26  storage.py  category_names  91
 27  storage.py  rows  61 → 60
 28  csv_io.py  csv_items  36 → 37 → 38 → 38 → 38 → 38 → 40 → 41 → 42 → 42 → 42 → 42 → 42 → 42 → 42 → 44
 29  models.py  create  44 → 46
 30  validation.py  day  7 → 8 → 9
 31  models.py  create  47
 32  validation.py  positive  24 → 26
 33  models.py  create  48
 34  validation.py  tags  30 → 30 → 30
 35  models.py  create  46
 36  models.py  __post_init__  31
 37  validation.py  day  7 → 8 → 9
 38  models.py  __post_init__  32 → 34 → 36
 39  validation.py  positive  24 → 26
 40  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 41  csv_io.py  csv_items  40 → 36
 42  bulk.py  import_sorted  21 → 22 → 23 → 24
 43  transactions.py  key  14
 44  bulk.py  import_sorted  25 → 26 → 31 → 32 → 33
 45  storage.py  __init__  49 → 50 → 51
 46  storage.py  path  57
 47  storage.py  __init__  52
 48  storage.py  write  73
 49  storage.py  path  57
 50  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 51  storage.py  write  74 → 73
 52  storage.py  atomic  23 → 24 → 21 → 25 → 27
 53  storage.py  __init__  50 → 51
 54  storage.py  path  57
 55  storage.py  __init__  52
 56  storage.py  write  73
 57  storage.py  path  57
 58  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 59  storage.py  write  74 → 73
 60  storage.py  atomic  23 → 24 → 21 → 25 → 27
 61  storage.py  __init__  50 → 51
 62  storage.py  path  57
 63  storage.py  __init__  52
 64  storage.py  write  73
 65  storage.py  path  57
 66  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 67  storage.py  write  74 → 73
 68  storage.py  atomic  23 → 24 → 21 → 25 → 27
 69  storage.py  __init__  50 → 51
 70  storage.py  path  57
 71  storage.py  __init__  52
 72  storage.py  write  73
 73  storage.py  path  57
 74  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 75  storage.py  write  74 → 73
 76  storage.py  atomic  23 → 24 → 21 → 25 → 27
 77  storage.py  __init__  50 → 51
 78  storage.py  path  57
 79  storage.py  __init__  52
 80  storage.py  write  73
 81  storage.py  path  57
 82  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 83  storage.py  write  74 → 73
 84  storage.py  atomic  23 → 24 → 21 → 25 → 27
 85  storage.py  __init__  50 → 53
 86  storage.py  rows  60
 87  storage.py  path  57
 88  storage.py  rows  61 → 60
 89  storage.py  __init__  54
 90  storage.py  write  73
 91  storage.py  path  57
 92  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 93  storage.py  write  74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 75 → 74 → 73
 94  storage.py  atomic  23 → 24 → 21 → 25 → 27
 95  bulk.py  import_sorted  34
 96  storage.py  save  117
 97  storage.py  write  73
 98  storage.py  path  57
 99  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
100  storage.py  write  74 → 75 → 74 → 73
101  storage.py  atomic  23 → 24 → 21 → 25 → 27
102  bulk.py  import_sorted  35 → 37 → 20 → 38 → 39 → 39 → 40
103  transactions.py  merge  18
104  transactions.py  insert_sorted  31
105  storage.py  reserve_ids  79 → 80
106  storage.py  rows  60
107  storage.py  path  57
108  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
109  storage.py  reserve_ids  81
110  validation.py  positive  24 → 26
111  storage.py  reserve_ids  80
112  storage.py  rows  61 → 60
113  storage.py  reserve_ids  82
114  storage.py  transactions  110
115  storage.py  rows  60
116  storage.py  path  57
117  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
118  storage.py  transactions  111 → 112
119  models.py  __post_init__  31
120  validation.py  day  7 → 8 → 9
121  models.py  __post_init__  32 → 34 → 36
122  validation.py  positive  24 → 26
123  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
124  storage.py  reserve_ids  83 → 84 → 85 → 82
125  storage.py  transactions  110
126  storage.py  rows  61 → 60
127  storage.py  reserve_ids  86
128  validation.py  positive  24 → 26
129  storage.py  reserve_ids  87
130  storage.py  write  73
131  storage.py  path  57
132  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
133  storage.py  write  74 → 75 → 74 → 73
134  storage.py  atomic  23 → 24 → 21 → 25 → 27
135  storage.py  reserve_ids  88
136  transactions.py  insert_sorted  32 → 33 → 34 → 33 → 35
137  transactions.py  merge  18
138  storage.py  save  117
139  storage.py  write  73
140  storage.py  path  57
141  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
142  storage.py  write  74
143  storage.py  transactions  110
144  storage.py  rows  60
145  storage.py  path  57
146  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
147  storage.py  transactions  111 → 112
148  models.py  __post_init__  31
149  validation.py  day  7 → 8 → 9
150  models.py  __post_init__  32 → 34 → 36
151  validation.py  positive  24 → 26
152  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
153  transactions.py  key  14
154  models.py  __post_init__  31
155  validation.py  day  7 → 8 → 9
156  models.py  __post_init__  32 → 34 → 36
157  validation.py  positive  24 → 26
158  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
159  transactions.py  key  14
160  storage.py  transactions  110
161  storage.py  rows  60
162  storage.py  path  57
163  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
164  storage.py  transactions  111 → 112
165  models.py  __post_init__  31
166  validation.py  day  7 → 8 → 9
167  models.py  __post_init__  32 → 34 → 36
168  validation.py  positive  24 → 26
169  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
170  transactions.py  key  14
171  storage.py  write  75 → 74
172  storage.py  transactions  110
173  storage.py  rows  61 → 60
174  storage.py  write  75 → 74
175  storage.py  transactions  110
176  storage.py  rows  61 → 60
177  storage.py  write  73
178  storage.py  atomic  23 → 24 → 21 → 25 → 27
179  transactions.py  insert_sorted  36
180  bulk.py  import_sorted  41 → 17
181  cli.py  main  15
182  storage.py  exclusive  33
183  cli.py  main  17
~~~

</details>

<a id="run12"></a>

### 13. `repeat add -day 31`

매월 31일, 월세 30,000원 규칙을 등록했다. 입력 순서는 `expense → rent → 30000 → 월세 → 정기`였다.

관련 원문 · [commands.py](#f7) · [categories.py](#f16) · [storage.py](#f20) · [prompts.py](#f10) · [validation.py](#f21) · [recurring.py](#f17) · [models.py](#f12) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 228개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 35 → 39 → 42 → 44 → 46 → 48 → 49 → 50
  2  categories.py  names  11
  3  storage.py  category_names  91
  4  storage.py  rows  60
  5  storage.py  path  57
  6  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  7  storage.py  category_names  91
  8  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  9  storage.py  category_names  91
 10  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 11  storage.py  category_names  91
 12  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 13  storage.py  category_names  91
 14  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 15  storage.py  category_names  91
 16  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 17  storage.py  category_names  91
 18  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 19  storage.py  category_names  91
 20  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 21  storage.py  category_names  91
 22  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 23  storage.py  category_names  91
 24  storage.py  rows  61 → 60
 25  prompts.py  prompt  5 → 6 → 8 → 9 → 11 → 12 → 13 → 15
 26  validation.py  positive  24 → 26
 27  prompts.py  prompt  16 → 17 → 18
 28  recurring.py  register  27 → 29
 29  categories.py  names  11
 30  storage.py  category_names  91
 31  storage.py  rows  60
 32  storage.py  path  57
 33  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 34  storage.py  category_names  91
 35  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 36  storage.py  category_names  91
 37  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 38  storage.py  category_names  91
 39  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 40  storage.py  category_names  91
 41  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 42  storage.py  category_names  91
 43  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 44  storage.py  category_names  91
 45  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 46  storage.py  category_names  91
 47  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 48  storage.py  category_names  91
 49  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 50  storage.py  category_names  91
 51  storage.py  rows  61 → 60
 52  models.py  create  44 → 46
 53  validation.py  day  7 → 8 → 9
 54  models.py  create  47
 55  validation.py  positive  24 → 26
 56  models.py  create  48
 57  validation.py  tags  30 → 30
 58  models.py  create  46
 59  models.py  __post_init__  31
 60  validation.py  day  7 → 8 → 9
 61  models.py  __post_init__  32 → 34 → 36
 62  validation.py  positive  24 → 26
 63  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39
 64  recurring.py  register  30 → 31 → 30 → 32
 65  recurring.py  rules  17
 66  storage.py  rules  103
 67  storage.py  rows  60
 68  storage.py  path  57
 69  storage.py  rows  61 → 60
 70  storage.py  save_rules  107
 71  storage.py  write  73
 72  storage.py  path  57
 73  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 74  storage.py  write  74 → 75 → 74 → 73
 75  storage.py  atomic  23 → 24 → 21 → 25 → 27
 76  recurring.py  register  33
 77  cli.py  main  15
 78  storage.py  exclusive  33
 79  cli.py  main  17
~~~

</details>

<a id="run13"></a>

### 14. `repeat list`

등록한 규칙 1개가 나타났다.

관련 원문 · [commands.py](#f7) · [recurring.py](#f17) · [storage.py](#f20) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 38개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 35 → 39 → 42 → 44 → 46 → 48 → 49 → 51 → 53 → 57
  2  recurring.py  rules  17
  3  storage.py  rules  103
  4  storage.py  rows  60
  5  storage.py  path  57
  6  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  7  storage.py  rules  104 → 103
  8  storage.py  rows  61 → 60
  9  commands.py  execute  58 → 59 → 58 → 60
 10  cli.py  main  15
 11  storage.py  exclusive  33
 12  cli.py  main  17
~~~

</details>

<a id="run14"></a>

### 15. `repeat run -month 2027-02`

평년 2월에 맞춰 28일 거래 한 건을 만들었다.

관련 원문 · [commands.py](#f7) · [recurring.py](#f17) · [validation.py](#f21) · [storage.py](#f20) · [transactions.py](#f19) · [models.py](#f12) · [categories.py](#f16) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 422개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 35 → 39 → 42 → 44 → 46 → 48 → 49 → 51 → 52
  2  recurring.py  generate  36
  3  validation.py  month  16 → 17
  4  validation.py  day  7 → 8 → 9
  5  validation.py  month  20
  6  recurring.py  generate  37
  7  recurring.py  rules  17
  8  storage.py  rules  103
  9  storage.py  rows  60
 10  storage.py  path  57
 11  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 12  storage.py  rules  104 → 103
 13  storage.py  rows  61 → 60
 14  recurring.py  generate  37 → 38
 15  transactions.py  generated  39
 16  storage.py  transactions  110
 17  storage.py  rows  60
 18  storage.py  path  57
 19  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 20  storage.py  transactions  111 → 112
 21  models.py  __post_init__  31
 22  validation.py  day  7 → 8 → 9
 23  models.py  __post_init__  32 → 34 → 36
 24  validation.py  positive  24 → 26
 25  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 26  transactions.py  generated  39
 27  storage.py  transactions  110
 28  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 29  storage.py  transactions  111 → 112
 30  models.py  __post_init__  31
 31  validation.py  day  7 → 8 → 9
 32  models.py  __post_init__  32 → 34 → 36
 33  validation.py  positive  24 → 26
 34  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 35  transactions.py  generated  39
 36  storage.py  transactions  110
 37  storage.py  rows  61 → 60
 38  recurring.py  generate  40
 39  categories.py  names  11
 40  storage.py  category_names  91
 41  storage.py  rows  60
 42  storage.py  path  57
 43  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 44  storage.py  category_names  91
 45  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 46  storage.py  category_names  91
 47  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 48  storage.py  category_names  91
 49  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 50  storage.py  category_names  91
 51  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 52  storage.py  category_names  91
 53  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 54  storage.py  category_names  91
 55  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 56  storage.py  category_names  91
 57  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 58  storage.py  category_names  91
 59  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 60  storage.py  category_names  91
 61  storage.py  rows  61 → 60
 62  recurring.py  generate  41 → 42 → 43 → 45 → 46 → 44 → 48
 63  models.py  create  44 → 46
 64  validation.py  day  7 → 8 → 9
 65  models.py  create  47
 66  validation.py  positive  24 → 26
 67  models.py  create  48
 68  validation.py  tags  30 → 30
 69  models.py  create  46
 70  models.py  __post_init__  31
 71  validation.py  day  7 → 8 → 9
 72  models.py  __post_init__  32 → 34 → 36
 73  validation.py  positive  24 → 26
 74  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39
 75  recurring.py  generate  42 → 49 → 50
 76  transactions.py  key  14
 77  transactions.py  insert_sorted  31
 78  storage.py  reserve_ids  79 → 80
 79  storage.py  rows  60
 80  storage.py  path  57
 81  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 82  storage.py  reserve_ids  81
 83  validation.py  positive  24 → 26
 84  storage.py  reserve_ids  80
 85  storage.py  rows  61 → 60
 86  storage.py  reserve_ids  82
 87  storage.py  transactions  110
 88  storage.py  rows  60
 89  storage.py  path  57
 90  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 91  storage.py  transactions  111 → 112
 92  models.py  __post_init__  31
 93  validation.py  day  7 → 8 → 9
 94  models.py  __post_init__  32 → 34 → 36
 95  validation.py  positive  24 → 26
 96  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 97  storage.py  reserve_ids  83 → 84 → 85 → 82
 98  storage.py  transactions  110
 99  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
100  storage.py  transactions  111 → 112
101  models.py  __post_init__  31
102  validation.py  day  7 → 8 → 9
103  models.py  __post_init__  32 → 34 → 36
104  validation.py  positive  24 → 26
105  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
106  storage.py  reserve_ids  83 → 84 → 85 → 82
107  storage.py  transactions  110
108  storage.py  rows  61 → 60
109  storage.py  reserve_ids  86
110  validation.py  positive  24 → 26
111  storage.py  reserve_ids  87
112  storage.py  write  73
113  storage.py  path  57
114  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
115  storage.py  write  74 → 75 → 74 → 73
116  storage.py  atomic  23 → 24 → 21 → 25 → 27
117  storage.py  reserve_ids  88
118  transactions.py  insert_sorted  32 → 33 → 34 → 33 → 35
119  transactions.py  merge  18
120  storage.py  save  117
121  storage.py  write  73
122  storage.py  path  57
123  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
124  storage.py  write  74
125  models.py  __post_init__  31
126  validation.py  day  7 → 8 → 9
127  models.py  __post_init__  32 → 34 → 36
128  validation.py  positive  24 → 26
129  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39
130  transactions.py  key  14
131  storage.py  transactions  110
132  storage.py  rows  60
133  storage.py  path  57
134  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
135  storage.py  transactions  111 → 112
136  models.py  __post_init__  31
137  validation.py  day  7 → 8 → 9
138  models.py  __post_init__  32 → 34 → 36
139  validation.py  positive  24 → 26
140  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
141  transactions.py  key  14
142  storage.py  write  75 → 74 → 75 → 74
143  storage.py  transactions  110
144  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
145  storage.py  transactions  111 → 112
146  models.py  __post_init__  31
147  validation.py  day  7 → 8 → 9
148  models.py  __post_init__  32 → 34 → 36
149  validation.py  positive  24 → 26
150  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
151  storage.py  write  75 → 74
152  storage.py  transactions  110
153  storage.py  rows  61 → 60
154  storage.py  write  73
155  storage.py  atomic  23 → 24 → 21 → 25 → 27
156  transactions.py  insert_sorted  36
157  recurring.py  generate  51
158  cli.py  main  15
159  storage.py  exclusive  33
160  cli.py  main  17
~~~

</details>

<a id="run15"></a>

### 16. `repeat run -month 2027-02`

두 번째 실행에서는 이미 생성한 월이어서 추가 0건이었다.

관련 원문 · [commands.py](#f7) · [recurring.py](#f17) · [validation.py](#f21) · [storage.py](#f20) · [transactions.py](#f19) · [models.py](#f12) · [categories.py](#f16) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 205개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 35 → 39 → 42 → 44 → 46 → 48 → 49 → 51 → 52
  2  recurring.py  generate  36
  3  validation.py  month  16 → 17
  4  validation.py  day  7 → 8 → 9
  5  validation.py  month  20
  6  recurring.py  generate  37
  7  recurring.py  rules  17
  8  storage.py  rules  103
  9  storage.py  rows  60
 10  storage.py  path  57
 11  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 12  storage.py  rules  104 → 103
 13  storage.py  rows  61 → 60
 14  recurring.py  generate  37 → 38
 15  transactions.py  generated  39
 16  storage.py  transactions  110
 17  storage.py  rows  60
 18  storage.py  path  57
 19  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 20  storage.py  transactions  111 → 112
 21  models.py  __post_init__  31
 22  validation.py  day  7 → 8 → 9
 23  models.py  __post_init__  32 → 34 → 36
 24  validation.py  positive  24 → 26
 25  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39
 26  transactions.py  generated  39
 27  storage.py  transactions  110
 28  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 29  storage.py  transactions  111 → 112
 30  models.py  __post_init__  31
 31  validation.py  day  7 → 8 → 9
 32  models.py  __post_init__  32 → 34 → 36
 33  validation.py  positive  24 → 26
 34  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 35  transactions.py  generated  39
 36  storage.py  transactions  110
 37  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 38  storage.py  transactions  111 → 112
 39  models.py  __post_init__  31
 40  validation.py  day  7 → 8 → 9
 41  models.py  __post_init__  32 → 34 → 36
 42  validation.py  positive  24 → 26
 43  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 44  transactions.py  generated  39
 45  storage.py  transactions  110
 46  storage.py  rows  61 → 60
 47  recurring.py  generate  39 → 38 → 40
 48  categories.py  names  11
 49  storage.py  category_names  91
 50  storage.py  rows  60
 51  storage.py  path  57
 52  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 53  storage.py  category_names  91
 54  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 55  storage.py  category_names  91
 56  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 57  storage.py  category_names  91
 58  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 59  storage.py  category_names  91
 60  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 61  storage.py  category_names  91
 62  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 63  storage.py  category_names  91
 64  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 65  storage.py  category_names  91
 66  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 67  storage.py  category_names  91
 68  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 69  storage.py  category_names  91
 70  storage.py  rows  61 → 60
 71  recurring.py  generate  41 → 42 → 49 → 51
 72  cli.py  main  15
 73  storage.py  exclusive  33
 74  cli.py  main  17
~~~

</details>

<a id="run16"></a>

### 17. `repeat remove -id RID`

규칙만 삭제하고 만들어 둔 거래는 남겼다.

관련 원문 · [commands.py](#f7) · [recurring.py](#f17) · [storage.py](#f20) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 56개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 35 → 39 → 42 → 44 → 46 → 48 → 49 → 51 → 53 → 54
  2  recurring.py  remove  20
  3  recurring.py  rules  17
  4  storage.py  rules  103
  5  storage.py  rows  60
  6  storage.py  path  57
  7  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  8  storage.py  rules  104 → 103
  9  storage.py  rows  61 → 60
 10  recurring.py  remove  21 → 21 → 22 → 24
 11  storage.py  save_rules  107
 12  storage.py  write  73
 13  storage.py  path  57
 14  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 15  storage.py  write  74 → 73
 16  storage.py  atomic  23 → 24 → 21 → 25 → 27
 17  commands.py  execute  55
 18  cli.py  main  15
 19  storage.py  exclusive  33
 20  cli.py  main  17
~~~

</details>

<a id="run17"></a>

### 18. `backup`

검사한 ZIP이 임시 폴더에 만들어졌다.

관련 원문 · [commands.py](#f7) · [service.py](#f13) · [backup.py](#f2) · [storage.py](#f20) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 53개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 35 → 39 → 42 → 44 → 46 → 47
  2  service.py  backup  27
  3  backup.py  backup  12 → 13 → 14 → 15 → 16 → 15 → 17 → 18 → 19 → 20
  4  storage.py  path  57 → 57
  5  backup.py  backup  19 → 20
  6  storage.py  path  57 → 57
  7  backup.py  backup  19 → 20
  8  storage.py  path  57 → 57
  9  backup.py  backup  19 → 20
 10  storage.py  path  57 → 57
 11  backup.py  backup  19 → 20
 12  storage.py  path  57 → 57
 13  backup.py  backup  19 → 18 → 21 → 22 → 21 → 24 → 26 → 27
 14  cli.py  main  15
 15  storage.py  exclusive  33
 16  cli.py  main  17
~~~

</details>

<a id="run18"></a>

### 19. `delete -id TX-000001`

첫 거래번호를 삭제했다.

관련 원문 · [commands.py](#f7) · [transactions.py](#f19) · [storage.py](#f20) · [models.py](#f12) · [validation.py](#f21) · [cli.py](#f4)

<details>
<summary>실행 순서 펼치기 · 204개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 35 → 39 → 40
  2  transactions.py  delete  55
  3  transactions.py  _find  46
  4  storage.py  transactions  110
  5  storage.py  rows  60
  6  storage.py  path  57
  7  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  8  storage.py  transactions  111 → 112
  9  models.py  __post_init__  31
 10  validation.py  day  7 → 8 → 9
 11  models.py  __post_init__  32 → 34 → 36
 12  validation.py  positive  24 → 26
 13  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39
 14  storage.py  transactions  110
 15  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 16  storage.py  transactions  111 → 112
 17  models.py  __post_init__  31
 18  validation.py  day  7 → 8 → 9
 19  models.py  __post_init__  32 → 34 → 36
 20  validation.py  positive  24 → 26
 21  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 22  storage.py  transactions  110
 23  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 24  storage.py  transactions  111 → 112
 25  models.py  __post_init__  31
 26  validation.py  day  7 → 8 → 9
 27  models.py  __post_init__  32 → 34 → 36
 28  validation.py  positive  24 → 26
 29  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 30  storage.py  transactions  113
 31  storage.py  rows  69 → 60
 32  transactions.py  _find  47 → 49
 33  transactions.py  delete  56
 34  transactions.py  _without  52
 35  storage.py  save  117
 36  storage.py  write  73
 37  storage.py  path  57
 38  storage.py  atomic  18 → 19 → 18 → 20 → 21 → 22
 39  storage.py  write  74
 40  storage.py  transactions  110
 41  storage.py  rows  60
 42  storage.py  path  57
 43  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 44  storage.py  transactions  111 → 112
 45  models.py  __post_init__  31
 46  validation.py  day  7 → 8 → 9
 47  models.py  __post_init__  32 → 34 → 36
 48  validation.py  positive  24 → 26
 49  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39
 50  storage.py  write  75 → 74
 51  storage.py  transactions  110
 52  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 53  storage.py  transactions  111 → 112
 54  models.py  __post_init__  31
 55  validation.py  day  7 → 8 → 9
 56  models.py  __post_init__  32 → 34 → 36
 57  validation.py  positive  24 → 26
 58  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 59  storage.py  write  75 → 74
 60  storage.py  transactions  110
 61  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 62  storage.py  transactions  111 → 112
 63  models.py  __post_init__  31
 64  validation.py  day  7 → 8 → 9
 65  models.py  __post_init__  32 → 34 → 36
 66  validation.py  positive  24 → 26
 67  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 68  storage.py  transactions  110
 69  storage.py  rows  61 → 60
 70  storage.py  write  73
 71  storage.py  atomic  23 → 24 → 21 → 25 → 27
 72  commands.py  execute  41
 73  cli.py  main  15
 74  storage.py  exclusive  33
 75  cli.py  main  17
~~~

</details>

<a id="run19"></a>

### 20. `delete -id TX-000001`

같은 번호를 다시 지우려 하자 없는 데이터 안내와 힌트를 출력했다.

관련 원문 · [commands.py](#f7) · [transactions.py](#f19) · [storage.py](#f20) · [models.py](#f12) · [validation.py](#f21) · [cli.py](#f4) · [errors.py](#f8)

<details>
<summary>실행 순서 펼치기 · 76개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 15 → 17 → 19 → 21 → 28 → 35 → 39 → 40
  2  transactions.py  delete  55
  3  transactions.py  _find  46
  4  storage.py  transactions  110
  5  storage.py  rows  60
  6  storage.py  path  57
  7  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  8  storage.py  transactions  111 → 112
  9  models.py  __post_init__  31
 10  validation.py  day  7 → 8 → 9
 11  models.py  __post_init__  32 → 34 → 36
 12  validation.py  positive  24 → 26
 13  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39
 14  storage.py  transactions  110
 15  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 16  storage.py  transactions  111 → 112
 17  models.py  __post_init__  31
 18  validation.py  day  7 → 8 → 9
 19  models.py  __post_init__  32 → 34 → 36
 20  validation.py  positive  24 → 26
 21  models.py  __post_init__  37 → 37 → 37 → 37 → 37 → 39 → 39 → 39
 22  storage.py  transactions  110
 23  storage.py  rows  61 → 60
 24  transactions.py  _find  47 → 48
 25  cli.py  main  15
 26  storage.py  exclusive  33
 27  errors.py  wrapper  11 → 12 → 13 → 14
~~~

</details>

<a id="run20"></a>

### 21. `add`

2027년 2월 29일은 없어 금액 입력 전에 날짜 오류가 발생했다. 입력 순서는 `2027-02-29`였다.

관련 원문 · [commands.py](#f7) · [categories.py](#f16) · [storage.py](#f20) · [prompts.py](#f10) · [validation.py](#f21) · [cli.py](#f4) · [errors.py](#f8)

<details>
<summary>실행 순서 펼치기 · 86개 줄 이벤트</summary>

~~~text
  1  commands.py  execute  12 → 13 → 14
  2  categories.py  names  11
  3  storage.py  category_names  91
  4  storage.py  rows  60
  5  storage.py  path  57
  6  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  7  storage.py  category_names  91
  8  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
  9  storage.py  category_names  91
 10  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 11  storage.py  category_names  91
 12  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 13  storage.py  category_names  91
 14  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 15  storage.py  category_names  91
 16  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 17  storage.py  category_names  91
 18  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 19  storage.py  category_names  91
 20  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 21  storage.py  category_names  91
 22  storage.py  rows  61 → 62 → 64 → 65 → 66 → 68
 23  storage.py  category_names  91
 24  storage.py  rows  61 → 60
 25  prompts.py  prompt  5 → 6 → 7
 26  validation.py  day  7 → 8 → 10 → 11 → 12
 27  cli.py  main  15
 28  storage.py  exclusive  33
 29  errors.py  wrapper  11 → 12 → 13 → 14
~~~

</details>

## 9. 스스로 설명해 보기

**왜 금액을 두 번 확인하나요?** 입력 단계는 잘못된 값을 사용자에게 일찍 알려 준다. 거래 객체의 검사는 CSV, 저장 파일 복원, 수정 등 입력 화면을 거치지 않는 길에서도 잘못된 값이 들어오지 않게 한다.

**왜 add로 만든 번호와 repeat add로 만든 번호가 다르나요?** TX-는 이미 기록한 거래 한 건이다. R-는 앞으로 어느 날 어떤 거래를 만들지 나타내는 규칙이다. 1개 규칙으로 여러 달에 서로 다른 거래번호를 만들 수 있다.

**왜 사용자 입력을 바꿔도 계산 테스트가 가능한가요?** 집계 함수는 화면에서 값을 묻지 않는다. 이미 만들어진 거래를 받아 MonthlyReport를 반환한다. 계산 공식이 맞는지는 tests/test_services.py에서, 화면 문구까지 맞는지는 tests/test_app.py에서 확인한다.

**어떻게 다시 검증하나요?** 프로젝트 최상위 폴더에서 다음 명령을 실행한다. 테스트는 각자 임시 폴더를 쓰므로 실제 거래 내역을 대상으로 하지 않는다.

```powershell
python -m unittest discover -v
```

[처음으로](#basics) · [함수 찾기](#directory) · [실행 기록](#runtime)
