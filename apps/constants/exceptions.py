class ConcurrentLockError(Exception):
    """ 并发锁错误 """


class ParamsError(ValueError):
    """ 参数错误 """


class DescriptorError(Exception):
    """ 描述符错误 """

class WorkBenchStatException(Exception):
    """
    工作台统计任务异常
    """
    def __init__(self, err_code, err_msg):
        super(WorkBenchStatException, self).__init__()
        self.err_code = err_code
        self.err_msg = err_msg

