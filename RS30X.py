import os
import serial
import array
import struct
import datetime
from collections.abc import Iterable
import enum 
import inspect

SERIAL_BAUDRATE = 115200
SERIAL_BYTESIZE = serial.EIGHTBITS
SERIAL_PARITY   = serial.PARITY_NONE
SERIAL_STOPBIT  = serial.STOPBITS_ONE
SERIAL_TIMEOUT  = 1

class Logger:
    logging = True
    ELogLevel = enum.Enum("ELogLevel", "ERROR WARN_ INFO_ DEBUG TRACE")
    level = ELogLevel.ERROR

    @classmethod
    def get_line(cls, depth=0):
        frame = inspect.currentframe()
        for _ in range(depth + 1):
            if frame is None:
                return ("<unknown>", 0)
            frame = frame.f_back
        if frame is None:
            return ("<unknown>", 0)
        filename = frame.f_code.co_filename
        if filename.find('/') >= 0:
            filename = filename.rsplit('/', 1)[1]
        return (filename, frame.f_lineno)

    @classmethod
    def log(cls, level, message, *values):
        if cls.logging and cls.level.value >= level.value:
            line = cls.get_line(1)
            print("%s:[%s]:%s:%d: %s" % (datetime.datetime.now(), level.name, line[0], line[1], message % values))

    @classmethod
    def logging(cls, logging = True):
        cls.logging = logging


class RS30XParameter:
    def __init__(self, id, pos = 0, time = -1):
        self.id = int(id)
        self.pos = int(pos)
        self.time = int(time)

class RS30XController:
    def __init__(self):
        self.dev = os.getenv('RS30X_SERIAL_DEVICE')
        self.ser = None
        self.status = {}
        if self.dev is not None:
            self.ser = serial.Serial(self.dev, SERIAL_BAUDRATE, SERIAL_BYTESIZE, SERIAL_PARITY, SERIAL_STOPBIT, SERIAL_TIMEOUT)


    def __send(self, array_obj):
        if self.ser is None:
            return

        self.ser.reset_output_buffer()
        self.ser.reset_input_buffer()
        self.ser.write(array_obj.tobytes())
        self.ser.flush()

    def close(self):
        if self.ser is not None:
            self.ser.close()
            self.ser = None
    
    def initMemMap(self, id):
        a = RS30XController.createShortPacketHeader(id)
        a.extend(array.array('B', [0x10, 0xFF, 0xFF, 0x00]))
        RS30XController.appendCheckSum(a)
        Logger.log(Logger.ELogLevel.TRACE, "initMemMap, %s", a)
        self.__send(a)

    def setReplyDelay(self, id, delay):
        a = RS30XController.createShortPacketHeader(id)
        a.extend(array.array('B', [0x00, 0x07, 0x01, 0x01, delay]))
        RS30XController.appendCheckSum(a)
        Logger.log(Logger.ELogLevel.TRACE, "setReplyDelay, %s", a)
        self.__send(a)

    def setServoId(self, id, dest):
        a = RS30XController.createShortPacketHeader(id)
        a.extend(array.array('B', [0x00, 0x04, 0x01, 0x01, dest]))
        RS30XController.appendCheckSum(a)
        Logger.log(Logger.ELogLevel.TRACE, "setServoId, %s", a)
        self.__send(a)

    def commitToFlashROM(self, id):
        a = RS30XController.createShortPacketHeader(id)
        a.extend(array.array('B', [0x40,0xFF,0x00,0x00]))
        RS30XController.appendCheckSum(a)
        Logger.log(Logger.ELogLevel.TRACE, "commitToFlashROM, %s", a)
        self.__send(a)

    def restart(self, id):
        a = RS30XController.createShortPacketHeader(id)
        a.extend(array.array('B', [0x20,0xFF,0x00,0x00]))
        RS30XController.appendCheckSum(a)
        Logger.log(Logger.ELogLevel.TRACE, "restart, %s", a)
        self.__send(a)

    def torqueOn(self, id):
        a = RS30XController.createShortPacketHeader(id)
        a.extend(array.array('B', [0x00, 0x24, 0x01, 0x01, 0x01]))
        RS30XController.appendCheckSum(a)
        Logger.log(Logger.ELogLevel.TRACE, "torqueOn, %s", a)
        self.__send(a)

    def torqueOff(self, id):
        a = RS30XController.createShortPacketHeader(id)
        a.extend(array.array('B', [0x00, 0x24, 0x01, 0x01, 0x00]))
        RS30XController.appendCheckSum(a)
        Logger.log(Logger.ELogLevel.TRACE, "torqueOff, %s", a)
        self.__send(a)

    def move(self, *args):
        if isinstance(args[0], Iterable) or isinstance(args[0], tuple):
            self.__moveLong(args[0])
        elif isinstance(args[0], RS30XParameter):
            self.__moveLong(args)
        else:
            self.__moveShort(*args)
    
    def __moveLong(self, args):
        datlen = 3
        if args[0].time != -1:
            datlen = 5
    
        a = RS30XController.createLongPacketHeader()
        a.extend(array.array('B', [0x1E, datlen, len(args)]))

        for arg in args:
            Logger.log(Logger.ELogLevel.TRACE, "__moveLong, id = %d, pos = %d, time = %d", arg.id, arg.pos, arg.time)
            
            a.append(arg.id)
            p = struct.pack('<h', arg.pos)
            u = struct.unpack('<BB',p)
            a.append(u[0])
            a.append(u[1])
    
            if datlen > 3:
                t = struct.pack('<h', arg.time)
                u = struct.unpack('<BB',t)
                a.append(u[0])
                a.append(u[1])

        RS30XController.appendCheckSum(a)
        Logger.log(Logger.ELogLevel.TRACE, "__moveLong, packet = %s", a)
        self.__send(a)

    def __moveShort(self, id_, pos_, time_ = -1):
        id = int(id_)
        pos = int(pos_)
        time = int(time_)

        datlen = 2
        if time != -1:
            datlen = 4

        a = RS30XController.createShortPacketHeader(id)
        a.extend(array.array('B', [0x00, 0x1E, datlen, 0x01]))
        p = struct.pack('<h', pos)
        u = struct.unpack('<BB', p)
        a.append(u[0])
        a.append(u[1])

        if datlen > 2:
            t = struct.pack('<h', time)
            u = struct.unpack('<BB', t)
            a.append(u[0])
            a.append(u[1])

        RS30XController.appendCheckSum(a)
        Logger.log(Logger.ELogLevel.TRACE, "__moveShort, id = %d, pos = %d, time = %d, packet = %s", id, pos, time, a)
        self.__send(a)

    @staticmethod
    def __read_exact(serial_port, size):
        data = bytearray()
        while len(data) < size:
            chunk = serial_port.read(size - len(data))
            if not chunk:
                raise IOError("Timed out while reading servo reply")
            data.extend(chunk)
        return bytes(data)

    @staticmethod
    def __checksum(data):
        checksum = data[2]
        for value in data[3:]:
            checksum ^= value
        return checksum

    def __read_status_reply(self, id):
        expected_address = 0x2A
        expected_length = 0x0C
        while True:
            first = self.__read_exact(self.ser, 1)[0]
            if first != 0xFD:
                continue
            second = self.__read_exact(self.ser, 1)[0]
            while second == 0xFD:
                second = self.__read_exact(self.ser, 1)[0]
            if second != 0xDF:
                continue

            header = self.__read_exact(self.ser, 5)
            reply_id, flags, address, length, count = header[:5]
            if length > 0:
                body = self.__read_exact(self.ser, length + 1)
            else:
                body = self.__read_exact(self.ser, 1)
            packet = bytes([0xFD, 0xDF]) + header + body

            if reply_id != id or address != expected_address or length != expected_length or count != 0x01:
                Logger.log(Logger.ELogLevel.TRACE,
                           "Ignoring unrelated return packet: %s",
                           array.array("B", packet))
                continue
            if self.__checksum(packet) != packet[-1]:
                Logger.log(Logger.ELogLevel.WARN_,
                           "Ignoring status reply with invalid checksum: %s",
                           array.array("B", packet))
                continue
            Logger.log(Logger.ELogLevel.TRACE, "getStatusReply, %s",
                       array.array("B", packet))
            return packet[7:-1]

    def getStatus(self, id):
        a = RS30XController.createShortPacketHeader(id)
        a.extend(array.array("B", [0x0F, 0x2A, 0x0C, 0x00]))
        RS30XController.appendCheckSum(a)
        Logger.log(Logger.ELogLevel.TRACE, "getStatus, %s", a)
        self.__send(a)

        if self.ser is None:
            self.status[id] = bytes(12)
            return

        Logger.log(Logger.ELogLevel.TRACE, "getStatus, reading...")
        self.status[id] = self.__read_status_reply(id)

    def getPosition(self, id):
        return struct.unpack('<hh', self.status[id][0:4])

    @classmethod
    def createShortPacketHeader(cls, id):
        return array.array('B', [0xFA, 0xAF, id])

    @classmethod
    def createLongPacketHeader(cls):
        return array.array('B', [0xFA, 0xAF, 0x00, 0x00])

    @classmethod
    def appendCheckSum(cls, array_obj):
        sum = array_obj[2]
        for i in range(3, len(array_obj)):
            sum = sum ^ array_obj[i]

        array_obj.extend(array.array('B', [sum])) 
