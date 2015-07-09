#!/usr/bin/env python3
import sys
from bencode import Writer
from metainfo import from_single_file

if '__main__' == __name__:
    args = sys.argv[1:]
    if 1 == len(args):
        tr = from_single_file( 'Some torrent', 'http://opentracker.net'
                             , args[0], power=18                        )
        tr.pretty_print()

