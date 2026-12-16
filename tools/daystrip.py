"""Pack unmodified WebP frames into the little-endian calendar seek table."""
from pathlib import Path
import struct


def needed(slot):
    return ((slot % 3 == 0 or 27 <= slot <= 47 or 99 <= slot <= 117)
            and (slot % 6 == 0 or 27 <= slot <= 117))


def slots():
    for state in range(20):
        for slot in range(144):
            if needed(slot):
                yield state, slot


def pack(folder, destination, *, flat=False):
    """Use separate weather folders, or the camera's flat set of captures."""
    from PIL import Image

    header = bytearray(20 * 144 * 8)
    frames = 0
    payload = bytearray()
    for state, slot in slots():
        name = f"{state:02}-{slot:03}.webp" if flat else f"{state:02}/{slot:03}.webp"
        path = Path(folder) / name
        with Image.open(path) as im:
            if im.size != (948, 232) or im.format != "WEBP":
                raise ValueError(f"Expected a 948 by 232 WebP at {path}")
            im.verify()
        data = path.read_bytes()
        struct.pack_into("<II", header, (state * 144 + slot) * 8,
                         len(header) + len(payload), len(data))
        payload.extend(data)
        frames += 1
    if frames != 1320:
        raise ValueError("Update the calendar reader and tests for this schedule.")
    Path(destination).write_bytes(header + payload)
    print(f"{frames} calendar frames, {len(header) + len(payload)} bytes")


if __name__ == "__main__":
    # Camera output used by studio/render.py. The source builder calls pack().
    pack("qa/year", "game/data/daystrip.dat", flat=True)
