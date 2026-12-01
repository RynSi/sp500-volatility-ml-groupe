"""Run notebook code cells in fresh Jupyter kernels without storing data outputs."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager

ROOT = Path(__file__).resolve().parents[1]


def select_chapters(root, shared=False):
    """The upstream example is a placeholder; shared mode reads only chapter 00."""
    pattern = "00_*.ipynb" if shared else "[0-9][0-9]_*.ipynb"
    chapters = sorted((Path(root) / "notebooks").glob(pattern))
    if not chapters:
        raise FileNotFoundError(f"No course chapters match {pattern}")
    return chapters


def kernel_options(folder, stem, transport):
    """Use local loopback by default; IPC is an explicit option for restricted hosts."""
    if transport not in ("tcp", "ipc"):
        raise ValueError(f"Unsupported kernel transport: {transport}")
    return {
        "transport": transport,
        "ip": "127.0.0.1" if transport == "tcp" else str(Path(folder) / "sock"),
        "connection_file": str(Path(folder) / f"{stem}.json"),
    }


def check(chapters, transport="tcp", root=ROOT):
    with tempfile.TemporaryDirectory(prefix="course_kernels_") as folder:
        spec = Path(folder) / "course"
        spec.mkdir()
        (spec / "kernel.json").write_text(json.dumps({
            "argv": [sys.executable, "-B", "-m", "ipykernel_launcher", "-f", "{connection_file}"],
            "display_name": "Course verification", "language": "python",
        }))
        manager = KernelSpecManager(kernel_dirs=[folder], ensure_native_kernel=False)
        for path in chapters:
            notebook = json.loads(path.read_text())
            kernel = KernelManager(kernel_name="course", kernel_spec_manager=manager,
                                   **kernel_options(folder, path.stem, transport))
            kernel.start_kernel(cwd=root)
            client = kernel.client()
            try:
                client.start_channels()
                client.wait_for_ready(timeout=25)
                executed = 0
                for cell in notebook["cells"]:
                    if cell["cell_type"] != "code":
                        continue
                    reply = client.execute_interactive("".join(cell["source"]), timeout=60, output_hook=lambda _: None)
                    if reply["content"]["status"] != "ok":
                        raise RuntimeError(f"{path.name}, code cell {executed + 1}: {reply['content']}")
                    executed += 1
                print(f"{path.name}: {executed} code cells passed")
            finally:
                client.stop_channels()
                kernel.shutdown_kernel(now=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shared", action="store_true", help="Check only shared chapter 00.")
    parser.add_argument("--transport", choices=("tcp", "ipc"), default="tcp",
                        help="Local Jupyter transport (default: TCP loopback).")
    args = parser.parse_args()
    check(select_chapters(ROOT, shared=args.shared), transport=args.transport)


if __name__ == "__main__":
    main()
