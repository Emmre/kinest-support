"""Compatibility entry point; regenerate static output from the single release.json."""
import argparse
from build_site import build

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    build(parser.parse_args().check)
