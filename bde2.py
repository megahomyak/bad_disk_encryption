import secrets, hashlib, os

class EncryptedFile:
    _SALT_LENGTH = secrets.DEFAULT_ENTROPY
    def __init__(self, file_path, password):
        self._file = os.fdopen(os.open(file_path, os.O_CREAT | os.O_RDWR, mode=0o666), mode="w+b")
        self._offset = 0
        self._password = password
        self._salt = self._file.read(self._SALT_LENGTH)
        if not self._salt:
            self._salt = secrets.token_bytes(nbytes=self._SALT_LENGTH)
            self._file.write(self._salt)
    def __enter__(self):
        return self
    def __exit__(self, *_):
        self.close()
    def _mask_one(self, byte, offset):
        byte_mask = hashlib.sha256(self._password + self._salt + offset.to_bytes()).digest()[0]
        return byte_mask ^ byte
    def _mask_many(self, bytes_, offset):
        return bytes(
            self._mask_one(byte, offset + i)
            for i, byte in enumerate(bytes_)
        )
    def seek(self, pos):
        self._file.seek(pos + self._SALT_LENGTH)
    def read(self, bytes_limit=None):
        offset = self._file.tell()
        bytes_ = self._file.read(bytes_limit)
        return self._mask_many(bytes_, offset)
    def write(self, bytes_):
        offset = self._file.tell()
        encrypted = self._mask_many(bytes_, offset)
        return self._file.write(encrypted)
    def close(self):
        self._file.close()
    def truncate(self, limit=None):
        if limit is None:
            limit = self._file.tell()
        else:
            limit += self._SALT_LENGTH
        self._file.truncate(limit)

def main():
    with EncryptedFile("test.txt", b"password goes here") as f:
        f.truncate()
        f.write(b"test data")
    print(open("test.txt", "rb").read())
    with EncryptedFile("test.txt", b"password goes here") as f:
        print(f.read())
    with EncryptedFile("test.txt", b"incorrect password goes here") as f:
        print(f.read())

main()
