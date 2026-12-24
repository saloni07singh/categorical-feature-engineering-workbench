
import csv
from collections import defaultdict
from typing import Dict, Iterator, TextIO, Any

from exceptions import DataValidationError, FeatureEncodingError


REQUIRED_COLUMNS = {
    "order_id",
    "region",
    "product_category",
    "return_status"
}

CATEGORY_COLUMNS = [
    "region",
    "product_category",
    "return_status"
]

VALID_RETURN_STATUSES = {
    "Returned",
    "Not Returned"
}


def validate_schema(columns: list[str]) -> None:
    """
    Validate the input CSV schema using set operations.
    """

    actual_columns = set(columns)

    missing_columns = REQUIRED_COLUMNS - actual_columns

    if missing_columns:
        raise DataValidationError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if len(columns) != len(actual_columns):
        raise DataValidationError(
            "Duplicate column names were detected."
        )


def normalize_record(row: Dict[str, Any]) -> Dict[str, str]:
    """
    Normalize and validate one CSV record.
    """

    cleaned = {
        key: str(value).strip() if value is not None else ""
        for key, value in row.items()
    }

    for column in REQUIRED_COLUMNS:
        if not cleaned.get(column):
            raise DataValidationError(
                f"Missing value in required field: {column}"
            )

    status = cleaned["return_status"].strip().lower()

    status_mapping = {
        "returned": "Returned",
        "not returned": "Not Returned",
        "not_returned": "Not Returned",
        "not-returned": "Not Returned"
    }

    if status not in status_mapping:
        raise DataValidationError(
            f"Invalid return status: {cleaned['return_status']}"
        )

    cleaned["return_status"] = status_mapping[status]

    return cleaned


def iter_csv_records(file_obj: TextIO) -> Iterator[Dict[str, str]]:
    """
    Lazily read and yield one validated CSV record at a time.
    """

    file_obj.seek(0)

    reader = csv.DictReader(file_obj)

    if not reader.fieldnames:
        raise DataValidationError("The uploaded CSV has no header.")

    validate_schema(reader.fieldnames)

    for row in reader:
        if not row or all(value is None for value in row.values()):
            continue

        yield normalize_record(row)


def build_category_indexer(
    categories: list[str]
) -> Dict[str, int]:
    """
    Create a deterministic category-to-integer mapping.

    Dictionary lookup is average-case O(1).
    """

    unique_categories = sorted(set(categories))

    return {
        category: index
        for index, category in enumerate(unique_categories)
    }


def scan_dataset(file_obj: TextIO) -> Dict[str, Any]:
    """
    Scan records using a generator.

    Retains category sets and aggregate counters rather than
    storing every input record in a list.
    """

    category_values = {
        column: set()
        for column in CATEGORY_COLUMNS
    }

    returns_by_region = defaultdict(int)
    orders_by_region = defaultdict(int)

    total_orders = 0
    returned_orders = 0

    for record in iter_csv_records(file_obj):

        total_orders += 1

        region = record["region"]
        status = record["return_status"]

        orders_by_region[region] += 1

        for column in CATEGORY_COLUMNS:
            category_values[column].add(record[column])

        if status == "Returned":
            returned_orders += 1
            returns_by_region[region] += 1

    if total_orders == 0:
        raise DataValidationError(
            "The dataset contains no valid records."
        )

    mappings = {
        column: build_category_indexer(
            list(category_values[column])
        )
        for column in CATEGORY_COLUMNS
    }

    return_rate = (
        returned_orders / total_orders
    ) * 100

    top_region = (
        max(
            returns_by_region,
            key=returns_by_region.get
        )
        if returns_by_region
        else "No returned orders"
    )

    return {
        "total_orders": total_orders,
        "returned_orders": returned_orders,
        "return_rate": return_rate,
        "top_region": top_region,
        "returns_by_region": dict(returns_by_region),
        "orders_by_region": dict(orders_by_region),
        "mappings": mappings
    }


def encode_dataset(
    file_obj: TextIO,
    mappings: Dict[str, Dict[str, int]],
    output_path: str
) -> int:
    """
    Stream encoded records into an output CSV file.

    The encoded dataset is written to disk rather than
    accumulated as a complete list in memory.
    """

    encoded_columns = [
        f"{column}_id"
        for column in CATEGORY_COLUMNS
    ]

    file_obj.seek(0)
    reader = csv.DictReader(file_obj)

    if not reader.fieldnames:
        raise DataValidationError("The uploaded CSV has no header.")

    validate_schema(reader.fieldnames)

    output_columns = list(reader.fieldnames) + encoded_columns

    rows_written = 0

    try:
        with open(
            output_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as output_file:

            writer = csv.DictWriter(
                output_file,
                fieldnames=output_columns
            )

            writer.writeheader()

            for raw_record in reader:

                if not raw_record or all(
                    value is None
                    for value in raw_record.values()
                ):
                    continue

                record = normalize_record(raw_record)

                encoded_record = dict(record)

                for column in CATEGORY_COLUMNS:

                    category = record[column]

                    encoded_record[
                        f"{column}_id"
                    ] = mappings[column][category]

                writer.writerow(encoded_record)

                rows_written += 1

    except KeyError as err:
        raise FeatureEncodingError(
            f"Missing category mapping: {err}"
        ) from err

    except OSError as err:
        raise FeatureEncodingError(
            "Could not write the encoded dataset."
        ) from err

    return rows_written
