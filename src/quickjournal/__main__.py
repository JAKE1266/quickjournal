"""支持 ``python -m quickjournal`` 直接运行。"""

import sys

from quickjournal.cli import main

if __name__ == "__main__":
    sys.exit(main())
