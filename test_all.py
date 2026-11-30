# 검사 코드: 세 단계를 같은 입력으로 실행해 예상 결과와 비교하고, 결과를 test_result.txt에 저장한다.
# 실행: python test_all.py
# 단계마다 따로 만든 빈 작업 폴더에서 실행해서, 화면 출력·종료 코드·저장된 report.txt를 모두 비교한다.
import datetime, hashlib, os, platform, subprocess, sys, tempfile  # noqa: E401

ROOT = os.path.dirname(os.path.abspath(__file__))
STEPS = ["step1_main.py", "step2_main.py", "step3_main.py"]

# (상황, 입력, 예상 종료 코드, 예상 문장 목록 — 모두 출력에 있어야 함)
CASES = [
    ("정상 입력", ["sales.csv"], 0, ["총 매출: 17400원", "평균: 3480.0원"]),
    ("정상 + 필터", ["sales.csv", "음료"], 0, ["총 매출: 10100원", "평균: 3366.7원"]),
    ("경계: 필터 결과 없음", ["sales.csv", "문구"], 0, ["총 매출: 0원", "평균: 0.0원", "제외된 줄: 없음"]),
    ("잘못된 값 + 빈 줄", ["sales_bad.csv"], 0, ["총 매출: 5500원", "제외된 줄: 4, 5, 7, 8"]),  # 3번 줄은 빈 줄, 8번 줄은 품목 빈칸
    ("없는 파일", ["없음.csv"], 1, ["오류: 파일 없음"]),
    ("파일 이름 없음", [], 1, ["사용법: python 프로그램.py CSV파일 [분류]"]),
]
# 기능 변경: 작년 양식은 1·2단계에선 오류, 3단계에선 정상이어야 한다.
NEW_ARGS = ["sales_old.csv"]
NEW_EXPECT = {"step1_main.py": (1, "오류: 모르는 양식"), "step2_main.py": (1, "오류: 모르는 양식"),
              "step3_main.py": (0, "총 매출: 17400원")}


def run(step, args):
    """빈 작업 폴더에서 실행 → (종료 코드, 화면 출력, report.txt 내용 또는 None)"""
    work = tempfile.mkdtemp()
    script = os.path.join(ROOT, step)
    paths = [os.path.join(ROOT, args[0])] + args[1:] if args else []
    env = dict(os.environ, PYTHONIOENCODING="utf-8")  # 윈도에서도 한글이 안 깨지게
    r = subprocess.run([sys.executable, script] + paths, cwd=work,
                       capture_output=True, text=True, encoding="utf-8", env=env)
    report = os.path.join(work, "report.txt")
    saved = open(report, encoding="utf-8").read() if os.path.exists(report) else None
    return r.returncode, r.stdout.strip(), saved


log = []
fails = 0
for name, args, code, expect in CASES:
    results = [run(step, args) for step in STEPS]
    ok = all(c == code and all(e in out for e in expect) for c, out, saved in results)
    saved_ok = all((saved == out) if code == 0 else (saved is None) for c, out, saved in results)
    same = results[0] == results[1] == results[2]
    passed = ok and saved_ok and same
    fails += not passed
    c, out, saved = results[0]
    log.append(f"[{'PASS' if passed else 'FAIL'}] {name} — 입력: {' '.join(args) or '(없음)'}")
    log.append(f"  예상: 종료 코드 {code}, " + ", ".join(f"'{e}'" for e in expect))
    log.append(f"  실제: 종료 코드 {c}, 출력 마지막 줄들: {' / '.join(out.splitlines()[-3:])}")
    log.append(f"  report.txt: {'저장됨(화면 출력과 같음)' if saved == out else '저장 안 됨' if saved is None else '내용 다름'}")
    log.append(f"  1·2·3단계 종료 코드·출력·저장 파일 모두 같음: {same}")

for step in STEPS:
    code, expect = NEW_EXPECT[step]
    c, out, saved = run(step, NEW_ARGS)
    saved_ok = (saved == out) if code == 0 else (saved is None)
    passed = c == code and expect in out and saved_ok
    if code == 0:  # 정상 처리되는 단계는 기본 양식(sales.csv) 보고서 전체와 글자까지 같아야 함
        same_report = out == run(step, ["sales.csv"])[1]
        passed = passed and same_report
    fails += not passed
    log.append(f"[{'PASS' if passed else 'FAIL'}] 작년 양식 ({step}) — 예상: 종료 코드 {code}, '{expect}' / "
               f"실제: 종료 코드 {c}, '{out.splitlines()[-3] if c == 0 else out}', "
               f"report.txt {'저장됨(화면 출력과 같음)' if saved == out else '저장 안 됨' if saved is None else '내용 다름'}"
               + (f", sales.csv 보고서 전체와 같음: {same_report}" if code == 0 else ""))

log.append(f"실패: {fails}")

# 실행 환경과 검사한 파일의 SHA-256을 함께 남겨, 이 기록이 어떤 코드로 만든 결과인지 확인할 수 있게 한다.
env = [f"실행 시각: {datetime.datetime.now().isoformat(timespec='seconds')}",
       f"Python {platform.python_version()} / {platform.system()} {platform.release()}"]
for name in sorted(os.listdir(ROOT)):
    if name.endswith((".py", ".csv")):
        digest = hashlib.sha256(open(os.path.join(ROOT, name), "rb").read()).hexdigest()
        env.append(f"SHA-256 {digest[:16]}  {name}")
text = "\n".join(env + [""] + log)
print(text)
with open(os.path.join(ROOT, "test_result.txt"), "w", encoding="utf-8") as f:
    f.write(text + "\n")
sys.exit(1 if fails else 0)  # 실패가 있으면 종료 코드 1 (GitHub Actions에서 빨간 X로 표시)
