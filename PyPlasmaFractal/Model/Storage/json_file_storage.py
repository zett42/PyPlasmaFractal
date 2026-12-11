import json
from enum import Enum
from pathlib import Path
from typing import *

from .exceptions import (
    StorageCreateDirectoryError,
    StorageItemDeletionError,
    StorageItemListingError,
    StorageItemLoadError,
    StorageItemNotFoundError,
    StorageItemSaveError,
)
from .storage import Storage


class EnumJSONEncoder(json.JSONEncoder):
    """ Custom JSON encoder for Enum objects (which are not serializable by default)."""

    def default(self, o: Any):
        if isinstance(o, Enum):
            return o.name
        return json.JSONEncoder.default(self, o)


class JsonFileStorage(Storage[Dict[str, Any]]):
    """
    A class that provides storage operations for JSON files.
    """

    def __init__(self, directory: str, list_extension: bool = True) -> None:
        """
        Initialize a JsonFileStorage object from a directory path.

        Args:
            directory (str): The base directory where the JSON files will be stored.
            list_extension (bool): Whether to list file extensions in the output of the list method.

        Raises:
            StorageCreateDirectoryError: If the directory cannot be created.
        """
        self.directory = Path(directory)
        self.list_extension = list_extension
        try:
            self.directory.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            raise StorageCreateDirectoryError(str(self.directory), "Could not create directory") from e

    def load(self, name: str) -> Dict[str, Any]:
        """
        Load a JSON file from the storage directory.

        Args:
            name (str): The name of the JSON file to load.

        Returns:
            Dict[str, Any]: The loaded JSON data.

        Raises:
            StorageItemNotFoundError: If the specified file is not found.
            StorageItemLoadError: If the JSON file cannot be loaded.
        """
        # Add the .json extension to the filename, if missing
        name = self._ensure_extension(name)
        path = self.directory / name
        try:
            with path.open('r') as file:
                return json.load(file)
        except FileNotFoundError as e:
            raise StorageItemNotFoundError(name, "File not found") from e
        except Exception as e:
            raise StorageItemLoadError(name, "Could not load JSON file") from e

    def save(self, data: Dict[str, Any], name: str) -> None:
        """
        Save JSON data to a file in the storage directory.

        Args:
            data (Dict[str, Any]): The JSON data to save.
            name (str): The name of the JSON file to save.

        Raises:
            StorageItemSaveError: If the JSON file cannot be saved.
        """
        # Add the .json extension to the filename, if missing
        name = self._ensure_extension(name)
        path = self.directory / name
        try:
            with path.open('w') as file:
                json.dump(data, file, indent=4, cls=EnumJSONEncoder)
        except Exception as e:
            raise StorageItemSaveError(name, "Could not save JSON file") from e

    def delete(self, name: str) -> None:
        """
        Delete a JSON file from the storage directory.

        Args:
            name (str): The name of the JSON file to delete.

        Raises:
            StorageItemNotFoundError: If the specified file is not found.
            StorageItemDeletionError: If the file cannot be deleted.
        """
        name = self._ensure_extension(name)
        path = self.directory / name
        try:
            path.unlink()
        except FileNotFoundError as e:
            raise StorageItemNotFoundError(name, "File not found") from e
        except Exception as e:
            raise StorageItemDeletionError(name, "Could not delete file") from e

    def list(self) -> List[str]:
        """
        List all JSON files in the storage directory.

        Returns:
            List[str]: A list of filenames of all JSON files.

        Raises:
            StorageItemListingError: If the files in the directory cannot be listed.
        """
        try:
            return [file.name if self.list_extension else file.stem for file in self.directory.glob('*.json')]

        except Exception as e:
            raise StorageItemListingError(str(self.directory), "Could not list files from directory") from e

    def exists(self, name: str) -> bool:
        """
        Check if a JSON file exists in the storage directory.

        Args:
            name (str): The name of the JSON file to check.

        Returns:
            bool: True if the file exists, False otherwise.
        """
        name = self._ensure_extension(name)
        return (self.directory / name).exists()

    def get_full_path(self, name: str) -> str:
        """
        Get the full path of a JSON file in the storage directory.

        Args:
            name (str): The name of the JSON file.

        Returns:
            str: The full path of the JSON file.
        """
        name = self._ensure_extension(name)
        return str(self.directory / name)

    @staticmethod
    def _ensure_extension(filename: str) -> str:
        """
        Ensure that the filename has a .json extension.

        Args:
            filename (str): The filename to check.

        Returns:
            str: The filename with .json extension.
        """
        filename = Path(filename)
        return str(filename if filename.suffix.lower() == '.json' else filename.with_suffix('.json'))
