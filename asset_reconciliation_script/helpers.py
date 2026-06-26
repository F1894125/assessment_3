from . constants import ASSET_CODE_REGEX, DAY_NO_REGEX, EMAIL_REGEX ,VALID_TYPES
from .exceptions import InvalidAssetCodeError, InvalidDayNoError, InvalidAssetTypeError, InvalidEmailError

def flatten_tags(tag_string: str) -> list:
    """
    Recursively flattens tag strings separated by '|'.

    Args:
        tag_string (str): The raw tag string from the CSV manifest.
    
    Returns:
        list: A flattened list of individual tags.
    """
    if not tag_string:
    # In case there's leading/trailing/succesive pipe characters, an empty list is returned
        return []
    if "|" not in tag_string:
    # For the last tag in the string, we return it as a single-item list
        return [tag_string]
    
    # Split only on the first '|' and recurse on the remainder
    first, rest = tag_string.split("|", 1)
    return [first] + flatten_tags(rest)

def check_row_values(row: dict[str, str], line_no: int):
    """
    Validates the values of a single CSV row.
    
    Args:
        row (dict): A dictionary representing a single row from the CSV manifest.
        line_no (int): The line number of the row in the CSV file for error reporting.
    
    Raises:
        InvalidAssetCodeError: If asset_code does not match the expected format.
        InvalidDayNoError: If day_no is not a valid integer or out of the allowed range.
        InvalidAssetTypeError: If asset_type is not one of the allowed types.
        InvalidEmailError: If owner_email does not match a valid email format.
    """
    asset_code = row["asset_code"].strip()
    if not ASSET_CODE_REGEX.fullmatch(asset_code):
        raise InvalidAssetCodeError(f"Invalid asset_code '{asset_code}' at line {line_no}")

    day_no_raw = row["day_no"].strip()
    if not DAY_NO_REGEX.fullmatch(day_no_raw):
        raise InvalidDayNoError(f"Invalid day_no '{day_no_raw}' at line {line_no}")
    day_no = int(day_no_raw)
    if not (1 <= day_no <= 40):
        raise InvalidDayNoError(f"day_no {day_no} out of allowed range 1-40 at line {line_no}")
    
    asset_type = row["asset_type"].strip().lower()
    if asset_type not in VALID_TYPES:
        raise InvalidAssetTypeError(f"Invalid asset_type '{asset_type}' at line {line_no}")
    
    owner_email = row["owner_email"].strip()
    if not EMAIL_REGEX.fullmatch(owner_email):
        raise InvalidEmailError(f"Invalid owner_email '{owner_email}' at line {line_no}")
    
    return asset_code, day_no, asset_type, owner_email