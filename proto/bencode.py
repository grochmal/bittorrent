#!/usr/bin/env python3
import io, sys

class SerializationError(TypeError):
    def __init__(self, msg, obj):
        super(SerializationError, self).__init__(msg)
        self.obj = obj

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

    def write(self, end=b'\n'):
        self.write_it(self.obj)
        self.stream.write(end)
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

