#!/usr/bin/env python3
"""Build and check Qosqo from the repository root. See docs/build.md."""
import argparse
from pathlib import Path
import subprocess
import sys
import tarfile

if sys.version_info < (3, 11) or not sys.platform.startswith("linux"):
    sys.exit("Use Python 3.12 on x86-64 Linux. See docs/build.md.")

from maintenance import preflight, project, release


def visits(value):
    n = int(value)
    if not 1 <= n <= 104:
        raise argparse.ArgumentTypeError("choose 1 to 104 stops")
    return n


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    doctor = commands.add_parser("doctor", help="check local tools, libraries and compiler")
    doctor.add_argument("--flatpak", action="store_true", help="also inspect Linux packaging tools")
    verify = commands.add_parser("verify", help="compare compiler inputs and sound with 1.1.0")
    verify.add_argument("--world", action="store_true", help="also compare the generated world")
    build = commands.add_parser("build", help="compile the world offline and install it under game/data")
    restore = commands.add_parser("restore", help="reuse the data from a local 1.1.0 source.tar.xz")
    restore.add_argument("archive", type=Path)
    for command in (build, restore):
        command.add_argument("--force", action="store_true",
                             help="replace even a changed or current world, retaining a backup in build/")
    test = commands.add_parser("test", help="run the five headless checks with isolated settings")
    test.add_argument("--paths", action="store_true",
                      help="also check physical thresholds and 340 camera/movement routes")
    test.add_argument("--tour", nargs="?", const=104, type=visits, metavar="N",
                      help="also play a headless expedition through N stops (default all 104)")
    commands.add_parser("flatpak", help="export the prepared game and create a local Flatpak")
    options = parser.parse_args()
    if options.action == "doctor":
        preflight.doctor(bundle=options.flatpak)
    elif options.action == "verify":
        release.verify(world=options.world)
    else:
        with project.exclusive():
            if options.action == "build":
                project.prepare(force=options.force)
            elif options.action == "restore":
                project.prepare(options.archive.resolve(), force=options.force)
            elif options.action == "test":
                project.tests(options.tour, options.paths)
            elif options.action == "flatpak":
                project.package()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError, tarfile.TarError) as error:
        sys.exit(f"qosqo: {error}")
    except KeyboardInterrupt:
        sys.exit("Interrupted.")
