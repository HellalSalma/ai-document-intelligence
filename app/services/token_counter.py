from functools import lru_cache

import tiktoken


@lru_cache(maxsize=8)
def get_encoding(model: str) -> tiktoken.Encoding:
    try:
        return tiktoken.encoding_for_model(model)

    except KeyError:
        return tiktoken.get_encoding("o200k_base")


def count_tokens(text: str, model: str) -> int:
    encoding = get_encoding(model)

    return len(
        encoding.encode(
            text,
            disallowed_special=(),
        )
    )
