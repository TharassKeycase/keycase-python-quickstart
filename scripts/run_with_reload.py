"""Run Keycase tests with hot reload enabled."""
import json
import sys
import os
import threading
import time

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from keycase_agent import ExecutionManager, load_keywords
from keycase_agent.decorators import BeforeRun, AfterRun
from utils.test_storage import close_browser_session, clear_storage
from utils.hot_reload import KeycaseReloader
from utils.failure_screenshot import install_failure_screenshots
from utils.dynamic_values import install_generated_values

# Attach a screenshot to the step when a keyword fails
install_failure_screenshots()
# Generate {{$randomEmail}}, {{$randomName}}, ... before each keyword runs
install_generated_values()

PLAN_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'tests', 'test_data', 'Regression-report.json',
)


# Initial load of keywords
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


def run_test():
    """Run the test execution."""
    try:
        manager = ExecutionManager(mode='local')
        with open(PLAN_PATH, encoding='utf-8') as f:
            execution_plan = json.load(f)
        
        results = manager.execute_local(
            execution_plan,
            project_id="my-project",
            run_id=f"run-{int(time.time())}"
        )
        
        print("Test Results:", results)
    except Exception as e:
        print(f"Test failed: {e}")


def main():
    """Main entry point with hot reload support."""
    # Start the hot reloader in background
    reloader = KeycaseReloader('keywords')
    reloader.start()
    
    print("\n" + "="*50)
    print("🚀 Keycase Test Runner with Hot Reload")
    print("="*50)
    print("📝 Edit your keyword files - they'll reload automatically!")
    print("📌 Commands:")
    print("   'r' or 'run' - Run tests")
    print("   'q' or 'quit' - Exit")
    print("="*50 + "\n")
    
    try:
        while True:
            command = input("\n> ").strip().lower()
            
            if command in ['r', 'run']:
                print("\n🏃 Running tests...")
                run_test()
                
            elif command in ['q', 'quit']:
                break
                
            elif command:
                print(f"Unknown command: {command}")
                
    except KeyboardInterrupt:
        pass
    finally:
        print("\n🛑 Stopping hot reload...")
        reloader.stop()
        print("Goodbye!")


if __name__ == "__main__":
    main()