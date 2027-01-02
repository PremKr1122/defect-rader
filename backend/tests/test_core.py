import pandas as pd

from ml.src.components.data_cleaning import clean_text
from ml.src.components.issue_clustering import find_alerts


def reviews(counts):
    dates = pd.period_range("2020Q1", periods=len(counts), freq="Q").to_timestamp()
    return pd.DataFrame([{"timestamp": d, "cluster": 0}
                         for d, n in zip(dates, counts) for _ in range(n)])


def test_spike_raises_alert():
    assert find_alerts(reviews([1, 1, 1, 1, 6])) == [
        {"quarter": "2021Q1", "cluster": 0, "count": 6}]


def test_steady_complaints_raise_nothing():
    assert find_alerts(reviews([4, 4, 4, 4, 4])) == []


def test_clean_text_removes_line_breaks():
    assert clean_text(pd.Series(["Good<br />noisy "]))[0] == "Good noisy"
