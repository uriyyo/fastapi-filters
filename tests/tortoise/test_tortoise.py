import pytest
from tortoise import Tortoise, fields
from tortoise.models import Model

from fastapi_filters.ext.tortoise import apply_filters
from fastapi_filters.operators import FilterOperator


class Person(Model):
    id = fields.IntField(primary_key=True)
    name = fields.CharField(max_length=50)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("op", "val", "expected"),
    [
        (FilterOperator.like, "Joh", ["John", "Johnny"]),
        (FilterOperator.ilike, "joh", ["John", "Johnny"]),
        (FilterOperator.eq, "jane", ["jane"]),
    ],
)
async def test_apply_filters(op, val, expected):
    await Tortoise.init(db_url="sqlite://:memory:", modules={"models": [__name__]})
    try:
        await Tortoise.generate_schemas()
        for name in ("John", "Johnny", "jane"):
            await Person.create(name=name)

        rows = await apply_filters(Person.all(), {"name": {op: val}})
        assert sorted(row.name for row in rows) == expected
    finally:
        await Tortoise.close_connections()
