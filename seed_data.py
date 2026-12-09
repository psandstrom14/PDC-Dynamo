
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError


# AWS configuration
TABLE_NAME = "StoreItems"
AWS_REGION = "us-west-2"

# Resolve the JSON path relative to this script.
DATA_FILE = Path(__file__).resolve().parent / "data" / "donuts.json"

REQUIRED_FIELDS = {"storeId", "itemId", "name", "price", "imageUrl"}


def load_and_validate_donuts():
    """Load donut records and validate them before writing to AWS."""

    with DATA_FILE.open("r", encoding="utf-8") as file:
        donuts = json.load(file)

    if not isinstance(donuts, list):
        raise ValueError("donuts.json must contain a list of donuts.")

    if not donuts:
        raise ValueError("donuts.json cannot be empty.")

    seen_keys = set()

    for index, donut in enumerate(donuts, start=1):
        if not isinstance(donut, dict):
            raise ValueError(f"Donut #{index} must be a JSON object.")

        # Check for missing required attributes.
        missing = REQUIRED_FIELDS - donut.keys()

        if missing:
            raise ValueError(
                f"Donut #{index} is missing fields: {sorted(missing)}"
            )

        # Validate all string attributes.
        for field in ("storeId", "itemId", "name", "imageUrl"):
            value = donut[field]

            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"Donut #{index}: {field} must be a non-empty string."
                )

        # DynamoDB uses both keys to identify a unique item.
        key = (donut["storeId"], donut["itemId"])

        if key in seen_keys:
            raise ValueError(
                f"Duplicate storeId/itemId combination: {key}"
            )

        seen_keys.add(key)

        # Convert prices to Decimal to avoid floating-point issues.
        try:
            price = Decimal(str(donut["price"]))
        except (InvalidOperation, TypeError, ValueError):
            raise ValueError(
                f"Donut #{index} has an invalid price."
            ) from None

        if not price.is_finite() or price < 0:
            raise ValueError(
                f"Donut #{index} must have a finite, non-negative price."
            )

        if price.as_tuple().exponent < -2:
            raise ValueError(
                f"Donut #{index} cannot have more than two decimal places."
            )

        donut["price"] = price

    return donuts


def seed_database():
    """Insert or replace donut records in DynamoDB."""

    # Validate all records before making any AWS writes.
    donuts = load_and_validate_donuts()

    print(f"Validated {len(donuts)} donut records.")

    dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
    table = dynamodb.Table(TABLE_NAME)

    # Batch writer handles batching and retries for unprocessed items.
    with table.batch_writer() as batch:
        for donut in donuts:
            batch.put_item(Item=donut)
            print(
                f"Queued: {donut['storeId']} / {donut['name']}"
            )

    print(f"Successfully seeded {len(donuts)} donut records.")


if __name__ == "__main__":
    try:
        seed_database()
    except (
        OSError,
        json.JSONDecodeError,
        ValueError,
        BotoCoreError,
        ClientError,
    ) as error:
        print(f"Seeding failed: {error}")
        raise SystemExit(1)
