r"""Collect the accepted subjects of one or more sweep runs into ONE flat subjects.yaml.

    .venv\Scripts\python.exe tools\dcp\dcp_collect_subjects.py output\test6\run-xxxx [more runs] [--min-devices N]
                                                          [--out data\counterpoint\subjects.yaml]

Reads each run's receipts and the `.audition` claims the watcher leaves beside them; a subject without a clean
audition is left out. Thin CLI facade: the collection lives in subject_generator.subject_dcp_collect, and the file is
written whole and atomically, so a reader never sees half of it. The committed per-frame library under
data\\counterpoint\\subjects is untouched.
"""
import argparse
from pathlib import Path

from subject_generator.subject_dcp_collect import subjects_file
from subject_generator.subject_dcp_sweep_records import write_export

_ROOT: Path = Path(__file__).resolve().parents[2]
DEFAULT_OUT: Path = _ROOT / "data" / "counterpoint" / "subjects.yaml"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("runs", type=Path, nargs="+", help="Run directories (a later run replaces an earlier one)")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help=f"The one file to write (default: {DEFAULT_OUT})")
    parser.add_argument("--min-devices", type=int, default=0, metavar="N",
                        help="Keep only subjects whose audition certifies at least N clean devices")
    args = parser.parse_args()
    assert args.min_devices >= 0, "--min-devices is not negative"
    runs = [run.resolve() for run in args.runs]
    content = subjects_file(runs, min_devices=args.min_devices)
    assert content["subjects"], f"no accepted subjects with a clean audition in {', '.join(map(str, runs))}"
    write_export(args.out, content)
    print(f"Wrote {content['subject_count']} subject(s) to {args.out}", flush=True)


if __name__ == "__main__":
    main()
