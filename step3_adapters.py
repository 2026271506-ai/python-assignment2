# [Adapter 패턴] CSV마다 다른 열 이름을 표준 이름(품목, 분류, 수량, 단가)으로 바꾼다.
# 새 양식이 생기면 이 파일에 클래스를 정의한 뒤 아래 ADAPTERS 목록에 등록하면 된다.


class StandardAdapter:
    """기본 양식: 품목,분류,수량,단가"""
    columns = {"품목": "품목", "분류": "분류", "수량": "수량", "단가": "단가"}  # 원래 이름: 표준 이름

    def fits(self, header):
        return all(name in header for name in self.columns)

    def convert(self, row):
        return {std: row[orig] for orig, std in self.columns.items()}


class OldLedgerAdapter(StandardAdapter):
    """[3단계 추가] 작년 장부 양식: 상품명,종류,개수,가격"""
    columns = {"상품명": "품목", "종류": "분류", "개수": "수량", "가격": "단가"}


ADAPTERS = [StandardAdapter(), OldLedgerAdapter()]


def pick_adapter(header):
    for adapter in ADAPTERS:
        if adapter.fits(header):
            return adapter
    return None
