import logging

from openai.types.responses import Response

from app.core.exceptions import LLMIncompleteResponseError, LLMRefusalError

logger = logging.getLogger(__name__)


def validate_llm_response(response: Response) -> None:
    for item in response.output:
        if item.type != "message":
            continue

        for content in item.content:
            if content.type == "refusal":
                logger.warning("LLM refused the request.")

                raise LLMRefusalError("The LLM refused to process the document.")

    if response.status != "completed":
        logger.warning("LLM response did not complete.")

        raise LLMIncompleteResponseError("The LLM response did not complete.")
