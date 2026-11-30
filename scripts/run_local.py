import json
import sys
import os

# Add parent directory to path BEFORE imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from keycase_agent import ExecutionManager, load_keywords
from keycase_agent import BeforeRun, AfterRun
from utils.test_storage import close_browser_session, clear_storage
from utils.failure_screenshot import install_failure_screenshots
from utils.dynamic_values import install_generated_values

# Attach a screenshot to the step when a keyword fails
install_failure_screenshots()
# Generate {{$randomEmail}}, {{$randomName}}, ... before each keyword runs
install_generated_values()


# Load keywords
load_keywords('keywords')

@BeforeRun
def before_run():
    print("Setting up test environment...")
    

@AfterRun
def after_run():
    print("Cleaning up test environment...")
    close_browser_session()
    clear_storage()

    print("Cleanup complete")

# Create manager in local mode
manager = ExecutionManager(mode='local')

PLAN_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'tests', 'test_data', 'Regression-report.json',
)
with open(PLAN_PATH, encoding='utf-8') as f:
    execution_plan = json.load(f)

# Execute plan (can be dict or JSON string)
results = manager.execute_local(
    execution_plan,
    project_id="my-project",
    run_id="run-123"
)

print(results)