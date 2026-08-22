#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""兼容入口：等价于 auto/init.py（自适应架构，本地 wheel 优先 + PyPI 兜底）。"""
from init import main as _main
from init import detect_arch, available_local_specs, install_from_local, install_from_internet

if __name__ == "__main__":
    raise SystemExit(_main())
