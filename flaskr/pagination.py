"""Small helper that turns (total, page, per_page) into everything a list page needs."""
import math
from dataclasses import dataclass

DEFAULT_PAGE_SIZE = 4


@dataclass(frozen=True)
class Page:
    number: int
    per_page: int
    total: int

    @property
    def pages(self):
        """How many pages are needed. There is always at least one."""
        return max(1, math.ceil(self.total / self.per_page))

    @property
    def offset(self):
        """How many rows to skip before this page starts."""
        return (self.number - 1) * self.per_page

    @property
    def has_prev(self):
        return self.number > 1

    @property
    def has_next(self):
        return self.number < self.pages


def paginate(total, page, per_page=DEFAULT_PAGE_SIZE):
    """Build a Page, keeping the requested page number inside 1..pages."""
    pages = max(1, math.ceil(total / per_page))
    number = min(max(page, 1), pages)
    return Page(number=number, per_page=per_page, total=total)
