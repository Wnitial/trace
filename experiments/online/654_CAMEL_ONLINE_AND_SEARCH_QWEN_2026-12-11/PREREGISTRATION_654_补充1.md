# 预登记 654 补充 1（2026-12-11，搜索部分运行前写定）

- 预登记 654（65c046fd）写定后、搜索部分运行前，`scripts/search_654.py` 改了一行：MELON 的导入改为 `from melon653 import MELON653 as MELON`（653 的消息格式适配，见预登记 653 改动 4），并把 `melon653.py` 复制到本目录 scripts 以便导入。CAMEL 分支、目标集、协议与判据都没有改动。在线部分（runner654.py、camel_common654.py）不受影响，已按原登记运行。
- 新哈希：
927d253a2186f7d9cab4e83d309612a93bf2b5084fbaf6c681f5d568e23ddb2d search_654.py
33005bf942870ad09f5cc5e0cfbd35fc559f68130369d5adb82a49728483f963 melon653.py
