import pathlib
import sys

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding

parent_path = pathlib.Path(__file__).parent.absolute()
sys.path.insert(0, str(parent_path.parent.resolve()))
from helpers import *

# unpadder = padding.PKCS7(128).unpadder()

backend = default_backend()
encryption_key = bytes.fromhex('34522A5B7A6E492C08090A9D8D2A23F8')
def encrypt(text):
    encryptor = Cipher(algorithms.AES(encryption_key), modes.ECB(), backend=backend).encryptor()
    return encryptor.update(text) + encryptor.finalize()

def unencrypt(ciphertext):
    decryptor = Cipher(algorithms.AES(encryption_key), modes.ECB(), backend=backend).decryptor()
    return decryptor.update(ciphertext) + decryptor.finalize()




if __name__ == '__main__':
    to_decrypt = [
        '7fcd6c7074690e4474ef7d83af74363e',
        '126896eebcf99aa6385769457d0df8cb',
        
        'e3042902634339d76a26a229432bea32',
        # '1600ff0000ff0000ff0000ff0000ff0000ff00004000ff000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000'


        'e3042902634339d76a26a229432bea32',

        # '16000000ff0000ff0000ff0000ff0000ff0000ff00ff00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000',

        '46e92f832b905433f547bc6cd3e920aa',
        # '0700140a00140a00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000',

        # '020300002a',
        # '0c060000961216549275b5a245fdab39c44bd4',
        # '0c09000a961216549275b5a245fdab39c44bd4',
        # '0c0b000b961216549275b5a245fdab39c44bd4',
        # '100d0001961216549275b5a245fdab39c44bd4',
        # '08110001fd',
        # '18130002fd',
        # '04820001ae',
        # '10840002ae',
        # '020300002a',
        # '0c060000961216549275b5a245fdab39c44bd4',
        # '0c09000a961216549275b5a245fdab39c44bd4',
        # '0c0b000b961216549275b5a245fdab39c44bd4',
        # '100d0001961216549275b5a245fdab39c44bd4',
        # '08110001fd',
        # '18130002fd',
        # '04820001ae',
        # '10840002ae',
    ]
    for hex_version in to_decrypt:
        decrypted_data = unencrypt(bytes.fromhex(hex_version))
        print(f'{decrypted_data.hex()}, used key: {encryption_key.hex()}')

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