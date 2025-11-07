import argparse
import pathlib
import sys

from .file_gen import ButaneJob
from .vm import VMConfig, VMInstance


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
    parser.add_argument(
        "--qcow", "-q", required=True,
        help="Path to the fedora-coreos.qcow2"
    )
    parser.add_argument(
        "--ssh_port", type=int, default=2222,
        help="Host port forwarded to guest 22 (default: 2222)"
    )
    parser.add_argument(
        "--ssh_host", type=str, default="127.0.0.1",
        help="Host to SSH into (default: 127.0.0.1)"
    )
    args = parser.parse_args(argv)

    try:
        butane_job = ButaneJob(args.butane, args.ign)
        ig_p = butane_job.generate_ignition_file()
        qcow_p = pathlib.Path(args.qcow).expanduser().resolve()
        vm_config = VMConfig(qcow2=qcow_p, ign=ig_p, ssh_host=args.ssh_host,
                             ssh_port=args.ssh_port, ram_mb=256, cpus=2)
        VMInstance(vm_config).run()
    except Exception as e:
        print(f"There was an error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
