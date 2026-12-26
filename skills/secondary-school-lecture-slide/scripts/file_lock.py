"""Serialize access to local Lecture files on Windows and POSIX."""

from contextlib import contextmanager
import os


@contextmanager
def locked_stream(stream, *, shared=False):
    fd = stream.fileno()
    if os.name == "nt":
        import msvcrt

        # Windows locks a byte from the descriptor offset. It may be past EOF
        # for an empty lock file. Use exclusive locks for readers as well.
        stream.seek(0)
        msvcrt.locking(fd, msvcrt.LK_LOCK, 1)
        try:
            yield stream
        finally:
            try:
                stream.flush()
            finally:
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    else:
        import fcntl

        fcntl.flock(fd, fcntl.LOCK_SH if shared else fcntl.LOCK_EX)
        try:
            yield stream
        finally:
            try:
                stream.flush()
            finally:
                fcntl.flock(fd, fcntl.LOCK_UN)


@contextmanager
def file_lock(path):
    with path.open("a+b") as stream, locked_stream(stream):
        yield
