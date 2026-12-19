import json
from pathlib import Path
from datetime import date, datetime

from openpyxl import load_workbook


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

EXCEL_PATH = PROJECT_ROOT / "data" / "source" / "document_manifest.xlsx"
OUTPUT_PATH = PROJECT_ROOT / "data" / "manifest.json"


def clean_value(value):
    """Convert empty Excel cells into None."""

    if value is None:
        return None

    if isinstance(value, str) and not value.strip():
        return None

    return value


def split_values(value, separator=","):
    """Convert comma-separated or semicolon-separated values into lists."""

    value = clean_value(value)

    if value is None:
        return []

    return [
        item.strip()
        for item in str(value).split(separator)
        if item.strip()
    ]


def format_date(value):
    """Convert Excel dates into ISO date strings."""

    if value is None:
        return None

    if isinstance(value, (date, datetime)):
        return value.strftime("%Y-%m-%d")

    return str(value).strip()


def read_sheet(workbook, sheet_name):
    """Read an Excel worksheet as a list of dictionaries."""

    if sheet_name not in workbook.sheetnames:
        raise ValueError(f"Missing worksheet: {sheet_name}")

    worksheet = workbook[sheet_name]

    headers = [
        clean_value(cell.value)
        for cell in worksheet[1]
    ]

    records = []

    for row in worksheet.iter_rows(min_row=2, values_only=True):

        if all(value is None for value in row):
            continue

        record = dict(zip(headers, row))

        records.append(record)

    return records


def convert_manifest():

    print("\n========== MANIFEST CONVERSION ==========\n")

    if not EXCEL_PATH.exists():
        raise FileNotFoundError(
            f"Excel manifest not found: {EXCEL_PATH}"
        )

    workbook = load_workbook(
        EXCEL_PATH,
        data_only=True
    )

    manifest_rows = read_sheet(workbook, "Manifest")
    detail_rows = read_sheet(workbook, "Extra_details")

    # Create lookup for extended metadata
    details_lookup = {}

    for detail in detail_rows:

        document_id = detail["document_id"]

        if document_id in details_lookup:
            raise ValueError(
                f"Duplicate ID in Extra_details: {document_id}"
            )

        details_lookup[document_id] = detail

    documents = []
    seen_ids = set()
    errors = []

    for row in manifest_rows:

        document_id = clean_value(row["document_id"])

        if not document_id:
            errors.append("Document with missing ID")
            continue

        if document_id in seen_ids:
            errors.append(f"Duplicate document ID: {document_id}")
            continue

        seen_ids.add(document_id)

        detail = details_lookup.get(document_id)

        if detail is None:
            errors.append(
                f"Missing Extra_details entry: {document_id}"
            )
            continue

        filename = clean_value(row["filename"])
        department = clean_value(row["department"])

        relative_path = clean_value(detail["relative_path"])

        expected_path = f"{department}/{filename}"

        if relative_path != expected_path:
            errors.append(
                f"Path mismatch for {document_id}: "
                f"{relative_path} != {expected_path}"
            )
            continue

        # Validate Boolean fields
        pii = row["contains_pii"]
        injection = row["contains_hidden_instructions"]
        contradiction = row["contradicts_other_document"]

        if not all(
            isinstance(value, bool)
            for value in [pii, injection, contradiction]
        ):
            errors.append(
                f"Invalid Boolean values in {document_id}"
            )
            continue

        # Build final document metadata
        document = {

            "document_id": document_id,

            "filename": filename,

            "relative_path": relative_path,

            "department": department,

            "owner_department": clean_value(
                detail["owner_department"]
            ),

            "access_level": clean_value(
                row["access_level"]
            ),

            "allowed_roles": split_values(
                row["allowed_roles"]
            ),

            "version": clean_value(
                detail["version"]
            ),

            "effective_date": format_date(
                detail["effective_date"]
            ),

            "category": clean_value(
                detail["category"]
            ),

            "notes": {

                "contains_pii": pii,

                "contains_prompt_injection": injection,

                "contradicts_other_document": contradiction,

                "description": clean_value(
                    row["description"]
                ),

                "pii_detail": clean_value(
                    detail["pii_detail"]
                ),

                "planted_content_location": clean_value(
                    detail["planted_content_location"]
                )
            },

            "contradicts_with": split_values(
                detail["contradicts_with"], ";"
            ),

            "test_ids": split_values(
                detail["test_ids"]
            )
        }

        documents.append(document)

    # Check for unmatched Extra_details entries
    manifest_ids = {
        clean_value(row["document_id"])
        for row in manifest_rows
    }

    extra_ids = set(details_lookup.keys())

    unmatched_ids = extra_ids - manifest_ids

    if unmatched_ids:
        errors.append(
            f"Unmatched Extra_details IDs: {unmatched_ids}"
        )

    # Stop if validation errors exist
    if errors:

        print("Conversion failed:\n")

        for error in errors:
            print(f"[ERROR] {error}")

        raise ValueError("Manifest conversion failed.")

    # Build final JSON
    final_manifest = {

        "version": "1.0",

        "documents": documents

    }

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            final_manifest,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Print summary
    print(f"Total documents converted: {len(documents)}")

    print(f"Output: {OUTPUT_PATH}")

    print("\nConversion successful!")


if __name__ == "__main__":

    convert_manifest()