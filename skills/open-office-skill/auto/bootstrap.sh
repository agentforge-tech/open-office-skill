#!/bin/sh
# open-office-skill 一键引导初始化（macOS / Linux）
#
# 面向「机器上没有 Python」的客户：
#   1) 优先复用本机已有 Python >= 3.10；
#   2) 否则从国内镜像（npmmirror，失败回退 GitHub）下载便携 Python 3.12
#      （python-build-standalone，免 root、免安装、解压即用）；
#   3) 调用 auto/init.py 安装四件套依赖（内置离线 wheel 优先，缺失则走国内 pip 镜像）
#      并生成 office-python / office-run 启动器。
#
# 用法：
#   sh auto/bootstrap.sh                 # 自动完成全部初始化
#   sh auto/bootstrap.sh --dry-run       # 只打印将执行的步骤
#   sh auto/bootstrap.sh --no-init       # 只装便携 Python，不动依赖
#   sh auto/bootstrap.sh -- --check-only # 额外参数透传给 auto/init.py
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SKILL_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)

PY_VERSION="${OPEN_OFFICE_PY_VERSION:-3.12}"
ROOT="${OPEN_OFFICE_BOOTSTRAP_ROOT:-$HOME/.sandbox-agent/runtime/open-office-skill/python-standalone}"
MIRROR="${OPEN_OFFICE_PBS_MIRROR:-https://registry.npmmirror.com/-/binary/python-build-standalone}"
GITHUB_FALLBACK="https://github.com/astral-sh/python-build-standalone/releases/download"
RELEASE="${OPEN_OFFICE_PBS_RELEASE:-}"
RUN_INIT=1
DRY_RUN=0
INIT_ARGS=""

usage() {
  cat <<'USAGE'
open-office-skill 引导初始化（无 Python 环境也能用）

选项：
  --root DIR          便携 Python 安装根目录（默认 ~/.sandbox-agent/runtime/open-office-skill/python-standalone）
  --python MAJOR.MINOR  希望使用的 Python 版本（默认 3.12）
  --release YYYYMMDD  指定 python-build-standalone 发布号（默认自动发现最新可用）
  --mirror URL        镜像根地址（默认 npmmirror，失败自动回退 GitHub）
  --no-init           只准备便携 Python，不执行 auto/init.py
  --dry-run           只打印将执行的步骤，不下载
  -h, --help          显示本帮助
  -- ARGS...          之后的所有参数原样透传给 auto/init.py
USAGE
}

while [ $# -gt 0 ]; do
  case "$1" in
    --root) [ $# -ge 2 ] || { echo "[ERROR] --root 缺少参数" >&2; exit 2; }; ROOT="$2"; shift 2;;
    --python) [ $# -ge 2 ] || { echo "[ERROR] --python 缺少参数" >&2; exit 2; }; PY_VERSION="$2"; shift 2;;
    --release) [ $# -ge 2 ] || { echo "[ERROR] --release 缺少参数" >&2; exit 2; }; RELEASE="$2"; shift 2;;
    --mirror) [ $# -ge 2 ] || { echo "[ERROR] --mirror 缺少参数" >&2; exit 2; }; MIRROR="$2"; shift 2;;
    --no-init) RUN_INIT=0; shift;;
    --dry-run) DRY_RUN=1; shift;;
    -h|--help) usage; exit 0;;
    --) shift; INIT_ARGS="$*"; break;;
    *) echo "[ERROR] 未知参数: $1" >&2; usage; exit 2;;
  esac
done

log() { printf '%s\n' "$*"; }

need_downloader() {
  if command -v curl >/dev/null 2>&1 || command -v wget >/dev/null 2>&1; then
    return 0
  fi
  echo "[ERROR] 需要 curl 或 wget 才能下载便携 Python" >&2
  exit 1
}

fetch_stdout() {
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL --connect-timeout 15 --max-time 60 "$1"
  else
    wget -qO- --timeout=60 "$1"
  fi
}

download_file() {
  url=$1; out=$2
  if command -v curl >/dev/null 2>&1; then
    curl -fL --connect-timeout 15 --retry 2 --max-time 600 -o "$out" "$url"
  else
    wget -q --tries=3 --timeout=120 -O "$out" "$url"
  fi
}

verify_sha256() {
  file=$1; sha_file=$2
  [ -f "$sha_file" ] || return 0
  expected=$(awk 'NR==1 {print $1}' "$sha_file" | tr -d '\r')
  [ -n "$expected" ] || return 0
  if command -v sha256sum >/dev/null 2>&1; then
    actual=$(sha256sum "$file" | awk '{print $1}')
  elif command -v shasum >/dev/null 2>&1; then
    actual=$(shasum -a 256 "$file" | awk '{print $1}')
  else
    log "[WARN] 未找到 sha256sum/shasum，跳过校验"
    return 0
  fi
  if [ "$actual" != "$expected" ]; then
    echo "[ERROR] sha256 校验失败: $file" >&2
    rm -f "$file"
    return 1
  fi
  log "[OK] sha256 校验通过"
}

detect_platform() {
  OS_RAW=$(uname -s)
  ARCH_RAW=$(uname -m)
  case "$OS_RAW" in
    Darwin) OS_KIND=darwin ;;
    Linux) OS_KIND=linux ;;
    *) echo "[ERROR] 当前系统不受支持: $OS_RAW（Windows 请使用 auto/bootstrap.cmd）" >&2; exit 1;;
  esac
  case "$ARCH_RAW" in
    x86_64|amd64) ARCH_KIND=x86_64 ;;
    arm64|aarch64) ARCH_KIND=aarch64 ;;
    *) echo "[ERROR] 当前架构不受支持: $ARCH_RAW" >&2; exit 1;;
  esac
  case "$OS_KIND/$ARCH_KIND" in
    darwin/x86_64) TRIPLE=x86_64-apple-darwin ;;
    darwin/aarch64) TRIPLE=aarch64-apple-darwin ;;
    linux/x86_64) TRIPLE=x86_64-unknown-linux-gnu ;;
    linux/aarch64) TRIPLE=aarch64-unknown-linux-gnu ;;
  esac
}

find_existing_python() {
  for cand in python3.12 python3.11 python3.13 python3.10 python3 python; do
    if command -v "$cand" >/dev/null 2>&1; then
      if "$cand" -c 'import sys; sys.exit(0 if sys.version_info[:2] >= (3, 10) else 1)' >/dev/null 2>&1; then
        printf '%s\n' "$cand"
        return 0
      fi
    fi
  done
  return 1
}

list_releases() {
  fetch_stdout "$MIRROR/" 2>/dev/null \
    | grep -o '"name":"[0-9][0-9]*/"' \
    | sed 's/.*"name":"\([0-9]*\)\/".*/\1/' \
    | sort -r \
    | head -12
}

pick_asset() {
  rel=$1
  files=$(fetch_stdout "$MIRROR/$rel/" 2>/dev/null | grep -o '"name":"[^"]*"' | sed 's/"name":"//; s/"$//')
  [ -n "$files" ] || return 1
  match=$(printf '%s\n' "$files" \
    | grep -E "^cpython-${PY_VERSION}\.[0-9]+\+${rel}-${TRIPLE}-install_only\.tar\.gz$" \
    | sed -E "s/^cpython-${PY_VERSION}\.([0-9]+).*/\1 &/" \
    | sort -k1,1n \
    | tail -1 \
    | cut -d' ' -f2-)
  [ -n "$match" ] || return 1
  printf '%s\n' "$match"
}

resolve_release_and_asset() {
  if [ -n "$RELEASE" ]; then
    ASSET=$(pick_asset "$RELEASE") || {
      echo "[ERROR] 在 $MIRROR/$RELEASE/ 未找到适配 $TRIPLE 的 Python $PY_VERSION 便携包" >&2
      exit 1
    }
    FOUND_RELEASE="$RELEASE"
    return 0
  fi
  releases=$(list_releases) || true
  if [ -z "$releases" ]; then
    echo "[ERROR] 无法从镜像读取发布列表: $MIRROR/" >&2
    exit 1
  fi
  for rel in $releases; do
    if ASSET=$(pick_asset "$rel"); then
      FOUND_RELEASE="$rel"
      return 0
    fi
  done
  echo "[ERROR] 未能在最近发布中找到适配 $TRIPLE 的 Python $PY_VERSION 便携包" >&2
  exit 1
}

main() {
  detect_platform
  log "[INFO] 平台: $OS_KIND / $ARCH_KIND（构建目标 $TRIPLE）"

  # 快路径：本机已有 Python >= 3.10 就直接用，无需下载
  if existing=$(find_existing_python); then
    log "[OK] 检测到本机 Python: $existing"
    PY_BIN=$(command -v "$existing")
  else
    need_downloader
    resolve_release_and_asset
    TARGET_DIR="$ROOT/$FOUND_RELEASE-$TRIPLE"
    PY_BIN="$TARGET_DIR/python/bin/python3"
    if [ -x "$PY_BIN" ] && [ -f "$TARGET_DIR/.ready" ]; then
      log "[OK] 复用已下载的便携 Python: $PY_BIN"
    else
      URL="$MIRROR/$FOUND_RELEASE/$ASSET"
      TARBALL="$ROOT/.cache/$ASSET"
      log "[INFO] 将下载便携 Python: $ASSET"
      log "[INFO] 来源: $URL"
      if [ "$DRY_RUN" = "1" ]; then
        log "[DRY-RUN] 跳过实际下载/解压/初始化"
        return 0
      fi
      need_untar() {
        if command -v tar >/dev/null 2>&1; then return 0; fi
        echo "[ERROR] 需要 tar 解压便携 Python" >&2; exit 1
      }
      need_untar
      mkdir -p "$ROOT/.cache"
      rm -f "$ROOT/.cache/$ASSET"
      if ! download_file "$URL" "$TARBALL"; then
        log "[WARN] 镜像下载失败，回退 GitHub"
        download_file "$GITHUB_FALLBACK/$FOUND_RELEASE/$ASSET" "$TARBALL"
      fi
      SHA_FILE="$ROOT/.cache/$ASSET.sha256"
      if download_file "$URL.sha256" "$SHA_FILE" 2>/dev/null; then
        verify_sha256 "$TARBALL" "$SHA_FILE"
      fi
      mkdir -p "$TARGET_DIR"
      tar -xzf "$TARBALL" -C "$TARGET_DIR"
      : > "$TARGET_DIR/.ready"
      log "[OK] 便携 Python 已解压: $PY_BIN"
    fi
  fi

  if [ "$DRY_RUN" = "1" ]; then
    log "[DRY-RUN] 将执行: \"$PY_BIN\" \"$SKILL_ROOT/auto/init.py\" $INIT_ARGS"
    return 0
  fi

  if [ "$RUN_INIT" = "1" ]; then
    log "[INFO] 执行 auto/init.py 安装依赖并生成启动器..."
    # shellcheck disable=SC2086
    "$PY_BIN" "$SKILL_ROOT/auto/init.py" $INIT_ARGS
  fi

  log ""
  log "[DONE] 初始化完成。常用命令："
  log "  export PATH=\"\$HOME/.local/bin:\$PATH\""
  log "  office-python scripts/common/smoke.py"
  log "  office-python scripts/cli/office_cli.py --tool quickstart --params '{}'"
}

main
