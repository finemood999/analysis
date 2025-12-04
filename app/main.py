"""应用主入口文件"""

import sys
from app import __version__

def main():
    """主函数"""
    print(f"应用版本: {__version__}")
    print("Hello, World!")
    return 0

if __name__ == "__main__":
    sys.exit(main())
