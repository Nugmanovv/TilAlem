"""Local Windows mail settings, protected for the current Windows account."""
import base64
import ctypes
import json
import os
from pathlib import Path
import tempfile

SETTINGS_PATH = Path(__file__).resolve().parent.parent / 'data' / 'mail_settings.json'


def protect_secret(value, decrypt=False):
    if os.name != 'nt':
        raise OSError('Use SMTP environment variables on non-Windows systems.')
    from ctypes import wintypes
    class Blob(ctypes.Structure):
        _fields_ = [('size', wintypes.DWORD), ('data', ctypes.POINTER(ctypes.c_ubyte))]
    buffer = ctypes.create_string_buffer(value)
    source = Blob(len(value), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ubyte)))
    result = Blob()
    crypt = ctypes.WinDLL('crypt32', use_last_error=True)
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    crypt.CryptProtectData.argtypes = [ctypes.POINTER(Blob), ctypes.c_wchar_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob)]
    crypt.CryptProtectData.restype = wintypes.BOOL
    crypt.CryptUnprotectData.argtypes = [ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob)]
    crypt.CryptUnprotectData.restype = wintypes.BOOL
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    kernel.LocalFree.restype = ctypes.c_void_p
    if decrypt:
        ok = crypt.CryptUnprotectData(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(result))
    else:
        ok = crypt.CryptProtectData(ctypes.byref(source), 'TilAlem Gmail', None, None, None, 1, ctypes.byref(result))
    if not ok:
        raise OSError('Windows could not protect or read mail settings.')
    try:
        return ctypes.string_at(result.data, result.size)
    finally:
        kernel.LocalFree(ctypes.cast(result.data, ctypes.c_void_p))


def save_gmail(address, password):
    secret = base64.b64encode(protect_secret(password.encode())).decode('ascii')
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    data = {'host':'smtp.gmail.com', 'port':465, 'ssl':True, 'sender':address, 'username':address, 'password_protected':secret}
    fd, temporary = tempfile.mkstemp(prefix='mail-', suffix='.tmp', dir=SETTINGS_PATH.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            json.dump(data, stream)
        os.replace(temporary, SETTINGS_PATH)
    finally:
        Path(temporary).unlink(missing_ok=True)


def smtp_settings():
    if os.getenv('SMTP_HOST') and os.getenv('SMTP_FROM'):
        ssl_enabled = os.getenv('SMTP_SSL', '0') == '1'
        return {'host':os.environ['SMTP_HOST'], 'sender':os.environ['SMTP_FROM'],
                'port':int(os.getenv('SMTP_PORT', '465' if ssl_enabled else '587')),
                'ssl':ssl_enabled, 'username':os.getenv('SMTP_USER',''), 'password':os.getenv('SMTP_PASSWORD','')}
    try:
        data = json.loads(SETTINGS_PATH.read_text(encoding='utf-8'))
        data['password'] = protect_secret(base64.b64decode(data.pop('password_protected')), decrypt=True).decode()
        return data
    except (OSError, ValueError, KeyError, TypeError):
        return None
