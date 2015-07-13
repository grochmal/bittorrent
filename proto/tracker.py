#!/usr/bin/env python3
import urllib.request as req
import urllib.parse   as par

class InvalidTrackerProtocol(TypeError):
    pass

class TrackerComm(object):
    VALID_PROTOCOL = [ 'http' , 'udp' ]

    def __init__(self, announce, metainfo, stats=None):
        self.scheme , self.netloc , \
        self.path   , self.query  , self.fragment = par.urlsplit(announce)
        self.info = metainfo
        if not self.scheme in self.VALID_PROTOCOL:
            err = '%s: unsupported tracker protocol' % self.scheme
            raise InvalidTrackerProtocol(err)

    def url(self, query=None):
        if not query:
            query = self.query
        parts = (self.scheme, self.netloc, self.path, query, self.fragment)
        return par.urlunsplit(parts)

    def send(self, event=None):
        obj = { 'info_hash' : self.info.hash
              , 'peer_id'   : '-' + VERSION + 'random'
        query = par.urlencode(obj)
        if 'http' == self.scheme:
            f = req.urlopen(self.url(query=query))
            response = Parser(f).parse()

#/announce
#?info_hash=YD%f0%c8%e0%b5%5d%1aH%12b%f4%ebAgc%d2%9a%e7R
#&peer_id=-TR2840-hmqg3kphoiq2
##&ip=....
#&port=51413
#&uploaded=0
#&downloaded=0
#&left=953551
#&numwant=0
#&key=371654d0
#&compact=1
#&supportcrypto=1
#&event=stopped
