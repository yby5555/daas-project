import re
import time
from datetime import datetime, timedelta

from calendar import timegm, monthrange, weekday


def utc2local(utc_dt):
    """Convert utc datetime to local datetime"""
    return datetime.fromtimestamp(timegm(utc_dt.timetuple()))


def datetime2timestamp(dt):
    return int(timegm(dt.timetuple()) * 1000 + dt.microsecond / 1e3)


def timestamp2datetime(stamp, to_local=False):
    dt = datetime.utcfromtimestamp(stamp / 1e3)
    if to_local:
        return utc2local(dt)
    return dt


def datetime2string(dt, pattern='%Y-%m-%d %H:%M:%S'):
    return dt.strftime(pattern)


def local2utc(dt):
    """Convert local time string to utc datetime"""
    return datetime.utcfromtimestamp(time.mktime(dt.timetuple()))


def now_timestamp():
    """当前时间戳"""
    return datetime2timestamp(datetime.utcnow())


def string2datetime(date_str, pattern='%Y-%m-%d %H:%M:%S'):
    return datetime.strptime(date_str, pattern)


def cal_time_range(dt):
    """
    计算时长(运营系统使用)
    :param dt:
    :return:
    """
    total_days = (datetime.utcnow() - dt).days
    years = total_days // 365
    months = total_days % 365 // 30
    days = (total_days % 365) % 30
    if years > 0:
        if months > 0:
            if days > 0:
                time_range = u'%s年%s个月%s天' % (years, months, days)
            else:
                time_range = u'%s年%s个月' % (years, months)
        else:
            if days > 0:
                time_range = u'%s年%s天' % (years, days)
            else:
                time_range = u'%s年' % years
    else:
        if months > 0:
            if days > 0:
                time_range = u'%s个月%s天' % (months, days)
            else:
                time_range = u'%s个月' % months
        else:
            if days > 0:
                time_range = u'%s天' % days
            else:
                time_range = u'不足1天'

    return time_range


def time_add_months(time_begin, months):
    """ 添加月份"""
    target_year = time_begin.year
    target_month = time_begin.month
    target_year += months // 12
    target_month += months % 12
    if target_month > 12:
        target_month -= 12
        target_year += 1

    # 计算目标月份的最大月份
    begin_max_day = monthrange(time_begin.year, time_begin.month)[1]
    target_max_day = monthrange(target_year, target_month)[1]

    if time_begin.day == begin_max_day:
        # 如果当前天数是当月的最大天数，则目标月份使用最大天数
        target_day = target_max_day
    else:
        target_day = min(time_begin.day, target_max_day)

    return datetime(target_year, target_month, target_day)


def get_next_month_same_day(day, date_begin=None):
    """ 获取下个月同一天(如果没有同一天，则获取下下个余额的第一天)"""
    if date_begin is not None:
        now = date_begin
    else:
        now = datetime.now()
        now = datetime(now.year, now.month, now.day)

    # 获取下个月
    next_year = now.year
    next_month = now.month + 1
    if next_month > 12:
        next_year += 1
        next_month -= 12

    next_month_days = monthrange(next_year, next_month)[1]

    if day > next_month_days:
        date = datetime(next_year, next_month, next_month_days) + timedelta(1)
    else:
        date = datetime(next_year, next_month, day)

    return date


def get_before_month_same_day(day, date_begin=None):
    """ 获取上个月同一天(如果没有同一天，则获取上上个余额的第一天)"""
    if date_begin is not None:
        now = date_begin
    else:
        now = datetime.now()
        now = datetime(now.year, now.month, now.day)

    # 获取下个月
    before_year = now.year
    before_month = now.month - 1
    if before_month < 1:
        before_year -= 1
        before_month += 12

    before_month_days = monthrange(before_year, before_month)[1]

    if day > before_month_days:
        date = datetime(before_year, before_month, before_month_days) + timedelta(1)
    else:
        date = datetime(before_year, before_month, day)

    return date


def get_date_list(date_begin, date_end, fmt='%Y-%m-%d'):
    """ 获取日期列表"""
    time_begin = datetime.strptime(date_begin, fmt)
    time_end = datetime.strptime(date_end, fmt)

    time_tmp = time_begin
    date_list = list()
    while time_tmp <= time_end:
        date_list.append(time_tmp.strftime(fmt))
        time_tmp += timedelta(days=1)

    return date_list


def time_countdown(rt):
    """ 回收时间倒计时"""
    now = datetime.utcnow()
    if rt < datetime.utcnow():
        rt = now
    delta = rt - now
    days = int(delta.total_seconds() / (3600 * 24))
    hours = int((delta.total_seconds() % (3600 * 24)) / 3600)
    if days > 0:
        rt_str = '%s天' % days
    elif hours > 0:
        rt_str = '%s小时' % hours
    else:
        rt_str = '1小时'

    return rt_str


def cal_domain_age(dt_or_str):
    """
    计算域名年龄
    :param dt_or_str:
    :return:
    """
    if isinstance(dt_or_str, str):
        match_1 = re.match(r'\d{4}-\d{1,2}-\d{1,2}', dt_or_str)
        match_2 = re.match(r'\d{4}-\d{1,2}', dt_or_str)
        match_3 = re.match(r'\d{4}', dt_or_str)
        try:
            if match_1:
                dt = datetime.strptime(dt_or_str, '%Y-%m-%d')
            elif match_2:
                dt = datetime.strptime(dt_or_str, '%Y-%m')
            elif match_3:
                dt = datetime.strptime(dt_or_str, '%Y')
            else:
                return None
        except:
            return None
    else:
        dt = dt_or_str

    now = datetime.now()

    result_days = now.day - dt.day
    day_tmp = 0
    if result_days < 0:
        if dt.month == 2 and dt.year % 4 != 0:
            result_days += 28
        elif dt.month == 2 and dt.year % 4 == 0:
            result_days += 29
        elif dt.month in [1, 3, 5, 7, 8, 10, 12]:
            result_days += 31
        else:
            result_days += 30
        day_tmp = 1
    result_months = now.month - dt.month - day_tmp
    month_tmp = 0
    if result_months < 0:
        result_months += 12
        month_tmp = 1
    result_years = now.year - dt.year - month_tmp

    years = result_years
    months = result_months
    days = result_days
    if years > 0:
        if months > 0:
            if days > 0:
                time_range = '%s年%s个月%s天' % (years, months, days)
            else:
                time_range = '%s年%s个月' % (years, months)
        else:
            if days > 0:
                time_range = '%s年%s天' % (years, days)
            else:
                time_range = '%s年' % years
    else:
        if months > 0:
            if days > 0:
                time_range = '%s个月%s天' % (months, days)
            else:
                time_range = '%s个月' % months
        else:
            if days > 0:
                time_range = '%s天' % days
            else:
                time_range = '不足1天'

    return time_range


def get_begin_and_end_date_of_week(dt):
    """
    获取一周的开始日期和结束日期（周一，周日）
    :param dt:
    :return:
    """
    dt = datetime(dt.year, dt.month, dt.day)
    day_in_week = weekday(dt.year, dt.month, dt.day)
    monday = dt - timedelta(days=day_in_week)
    sunday = dt + timedelta(days=6 - day_in_week)

    return monday, sunday


def get_begin_and_end_date_of_month(dt):
    """
    获取一个月的开始和结束日期
    :param dt:
    :return:
    """
    dt = datetime(dt.year, dt.month, dt.day)
    _, max_day = monthrange(dt.year, dt.month)
    begin_date = datetime(dt.year, dt.month, 1)
    end_date = datetime(dt.year, dt.month, max_day)

    return begin_date, end_date


def get_next_month(dt):
    """
    获取下个月月初的日期
    :param dt:
    :return:
    """
    start_dt, end_dt = get_begin_and_end_date_of_month(dt)
    dt = end_dt + timedelta(days=1)
    return dt


def cal_work_hours(work_durations):
    """
    计算工作时间段所占的小时（遵循左闭右开）
    :param work_durations:
        begin: 开始时间，`%H:%M`格式
        end: 结束时间，`%H:%M`格式
    :return work_hours:
    """
    # 按小时划分工作时间段
    work_hours = []
    for duration in work_durations:
        begin = duration['begin']
        end = duration['end']
        begin = datetime.strptime(begin, '%H:%M')
        end = datetime.strptime(end, '%H:%M')
        begin_hour = begin.hour
        end_hour = end.hour
        cur_hour = begin_hour
        work_hours.append(begin_hour)
        for i in range(24):
            cur_hour += 1
            if cur_hour < end_hour:
                work_hours.append(cur_hour)
                continue
            elif cur_hour == end_hour and end.minute > 0:
                work_hours.append(cur_hour)
                continue
            else:
                break

    return work_hours


def convert_work_durations_to_minute_set(work_durations):
    """
    将工作时间段转换成以分钟为单位的集合（工作时间段遵循左闭右开原则）
    :param work_durations:
    :return minute_set:
    """
    minute_set = set()
    for duration in work_durations:
        begin = duration['begin']
        end = duration['end']
        begin = datetime.strptime(begin, '%H:%M')
        end = datetime.strptime(end, '%H:%M')
        begin_minute = begin.hour * 60 + begin.minute
        end_minute = end.hour * 60 + end.minute
        minute_set.update(set(range(begin_minute, end_minute)))

    return minute_set


def cal_timestamp_range(ts, range_type):
    """
    计算时间戳范围
    :param ts:
    :param range_type:
        week:
        month:
    :return begin_ts:
    :return end_ts:
    """
    date_time = utc2local(timestamp2datetime(ts))
    if range_type == 'week':
        begin_date, end_date = get_begin_and_end_date_of_week(date_time)
        begin_ts = datetime2timestamp(local2utc(begin_date))
        end_ts = datetime2timestamp(local2utc(end_date + timedelta(days=1))) - 1
    elif range_type == 'month':
        begin_date, end_date = get_begin_and_end_date_of_month(date_time)
        begin_ts = datetime2timestamp(local2utc(begin_date))
        end_ts = datetime2timestamp(local2utc(end_date + timedelta(days=1))) - 1
    else:
        begin_ts = ts
        end_ts = ts

    return begin_ts, end_ts
