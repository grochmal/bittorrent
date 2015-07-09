#!/usr/bin/env python3
import sys, os
from bencode import Parser
from metainfo import TorrentMeta

if '__main__' == __name__:
    for a in sys.argv[1:]:
        if os.access(a, os.R_OK):
            with open(a, 'rb') as f:
                bt = Parser(f).parse()
                tr = TorrentMeta(obj=bt)
                if tr.valid():
                    valid = 'Valid torrent file'
                else:
                    valid = 'INVALID torrent file'
                print('%s: %s' % (a, valid))
                tr.pretty_print()
        else:
            print('%s: no such file' % a)

