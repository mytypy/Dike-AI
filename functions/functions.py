from typing import List
from models.models import State


def concat_sites_names(trusted_sites: list):
    return ' OR '.join(f'site:{i}' for i in trusted_sites) or ''


def format_titles(titles: List[str]):
    return "\n".join(f"- {t}" for t in titles)


def route_research(state: State):
    ...