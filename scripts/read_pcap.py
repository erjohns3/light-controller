import pathlib
import sys

this_file_directory = pathlib.Path(__file__).parent.absolute()
from bluepy.btle import Peripheral, BTLEException
from pcapng import FileScanner

parent_path = pathlib.Path(__file__).parent.absolute()
sys.path.insert(0, str(parent_path.parent.resolve()))
from helpers import *
import ideal_encryption


# this takes the exported pcapng file from wireshark, grabs the last 16(?) bytes and then decrypts them
the_file = this_file_directory.parent.joinpath('diy2.pcapng')
with open(the_file, 'rb') as fp:
    scanner = FileScanner(fp)
    for index, block in enumerate(scanner):
        if getattr(block, 'packet_data', None) is None:
            continue
        # print(f'  {index=}  {block.packet_data}')
        print(f'{index=}: ', end='')
        think_data = str(block.packet_data.hex())[-32:]
        new_hex = ideal_encryption.decrypt(bytearray.fromhex(think_data))
        ideal_encryption.print_hex_nicely(new_hex)

