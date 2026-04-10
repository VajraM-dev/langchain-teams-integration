import pytest
from datetime import datetime


def test_get_current_time_returns_string():
    from app.agent.tools import get_current_time

    result = get_current_time.invoke({})
    assert isinstance(result, str)
    # Should contain the current year
    assert str(datetime.now().year) in result


def test_calculate_basic_arithmetic():
    from app.agent.tools import calculate

    assert calculate.invoke({"expression": "2 + 3"}) == "5"
    assert calculate.invoke({"expression": "10 * 5"}) == "50"
    assert calculate.invoke({"expression": "(2 + 3) * 4"}) == "20"


def test_calculate_division():
    from app.agent.tools import calculate

    assert calculate.invoke({"expression": "10 / 4"}) == "2.5"


def test_calculate_rejects_invalid_input():
    from app.agent.tools import calculate

    result = calculate.invoke({"expression": "import os"})
    assert "Error" in result


@pytest.mark.asyncio
async def test_search_wikipedia_returns_summary():
    from app.agent.tools import search_wikipedia

    result = await search_wikipedia.ainvoke({"query": "Python (programming language)"})
    assert isinstance(result, str)
    assert len(result) > 0
    assert "Python" in result


def test_get_tools_returns_list():
    from app.agent.tools import get_tools

    tools = get_tools()
    assert len(tools) == 3
    names = {t.name for t in tools}
    assert names == {"get_current_time", "calculate", "search_wikipedia"}
