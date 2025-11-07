import subprocess
import shutil
import pathlib

from .errors import ButaneNotFound, ButaneFailed


class ButaneJob:
    butane_path: pathlib.Path
    output_path: pathlib.Path

    def __init__(self, input_p: str, output_p: str):
        """
        Initialize arguments, and check for their validity.

        If inputs were invalid, exceptions will be raised.
        """
        self.butane_path = pathlib.Path(input_p).expanduser().resolve()
        self.output_path = pathlib.Path(output_p).expanduser().resolve()

        # If the parent does not exists, then create it so that we dont have an
        # error when creating the ign file
        if not self.output_path.parent.exists():
            self.output_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.butane_path.exists():
            raise FileNotFoundError(self.butane_path)

        if not self.butane_path.is_file():
            raise IsADirectoryError(self.butane_path)

        # We will allow yaml extensions too, but we should log an error
        if self.butane_path.suffix not in {".bu", ".yml", ".yaml"}:
            raise ValueError("unsupported extension")

    @staticmethod
    def ensure_binary_exists():
        if shutil.which("butane") is None:
            raise ButaneNotFound

    def generate_ignition_file(self) -> pathlib.Path:
        """
        Call the butane binary on some path, with given arguments
        """
        self.ensure_binary_exists()
        argv = ["butane", "--strict", "--pretty", "-o",
                str(self.output_path), str(self.butane_path)]

        try:
            _ = subprocess.run(argv, check=True, capture_output=True,
                               text=True, timeout=10)
        except subprocess.CalledProcessError:
            raise ButaneFailed
        except subprocess.TimeoutExpired:
            raise ButaneFailed

        return self.output_path
