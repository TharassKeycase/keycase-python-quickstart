"""Run Keycase WebSocket agent with hot reload support."""
import sys
import threading
from pathlib import Path

# Add parent directory to path so we can import utils
sys.path.insert(0, str(Path(__file__).parent.parent))

from keycase_agent.agent import KeycaseAgent
from keycase_agent.config import load_config
from dotenv import load_dotenv
from keycase_agent import load_keywords
from keycase_agent.decorators import BeforeRun, AfterRun
from utils.test_storage import close_browser_session, clear_storage
from utils.hot_reload import KeycaseReloader
from utils.failure_screenshot import install_failure_screenshots
from utils.dynamic_values import install_generated_values

# Attach a screenshot to the step when a keyword fails
install_failure_screenshots()
# Generate {{$randomEmail}}, {{$randomName}}, ... before each keyword runs
install_generated_values()


@BeforeRun
def before_run():
    print("Before run....")
        
    
@AfterRun
def after_run():
    close_browser_session()
    clear_storage()


def start_agent():
    """Start the Keycase WebSocket agent."""
    load_dotenv()
    
    # Load keywords initially
    load_keywords('keywords')
    
    # Load configuration from environment
    config = load_config()
    
    # Create and start agent
    agent = KeycaseAgent(config)
    
    print("\n" + "="*60)
    print("🚀 Keycase WebSocket Agent with Hot Reload")
    print("="*60)
    print("📝 Edit your keyword files - they'll reload automatically!")
    print("🔌 WebSocket agent is running and listening for commands...")
    print("📌 Press Ctrl+C to stop")
    print("="*60 + "\n")
    
    return agent


def main():
    """Main entry point with hot reload support."""
    # Start the hot reloader for keywords, pages, and utils
    reloader = KeycaseReloader('keywords', watch_dirs=['keywords', 'pages', 'utils'])
    reloader.start()
    
    try:
        # Start the agent
        agent = start_agent()
        
        # Keep the agent running
        agent.start()
        
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
    finally:
        print("Stopping hot reload...")
        reloader.stop()
        print("Cleanup complete. Goodbye!")


if __name__ == "__main__":
    main()