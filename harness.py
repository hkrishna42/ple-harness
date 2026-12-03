"""Root entry that Kaggle's submission requirements name (rule R18).

The harness lives in the harness/ package and serve.py starts it, so this script only runs
serve.py. Never import this file: `import harness` resolves to the package.
"""

import runpy
from pathlib import Path

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).with_name("serve.py")), run_name="__main__")
