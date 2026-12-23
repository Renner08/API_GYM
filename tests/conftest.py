import pytest

import load_router
import log_router
import sheet_router


class FakeDynamoTable:
    def __init__(self):
        self.items: dict[tuple[str, str], dict] = {}

    def put_item(self, Item: dict):
        key = (Item["pk"], Item["sk"])
        self.items[key] = dict(Item)

    def get_item(self, Key: dict):
        item = self.items.get((Key["pk"], Key["sk"]))
        return {"Item": dict(item)} if item else {}

    def delete_item(self, Key: dict):
        self.items.pop((Key["pk"], Key["sk"]), None)

    def query(self, KeyConditionExpression):
        left, right = KeyConditionExpression._values
        pk_value = left._values[1]
        sk_prefix = right._values[1]

        matched = [
            dict(item)
            for (pk, sk), item in self.items.items()
            if pk == pk_value and sk.startswith(sk_prefix)
        ]
        return {"Items": matched}


@pytest.fixture(autouse=True)
def clean_db(monkeypatch):
    fake_table = FakeDynamoTable()
    monkeypatch.setattr(sheet_router, "table", fake_table)
    monkeypatch.setattr(log_router, "table", fake_table)
    monkeypatch.setattr(load_router, "table", fake_table)