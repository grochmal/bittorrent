#!/usr/bin/env python3

from bencode import Parser, TorrentInfo

#f = open('kihiru.zip.torrent', 'rb')
f = open('amaze-adword-attack.torrent', 'rb')
p = Parser(f)
r = p.parse()
#print(r)
t = TorrentInfo(obj=r)
t.print_it(t.obj, 0, 60)

