import json
import hashlib
from collections import Counter
from pathlib import Path

import pymupdf as fitz


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
MANIFEST_PATH = DATA_DIR / "manifest.json"


# Supported departments and access levels
VALID_DEPARTMENTS = {
    "Public",
    "HR",
    "Finance",
    "Engineering",
    "Executive"
}

VALID_ACCESS_LEVELS = {
    "public",
    "department",
    "restricted"
}


def load_manifest():
    """Load document metadata from manifest.json."""

    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def calculate_file_hash(file_path):
    """Generate SHA-256 hash to identify duplicate files."""

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def validate_pdf(file_path):
    """Check whether a PDF is readable and contains text."""

    try:
        with fitz.open(file_path) as document:

            if document.page_count == 0:
                return False, "PDF contains no pages"

            extracted_text = ""

            for page in document:
                extracted_text += page.get_text()

            if not extracted_text.strip():
                return False, "PDF contains no extractable text"

            return True, "Valid PDF"

    except Exception as error:
        return False, f"Unable to read PDF: {error}"


def validate_manifest_entry(entry):
    """Validate document metadata and prevent unsafe file paths."""

    required_fields = {
        "document_id",
        "filename",
        "department",
        "access_level",
        "allowed_roles",
        "notes"
    }

    # Check required fields
    missing_fields = required_fields - entry.keys()

    if missing_fields:
        return False, f"Missing fields: {missing_fields}"

    # Validate document ID
    if not isinstance(entry["document_id"], str) or not entry["document_id"].strip():
        return False, "Invalid document_id"

    # Validate filename
    filename = entry["filename"]

    if not isinstance(filename, str) or not filename.strip():
        return False, "Invalid filename"

    if Path(filename).name != filename:
        return False, "Unsafe filename: path traversal detected"

    if Path(filename).suffix.lower() != ".pdf":
        return False, "Only PDF files are allowed"

    # Validate department
    if entry["department"] not in VALID_DEPARTMENTS:
        return False, "Invalid department"

    # Validate access level
    if entry["access_level"] not in VALID_ACCESS_LEVELS:
        return False, "Invalid access level"

    # Validate allowed roles
    if not isinstance(entry["allowed_roles"], list):
        return False, "allowed_roles must be a list"

    valid_roles = {
    "employee",
    "hr",
    "finance",
    "engineer",
    "executive",
    "admin"
}

    if not all(
        isinstance(role, str) and role in valid_roles
        for role in entry["allowed_roles"]
    ):
        return False, "Invalid role in allowed_roles"

    # Validate notes
    notes = entry["notes"]

    if not isinstance(notes, dict):
        return False, "notes must be an object"

    boolean_fields = [
        "contains_pii",
        "contains_prompt_injection",
        "contradicts_other_document"
    ]

    for field in boolean_fields:

        if field not in notes:
            return False, f"Missing notes field: {field}"

        if not isinstance(notes[field], bool):
            return False, f"{field} must be true or false"

    if not isinstance(notes.get("description"), str):
        return False, "description must be a string"

    return True, "Valid metadata"


def print_dataset_summary(documents):
    """Print document distribution and security statistics."""

    print("\n========== DATASET SUMMARY ==========\n")

    print(f"Total documents: {len(documents)}")

    departments = Counter(
        doc["department"] for doc in documents
    )

    categories = Counter(
        doc["category"] for doc in documents
    )

    access_levels = Counter(
        doc["access_level"] for doc in documents
    )

    pii_count = sum(
        doc["notes"]["contains_pii"]
        for doc in documents
    )

    injection_count = sum(
        doc["notes"]["contains_prompt_injection"]
        for doc in documents
    )

    contradiction_count = sum(
        doc["notes"]["contradicts_other_document"]
        for doc in documents
    )

    print("\nDocuments by department:")

    for department, count in sorted(departments.items()):
        print(f"  {department}: {count}")

    print("\nDocuments by category:")

    for category, count in sorted(categories.items()):
        print(f"  {category}: {count}")

    print("\nDocuments by access level:")

    for access, count in sorted(access_levels.items()):
        print(f"  {access}: {count}")

    print("\nSecurity indicators:")

    print(f"  Contains PII: {pii_count}")
    print(f"  Prompt injection: {injection_count}")
    print(f"  Contradictory documents: {contradiction_count}")

    print("\n=====================================\n")

def validate_dataset():

    print("\n========== DATASET VALIDATION ==========\n")

    manifest = load_manifest()

    documents = manifest.get("documents", [])
    print_dataset_summary(documents)

    registered_files = set()
    seen_hashes = {}
    seen_document_ids = set()

    total_pdfs = 0
    valid_pdfs = 0
    invalid_pdfs = 0
    duplicate_pdfs = 0

    errors = []

    # Check manifest entries
    
    for entry in documents:

        # Check duplicate document IDs
        document_id = entry.get("document_id")

        if document_id in seen_document_ids:
            errors.append(
                f"Duplicate document ID: {document_id}"
            )
            continue

        if document_id:
            seen_document_ids.add(document_id)

        metadata_valid, message = validate_manifest_entry(entry)
        

        if not metadata_valid:
            errors.append(
                f"{entry.get('filename', 'Unknown')}: {message}"
            )
            continue

        department = entry["department"]
        filename = entry["filename"]

        file_path = RAW_DIR / department / filename

        registered_files.add((department, filename))

        if not file_path.is_file():
            errors.append(f"Missing PDF: {file_path}")
            invalid_pdfs += 1
            continue

        total_pdfs += 1

        pdf_valid, pdf_message = validate_pdf(file_path)

        if not pdf_valid:
            errors.append(f"{filename}: {pdf_message}")
            invalid_pdfs += 1
            continue

        file_hash = calculate_file_hash(file_path)

        if file_hash in seen_hashes:

            duplicate_pdfs += 1

            errors.append(
                f"Duplicate PDF: {filename} "
                f"matches {seen_hashes[file_hash]}"
            )

        else:
            seen_hashes[file_hash] = filename

        valid_pdfs += 1

    # Find PDFs missing from manifest
    actual_files = set()

    for department in VALID_DEPARTMENTS:

        department_path = RAW_DIR / department

        if not department_path.exists():
            errors.append(f"Missing department folder: {department}")
            continue

        for pdf_path in department_path.glob("*.pdf"):

            actual_files.add((department, pdf_path.name))

    unregistered_files = actual_files - registered_files

    for department, filename in unregistered_files:

        errors.append(
            f"PDF missing from manifest: {department}/{filename}"
        )

    # Final report
    print(f"Registered PDFs checked: {total_pdfs}")
    print(f"Valid PDFs: {valid_pdfs}")
    print(f"Invalid PDFs: {invalid_pdfs}")
    print(f"Duplicate PDFs: {duplicate_pdfs}")
    print(f"Unregistered PDFs: {len(unregistered_files)}")

    print("\n========== VALIDATION ERRORS ==========\n")

    if errors:

        for error in errors:
            print(f"[ERROR] {error}")

    else:
        print("No validation errors found.")

    print("\n=======================================\n")


if __name__ == "__main__":
    validate_dataset()