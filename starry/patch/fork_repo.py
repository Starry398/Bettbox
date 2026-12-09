#!/usr/bin/env python3
"""把上游源码里指向 appshubcc/Bettbox 的自引用改成本 fork。

在 upstream 源码根目录执行：
    python3 ../custom-files/starry/patch/fork_repo.py

只依赖目标字符串/模式本身，不看上下文；匹配数不为 1 时显式失败，
避免上游重构后静默产出仍然指向上游的包。
"""

import pathlib
import re
import sys

FORK_REPO = "Starry398/Bettbox"

TARGETS = [
    (
        "lib/common/constant.dart",
        re.compile(r"const repository = '[^']+';"),
        f"const repository = '{FORK_REPO}';",
        "repository const",
    ),
    (
        "lib/views/about.dart",
        re.compile(r"https://github\.com/[A-Za-z0-9_.-]+/Bettbox(?=[)'\"])"),
        f"https://github.com/{FORK_REPO}",
        "about page GitHub link",
    ),
]

failed = False

for rel, pattern, replacement, label in TARGETS:
    path = pathlib.Path(rel)
    if not path.is_file():
        print(f"::error::missing file: {rel}")
        failed = True
        continue

    src = path.read_text(encoding="utf-8")
    new, count = pattern.subn(replacement, src)

    if count != 1:
        print(
            f"::error::{rel}: expected 1 match for /{pattern.pattern}/, "
            f"found {count} ({label})"
        )
        failed = True
        continue

    if new == src:
        print(f"already points to fork: {rel}")
        continue

    path.write_text(new, encoding="utf-8")
    print(f"patched {rel} ({label})")

sys.exit(1 if failed else 0)
