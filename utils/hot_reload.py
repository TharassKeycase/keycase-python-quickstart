"""Hot reload support for Keycase keyword development."""
import importlib
import sys
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from keycase_agent import load_keywords
from keycase_agent.decorators import keyword_registry


class KeycaseReloader(FileSystemEventHandler):
    """Handles hot reloading of Keycase keywords."""
    
    def __init__(self, keywords_dir='keywords', watch_dirs=None):
        self.keywords_dir = keywords_dir
        self.watch_dirs = watch_dirs or ['keywords', 'pages', 'utils']
        self.observer = Observer()
        
    def on_modified(self, event):
        """Handle file modification events."""
        if event.src_path.endswith('.py') and not event.is_directory:
            print(f"🔄 Detected change in: {event.src_path}")
            self.reload_keywords()
    
    def reload_keywords(self):
        """Clear and reload all keywords and their dependencies."""
        try:
            # Clear the keyword registry
            keyword_registry.keywords.clear()
            
            # Clear imported modules from all watched directories
            modules_to_reload = [
                name for name in sys.modules.keys() 
                if any(name.startswith(dir_name) for dir_name in self.watch_dirs)
            ]
            
            for module_name in modules_to_reload:
                del sys.modules[module_name]
            
            # Reload all keywords
            load_keywords(self.keywords_dir)
            
            print(f"✅ Reloaded keywords: {list(keyword_registry.keywords.keys())}")
            
        except Exception as e:
            print(f"❌ Reload failed: {e}")
    
    def start(self):
        """Start watching for file changes."""
        for watch_dir in self.watch_dirs:
            path = Path(watch_dir).resolve()
            if path.exists():
                self.observer.schedule(self, str(path), recursive=True)
                print(f"👁️  Watching: {path}")
        
        self.observer.start()
        print(f"🔍 Hot reload active for: {', '.join(self.watch_dirs)}")
        
    def stop(self):
        """Stop the file watcher."""
        self.observer.stop()
        self.observer.join()


def enable_hot_reload(keywords_dir='keywords'):
    """
    Enable hot reloading for keyword development.
    
    Usage:
        from utils.hot_reload import enable_hot_reload
        reloader = enable_hot_reload()
        # Your test code here
        # Press Ctrl+C to stop
    """
    reloader = KeycaseReloader(keywords_dir)
    reloader.start()
    
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping hot reload...")
        reloader.stop()
    
    return reloader