
class PipelineError(Exception):
    """Base exception for data pipeline errors."""


class DataValidationError(PipelineError):
    """Raised when the input dataset fails validation."""


class FeatureEncodingError(PipelineError):
    """Raised when categorical feature encoding fails."""
