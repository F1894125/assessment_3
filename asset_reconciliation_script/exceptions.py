# Custom exceptions and constraints
class InvalidHeaderError(Exception):
    """Raised when the CSV manifest headers do not match expected schema."""
    def __init__(self, message: str = "Invalid CSV headers"):
        super().__init__(message)

class MissingHeaderError(Exception):
    """Raised when required headers are missing from the CSV manifest."""
    def __init__(self, message: str = "Missing required CSV headers"):
        super().__init__(message)

class InvalidAssetCodeError(Exception):
    """Raised when an asset_code does not match the 'A-000' format."""
    def __init__(self, message: str = "Invalid asset_code format"):
        super().__init__(message)

class InvalidDayNoError(Exception):
    """Raised when day_no is not a valid integer or out of the allowed range."""
    def __init__(self, message: str = "Invalid day_no"):
        super().__init__(message)

class InvalidAssetTypeError(Exception):
    """Raised when asset_type is not one of the allowed types."""
    def __init__(self, message: str = "Invalid asset_type"):
        super().__init__(message)

class InvalidEmailError(Exception):
    """Raised when owner_email does not match a valid email format."""
    def __init__(self, message: str = "Invalid owner_email format"):
        super().__init__(message)