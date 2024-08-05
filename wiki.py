#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
    wiki.py
    ~~~~~~~~~~~~~~~~~~~~~~~

    Description of this file

    :author: Zhidong
    :copyright: (c) 2016, Tungee
    :date created: 2017-05-27
    :python version: 2.7

"""
import builtins
import importlib
import inspect
import os
import subprocess
import sys
from collections import OrderedDict
from urllib import parse

from gevent import monkey

# Monkey patch to support coroutine
# Must be at the start of the whole app
monkey.patch_all()
builtins.__dict__['GENERATING_WIKI'] = True
from apps.app import app

WIKI_DIR = os.getcwd() + '/wiki/'
WIKI_GIT_ACCESS = 'ssh://git@gitlab.tangees.com:2224/estate-backend/mixed-project.wiki.git'


class PageMaker(object):
    """生成页面"""

    def __init__(self, module, funcs):
        """
        :param module: 模块名
        :param funcs: 函数列表
        """
        self._module = module
        self._funcs = funcs

    @property
    def page_name(self):
        """文件名"""
        page_name = WIKI_DIR + '.'.join([self._module, 'md'])
        return page_name

    def run(self):
        """生成页面"""
        lines = list()

        ## 生成Error Code模块
        #lines.extend(self.gen_error_code())
        #lines.append('\n---\n')

        # 生成link模块
        lines.extend(self.gen_link())
        lines.append('\n---\n')

        # 生成func模块
        for index, func in enumerate(self._funcs):
            lines.extend(self.gen_func(func, index))

        with open(self.page_name, 'w') as f:
            for line in lines:
                f.write(line)

        return

    def gen_error_code(self):
        """生成Error Code模块"""
        module = importlib.import_module(self._module)
        if not hasattr(module, 'Error'):
            return []
        error = module.Error
        if not inspect.isclass(error):
            return []
        lines = list()
        lines.append('### Error Code\n')
        dic = {}
        for k, v in error.__dict__.items():
            if k[0] != '_':
                dic[k] = v
        values = list(dic.values())

        try:
            values.sort(key=lambda x: x['err'])
        except Exception as e:
            return []

        for v in values:
            try:
                lines.append('- `%d`: %s\n' % (v['err'], v['msg']))
            except Exception:
                pass

        return lines

    def gen_func(self, func, index):
        """生成func模块"""
        doc = func.__doc__
        if not doc:
            return []
        lines = map(
            lambda l: '## API-%d %s\n' % ((index + 1), l[7:]) if
            self.is_head(l) else l[4:] + '\n', doc.splitlines())
        return lines

    def gen_link(self):
        """生成link模块"""
        link_lines = list()
        for index, func in enumerate(self._funcs):
            doc = func.__doc__
            if not doc:
                continue
            lines = doc.splitlines()
            if len(lines) <= 1:
                continue
            title = lines[1]
            title = title.split('#')[-1].strip()
            title = 'API-%d %s' % (index + 1, title)
            link = self.gen_link_url(title)
            link_lines.append('* [%s](#%s)\n' % (title, link))

        return link_lines

    @staticmethod
    def gen_link_url(title):
        """生成link url"""
        title = title.lower().replace(' ', '-').replace('/', '')
        title = title.replace(')', '').replace('(', '')
        return parse.quote(title)

    @staticmethod
    def is_head(title):
        if title is not None and len(title) > 6 and title[4:7] == '## ':
            return True
        else:
            return False


def gen_homepage(module_pages_dict):
    content = """

# API Wiki :)

## Http Response Code
* `200` - Request success
* `201` - Resource created
* `204` - Resource successfully deleted

* `400` - Bad request, bad request parameters
* `401` - Unauthorized
* `403` - Request action is forbidden
* `404` - Resource not found
* `405` - Method not allowed
* `409` - Resource conflict, should change the value of resource
* `413` - Request entity too large
* `429` - Request Too Frequently

* `500` - Internal server error
* `501` - Not implemented
* `502` - Bad Gateway
* `503` - Remote service unavailable
* `504` - Gateway Timeout

---

## Global Error Code

**400**
* `err=10` - Bad Request
* `err=11` - Server Error
* `err=12` - 参数错误
* `err=13` - 并发错误，获取锁超时
* `err=14` - 网关层错误
* `err=15` - 账号服务错误

**401**
* `err=20` - 登录验证失败
* `err=21` - 被顶号
* `err=22` - 未登录企业账号
* `err=23` - 企业账号被禁用
* `err=24` - 用户不存在该企业账号

**403**
* `err=40` - 权限发生变更
* `err=41` - 暂无
* `err=42` - 接口频率限制
* `err=43` - 线索平台-企业详情页需要图片验证码
* `err=44` - 未开启智能呼叫
* `err=45` - 没有产品权限
* `err=46` - 不在产品可见范围内
* `err=47` - 产品被禁用
* `err=48` - 产品已过期
* `err=401` - Referrer限制

**404**
* `err=50` - Not Found

---

%s

---
    """
    lines = list()

    for postfix_module, pages in module_pages_dict.items():
        lines.append('\n## %s' % postfix_module)
        for page in pages:
            lines.append('- [%s](%s)' % (page, page))

    page_content = content % '\n'.join(lines)

    with open(WIKI_DIR + 'home.md', 'w') as f:
        f.writelines(page_content)

    return


def pull():
    sh = 'rm -rf wiki/ && git clone %s wiki' % WIKI_GIT_ACCESS
    p = subprocess.Popen(sh, cwd=sys.path[0], shell=True)
    p.wait()


def push():
    sh = 'git add -A && git commit -m "Update Wiki" && git push origin master'
    p = subprocess.Popen(sh, cwd=WIKI_DIR, shell=True)
    p.wait()


def main():
    pull()

    # 从Flask的app中获取所有视图
    page_dict = dict()
    page_dict_funcs = {}
    for route, func in app.view_functions.items():
        if route == 'static':
            continue
        if route == '_load_balance_handler':
            continue
        page = func.__module__
        page_dict.setdefault(page, [])
        page_dict_funcs.setdefault(page, set())
        if func.__name__ not in page_dict_funcs[page]:
            page_dict[page].append(func)
            page_dict_funcs[page].add(func.__name__)

    # 生成wiki页
    module_pages_dict = dict()
    for page, funcs in page_dict.items():
        page_maker = PageMaker(page, funcs)
        page_maker.run()
        # 取目录模块
        module = page.split('.')[0]
        module_pages_dict.setdefault(module, [])
        module_pages_dict[module].append(page)

    # 排序
    new_module_pages_dict = OrderedDict()
    for key in sorted(module_pages_dict.keys()):
        new_module_pages_dict[key] = sorted(module_pages_dict[key])

    # 生成主页
    gen_homepage(new_module_pages_dict)

    push()


if __name__ == '__main__':
    main()
