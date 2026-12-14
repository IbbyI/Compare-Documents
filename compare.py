import argparse
import os
import sys
import time

from utils.comparison import compare_docs
from utils.hash import file_hash
from utils.logger import log, setup_logging
from utils.reader import ReadError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="compare",
        description="Compare two documents (.txt, .pdf, .xlsx, .docx) for equality, "
        "line-level differences and word-level similarity.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("-f", "--file", nargs=2, required=True,
                        metavar=("FIRST", "SECOND"), help="paths of the two files")
    parser.add_argument("-o", "--output", default="output.txt", help="report path")
    return parser


def main(argv: list[str] | None = None) -> int:
    start = time.time()
    setup_logging()
    log("info", "Starting program.")
    args = build_parser().parse_args(argv)
    doc_1, doc_2 = args.file

    for path in (doc_1, doc_2):
        if not os.path.isfile(path):
            print(f"Error: file not found: {path}")
            log("error", f"File not found: {path}")
            return 2

    try:
        if file_hash(doc_1) == file_hash(doc_2):
            print(f"{doc_1} and {doc_2} are byte-identical.")
            log("info", f"{doc_1} and {doc_2} are byte-identical.")
            return 0
        compare_docs(doc_1, doc_2, args.output)
    except (ReadError, OSError) as e:
        print(f"Error: {e}")
        log("error", str(e), exc_info=True)
        return 1

    elapsed = round(time.time() - start, 2)
    print(f"Time taken: {elapsed}s")
    log("info", f"Time taken: {elapsed}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
