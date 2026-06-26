import re
import os

# Constants
EXPECTED_HEADERS = ["asset_code", "day_no", "asset_type", "filename", "owner_email", "tags"]
VALID_TYPES = {"image", "video", "css", "js", "csv"}

EMAIL_REGEX = re.compile(r"[\w\.-]+@[\w\.-]+\.\w+")
DAY_NO_REGEX = re.compile(r"^\d+$")
ASSET_CODE_REGEX = re.compile(r"A-\d{3}")

MANIFEST_PATH = os.path.join(os.path.dirname(__file__), "assets_manifest.csv")
REPORT_PATH = os.path.join(os.path.dirname(__file__), "reconciliation_report.txt")
DEPLOYMENT_PATH = os.path.join(os.path.dirname(__file__), "deployment_manifest.csv")
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")