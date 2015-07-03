#!/usr/bin/env python3

from bencode import Parser, Writer, TorrentMeta

f = open('kihiru.zip.torrent', 'rb')
#f = open('amaze-adword-attack.torrent', 'rb')
p = Parser(f)
r = p.parse()
#print(r)
#t = TorrentMeta(obj=r, bittorrent=False)
#t.print_it(t.obj, 0, 60)
t = TorrentMeta(obj=r)
t.pretty_print()

out = open('new.torrent', 'wb')
wr  = Writer(r, stream=out)
wr.write()
out.close()

#print(t[b'announce'])
#t.valid_torrent()
