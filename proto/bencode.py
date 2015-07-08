#!/usr/bin/env python3
import io, sys

class SerializationError(TypeError):
    def __init__(self, msg, obj):
        super(SerializationError, self).__init__(msg)
        self.obj = obj

class InvalidTorrent(SyntaxError):
    pass

class Parser(object):
    def __init__(self, stream, length_in_bytes=True):
        self.at    = 0
        self.lb    = length_in_bytes
        if not self.lb:
            err = 'UTF-8 code point length is not implemented'
            raise NotImplementedError(err)
        self.unget = []
        if hasattr(stream, 'read'):  # it is a stream
            if hasattr(stream, 'buffer'):  # drop encoding wrapper
                self.stream = stream.buffer
            else:                          # file was opened in binary mode
                self.stream = stream
        else:                        # it is a string
            if isinstance(stream, str):
                self.stream = bytes(stream, 'utf8')
            else:
                self.stream = stream
            self.stream = io.BytesIO(self.stream)

    def pop_byte(self):
        self.at += 1
        if self.unget:
            return self.unget.pop()
        else:
            return self.stream.read(1)

    def push_byte(self, b):
        self.at -= 1
        self.unget.append(b)

    def look_ahead(self):
        bt = self.pop_byte()
        self.push_byte(bt)
        return bt

    def read_bytes(self, num):
        '''Faster way to read several bytes'''
        ret = b''
        while self.unget and num > 0:
            ret += self.pop_byte()
            num -= 1
        if num > 0:
            ret += self.stream.read(num)
        return ret

    def syntax_error(self, msg, *args):
        for bt in args:
            self.push_byte(bt)
        tup = (self.at, self.read_bytes(16), msg)
        err = 'Syntax error at position %i (%s...) (%s)' % tup
        raise TypeError(err)

    def parse(self):
        bt = self.pop_byte()
        if bt.isdigit():
            self.push_byte(bt)
            return self.parse_str()
        elif b'i' == bt:
            return self.parse_int()
        elif b'l' == bt:
            return self.parse_list()
        elif b'd' == bt:
            return self.parse_dict()
        else:
            self.syntax_error('Not a string, integer, list of dictionary', bt)

    def parse_str(self):
        slen = 0
        bt   = self.pop_byte()
        while b':' != bt:
            if not bt.isdigit():
                self.syntax_error('Non-integer in string length', bt)
            slen *= 10
            slen += int(bt)
            bt    = self.pop_byte()
            if not bt:
                self.syntax_error('EOF before the end of string length', bt)
        # not all strings are utf8, the spec lies
        #return self.read_bytes(slen).decode('utf8')
        return self.read_bytes(slen)

    def parse_int(self):
        neg = False
        val = 0
        b1  = self.pop_byte()
        b2  = self.pop_byte()
        if b1.isdigit() and b'e' == b2:
            return int(b1)  # i0e, i1e, i2e, ...
        elif b'-' == b1 and b2.isdigit() and 0 < int(b2):
            neg  = True
            val += int(b2)
        elif b1.isdigit() and 0 < int(b1) and b2:
            val += 10*int(b1) + int(b2)
        else:
            self.syntax_error('Bad integer format', b2, b1)
        bt = self.pop_byte()
        while b'e' != bt:
            if not bt.isdigit():
                self.syntax_error('Non digit character in integer', bt)
            val *= 10
            val += int(bt)
            bt   = self.pop_byte()
            if not bt:
                self.syntax_error('EOF before the end of integer', bt)
        if neg:
            return -val
        return val

    def parse_list(self):
        ls = []
        bt = self.pop_byte()
        while b'e' != bt:
            self.push_byte(bt)
            item = self.parse()
            ls.append(item)
            bt   = self.pop_byte()
            if not bt:
                self.syntax_error('EOF before the end of list', bt)
        return ls

    def parse_dict(self):
        start = self.at
        keys  = []
        dt    = {}
        bt    = self.pop_byte()
        while b'e' != bt:
            self.push_byte(bt)
            key = self.parse_str()
            keys.append(key)
            val = self.parse()
            dt[key] = val
            bt  = self.pop_byte()
            if not bt:
                self.syntax_error('EOF before the end of dictionary', bt)
        if not all([ a <= b for a,b in zip(keys, keys[1:]) ]):
            warn = 'Keys in dictionary at position %i are not ordered' % start
            raise SyntaxWarning(warn)
        return dt

class Writer(object):
    def __init__(self, obj, stream=None):
        if stream and hasattr(stream, 'writable') and stream.writable():
            if hasattr(stream, 'buffer'):  # drop encoding wrapper
                self.stream = stream.buffer
            else:                          # file was opened in binary mode
                self.stream = stream
        elif not stream:
            self.stream = io.BytesIO()
        else:
            raise TypeError('Stream must be a writable file')
        self.obj = obj

    def write(self):
        self.write_it(self.obj)
        self.stream.write(b'\n')
        if hasattr(self.stream, 'getvalue'):  # io.BytesIO
            return self.stream.getvalue()
        else:
            self.stream.close()
            return None

    def write_it(self, obj):
        if isinstance(obj, str):
            self.write_bytes(bytes(obj, 'utf8'))
        elif isinstance(obj, bytes):
            self.write_bytes(obj)
        elif isinstance(obj, int):
            self.write_int(obj)
        elif isinstance(obj, list):
            self.write_list(obj)
        elif isinstance(obj, dict):
            self.write_dict(obj)
        else:
            tp = type(obj)
            raise SerializationError( '%s: cannot serialise object' % tp
                                    , obj                                )

    def write_bytes(self, obj):
        l = len(obj)
        self.stream.write(bytes(str(l), 'utf8'))
        self.stream.write(b':')
        self.stream.write(obj)

    def write_int(self, obj):
        self.stream.write(b'i')
        self.stream.write(bytes(str(obj), 'utf8'))
        self.stream.write(b'e')

    def write_list(self, obj):
        self.stream.write(b'l')
        for i in obj:
            self.write_it(i)
        self.stream.write(b'e')

    def write_dict(self, obj):
        self.stream.write(b'd')
        for k in sorted(obj.keys()):
            self.write_it(k)
            self.write_it(obj[k])
        self.stream.write(b'e')

class TorrentMeta(dict):
    VALID_ONE = { b'announce' : bytes
                , b'info'     : { b'length'       : int
                                , b'piece length' : int
                                , b'pieces'       : bytes
                                }
                }
    VALID_MUL = { b'announce' : bytes
                , b'info'     : { b'files'        : [ { b'length' : int
                                                      , b'path'   : [ bytes ]
                                                      }
                                                    ]
                                , b'piece length' : int
                                , b'pieces'       : bytes
                                }
                }
    MAND   = VALID_ONE.keys()
    INFO   = list(VALID_ONE[b'info'].keys()) + [ b'files' ]
    INDENT = '    '

    def __init__(self, file=None, obj=None, strict=False):
        if (not file and not obj) or (file and obj):
            raise TypeError('Either `file` or `obj` must be given')
        if file:
            obj = Parser(file).parse()
        self.update(obj)
        self.strict = strict
        if strict and not self.valid():
            raise InvalidTorrent('Not a valid BitTorrent metainfo mapping')

    def validate_obj(self, obj, valid, path, verbose=False):
        if type(obj) != type(valid):
            if verbose:
                f = (path, type(obj), type(valid))
                print('Invalid type: %s is a %s but shouild be %s' % f)
            return False
        elif isinstance(valid, bytes) or isinstance(valid, int):
            return True
        elif isinstance(valid, list):
            return self.validate_list(obj, valid, path, verbose)
        elif isinstance(valid, dict):
            return self.validate_list(obj, valid, path, verbose)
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

