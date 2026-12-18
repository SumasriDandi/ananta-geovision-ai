import pytest

from llm import tools


@pytest.fixture
def report():

    return tools.load_report()


@pytest.mark.parametrize(
    "function, category",
    [
        (tools.get_water_analysis, "water"),
        (tools.get_vegetation_analysis, "vegetation"),
        (tools.get_builtup_analysis, "builtup")
    ]
)
def test_area_tools(function, category, report):

    result = function()

    assert result == report["area_analysis"][category]


def test_cloud_analysis(report):

    result = tools.get_cloud_analysis()

    assert result == report["cloud_statistics"]


def test_image_metadata(report):

    result = tools.get_image_metadata()

    assert result == report["metadata"]


def test_spectral_statistics(report):

    result = tools.get_spectral_statistics()

    assert result == report["spectral_statistics"]


def test_analysis_summary(report):

    result = tools.get_analysis_summary()

    assert result["area_analysis"] == report["area_analysis"]

    assert result["metadata"] == report["metadata"]

    assert result["cloud_statistics"] == report["cloud_statistics"]


def test_analysis_limitations(report):

    result = tools.get_analysis_limitations()

    assert result["limitations"] == report["limitations"]


def test_available_tools():

    expected = {

        "get_water_analysis",

        "get_vegetation_analysis",

        "get_builtup_analysis",

        "get_cloud_analysis",

        "get_image_metadata",

        "get_spectral_statistics",

        "get_analysis_summary",

        "get_analysis_limitations"

    }

    actual = {
        function.__name__
        for function in tools.AVAILABLE_TOOLS
    }

    assert actual == expected


def test_all_tools_callable():

    for function in tools.AVAILABLE_TOOLS:

        assert callable(function)


def test_all_tools_return_dictionary():

    for function in tools.AVAILABLE_TOOLS:

        result = function()

        assert isinstance(result, dict)


def test_missing_report(monkeypatch, tmp_path):

    missing_path = tmp_path / "missing_report.json"

    monkeypatch.setattr(
        tools,
        "REPORT_PATH",
        missing_path
    )

    with pytest.raises(FileNotFoundError):

        tools.load_report()