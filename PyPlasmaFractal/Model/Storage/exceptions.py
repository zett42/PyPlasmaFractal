class StorageError(Exception):
    """Base class for all storage-related exceptions."""

    def __init__(self, name: str, message: str) -> None:
        super().__init__(f"{message}: {name}")
        self.name = name


class StorageCreateDirectoryError(StorageError):
    """Exception raised when a directory could not be created."""

    def __init__(self, directory: str, message: str) -> None:
        super().__init__(directory, message)


class StorageItemNotFoundError(StorageError):
    """Exception raised when an item is not found."""

    def __init__(self, name: str, message: str) -> None:
        super().__init__(name, message)


class StorageItemDeletionError(StorageError):
    """Exception raised when there is an error deleting an item."""

    def __init__(self, name: str, message: str) -> None:
        super().__init__(name, message)


class StorageItemSaveError(StorageError):
    """Exception raised when saving a file fails."""

    def __init__(self, name: str, message: str) -> None:
        super().__init__(name, message)


class StorageItemLoadError(StorageError):
    """Exception raised when there is an error loading a file."""

    def __init__(self, name: str, message: str) -> None:
        super().__init__(name, message)


class StorageItemListingError(StorageError):
    """Exception raised when listing files fails."""

    def __init__(self, directory: str, message: str) -> None:
        super().__init__(directory, message)
