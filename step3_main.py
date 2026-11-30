# 3단계: 기능 변경 후 — step2_main.py와 같고, step3_adapters.py에 새 양식만 추가했다.
# 실행: python step3_main.py sales.csv [분류]
import csv
import os
import sys

from step3_adapters import pick_adapter


def read_csv(path):
    """입력: CSV를 읽어 (실제 줄 번호, 표준 이름 행) 목록을 돌려준다."""
    with open(path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        adapter = pick_adapter(reader.fieldnames or [])
        if adapter is None:
            return None
        return [(reader.line_num, adapter.convert(row)) for row in reader]


def check_row(row):
    """처리 1: 한 행 검사. 올바르면 (수량, 단가), 잘못되면 None."""
    if not row["품목"] or not row["분류"]:  # 빈 값 검사
        return None
    try:
        qty, price = int(row["수량"]), int(row["단가"])
    except (ValueError, TypeError):
        return None
    if qty < 1 or price < 0:
        return None
    return qty, price


def summarize(rows, category):
    """처리 2: 필터 + 품목별 합계. (합계표, 제외된 줄, 건수)"""
    totals, bad, count = {}, [], 0
    for line, row in rows:
        checked = check_row(row)
        if checked is None:
            bad.append(line)
            continue
        if category and row["분류"] != category:
            continue
        qty, price = checked
        q, s = totals.get(row["품목"], (0, 0))
        totals[row["품목"]] = (q + qty, s + qty * price)
        count += 1
    return totals, bad, count


def make_report(totals, bad, count, category):
    """출력: 보고서 글 만들기."""
    total = sum(s for q, s in totals.values())
    lines = ["분류: " + (category or "전체")]
    for name, (q, s) in sorted(totals.items(), key=lambda x: -x[1][1]):
        lines.append(f"{name}: {q}개, {s}원")
    lines.append(f"총 매출: {total}원")
    lines.append(f"평균: {total / count if count else 0:.1f}원")
    lines.append("제외된 줄: " + (", ".join(map(str, bad)) or "없음"))
    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("사용법: python 프로그램.py CSV파일 [분류]")
        return 1
    path = sys.argv[1]
    category = sys.argv[2] if len(sys.argv) > 2 else None
    if not os.path.exists(path):
        print("오류: 파일 없음")
        return 1
    rows = read_csv(path)
    if rows is None:
        print("오류: 모르는 양식")
        return 1
    text = make_report(*summarize(rows, category), category)
    print(text)
    with open("report.txt", "w", encoding="utf-8") as f:  # 저장
        f.write(text)
    return 0


if __name__ == "__main__":  # 직접 실행할 때만 main() 실행 (import할 때는 실행 안 함)
    sys.exit(main())  # 정상 0, 오류 1
