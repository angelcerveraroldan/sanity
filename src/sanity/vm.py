from dataclasses import dataclass
from pathlib import Path
from .errors import QemuNotFound

import shutil
import socket
import time
import tempfile
import subprocess


@dataclass
class VMConfig:
    qcow2: Path
    ign: Path
    ssh_host: str
    ssh_port: int
    ram_mb: int
    cpus: int

    def qcow_overlay(self) -> Path:
        """
        Make a copy of the qemu-img so that we dont have to worry about
        mutation.
        """
        workdir = Path(tempfile.mkdtemp(prefix="sanity-vm-"))
        overlay = workdir / "overlay.qcow2"
        subprocess.run(
            ["qemu-img", "create", "-f", "qcow2", "-F", "qcow2",
             "-b", str(self.qcow2), str(overlay)],
            check=True
        )
        return overlay


class VMInstance:
    qcow2: Path
    ign: Path
    ssh_host: str
    ssh_port: int
    ram_mb: int
    cpus: int

    sp: subprocess.Popen | None = None

    def __init__(self, config: VMConfig):
        self.qcow2 = config.qcow_overlay()
        self.ign = config.ign
        self.ssh_host = config.ssh_host
        self.ssh_port = config.ssh_port
        self.ram_mb = config.ram_mb
        self.cpus = config.cpus

    @staticmethod
    def ensure_qemu_exists():
        if shutil.which("qemu-system-x86_64") is None:
            raise QemuNotFound

    def wait_for_port(self, timeout: int = 60):
        limit = time.time() + timeout
        while time.time() < limit:

            with socket.socket() as s:
                s.settimeout(1.0)
                try:
                    s.connect((self.ssh_host, self.ssh_port))
                    return
                except OSError:
                    time.sleep(1.0)

        raise TimeoutError(f"VM could not open {self.ssh_host}:{
                           self.ssh_port} in the maximum time")

    def launch_qemu(self):
        """
        Start qemu with the given qcow2 image
        """
        argv = [
            "qemu-system-x86_64",
            "-m", str(self.ram_mb),
            "-smp", str(self.cpus),
            "-drive", f"file={self.qcow2},if=virtio,cache=none,discard=unmap,format=qcow2",
            "-fw_cfg", f"name=opt/com.coreos/config,file={self.ign}",
            "-device", "virtio-net-pci,netdev=n0",
            "-netdev", f"user,id=n0,hostfwd=tcp::{self.ssh_port}-:22",
            "-nographic",
        ]

        self.sp = subprocess.Popen(
            argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def stop_open_process(self):
        """
        Kill the open process, this needs better error handling
        """
        if self.sp is None:
            return

        self.sp.kill()

    def run(self):
        try:
            self.launch_qemu()
            self.wait_for_port()

            print(f"[sanity] VM up: ssh core@127.0.0.1 -p {self.ssh_port}")
            # For now, sleep a few seconds. This will be deleted later
            time.sleep(3)
        finally:
            self.stop_open_process()


def download_qemu_image():
    """
    Download and temporarily save the CoreOS qcow image
    """
    pass
