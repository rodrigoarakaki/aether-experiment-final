class AetherError(Exception):
    exit_code = 4


class UsageError(AetherError):
    """Uso inválido / metadados inválidos (exit 2)."""
    exit_code = 2


class PolicyBlock(BaseException):
    """Bloqueio por política (exit 3). Herda de BaseException para não ser
    engolido por ``except Exception`` dentro do script ETL."""
    exit_code = 3

    def __init__(self, reason, message=""):
        super().__init__(message)
        self.reason = reason
        self.message = message


class OperationalError(AetherError):
    """Falha operacional (exit 4)."""
    exit_code = 4
