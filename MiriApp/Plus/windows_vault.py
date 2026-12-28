"""Current-user Windows vault access. The browser gets a temporary handle only."""
import hashlib
import os
from pathlib import Path
import secrets


def same_windows_user(client, server):
    # Loopback alone does not distinguish local Windows accounts. Verify
    # the owner of the connected client socket before issuing a handle.
    import psutil
    owner = psutil.Process().username().casefold()
    for link in psutil.net_connections(kind='tcp4'):
        if (link.laddr == client and link.raddr == server and link.pid
                and link.status == psutil.CONN_ESTABLISHED):
            return psutil.Process(link.pid).username().casefold() == owner
    return False


class Account:
    def __init__(self, vault, directory=None):
        self.vault = vault.resolve()
        base = directory if directory is not None else Path(os.environ['LOCALAPPDATA']) / 'MiriPlus'
        self.entropy = hashlib.sha256(os.path.normcase(str(self.vault)).encode()).digest()
        self.path = base / ('vault-' + self.entropy.hex()[:24] + '.dpapi')
        self.paused = False
        self.handles = set()

    def protect(self, password):
        import win32crypt
        # UI forbidden, current user only. Never set LOCAL_MACHINE.
        raw = win32crypt.CryptProtectData(password.encode(), 'Miri Memory', self.entropy, None, None, 1)
        if self.decode(raw) != password:
            raise ValueError('Windows protection failed')
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open('xb') as f:
            f.write(raw)

    def decode(self, raw):
        import win32crypt
        return win32crypt.CryptUnprotectData(raw, self.entropy, None, None, 1)[1].decode()

    def provision(self, encrypt):
        """Explicit one-time setup. Never replace an existing vault or credential."""
        if self.vault.exists() or self.path.exists():
            raise FileExistsError('Existing vault or credential')
        secret = secrets.token_urlsafe(48)
        data = encrypt(secret, [])
        self.protect(secret)
        try:
            with self.vault.open('xb') as f:
                f.write(data)
        except Exception:
            self.path.unlink(missing_ok=True)
            raise

    def unlock(self, manual):
        if self.paused and not manual:
            raise PermissionError('Memory locked')
        return self.decode(self.path.read_bytes())

    def issue(self):
        self.paused = False
        token = secrets.token_urlsafe(32)
        self.handles.add(token)
        return {'windows': token}

    def resolve(self, handle):
        if set(handle) != {'windows'} or handle['windows'] not in self.handles:
            raise PermissionError('Invalid vault session')
        return self.unlock(False)

    def lock(self):
        self.paused = True
        self.handles.clear()

    def forget(self):
        self.lock()
        self.path.unlink(missing_ok=True)
