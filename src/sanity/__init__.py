import argparse
import sys

from .butane import ButaneJob


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="sanity",
        description=""
    )
    parser.add_argument(
        "--butane", "-b", required=True,
        help="Path to the Butane file (.bu/.yaml/.yml)."
    )
    parser.add_argument(
        "--ign", "-o", required=True,
        help="Path to write the Ignition output"
    )
    args = parser.parse_args(argv)

    try:
        butane_job = ButaneJob(args.butane, args.ign)
        butane_job.generate_ignition_file()
    except Exception as e:
        print(f"There was an error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
