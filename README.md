# 판매 기록 CSV 점검·보고서 (과제 2)

판매 기록 CSV를 검사하고, 품목별 매출·총 매출·평균을 보고서(report.txt)로 저장합니다.

- Python 3.10 이상, 외부 패키지 없음 (requirements.txt 불필요)
- 모든 파일이 한 폴더에 있습니다. 명령은 이 폴더에서 실행합니다. 윈도에서 `python`이 안 되면 `py`를 씁니다.

## 파일

| 파일 | 내용 |
|---|---|
| sales.csv | 정상 자료 (품목,분류,수량,단가) |
| sales_bad.csv | 잘못된 값과 빈 줄이 섞인 자료 |
| sales_old.csv | 작년 장부 양식 (상품명,종류,개수,가격) |
| step1_main.py | 1단계: 구조 개선 전 (함수 하나) |
| step2_main.py, step2_adapters.py | 2단계: 구조 개선 후 (역할별 함수 + Adapter 패턴) |
| step3_main.py, step3_adapters.py | 3단계: 작년 양식 추가 (step3_adapters.py에 클래스 추가·등록, step3_main.py는 불러오는 파일 이름만 다름) |
| test_all.py | 검사 코드 (세 단계를 같은 입력으로 비교) |
| test_result.txt | 검사 실행 결과 |
| .github/workflows/test.yml | GitHub Actions 설정 (저장소에 올릴 때마다 test_all.py 자동 실행) |

## 예시 데이터 손계산 (예상 결과의 근거)

sales.csv (줄 번호는 머리글이 1번):

| 줄 | 품목 | 수량 × 단가 | 매출 |
|---|---|---|---|
| 2 | 아메리카노 | 3 × 1500 | 4500 |
| 3 | 초코파이 | 5 × 500 | 2500 |
| 4 | 컵라면 | 4 × 1200 | 4800 |
| 5 | 아메리카노 | 2 × 1500 | 3000 |
| 6 | 오렌지주스 | 2 × 1300 | 2600 |
| | **합계** | 5줄 | **17400** (평균 17400 ÷ 5 = 3480.0) |

- 음료만: 4500 + 3000 + 2600 = 10100, 평균 10100 ÷ 3 = 3366.7
- sales_bad.csv: 통과하는 줄은 2줄(3 × 1500 = 4500)과 6줄(2 × 500 = 1000)뿐 → 5500, 제외 4·5·7·8줄 (3줄은 빈 줄)
- sales_old.csv: sales.csv와 같은 내용이라 합계 17400

## 실행

```
python step1_main.py sales.csv          # 1단계(개선 전)
python step2_main.py sales.csv          # 2단계 전체
python step2_main.py sales.csv 음료     # 분류 필터
python step3_main.py sales_old.csv      # 작년 양식 (3단계만 가능)
```
결과는 화면에 나오고 현재 폴더의 report.txt에 저장됩니다. 종료 코드는 정상 0, 오류(파일 이름 없음·파일 없음·모르는 양식) 1이며 오류일 때는 report.txt를 만들지 않습니다.

검사 규칙: 품목·분류는 비어 있으면 안 되고, 수량은 1 이상 정수, 단가는 0 이상 정수여야 합니다. 하나라도 어긋나거나 값이 빠진 줄은 집계에서 빼고 실제 CSV 줄 번호(머리글이 1번 줄, 빈 줄도 셈)를 보고서에 적습니다.

## 검사

```
python test_all.py
```
정상 입력, 필터, 경계(필터 결과 없음), 잘못된 값과 빈 줄, 없는 파일, 파일 이름 없음, 작년 양식을 검사합니다. 단계마다 빈 작업 폴더에서 실행해 화면 출력·종료 코드·report.txt를 비교하고, 결과를 test_result.txt에 저장합니다. 마지막 줄이 `실패: 0`이면 통과입니다.

결과 파일 맨 위에는 실행 시각, Python 버전, 검사한 각 파일의 SHA-256(앞 16자리)이 적혀 있어 어떤 코드로 만든 결과인지 확인할 수 있습니다. 실패가 하나라도 있으면 test_all.py는 종료 코드 1로 끝납니다.

## 자동 실행 (GitHub Actions)

`.github/workflows/test.yml`이 있어서, GitHub 저장소에 코드를 올릴 때마다 GitHub 서버(Ubuntu, Python 3.12)가 `python test_all.py`를 직접 실행합니다. 저장소의 Actions 탭에서 실행 기록과 출력 전체를 볼 수 있고, 초록 체크(✓)면 모든 검사 통과입니다.
