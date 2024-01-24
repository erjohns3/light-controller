import pathlib
import sys

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

parent_path = pathlib.Path(__file__).parent.absolute()
sys.path.insert(0, str(parent_path.parent.resolve()))
from helpers import *

backend = default_backend()
encryption_key = bytes.fromhex('34522A5B7A6E492C08090A9D8D2A23F8')
def encrypt(text):
    encryptor = Cipher(algorithms.AES(encryption_key), modes.ECB(), backend=backend).encryptor()
    return encryptor.update(text) + encryptor.finalize()

def decrypt(cipher_text):
    decryptor = Cipher(algorithms.AES(encryption_key), modes.ECB(), backend=backend).decryptor()
    return decryptor.update(cipher_text) + decryptor.finalize()

# 0d444f4f4401002
# 90
# 264800020320000


# 0d 44 4f 4f 44 01 002
# a0
# 264800020320000


def print_hex_nicely(the_hex):
    if isinstance(the_hex, bytes):
        the_hex = the_hex.hex()

    last = (len(the_hex) // 2) - 1
    for index in range(0, last + 1):
        comma = ', '
        if index == last:
            comma = ''
        two = int(the_hex[index*2:(index*2)+2], 16)
        print(f'{two}{comma}', end='')
    print()


if __name__ == '__main__':
    just_print = [
        '0270617373',
        '5eb9c3c21f0457240f0c39e0d0953039',
    ]
    for hex_version in just_print:
        print(f'    ', end='')
        print_hex_nicely(hex_version)

    to_decrypt = [
        '5b729b0e60c9bebe56a0b88a405078b6', # 0d444f4f440100290264800020320000
        '935e4c46b2e4852bd5491c656959996d', # 0d444f4f4401002a0264800020320000
    ]
    for hex_version in to_decrypt:
        decrypted_data = decrypt(bytes.fromhex(hex_version))
        
        hex_stuff = decrypted_data.hex()
        
        print(f'{hex_stuff}, used key: {encryption_key.hex()}')
        print(f'    ', end='')
        print_hex_nicely(hex_stuff)

    # encrypted_cmds = {
    #     'green': '7fcd6c7074690e4474ef7d83af74363e',
    #     'red': '7afef5f6f591235593c64e8401a6b7de',
    #     'from_server': '41e04a049f327445031f51d5b96a933a',
    # }
    # for color, hex_version in encrypted_cmds.items():
    #     decrypted_data = unencrypt(bytes.fromhex(hex_version))
    #     print(f'{color.ljust(10)}: {decrypted_data.hex()}, used key: {encryption_key.hex()}')
    #     # green     : 0f53474c530000645000ff0000ff0064, used key: 41e04a049f327445031f51d5b96a933a
    #     # red       : 0f53474c5300006450ff0000ff000064, used key: 41e04a049f327445031f51d5b96a933a
    #     # from_server: 0653474c534f4b6450ff0000ff000065, used key: 41e04a049f327445031f51d5b96a933a