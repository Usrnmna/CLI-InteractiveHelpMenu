# Only the offline audit runner calls this loader, inside a disposable sandbox.
set -eu
[[ $PWD == /tmp/src && $HOME == /tmp/home && $EUID != 0 ]] || exit 2
target=$1
shift
export YQ_TEST_BINDIR="$PWD/tests/reports/yq-revisit"
export ZSH_TEST_BINARY="$PWD/tests/reports/zsh-revisit/zsh-static"
export OPENSSH_TEST_SERVER=/tmp/openssh/usr/lib/openssh/sftp-server
fixture=tests/reports/fzf-revisit
if [[ $target == noble310 || $target == noble312 ]]; then
    # Free the compressed copy in the private tmpfs before unpacking other packages.
    archive=tests/reports/ffmpeg-revisit/noble-runtime.tar.gz
    export FFMPEG_TEST_ROOT=/tmp/ffmpeg-noble
    mkdir -m 700 "$FFMPEG_TEST_ROOT"
    tar -xzf "$archive" -C "$FFMPEG_TEST_ROOT"
    unlink "$archive"
    fzf_deb=0.44.1-1ubuntu0.3.deb
    fd_deb=9.0.0-1.deb
    mkdir /tmp/debs /tmp/rsync
    tar -xf "$fixture/openssh-noble-debs.tar" -C /tmp/debs
    for package in /tmp/debs/*.deb; do dpkg-deb -x "$package" /tmp/openssh; done
    export OPENSSH_TEST_BINDIR=/tmp/openssh/usr/bin
    export OPENSSH_TEST_LIBDIR=/tmp/openssh/usr/lib/x86_64-linux-gnu
    tar -xf "$fixture/openssh-revisit-rsync.tar" -C /tmp/rsync
    printf '%s\n' '#!/bin/sh' 'LD_LIBRARY_PATH=/tmp/rsync/lib exec /tmp/rsync/bin/rsync "$@"' > /tmp/rsync/run
    chmod 700 /tmp/rsync/run
    export RSYNC_TEST_BINARY=/tmp/rsync/run
elif [[ $target == host ]]; then
    fzf_deb=0.67.0-1.deb
    fd_deb=10.3.0-2ubuntu1.deb
    dpkg-deb -x "$fixture/openssh-resolute-server.deb" /tmp/openssh
    printf 'ssh 22/tcp\nopensshfixture 54321/tcp\n' > /etc/services
else
    exit 2
fi
dpkg-deb -x "$fixture/$fd_deb" /tmp/fd
dpkg-deb -x "$fixture/$fzf_deb" /tmp/fzf-package
export FZF_TEST_BINARY=/tmp/fzf-package/usr/bin/fzf
export FD_TEST_BINARY=/tmp/fd/usr/bin/fdfind
"$FZF_TEST_BINARY" --version
"$FD_TEST_BINARY" --version
git --version
exec bash tests/run.sh "$@"
