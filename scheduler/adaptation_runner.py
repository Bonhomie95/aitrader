from learning.adaptation import adapt_policies
from utils.logger import setup_logger

log = setup_logger("scheduler")


def run_adaptation_once() -> None:
    adapt_policies()
    log.info("✅ Self-adaptation run complete")


if __name__ == "__main__":
    run_adaptation_once()
