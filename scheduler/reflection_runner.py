from learning.reflection_engine import run_reflection
from learning.reflection_memory import init_reflection_table
from utils.logger import setup_logger

log = setup_logger("scheduler")


def run_reflection_once() -> None:
    init_reflection_table()
    run_reflection()
    log.info("✅ Reflection run complete")


if __name__ == "__main__":
    run_reflection_once()
