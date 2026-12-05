
from app.parsers.base import DependencyParser


class ParserRegistry:
    """
    Maintains a mapping between dependency file formats
    and their corresponding parser objects.
    """

    def __init__(self):
        self._parsers: dict[str, DependencyParser] = {}

    def register(self, file_format: str, parser: DependencyParser):
        """
        Register a parser for a particular file format.
        """

        if file_format in self._parsers:
            raise ValueError(
                f"A parser is already registered for: {file_format}"
            )

        self._parsers[file_format] = parser

    def get_parser(self, file_format: str) -> DependencyParser:
        """
        Retrieve the parser associated with a file format.
        """

        if file_format not in self._parsers:
            raise ValueError(
                f"No parser registered for: {file_format}"
            )

        return self._parsers[file_format]

    def supported_formats(self) -> list[str]:
        """
        Return all currently registered file formats.
        """

        return list(self._parsers.keys())
