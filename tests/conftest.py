"""Testernas gemensamma inställningar.

Markern `payload` sitter på testerna som bygger ett program med demolasten eller
en egen last. De kan väljas bort, vilket arbetsflödet för GitHub gör:

    python -m pytest -m "not payload"
"""

PAYLOAD_MARK = "payload: bygger ett program som innehåller demolasten eller en egen last"


def pytest_configure(config):
    config.addinivalue_line("markers", PAYLOAD_MARK)
