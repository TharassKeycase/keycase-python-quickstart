
import sys
from pathlib import Path
# Add parent directory to path so we can import utils
sys.path.insert(0, str(Path(__file__).parent.parent))

from keycase_agent import KeycaseAgent, load_config, load_keywords
from keycase_agent import BeforeRun, AfterRun
from dotenv import load_dotenv
from utils.test_storage import close_browser_session, clear_storage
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

load_dotenv()
# Load keywords
load_keywords('keywords')
# Load configuration from environment
config = load_config()

# Create and start agent
agent = KeycaseAgent(config)
agent.start()
