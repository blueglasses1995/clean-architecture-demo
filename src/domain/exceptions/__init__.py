"""Domain exceptions"""


class DomainException(Exception):
    """Base domain exception"""

    pass


class ValidationError(DomainException):
    """Validation error"""

    pass


class EntityNotFoundError(DomainException):
    """Entity not found"""

    pass


class DuplicateEntityError(DomainException):
    """Duplicate entity error"""

    pass


class BusinessRuleViolationError(DomainException):
    """Business rule violation"""

    pass
