import shutil
from pathlib import Path


class HuggingFaceModelStore:
    def __init__(self, root: Path):
        self._root = root
        self._root.mkdir(parents=True, exist_ok=True)

    def _directory_size(self, dir_name: str) -> int:
        """Size of a directory in bytes"""
        dir = self._root / dir_name
        return sum(f.stat().st_size for f in dir.rglob("*") if f.is_file())

    def storage(self) -> tuple[int, int, int]:
        """
        Returns the total, used, and free space in bytes of the disk
        """
        try:
            total, used, free = shutil.disk_usage("/")
            print(f"Free space: {total / (2**30)} GiB")
        except OSError as e:
            # raise StoreUnavailableError(str(self._root)) from e
            raise e
        return total, used, free

    def remove_dir(self, dir: str):
        path = self._root / dir
        dir_size = self._directory_size(dir)
        if path.exists() and path.is_dir():
            shutil.rmtree(path)
            print(f"Removed directory: {path}. Freed {round(dir_size, 2) / (2**30)} GiB")
        else:
            print(f"Directory {path} does not exist or is not a directory")


if __name__ == "__main__":
    from src.config import get_settings

    settings = get_settings()
    total, used, free = shutil.disk_usage(settings.models_root_dir)
    print(f"Total: {total / (2**30)} GiB")
    print(f"Used: {used / (2**30)} GiB")
    print(f"Free: {free / (2**30)} GiB")

    print(
        HuggingFaceModelStore(settings.models_root_dir)._directory_size("Qwen3-0.6B")
        / (2**30)
    )
