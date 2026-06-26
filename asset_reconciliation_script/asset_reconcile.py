import os
import csv
from dataclasses import dataclass
from collections import defaultdict

from .constants import EXPECTED_HEADERS
from .exceptions import InvalidHeaderError, MissingHeaderError, InvalidAssetCodeError, InvalidDayNoError, InvalidAssetTypeError, InvalidEmailError
from .helpers import flatten_tags, check_row_values


@dataclass(slots=True)
class Asset:
    asset_code: str
    day_no: int
    asset_type: str
    filename: str
    owner_email: str
    tags: list[str]


class ReconciliationReport:
    def __init__(self):
        """
        Initializes the ReconciliationReport with empty lists for valid assets, invalid entries, and warnings.
        """
        self.valid_assets: list[Asset] = []
        self.invalid_entries: list[str] = []
        self.warnings: list[str] = []
        self.asset_code_map: dict[str, list[Asset|None]] = defaultdict(list)
        self.duplicate_codes: dict[str, list[Asset|None]] = defaultdict(list)
        self.conflicting_filenames: dict[str, list[str]] = defaultdict(list)
        self.missing_files: set[str] = set()
        self.orphan_files: set[str] = set()
        self.grouped: dict[int, dict[str, list[Asset]]] = defaultdict(lambda: defaultdict(list))
    
    def read_manifest(self, manifest_path: str) -> list[dict[str, str]]:
        """
        Reads CSV manifest and returns a list of rows as dicts.
        
        Args:
            manifest_path (str): Path to the CSV manifest file.
        
        Returns:
            list: List of dictionaries representing each row in the manifest.
        
        Raises:
            InvalidHeaderError: If the CSV headers do not match the expected schema.
        """
        with open(manifest_path, newline="", encoding="utf-8") as manifest_file:
            reader = csv.DictReader(manifest_file)
            if reader.fieldnames != EXPECTED_HEADERS: # Checking for exact match of headers
                raise InvalidHeaderError(f"Expected headers {EXPECTED_HEADERS}, got {reader.fieldnames}")
            return list(reader)


    def validate_row(self, row: dict[str, str], line_no: int) -> tuple[bool, str, Asset|None]:
        """
        Validates a single CSV row.

        Args:
            row (dict): A dictionary representing a single row from the CSV manifest.
            line_no (int): The line number of the row in the CSV file for error reporting.
        
        Returns:
            tuple: A tuple containing a boolean indicating validity, an error message if invalid, and the Asset object or None.
        
        Raises:
            MissingHeaderError: If required headers are missing from the row.
            InvalidAssetCodeError: If asset_code does not match the expected format.
            InvalidDayNoError: If day_no is not a valid integer or out of the allowed range.
            InvalidAssetTypeError: If asset_type is not one of the allowed types.
            InvalidEmailError: If owner_email does not match a valid email format.
        """
        # Checking for missing columns or None values
        missing = [k for k in EXPECTED_HEADERS if k not in row or row[k] is None]
        if missing:
            raise MissingHeaderError(f"Missing required headers {missing} at line {line_no}")

        try:
            # Validating columns of the row using the regexes in the helper function
            asset_code, day_no, asset_type, owner_email = check_row_values(row, line_no)
        except (InvalidAssetCodeError, InvalidDayNoError, InvalidAssetTypeError, InvalidEmailError) as e:
            return False, str(e), None

        filename = row["filename"].strip()
        
        # Flatten tags using recursion helper and strip empties
        tags_raw = row.get("tags", "")
        tags = [t.strip() for t in flatten_tags(tags_raw) if t and t.strip()]

        asset = Asset(
            asset_code=asset_code,
            day_no=day_no,
            asset_type=asset_type,
            filename=filename,
            owner_email=owner_email,
            tags=tags
        )

        return True, "", asset


    def reconcile(self, manifest_path: str, assets_dir: str, report_path: str, deployment_path: str):
        """
        Reconciliation method implementing the required tasks and outputs.
        
        Args:
            manifest_path (str): Path to the CSV manifest file.
            assets_dir (str): Path to the directory containing the assets.
            report_path (str): Path to the output report file.
            deployment_path (str): Path to the output deployment file.
        
        
        """
        rows = self.read_manifest(manifest_path)

        # Validating rows using the validate_row method
        for idx, row in enumerate(rows, start=2):
            status, message, asset = self.validate_row(row, idx)
            if not status:
                self.invalid_entries.append(message)
                continue
            if asset.day_no > 30:
                self.warnings.append(f"Asset {asset.asset_code} references Day {asset.day_no}")
            self.valid_assets.append(asset)

        # Detecting duplicates and conflicting filenames
        for asset in self.valid_assets:
            self.asset_code_map[asset.asset_code].append(asset)

        self.duplicate_codes = {key: value for key, value in self.asset_code_map.items() if len(value) > 1}
        for code, asset_list in self.duplicate_codes.items():
            name_count = len({asset.filename for asset in asset_list})
            if name_count > 1:
                self.conflicting_filenames[code] = [asset.filename for asset in asset_list]

        # Files comparison using set operations
        manifest_files = {asset.filename for asset in self.valid_assets} # Set containing filenames of valid assets
        try:
            actual_files = {file for file in os.listdir(assets_dir) if os.path.isfile(os.path.join(assets_dir, file))}
        except FileNotFoundError:
            actual_files = set()

        self.missing_files = manifest_files - actual_files # Set difference to find files in manifest but not in assets directory
        self.orphan_files = actual_files - manifest_files # Set difference to find files in assets directory but not in manifest

        
        for asset in self.valid_assets:
            self.grouped[asset.day_no][asset.asset_type].append(asset)

        # Write deployment CSV
        with open(deployment_path, "w", newline="", encoding="utf-8") as deployment_manifest:
            writer = csv.writer(deployment_manifest)
            writer.writerow(EXPECTED_HEADERS)
            for asset in self.valid_assets:
                if asset.filename in actual_files and asset.asset_code not in self.duplicate_codes:
                    writer.writerow([asset.asset_code, asset.day_no, asset.asset_type, asset.filename, asset.owner_email, "|".join(asset.tags)])

        # Write reconciliation report
        with open(report_path, "w", encoding="utf-8") as report:
            report.write("Reconciliation Report\n")
            report.write("============================================================\n\n")
            report.write(f"Total manifest rows: {len(rows)}\n")
            report.write(f"Valid rows: {len(self.valid_assets)}\n")
            report.write(f"Invalid rows: {len(self.invalid_entries)}\n")
            report.write(f"Duplicate asset codes: {len(self.duplicate_codes)}\n")
            report.write(f"Conflicting filenames: {len(self.conflicting_filenames)}\n")
            report.write(f"Missing files: {len(self.missing_files)}\n")
            report.write(f"Orphan files: {len(self.orphan_files)}\n")
            report.write(f"Warnings (day > 30): {len(self.warnings)}\n\n")

            if self.invalid_entries:
                report.writelines(["\nInvalid entries:\n", "============================================================\n"])
                for entry in self.invalid_entries:
                    report.write(f"- {entry}\n")

            if self.duplicate_codes:
                report.writelines([
                    "\nDuplicate asset codes and their filenames:\n",
                    "============================================================\n"
                ])
                for code, assets in self.duplicate_codes.items():
                    files = ", ".join({asset.filename for asset in assets})
                    report.write(f"- {code}: {files}\n")

            if self.missing_files:
                report.writelines([
                    "\nMissing files referenced in manifest:\n",
                    "============================================================\n"
                ])
                for file in sorted(list(self.missing_files), key=lambda s: s.lower()):
                    report.write(f"- {file}\n")

            if self.orphan_files:
                report.writelines([
                    "\nOrphan files in assets directory:\n",
                    "============================================================\n"
                ])
                for file in sorted(list(self.orphan_files), key=lambda s: s.lower()):
                    report.write(f"- {file}\n")

            if self.warnings:
                report.writelines([
                    "\nWarnings:\n",
                    "============================================================\n"
                ])
                for warning in self.warnings:
                    report.write(f"- {warning}\n")