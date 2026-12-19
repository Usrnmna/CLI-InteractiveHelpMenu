"""Compare an existing release's packaged sources with an explicit local Git tree."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_release


def git_sources(root, ref):
    """Read committed blobs and modes without checking out or executing the supplied tree."""
    def git(*args, data=None):
        return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=root, input=data,
                                       env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))

    tree = git("rev-parse", "--verify", "--quiet", "--end-of-options", ref + "^{tree}").decode().strip()
    entries = {}
    for record in git("ls-tree", "-rz", tree).split(b"\0"):
        if not record:
            continue
        header, raw = record.split(b"\t", 1)
        name = os.fsdecode(raw)
        path = Path(name)
        if name not in build_release.SOURCE_FILES and (
                path.parts[0] not in build_release.SOURCE_DIRECTORIES or build_release.excluded_source(path)):
            continue
        mode, kind, oid = header.split()
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise ValueError(f"Unsupported release input in Git tree: {name}")
        entries[name] = (oid, int(mode, 8) & 0o777)

    # One batch avoids launching a process for each of the 1,200+ inputs.
    request = b"".join(oid + b"\n" for oid, _ in entries.values())
    stream = io.BytesIO(git("cat-file", "--batch", data=request))
    hashes, modes = {}, {}
    version = None
    for name, (oid, mode) in entries.items():
        actual, kind, size = stream.readline().split()
        data = stream.read(int(size))
        if actual != oid or kind != b"blob" or len(data) != int(size) or stream.read(1) != b"\n":
            raise ValueError(f"Incomplete Git object: {name}")
        hashes[name] = hashlib.sha256(data).hexdigest()
        modes[name] = mode
        if name == "VERSION":
            version = data.decode().strip()
    return tree, version, hashes, modes


def archive_sources(path, prefix, runtime):
    """Read canonical regular source members in place, excluding only the compiled launcher."""
    hashes, modes = {}, {}
    with tarfile.open(path, "r:gz") as archive:
        for member in archive:
            name = member.name.removeprefix(prefix)
            if (member.name != prefix + name or not name or name.startswith("/") or ".." in Path(name).parts
                    or Path(name).as_posix() != name or name in hashes or not member.isfile() or member.issparse()):
                raise ValueError(f"Invalid or duplicate archive input: {member.name}")
            digest = hashlib.sha256()
            with archive.extractfile(member) as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            hashes[name] = digest.hexdigest()
            modes[name] = member.mode
    if runtime:
        if modes.pop("cli-help", None) != 0o755:
            raise ValueError("Missing or non-executable runtime launcher")
        del hashes["cli-help"]
    return hashes, modes


def unique_keys(items):
    """Reject ambiguous JSON manifests instead of using the last occurrence."""
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("Duplicate manifest key")
    return result


def compare(root, ref, directory):
    """Return independent manifest and archive differences, with Git as the expected source."""
    info = json.loads((directory / "BUILD-INFO.json").read_text(), object_pairs_hook=unique_keys)
    version = info["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[a-z0-9.]+)?", version):
        raise ValueError("Invalid candidate version")
    tree, expected_version, hashes, modes = git_sources(root, ref)
    base = f"cli-interactive-help-v{version}"
    differences = {}

    def check(label, actual, archive_modes=None):
        """Keep missing paths separate from mismatched bytes and permission bits."""
        shared = hashes.keys() & actual.keys()
        delta = dict(missing=sorted(hashes.keys() - actual.keys()), extra=sorted(actual.keys() - hashes.keys()),
                     content=sorted(name for name in shared if hashes[name] != actual[name]))
        if archive_modes is not None:
            delta["mode"] = {name: {"git": oct(modes[name]), "archive": oct(archive_modes[name])}
                             for name in sorted(shared) if modes[name] != archive_modes[name]}
        differences[label] = delta

    check("manifest", info["source_files"])
    for label, suffix in (("source", "-source.tar.gz"), ("runtime", "-linux-x86_64.tar.gz")):
        check(label, *archive_sources(directory / (base + suffix), base + "/", label == "runtime"))
    missing_required = sorted(set(build_release.SOURCE_FILES) - hashes.keys())
    match = (version == expected_version and not missing_required
             and not any(any(delta.values()) for delta in differences.values()))
    return dict(tree=tree, git_version=expected_version, package_version=version, git_inputs=len(hashes),
                missing_required=missing_required, differences=differences, match=match)


def main():
    """Exit 0 on exact agreement, 1 on differences or 2 on unreadable inputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", required=True, help="intended local commit or tree")
    parser.add_argument("directory", type=Path, help="existing first-build directory")
    args = parser.parse_args()
    try:
        result = compare(build_release.ROOT, args.ref, args.directory)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, tarfile.TarError,
            EOFError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return int(not result["match"])


if __name__ == "__main__":
    sys.exit(main())
