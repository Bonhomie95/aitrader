set -e

cd /path/to/aitrader
source .venv/bin/activate

echo "===== AI TRADER CYCLE START =====" >> logs/cron.log

python main.py >> logs/cron.log 2>&1
python -m scheduler.evaluator_runner >> logs/cron.log 2>&1
python -m scheduler.runner >> logs/cron.log 2>&1

# Reflection is heavier → less frequent
python -m scheduler.reflection_runner >> logs/cron.log 2>&1

echo "===== AI TRADER CYCLE END =====" >> logs/cron.log
