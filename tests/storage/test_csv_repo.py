from pathlib import Path
from edinvest.storage.csv_repo import CsvRepo


class SampleRepo(CsvRepo):
    fieldnames = ["id", "name", "value"]


def test_creates_file_with_header_when_missing(tmp_data_dir: Path):
    path = tmp_data_dir / "sample.csv"
    repo = SampleRepo(path)
    rows = repo.read_all()
    assert rows == []
    assert path.exists()
    header = path.read_text().splitlines()[0]
    assert header == "id,name,value"


def test_write_all_and_read_back(tmp_data_dir: Path):
    path = tmp_data_dir / "sample.csv"
    repo = SampleRepo(path)
    repo.write_all([{"id": "1", "name": "alpha", "value": "10"}])
    rows = repo.read_all()
    assert len(rows) == 1
    assert rows[0]["id"] == "1"
    assert rows[0]["name"] == "alpha"


def test_write_all_overwrites(tmp_data_dir: Path):
    path = tmp_data_dir / "sample.csv"
    repo = SampleRepo(path)
    repo.write_all([{"id": "1", "name": "alpha", "value": "10"}])
    repo.write_all([{"id": "2", "name": "beta", "value": "20"}])
    rows = repo.read_all()
    assert len(rows) == 1
    assert rows[0]["id"] == "2"


def test_two_sequential_writes(tmp_data_dir: Path):
    path = tmp_data_dir / "sample.csv"
    repo = SampleRepo(path)
    repo.write_all([{"id": "1", "name": "alpha", "value": "10"}])
    rows = repo.read_all()
    rows.append({"id": "2", "name": "beta", "value": "20"})
    repo.write_all(rows)
    result = repo.read_all()
    assert len(result) == 2


def test_creates_parent_directory(tmp_path: Path):
    path = tmp_path / "nested" / "dir" / "sample.csv"
    repo = SampleRepo(path)
    repo.write_all([{"id": "1", "name": "x", "value": "1"}])
    assert path.exists()
