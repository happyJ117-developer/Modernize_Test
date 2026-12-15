"""API 응답을 기준값과 비교하기 좋게 모으는 도우미."""


def all_items(api_client, path, page_size=20):
    """limit/offset으로 모든 항목을 모은다. → (total_count, items)"""
    items, offset = [], 0
    sep = "&" if "?" in path else "?"
    while True:
        status, data = api_client.get_json(f"{path}{sep}limit={page_size}&offset={offset}")
        assert status == 200, f"{path} 상태 {status}"
        items += data["items"]
        offset += page_size
        if offset >= data["meta"]["total_count"]:
            return data["meta"]["total_count"], items
