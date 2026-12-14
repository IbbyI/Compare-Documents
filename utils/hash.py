import hashlib

CHUNK_SIZE = 65536


def file_hash(path: str) -> str:
    """SHA-256 of the raw file bytes, read in chunks."""
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(CHUNK_SIZE), b""):
            sha.update(chunk)
    return sha.hexdigest()


def text_hash(text: str) -> str:
    """SHA-256 of extracted text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
