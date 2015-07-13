#!/usr/bin/env python3
import sys, os, hashlib
from bencode import Parser, Writer

class InvalidTorrent(SyntaxError):
    pass

MINLEN  = 15  # 2^15 is a singed short int, lowest length i've seen

def from_single_file( name, announce, file
                    , power=MINLEN, extra=None, strict=False ):
    if power < MINLEN:
        power = MINLEN
    if isinstance(announce, str):
        announce = bytes(announce, 'utf8')
    if isinstance(name, str):
        name = bytes(name, 'utf8')
    plen = 2**power
    obj  = { b'info' : { b'piece length' : plen } }
    obj[b'announce']        = announce
    obj[b'info'][b'name']   = name
    obj[b'info'][b'length'] = os.stat(file).st_size
    pieces = []
    with open(file, 'rb') as f:
        piece = f.read(plen)
        while piece:
            pieces.append(hashlib.sha1(piece).digest())
            piece = f.read(plen)
    obj[b'info'][b'pieces'] = b''.join(pieces)
    return TorrentMeta(obj=obj, strict=strict)

def from_file_list( name, announce, files
                  , power=MINLEN, extra=None, strict=False ):
    pass

class DataFile(object):
    TIMEOUT = 16  # wait 16 seconds for a lock or crash
                  # something must have gone very wrong

    def __init__(self, basedir, path, length):
        self.length = length
        self.name   = basedir
        self.btpath = path
        self.path   = os.path.join(self.name, *self.btpath)
        # Python has not RWLocks, sigh
        self.lock   = threading.Lock()
        try:
            f = open(self.path, 'r+b')
        except FileNotFoundError:
            f = open(self.path, 'a+b')
        finally:
            f.close()

    def read_piece(self, length, begin=0):
        bytes = None
        self.lock.acquire(timeout=TIMEOUT)
        with open(self.path, 'rb') as f:
            if begin:
                f.seek(begin)
            bytes = f.read(length)
        self.lock.release()
        return bytes

    def write_piece(self, data, begin=0):
        bytes = data[:(self.length-begin)]
        self.lock.acquire(timeout=TIMEOUT)
        with open(self.path, 'r+b') as f:
            if begin:
                f.seek(begin)
            f.write(bytes)
        self.lock.release()
        return len(bytes)

class TorrentData(list):
    def __init__(self, files):
        self.append(files[0])

class TorrentMeta(dict):
    VALID_ONE = { b'announce' : b''
                , b'info'     : { b'length'       : 0
                                , b'name'         : b''
                                , b'piece length' : 0
                                , b'pieces'       : b''
                                }
                }
    VALID_MUL = { b'announce' : b''
                , b'info'     : { b'files'        : [ { b'length' : 0
                                                      , b'path'   : [ b'' ]
                                                      }
                                                    ]
                                , b'name'         : b''
                                , b'piece length' : 0
                                , b'pieces'       : b''
                                }
                }
    MAND   = VALID_ONE.keys()
    INFO   = list(VALID_ONE[b'info'].keys()) + [ b'files' ]
    INDENT = '    '

    def __init__(self, obj=None, file=None, strict=False):
        if (not file and not obj) or (file and obj):
            raise TypeError('Either `file` or `obj` must be given')
        if file:
            obj = Parser(file).parse()
        self.update(obj)
        self.strict = strict
        if strict and not self.valid():
            raise InvalidTorrent('Not a valid BitTorrent metainfo mapping')
        info_bytes = Writer(self.get(b'info', b'')).write()
        self.hash  = hashlib.sha1(info_bytes).digest()

    def validate_obj(self, obj, valid, path, verbose=False):
        if not isinstance(obj, type(valid)):
            if verbose:
                f = (path, type(obj), type(valid))
                print('Invalid type: %s is a %s but shouild be %s' % f)
            return False
        elif isinstance(valid, bytes) or isinstance(valid, int):
            return True
        elif isinstance(valid, list):
            return self.validate_list(obj, valid, path, verbose)
        elif isinstance(valid, dict):
            return self.validate_dict(obj, valid, path, verbose)
        else:
            raise AssertionError('validating object of type %s' % type(obj))

    def validate_list(self, obj, valid, path, verbose=False):
        v = valid[0]
        if not len(obj):
            if verbose:
                print('List too short: %s is empty' % path)
            return False
        for i,l in enumerate(obj):
            p   = path+(':%i'%i)
            if not self.validate_obj(l, v, p, verbose):
                return False
        return True

    def validate_dict(self, obj, valid, path, verbose=False):
        for k in sorted(valid.keys()):
            if not obj.get(k, None):
                if verbose:
                    print('Missing key %s: at %s' % (k, path))
                return False
            p = path + ':' + k.decode('utf8')
            if not self.validate_obj(obj[k], valid[k], p, verbose):
                return False
        return True

    def valid(self, verbose=False):
        valid_one = self.validate_obj(self, self.VALID_ONE, '', verbose)
        valid_mul = self.validate_obj(self, self.VALID_MUL, '', verbose)
        if valid_one and valid_mul:
            if verbose:
                print('Invalid torrent, has both length and files')
            return False
        if (not valid_one) and (not valid_mul):
            return False
        return True

    def conv(self, string, indent, cut):
        i = self.INDENT*indent
        try:
            if not isinstance(string, str):
                s = string.decode('utf8')
            else:
                s = string
            print(i + s[:(cut or len(s))], end='')
        except UnicodeDecodeError:
            s = string
            sys.stdout.buffer.write(bytes(i, 'utf8') + s[:(cut or len(s))])

    def print_it(self, obj, indent, cut):
        if isinstance(obj, bytes) or isinstance(obj, str):
            self.print_str(obj, indent, cut)
        elif isinstance(obj, int):
            self.print_int(obj, indent, cut)
        elif isinstance(obj, list):
            print(self.INDENT*(indent+1) + '[')
            self.print_list(obj, indent+1, cut)
            print(self.INDENT*(indent+1) + ']')
        elif isinstance(obj, dict):
            print(self.INDENT*(indent+1) + '{')
            self.print_dict(obj, indent+1, cut)
            print(self.INDENT*(indent+1) + '}')
        else:
            raise AssertionError('%s type is not serialisable' % type(obj))

    def print_str(self, obj, indent, cut):
        self.conv(obj, indent, cut)
        print()

    def print_int(self, obj, indent, cut):
        s = str(obj)
        print(self.INDENT*indent + s[:(cut or len(s))])

    def print_list(self, obj, indent, cut):
        for i in obj:
            self.print_it(i, indent, cut)

    def print_dict(self, obj, indent, cut, bad_keys=None):
        do_not_print = []
        if bad_keys:
            do_not_print += bad_keys
        for k in sorted(obj.keys()):
            if k in do_not_print:
                continue
            if not ( isinstance(k, bytes) or isinstance(k, str) ):
                warn = 'Dictionary key (%s) not a string' % str(k)
                raise Warning(warn)
            self.print_it(k, indent, cut)
            self.print_it(obj[k], indent+1, cut)

    def print_elem(self, obj, key, indent, cut, missing='N/A'):
        self.print_str(key, indent, cut)
        val = obj.get(key, None)
        if not val:
            val = missing
        self.print_it(val, indent+1, cut)

    def print_info(self, obj, indent, cut, full=False):
        self.print_str(b'info', indent, cut)
        info = obj.get(b'info', None)
        err  = '*** MISSING, invalid torrent ***'
        if (not info) or (not isinstance(info, dict)):
            self.print_elem(obj, b'info', indent+1, cut, missing=err)
            return
        print(self.INDENT*(indent+1) + '{')
        msg = 'N/A (single file torrent)'
        self.print_elem(info, b'files', indent+1, cut, missing=msg)
        msg = 'N/A (multiple file torrent)'
        self.print_elem(info, b'length'       , indent+1, cut, missing=msg)
        self.print_elem(info, b'name'         , indent+1, cut, missing=err)
        self.print_elem(info, b'piece length' , indent+1, cut, missing=err)
        pieces = info.get(b'pieces', None)
        if (not pieces) or (not isinstance(pieces, bytes)):
            self.print_elem({}, b'pieces', indent+1, cut, missing=err)
        else:
            self.print_str(b'pieces', indent+1, cut)
            self.print_pieces(pieces, indent+1, cut)
        bkeys = self.INFO
        if (not self.strict) or full:
            self.print_dict(info, indent+1, cut, bad_keys=bkeys)
        print(self.INDENT*(indent+1) + '}')

    def print_pieces(self, pieces, indent, cut):
        SHA1LEN = 40
        ba      = bytearray(pieces)
        hexdump = ''.join(map(lambda x: '%02x' % x, ba))
        sha1s   = [hexdump[i:i+SHA1LEN] for i in range(0,len(hexdump),SHA1LEN)]
        c       = 1
        for s in sha1s:
            self.print_str(s + ' (piece %i)' % c, indent+1, cut)
            c += 1

    def pretty_print(self, full=False, cut=60):
        indent = 0
        print(self.INDENT*(indent) + '{')
        self.print_elem(self, b'announce', indent, cut)
        self.print_info(self, indent, cut, full=full)
        if (not self.strict) or full:
            self.print_dict(self, indent, cut, bad_keys=self.MAND)
        print(self.INDENT*(indent) + '}')

