# Helper utilities
class Utility:
    _TRUE_VALUES = ("1", "true", "yes", "on")

    @staticmethod
    def NullToBool(value: str | bool | None, default: bool = False) -> bool:
        if value is None:
            return default
        if isinstance(value, bool):
            return value
        return str(value).strip().lower() in Utility._TRUE_VALUES