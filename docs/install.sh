#!/bin/sh
set -e

REPO="shiftline-tw/ci-optimizer"
INSTALL_DIR="${CI_OPTIMIZER_INSTALL_DIR:-/usr/local/bin}"

detect_platform() {
  os="$(uname -s)"
  arch="$(uname -m)"
  case "$os" in
    Linux*)  os="linux" ;;
    Darwin*) os="darwin" ;;
    *)       echo "Unsupported OS: $os" >&2; exit 1 ;;
  esac
  case "$arch" in
    x86_64|amd64) arch="amd64" ;;
    arm64|aarch64) arch="arm64" ;;
    *)             echo "Unsupported arch: $arch" >&2; exit 1 ;;
  esac
  echo "${os}-${arch}"
}

get_latest_version() {
  curl -sI "https://github.com/$REPO/releases/latest" |
    grep -i '^location:' | sed 's|.*/v||;s/[[:space:]]*$//'
}

main() {
  platform="$(detect_platform)"
  version="${1:-$(get_latest_version)}"
  binary="ci-optimizer-${platform}"
  url="https://github.com/$REPO/releases/download/v${version}/${binary}"

  echo "Installing ci-optimizer v${version} (${platform})..."
  tmpdir="$(mktemp -d)"
  trap 'rm -rf "$tmpdir"' EXIT

  curl -fsSL "$url" -o "$tmpdir/ci-optimizer"
  chmod +x "$tmpdir/ci-optimizer"

  if [ -w "$INSTALL_DIR" ]; then
    mv "$tmpdir/ci-optimizer" "$INSTALL_DIR/ci-optimizer"
  else
    echo "Need sudo to install to $INSTALL_DIR"
    sudo mv "$tmpdir/ci-optimizer" "$INSTALL_DIR/ci-optimizer"
  fi

  echo "Installed ci-optimizer to $INSTALL_DIR/ci-optimizer"
  ci-optimizer --help 2>/dev/null || true
}

main "$@"
