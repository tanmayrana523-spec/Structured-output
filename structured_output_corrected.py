"""
Structured Output with Validation and Retry
-------------------------------------------
A beginner-friendly demonstration of:
1. Asking a model for JSON
2. Defining a JSON Schema
3. Validating the model's response
4. Retrying when the response is invalid
5. Returning typed Python data

Run:
    pip install jsonschema
    python structured_output.py

This version uses a simulated model, so it runs without an API key.
Replace get_model_response() with a real AI API call when ready.
"""

import json
import time
from typing import Any, Dict

from jsonschema import validate
from jsonschema.exceptions import ValidationError


# 1. Define the exact structure the model must return.
OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "topic": {
            "type": "string",
            "minLength": 1
        },
        "languages": {
            "type": "array",
            "items": {"type": "string", "minLength": 1},
            "minItems": 3,
            "uniqueItems": True
        },
        "beginner_friendly": {"type": "boolean"}
    },
    "required": ["topic", "languages", "beginner_friendly"],
    "additionalProperties": False
}


# 2. Simulate an AI model.
# The first response is deliberately invalid to demonstrate validation and retry.
# The second response is valid. In a real project, pass error_feedback to the
# AI provider as part of the correction prompt.
def get_model_response(
    topic: str,
    attempt_number: int,
    error_feedback: str = ""
) -> str:
    print(f"\n[MODEL] Generating response (attempt {attempt_number})...")

    if error_feedback:
        print(f"[MODEL] Previous error received: {error_feedback}")

    if attempt_number == 1:
        # Invalid: languages is a string, but the schema requires a list.
        return json.dumps({
            "topic": topic,
            "languages": "Python, Java, C++",
            "beginner_friendly": True
        })

    # Valid response on the next attempt.
    return json.dumps({
        "topic": topic,
        "languages": ["Python", "Java", "C++"],
        "beginner_friendly": True
    })


# 3. Parse JSON and validate it against the schema.
def parse_and_validate(raw_response: str) -> Dict[str, Any]:
    try:
        data = json.loads(raw_response)
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON syntax: {error}") from error

    try:
        validate(instance=data, schema=OUTPUT_SCHEMA)
    except ValidationError as error:
        location = ".".join(str(part) for part in error.absolute_path)
        location = location or "root"
        raise ValueError(
            f"Schema validation failed at '{location}': {error.message}"
        ) from error

    return data


# 4. Retry when the response is invalid.
def generate_valid_output(
    topic: str,
    max_attempts: int = 3
) -> Dict[str, Any]:
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1.")

    feedback = ""

    for attempt in range(1, max_attempts + 1):
        raw_response = get_model_response(
            topic=topic,
            attempt_number=attempt,
            error_feedback=feedback
        )

        try:
            valid_data = parse_and_validate(raw_response)
            print("[VALIDATION] Output is valid.")
            return valid_data

        except ValueError as error:
            feedback = str(error)
            print(f"[VALIDATION] Rejected: {feedback}")

            if attempt < max_attempts:
                print("[RETRY] Asking the model to correct its response...")
                time.sleep(0.5)

    raise RuntimeError(
        f"Could not get valid output after {max_attempts} attempts."
    )


# 5. Main program.
def main() -> None:
    print("=" * 48)
    print("       STRUCTURED OUTPUT VALIDATOR")
    print("=" * 48)

    topic = input("Enter a topic: ").strip()
    if not topic:
        topic = "Programming languages"

    try:
        result = generate_valid_output(topic, max_attempts=3)

        print("\n[FINAL RESULT]")
        print(json.dumps(result, indent=4))

        print("\n[CHECKED PYTHON DATA TYPES]")
        print("topic:", type(result["topic"]).__name__)
        print("languages:", type(result["languages"]).__name__)
        print("each language:", type(result["languages"][0]).__name__)
        print("beginner_friendly:", type(result["beginner_friendly"]).__name__)

        print("\nSUCCESS: Valid, correctly typed data returned.")

    except (RuntimeError, ValueError) as error:
        print("\nFAILED:", error)


if __name__ == "__main__":
    main()
