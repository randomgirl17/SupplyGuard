from typing import Protocol, TypedDict

from app.models.dependency import Dependency


class ParseError(TypedDict):
    line: int
    content: str
    reason: str


class ParserResult(TypedDict):
    dependencies: list[Dependency]
    errors: list[ParseError]


class DependencyParser(Protocol):
    """
    Common interface that all ecosystem parsers must follow.
    """

    def parse(self, file_path: str) -> ParserResult:
        ...