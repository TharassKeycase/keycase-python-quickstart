"""Hot reload support for Keycase keyword development."""
import sys
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from keycase_agent import load_keywords
from keycase_agent.decorators import keyword_registry


# Modules that hold run state (browser session, stored values). They are never
# unloaded: a fresh copy would start empty, and the BeforeRun/AfterRun hooks,
# which imported the original copy, would no longer see the keywords' session.
PRESERVED_MODULES = frozenset({'utils', 'utils.test_storage', 'utils.hot_reload'})

# Editors often emit several modified events for one save; reload once.
DEBOUNCE_SECONDS = 0.5


class KeycaseReloader(FileSystemEventHandler):
    """Handles hot reloading of Keycase keywords."""

    def __init__(self, keywords_dir='keywords', watch_dirs=None):
        self.keywords_dir = keywords_dir
        self.watch_dirs = watch_dirs or ['keywords', 'pages', 'utils']
        self.observer = Observer()
        self._last_reload = 0.0

    def on_modified(self, event):
        """Handle file modification events."""
        if event.src_path.endswith('.py') and not event.is_directory:
            now = time.monotonic()
            if now - self._last_reload < DEBOUNCE_SECONDS:
                return
            self._last_reload = now
            print(f"🔄 Detected change in: {event.src_path}")
            self.reload_keywords()

    def _should_unload(self, module_name):
        """True for modules inside a watched package (exact name or a submodule)."""
        if module_name in PRESERVED_MODULES:
            return False
        return any(
            module_name == dir_name or module_name.startswith(dir_name + '.')
            for dir_name in self.watch_dirs
        )

    def reload_keywords(self):
        """Clear and reload all keywords and their dependencies."""
        try:
            # Clear the keyword registry
            keyword_registry.keywords.clear()

            # Clear imported modules from all watched directories
            modules_to_reload = [
                name for name in list(sys.modules) if self._should_unload(name)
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