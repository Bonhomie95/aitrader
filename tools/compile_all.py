import compileall
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    print("🧪 Running full project compile check...\n")
    ok = compileall.compile_dir(
        str(ROOT),
        quiet=1,
        force=True,
    )

    if not ok:
        print("\n❌ Compile errors detected")
        sys.exit(1)

    print("✅ All files compiled successfully")


if __name__ == "__main__":
    main()
