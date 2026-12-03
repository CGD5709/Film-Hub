"""Pure unit tests for the filmdataset feature (CSV validation & movie metrics)."""

from datetime import datetime, timezone

import pytest

from app.features.dataset.models import DataSet
from app.features.filmdataset.models import FilmDataset
from app.features.filmdataset.services import FilmMetricsService
from app.features.filmdataset.validator import FilmCSVValidator

pytestmark = pytest.mark.unit

SAMPLE_MOVIES_CSV = (
    "title,year,genre,director,duration,rating,votes\n"
    "The Godfather,1972,Crime,Francis Ford Coppola,175,9.2,1900000\n"
    "Pulp Fiction,1994,Crime,Quentin Tarantino,154,8.9,2100000\n"
    "Inception,2010,Science Fiction,Christopher Nolan,148,8.8,2400000\n"
    "Spirited Away,2001,Animation,Hayao Miyazaki,125,8.6,790000\n"
    "Cinema Paradiso,1988,Drama,Giuseppe Tornatore,155,8.5,270000\n"
)


def test_validator_accepts_valid_csv_content():
    result = FilmCSVValidator().validate_content(SAMPLE_MOVIES_CSV)

    assert result.is_valid is True
    assert result.errors == []
    assert len(result.rows) == 5
    assert result.headers == ["title", "year", "genre", "director", "duration", "rating", "votes"]


def test_validator_normalizes_uppercase_headers_and_utf8_bom(tmp_path):
    csv_path = tmp_path / "bom_movies.csv"
    content = "\ufeff TITLE , Year , GENRE \nMatrix,1999,Science Fiction\n"
    csv_path.write_bytes(content.encode("utf-8"))

    result = FilmCSVValidator().validate_file(str(csv_path))

    assert result.is_valid is True
    assert result.headers == ["title", "year", "genre"]
    assert result.rows == [{"title": "Matrix", "year": "1999", "genre": "Science Fiction"}]


def test_validator_rejects_missing_required_columns():
    csv_text = "title,year\nInception,2010\n"
    result = FilmCSVValidator().validate_content(csv_text)

    assert result.is_valid is False
    assert any("genre" in err for err in result.errors)


def test_validator_rejects_empty_and_header_only_csv():
    assert FilmCSVValidator().validate_content("").is_valid is False
    header_only = FilmCSVValidator().validate_content("title,year,genre\n")
    assert header_only.is_valid is False
    assert any("at least one movie row" in err for err in header_only.errors)


def test_validator_rejects_empty_or_duplicate_headers():
    empty_col = FilmCSVValidator().validate_content("title,,year,genre\nA,x,2000,Drama\n")
    dup_col = FilmCSVValidator().validate_content("title,year,genre,title\nA,2000,Drama,A\n")

    assert empty_col.is_valid is False
    assert dup_col.is_valid is False


def test_validator_rejects_column_count_mismatch():
    csv_text = "title,year,genre\nInception,2010,Sci-Fi,Extra\n"
    result = FilmCSVValidator().validate_content(csv_text)

    assert result.is_valid is False
    assert any("Row 2" in err for err in result.errors)


@pytest.mark.parametrize(
    ("title", "year", "genre", "expected_error"),
    [
        ("", "2010", "Action", "'title' cannot be empty"),
        ("Bad Year", "notanint", "Drama", "'year' must be a valid integer"),
        ("No Genre", "2020", "", "'genre' cannot be empty"),
    ],
    ids=[
        "empty_title",
        "year_non_integer",
        "empty_genre",
    ],
)
def test_validator_rejects_invalid_title_year_and_genre(title, year, genre, expected_error):
    csv_text = f"title,year,genre\n{title},{year},{genre}\n"
    result = FilmCSVValidator().validate_content(csv_text)

    assert result.is_valid is False
    assert len(result.errors) == 1
    assert expected_error in result.errors[0]


@pytest.mark.parametrize(
    ("field", "value", "expected_valid", "expected_error"),
    [
        ("year", "1887", False, "'year' must be between 1888 and"),
        ("year", "1888", True, None),
        ("year", str(datetime.now(timezone.utc).year + 2), True, None),
        ("year", str(datetime.now(timezone.utc).year + 3), False, "'year' must be between 1888 and"),
        ("rating", "-0.1", False, "'rating' must be between 0.0 and 10.0"),
        ("rating", "0.0", True, None),
        ("rating", "10.0", True, None),
        ("rating", "10.1", False, "'rating' must be between 0.0 and 10.0"),
        ("duration", "0", False, "'duration' must be between 1 and 1499 minutes"),
        ("duration", "1", True, None),
        ("duration", "1499", True, None),
        ("duration", "1500", False, "'duration' must be between 1 and 1499 minutes"),
        ("title", "A" * 255, True, None),
        ("title", "A" * 256, False, "'title' exceeds 255 characters"),
    ],
    ids=[
        "year_below_min",
        "year_min",
        "year_max",
        "year_above_max",
        "rating_below_min",
        "rating_min",
        "rating_max",
        "rating_above_max",
        "duration_below_min",
        "duration_min",
        "duration_max",
        "duration_above_max",
        "title_max_len",
        "title_above_max_len",
    ],
)
def test_validator_boundary_values(field, value, expected_valid, expected_error):
    row = {
        "title": "Valid Film",
        "year": "2000",
        "genre": "Drama",
        "rating": "7.5",
        "duration": "120",
    }
    row[field] = value
    csv_text = (
        "title,year,genre,rating,duration\n"
        f"{row['title']},{row['year']},{row['genre']},{row['rating']},{row['duration']}\n"
    )

    result = FilmCSVValidator().validate_content(csv_text)

    assert result.is_valid is expected_valid
    if expected_valid:
        assert result.errors == []
        assert len(result.rows) == 1
    else:
        assert len(result.errors) == 1
        assert expected_error in result.errors[0]


@pytest.mark.parametrize(
    ("header_style", "rating_col", "duration_col", "genre_style"),
    [
        ("lower", "rating", "duration", "single"),
        ("lower", "vote_average", "runtime", "comma"),
        ("lower", None, None, "pipe"),
        ("upper_bom", "rating", "runtime", "pipe"),
        ("upper_bom", "vote_average", None, "single"),
        ("upper_bom", None, "duration", "comma"),
        ("lower", "rating", None, "comma"),
        ("upper_bom", "vote_average", "duration", "pipe"),
        ("lower", None, "runtime", "single"),
    ],
)
def test_validator_and_metrics_pairwise_combinations(tmp_path, header_style, rating_col, duration_col, genre_style):
    headers = ["title", "year", "genre"]
    row_values = ["Pairwise Film", "2020"]

    if genre_style == "single":
        row_values.append("Drama")
        expected_primary_genre = "Drama"
    elif genre_style == "comma":
        row_values.append('"Action, Comedy"')
        expected_primary_genre = "Action"
    else:
        row_values.append("Thriller|Mystery")
        expected_primary_genre = "Thriller"

    if rating_col is not None:
        headers.append(rating_col)
        row_values.append("8.4")
    if duration_col is not None:
        headers.append(duration_col)
        row_values.append("110")

    header_line = ",".join(f" {h.upper()} " for h in headers) if header_style == "upper_bom" else ",".join(headers)
    if header_style == "upper_bom":
        csv_file = tmp_path / "pairwise.csv"
        csv_file.write_bytes(f"\ufeff{header_line}\n{','.join(row_values)}\n".encode("utf-8"))
        result = FilmCSVValidator().validate_file(str(csv_file))
    else:
        csv_text = f"{header_line}\n{','.join(row_values)}\n"
        result = FilmCSVValidator().validate_content(csv_text)
    assert result.is_valid is True
    assert result.headers == headers
    assert len(result.rows) == 1

    metrics = FilmMetricsService.compute(result.rows)
    assert metrics["total_movies"] == 1
    assert metrics["min_year"] == 2020
    assert metrics["max_year"] == 2020
    assert metrics["primary_genre"] == expected_primary_genre
    assert metrics["avg_rating"] == (8.4 if rating_col is not None else None)


@pytest.mark.parametrize(
    ("column", "value", "expected_error"),
    [
        ("rating", "abc", "'rating' must be a valid number"),
        ("vote_average", "abc", "'vote_average' must be a valid number"),
        ("duration", "long", "'duration' must be a valid integer"),
        ("runtime", "long", "'runtime' must be a valid integer"),
    ],
    ids=[
        "rating_non_numeric",
        "vote_average_non_numeric",
        "duration_non_integer",
        "runtime_non_integer",
    ],
)
def test_validator_rejects_invalid_rating_and_duration(column, value, expected_error):
    csv_text = f"title,year,genre,{column}\nSample Film,2020,Drama,{value}\n"
    result = FilmCSVValidator().validate_content(csv_text)

    assert result.is_valid is False
    assert len(result.errors) == 1
    assert expected_error in result.errors[0]


def test_validator_handles_missing_file_and_invalid_utf8(tmp_path):
    missing_res = FilmCSVValidator().validate_file(str(tmp_path / "does_not_exist.csv"))
    assert missing_res.is_valid is False

    bad_utf8 = tmp_path / "latin1.csv"
    bad_utf8.write_bytes(b"\xff\xfeinvalid")
    utf8_res = FilmCSVValidator().validate_file(str(bad_utf8))
    assert utf8_res.is_valid is False
    assert any("UTF-8" in err for err in utf8_res.errors)


def test_metrics_service_computes_expected_movie_metrics():
    assert FilmMetricsService.compute([]) == {
        "total_movies": 0,
        "min_year": None,
        "max_year": None,
        "primary_genre": None,
        "avg_rating": None,
    }

    validation = FilmCSVValidator().validate_content(SAMPLE_MOVIES_CSV)
    metrics = FilmMetricsService.compute(validation.rows)

    assert metrics == {
        "total_movies": 5,
        "min_year": 1972,
        "max_year": 2010,
        "primary_genre": "Crime",
        "avg_rating": 8.8,
    }


def test_metrics_service_handles_multi_genres_vote_average_and_missing_ratings():
    rows = [
        {"title": "A", "year": "2000", "genre": "Action, Drama", "vote_average": "8.0"},
        {"title": "B", "year": "2005", "genre": "Drama|Sci-Fi", "vote_average": "9.0"},
    ]
    metrics = FilmMetricsService.compute(rows)
    assert metrics["primary_genre"] == "Drama"
    assert metrics["avg_rating"] == 8.5

    no_rating = FilmMetricsService.compute([{"title": "C", "year": "2010", "genre": "Comedy"}])
    assert no_rating["avg_rating"] is None


def test_view_template_uses_polymorphic_film_template():
    assert DataSet.view_template(None) == "dataset/view_dataset.html"
    assert FilmDataset.view_template(None) == "filmdataset/view_filmdataset.html"
