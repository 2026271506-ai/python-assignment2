# 1단계: 구조 개선 전 — 모든 일을 main() 함수 하나에서 한다.
# 실행: python step1_main.py sales.csv [분류]
import csv
import os
import sys


def main():
    if len(sys.argv) < 2:
        print("사용법: python 프로그램.py CSV파일 [분류]")
        return 1
    path = sys.argv[1]
    category = sys.argv[2] if len(sys.argv) > 2 else None

    # 입력
    if not os.path.exists(path):
        print("오류: 파일 없음")
        return 1
    with open(path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []
        rows = [(reader.line_num, row) for row in reader]  # (실제 줄 번호, 행)
    for col in ["품목", "분류", "수량", "단가"]:  # 열 이름이 코드에 박혀 있음
        if col not in header:
            print("오류: 모르는 양식")
            return 1

    # 처리: 검사 + 필터 + 집계
    totals, bad, count = {}, [], 0
    for line, row in rows:
        if not row["품목"] or not row["분류"]:  # 빈 값 검사
            bad.append(line)
            continue
        try:
            qty, price = int(row["수량"]), int(row["단가"])
        except (ValueError, TypeError):
            bad.append(line)
            continue
        if qty < 1 or price < 0:
            bad.append(line)
            continue
        if category and row["분류"] != category:
            continue
        name = row["품목"]
        q, s = totals.get(name, (0, 0))
        totals[name] = (q + qty, s + qty * price)
        count += 1

    # 출력·저장
    total = sum(s for q, s in totals.values())
    lines = ["분류: " + (category or "전체")]
    for name, (q, s) in sorted(totals.items(), key=lambda x: -x[1][1]):
        lines.append(f"{name}: {q}개, {s}원")
    lines.append(f"총 매출: {total}원")
    lines.append(f"평균: {total / count if count else 0:.1f}원")
    lines.append("제외된 줄: " + (", ".join(map(str, bad)) or "없음"))
    text = "\n".join(lines)
    print(text)
    with open("report.txt", "w", encoding="utf-8") as f:
        f.write(text)
    return 0


if __name__ == "__main__":  # 직접 실행할 때만 main() 실행 (import할 때는 실행 안 함)
    sys.exit(main())  # 정상 0, 오류 1
