import uuid

from socket import (
    AF_UNIX,
    socket
)


NoneType = type(None)

class StdIO:
    """ Container with auto make socket. That is different behaviour
    to original, because there was always made Pipe and passing here as
    a `stream`. """

    def __init__(self, label=None, stream=None, ignore=False, readable=True,
                 writable=True, create=True, **kwargs) -> NoneType:
        """
        :param label: Is reference for possible of communication in gaffer.
        :param stream: Can be int as file descriptor of file-like object.
        :param ignore: This will be ignoring further,
                       so every methods return falsy values.
        :param create: Flag to say if this should create underlying socket.
        """
        assert isinstance(readable, bool)
        assert isinstance(writable, bool)

        self.ignore = ignore
        if ignore:
            return None

        self.label = label
        if not label:
            self.label = str(uuid.uuid4())

        self._handle = stream
        if stream is None and create:
            self._handle = socket(AF_UNIX)
            self._handle.setblocking(False)

    @staticmethod
    def check_ignore(f):
        """ decorator to DRY ignore fragment in methods """
        def wrapper(self, *args, **kwargs):
            if self.ignore:
                return
            return f(self, *args, **kwargs)
        return wrapper

    @property
    def socket(self):
        return self._handle

    def __bool__(self):
        return self._handle is not None

    @check_ignore
    def start_read(self, callback, *args):
        l = asyncio.get_event_loop()
        l.add_reader(self.fd, callback, *args)

    @check_ignore
    def stop_read(self):
        l = asyncio.get_event_loop()
        l.remove_reader(self._handle)

    @check_ignore
    def stop(self):
        self.stop_read()
        if not self._handle.closed:
            self._handle.close()

    def fileno(self):
        try:
            return self._handle.fileno()
        except:
            pass
        return -1  # as invalid file descriptor

    @property
    def fd(self):
        return self.fileno()

    @property
    def writable(self):
        try:
            return self._handle.writable
        except:
            pass
        return False

    @property
    def readable(self):
        try:
            return self._handle.readable
        except:
            pass
        return False

