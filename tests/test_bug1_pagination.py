"""Tests for how the home page splits posts into pages."""
import pytest

from flaskr.pagination import paginate


@pytest.mark.parametrize(
    ("total", "per_page", "pages"),
    [(0, 5, 1), (1, 5, 1), (5, 5, 1), (6, 5, 2), (10, 5, 2), (13, 5, 3), (15, 5, 3)],
)
def test_page_count(total, per_page, pages):
    assert paginate(total, 1, per_page).pages == pages


@pytest.mark.parametrize(
    ("number", "per_page", "offset"),
    [(1, 5, 0), (2, 5, 5), (3, 5, 10), (2, 10, 10)],
)
def test_where_each_page_starts(number, per_page, offset):
    assert paginate(100, number, per_page).offset == offset


def test_page_number_stays_in_range():
    assert paginate(13, 0, 5).number == 1
    assert paginate(13, 99, 5).number == 3


def test_previous_and_next_flags():
    first, middle, last = paginate(13, 1, 5), paginate(13, 2, 5), paginate(13, 3, 5)
    assert (first.has_prev, first.has_next) == (False, True)
    assert (middle.has_prev, middle.has_next) == (True, True)
    assert (last.has_prev, last.has_next) == (True, False)


def test_first_page_shows_the_newest_posts(client, many_posts):
    data = client.get("/").data
    assert b"post 12" in data and b"post 08" in data
    assert b"post 07" not in data


def test_home_page_reports_the_right_page_count(client, many_posts):
    assert b"Page 1 of 3" in client.get("/").data


def test_second_page_continues_where_the_first_stopped(client, many_posts):
    data = client.get("/?page=2").data
    assert b"post 07" in data and b"post 03" in data
    assert b"post 08" not in data and b"post 02" not in data


def test_last_page_has_the_oldest_posts(client, many_posts):
    data = client.get("/?page=3").data
    assert b"post 02" in data and b"post 01" in data and b"test title" in data
    assert b"Next" not in data


def test_every_post_appears_exactly_once_across_the_pages(client, many_posts):
    seen = []
    for page in (1, 2, 3):
        data = client.get(f"/?page={page}").data
        seen += [n for n in range(1, 13) if f"post {n:02d}".encode() in data]
    assert sorted(seen) == list(range(1, 13))


def test_page_beyond_the_end_shows_the_last_page(client, many_posts):
    assert b"Page 3 of 3" in client.get("/?page=99").data
