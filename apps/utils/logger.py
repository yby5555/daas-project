import os
import time
import logging
from logging.handlers import TimedRotatingFileHandler

import ujson


class FileFormatter(logging.Formatter):
    """ For recording json format data log
    """

    def __init__(self, fmt=None, datefmt=None, style='%'):
        super(FileFormatter, self).__init__(fmt=fmt, datefmt=datefmt, 
                                            style=style)

    def format(self, record):
        """ Override format function"""
        line = (
            '[{time}]|{level_name}|{pathname}|line:{line_no}|'
            '{function_name}|%s'
        ).format(
            time=self.formatTime(record, self.datefmt),
            level_name=record.levelname,
            pathname=record.pathname,
            line_no=record.lineno,
            function_name=record.funcName
        )
        if isinstance(record.msg, dict):
            s = line % ujson.dumps(record.msg, ensure_ascii=False)
            # 防止log太大
            if len(s) > 1000:
                s = s[:500] + '......' + s[-500:]
            return s
        else:
            s = line % str(record.msg)
            # 防止log太大
            if len(s) > 1000:
                s = s[:500] + '......' + s[-250:]
            return s


class ConcurrentTimedRotatingFileHandler(TimedRotatingFileHandler):
    """
    ConcurrentTimedRotatingFileHandler: A smart replacement for the standard
    TimedRotatingFileHandler, the primary difference being that this handler
    support multiprocessing
    """

    def __init__(self, filename, when='h', interval=1, backupCount=0,
                 encoding=None, delay=False, utc=False):
        super(ConcurrentTimedRotatingFileHandler, self).__init__(
            filename, when=when, interval=interval,
            backupCount=backupCount, encoding=encoding, delay=delay, utc=utc)

    def doRollover(self):
        """
        Overwrite doRollover()
        """
        if self.stream:
            self.stream.close()
            self.stream = None
        # get the time that this sequence started at and make it a TimeTuple
        currentTime = int(time.time())
        dstNow = time.localtime(currentTime)[-1]
        t = self.rolloverAt - self.interval
        if self.utc:
            timeTuple = time.gmtime(t)
        else:
            timeTuple = time.localtime(t)
            dstThen = timeTuple[-1]
            if dstNow != dstThen:
                if dstNow:
                    addend = 3600
                else:
                    addend = -3600
                timeTuple = time.localtime(t + addend)
        dfn = self.baseFilename + "." + time.strftime(self.suffix, timeTuple)
        newRolloverAt = self.computeRollover(currentTime)
        while newRolloverAt <= currentTime:
            newRolloverAt = newRolloverAt + self.interval

        # If DST changes and midnight or weekly rollover, adjust for this.
        if (self.when == 'MIDNIGHT' or self.when.startswith('W')) and not self.utc:
            dstAtRollover = time.localtime(newRolloverAt)[-1]
            if dstNow != dstAtRollover:
                if not dstNow:
                    # DST kicks in before next rollover,
                    # so we need to deduct an hour
                    addend = -3600
                else:
                    # DST bows out before next rollover,
                    # so we need to add an hour
                    addend = 3600
                newRolloverAt += addend

        if os.path.exists(dfn):
            pass
        else:
            if os.path.exists(self.baseFilename):
                os.rename(self.baseFilename, dfn)

        if self.backupCount > 0:
            for s in self.getFilesToDelete():
                os.remove(s)
        if not self.delay:
            self.stream = self._open()

        self.rolloverAt = newRolloverAt


class Logger(object):
    def __init__(self, default='default', loggers=None):
        self.loggers = loggers
        self.default = default

    def debug(self, msg, *args, logger_name=None, **kwargs):
        self._log(logger_name, msg, *args, level='debug', **kwargs)

    def info(self, msg, *args, logger_name=None, **kwargs):
        self._log(logger_name, msg, *args, level='info', **kwargs)

    def warning(self, msg, *args, logger_name=None, **kwargs):
        self._log(logger_name, msg, *args, level='warning', **kwargs)

    def error(self, msg, *args, logger_name=None, **kwargs):
        self._log(logger_name, msg, *args, level='error', **kwargs)

    def critical(self, msg, *args, logger_name=None, **kwargs):
        self._log(logger_name, msg, *args, level='critical', **kwargs)

    def _log(self, logger_name, msg, *args, level='info', **kwargs):
        if not logger_name:
            _logger_name = self.default
        else:
            _logger_name = logger_name

        if not isinstance(_logger_name, list):
            _logger_name = [_logger_name]

        for name in _logger_name:
            if name not in self.loggers:
                continue
            _logger = logging.getLogger(name)
            if not _logger:
                continue

            level = level.lower()
            if level == 'debug':
                _logger.debug(msg, *args, **kwargs)
            elif level == 'info':
                _logger.info(msg, *args, **kwargs)
            elif level == 'warn' or level == 'warning':
                _logger.warning(msg, *args, **kwargs)
            elif level == 'error':
                _logger.error(msg, *args, **kwargs)
            elif level == 'critical':
                _logger.critical(msg, *args, **kwargs)
