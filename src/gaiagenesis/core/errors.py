"""Domain-specific errors used for actionable failure reporting."""
class GAIAGENESISException(Exception):
    """Base exception for expected project errors."""
class ScenarioValidationError(GAIAGENESISException):
    """Scenario failed structural or semantic validation."""
class ModelInputError(GAIAGENESISException):
    """A model input is outside its admissible domain."""
