#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
    wiki_plus

    自动解析Python项目，生成树形图以及模块的注释.

    :author: Jason Wang
    :copyright: (c) 2023, Tungee
    :date created: 2023/9/2
    :python version: 3.7
"""
import os
import types


class Symbol(object):
    DOT = '.'
    BLANK = ' '
    VERTICAL = '│' 
    VERTICAL_HORIZONTAL = '├──'
    HALF_VERTICAL_HORIZONTAL = '└──'


class TreeParser(object):
    """
    解析项目生成树结构
    """
    DEFAULT_INDENTATION = 4

    def __init__(
            self,
            root,
            exclude_dirs=None,
            exclude_files=None,
            exclude_load_dirs=None,
            exclude_load_files=None
    ):
        self._root = root
        self._exclude_dirs = exclude_dirs if exclude_dirs is not None\
            else list()
        self._exclude_files = exclude_files if exclude_files is not None\
            else list()
        self._exclude_load_dirs = exclude_load_dirs if exclude_load_dirs is\
            not None else list()
        self._exclude_load_files = exclude_load_files if exclude_load_files is\
            not None else list()
        self._walks = list()
        self._walk_d = dict()
        self._init_walk_tree()

    def _init_walk_tree(self):
        """
        使用walk先遍历文件目录
        :return:
        """
        self._walks = list(os.walk(self._root))
        self._walk_d = {
            _[0]: {'dirs': _[1], 'files': _[2]} for _ in self._walks
        }

    def generate_root_tree(self):
        """
        生成从根目录开始的树状结构
        :return:
        """
        return self.generate_package_line(
            self._root, indentation=0, is_last=False
        )

    @classmethod
    def import_from_pyfile(cls, filename, module_name):
        d = types.ModuleType(module_name)  # 创建一个模块对象
        d.__file__ = filename

        try:
            with open(filename, "r") as config_file:
                exec(compile(config_file.read(), filename, "exec"), d.__dict__)
        except ImportError as e:
            print("fail to read file: {}".format(filename))
            raise e

        return d

    @classmethod
    def generate_line_via_indentation(cls, indentation):
        """
        辅助函数，根据间隔的长度生成相应的字符串
        :param indentation:
        :return:
        """
        if indentation <= 0:
            return ''
        if indentation % cls.DEFAULT_INDENTATION != 0:
            raise ValueError('错误的indentation: %d' % indentation)
        unit = '%s%s' % (
            Symbol.VERTICAL, Symbol.BLANK * (cls.DEFAULT_INDENTATION-1)
        )
        return unit * (indentation // cls.DEFAULT_INDENTATION)

    @classmethod
    def path_to_module(cls, filename):
        """
        从文件路径转换为python模块引用格式

        :param filename:
        :return:
        """
        p, t = os.path.splitext(filename)
        if t != '.py':
            # 不是python模块文件
            return False, None
        module_name = '.'.join([_ for _ in p.split('/') if _ not in {'.', '..'}])
        if module_name.endswith('.__init__'):
            # 对__init__做特殊处理
            module_name = module_name.replace('.__init__', '')
        return True, module_name

    @classmethod
    def generate_line(cls, module_path, indentation, is_last, load=True):
        """
        生成的树形结构的一行数据

        :param module_path:
        :param indentation: 需要增加多少缩进
        :param is_last: 是否是最后一个节点
        :param load: 可以指定是否需要加载模块，默认是True
        :return:
        """
        line = cls.generate_line_via_indentation(indentation)

        basename = os.path.basename(module_path)
        if is_last:
            line = '%s%s%s' % (line, Symbol.HALF_VERTICAL_HORIZONTAL, basename)
        else:
            line = '%s%s%s' % (line, Symbol.VERTICAL_HORIZONTAL, basename)

        if os.path.isdir(module_path) or not load:
            # 文件夹或者包不需要解析注释
            return '%s\n' % line

        ok, module_name = cls.path_to_module(module_path)
        if not ok:
            # 不是python模块，不需要解析注释
            line = '%s\n' % line
            return line

        try:
            m = cls.import_from_pyfile(module_path, module_name)
        except Exception as e:
            print('加载模块%s失败: %s' % (module_path, str(e)))
            line = '%s\n' % line
            return line

        doc = m.__doc__
        if doc is None:
            print('模块没有doc: %s' % module_path)
            line = '%s\n' % line
            return line

        try:
            # TODO: 需要定义好模块描述的规则
            desc = m.__doc__.splitlines()[4].strip()
            line = '%s  # %s\n' % (line, desc)
        except IndexError:
            print('模块文档格式不正确: %s' % module_path)
            line = '%s\n' % line
            return line

        return line

    def generate_package_line(self, root, indentation, is_last):
        """
        生成一个包的树形结构节点

        :param root:
        :param indentation:
        :param is_last:
        :return:
        """
        if root not in self._walk_d:
            print('异常的根路径: %s' % root)
            return ''

        dirs = self._walk_d[root]['dirs']
        files = self._walk_d[root]['files']

        if root == self._root:
            # 根目录不需要加缩进
            extra_indentation = 0
        else:
            extra_indentation = 4
        s = self.generate_line(root, indentation=indentation, is_last=is_last)
        # 过滤内部文件
        dirs = sorted([
            _ for _ in dirs if
            not _.startswith('_') and not _.startswith('.') and
            os.path.join(root, _) not in self._exclude_dirs
        ], reverse=False)
        files = sorted([
            _ for _ in files if
            not _.startswith('_') and not _.startswith('.')
            and _ != '__init__.py'
            and os.path.join(root, _) not in self._exclude_files
        ], reverse=False)
        # 先处理__init__.py
        if '__init__.py' in files:
            # 判断是否是最后一个
            if len(dirs) + len(files) <= 1:
                last = True
            else:
                last = False

            line = self.generate_line(
                os.path.join(root, '__init__.py'),
                indentation=indentation+extra_indentation,
                is_last=last
            )
            s = '%s%s' % (s, line)
            files.remove('__init__.py')

        # 再处理目录
        for i, d in enumerate(dirs):
            # 判断是否为最后一个
            if len(files) <= 0 and len(dirs) == i+1:
                last = True
            else:
                last = False
            line = self.generate_package_line(
                os.path.join(root, d),
                indentation=indentation+extra_indentation,
                is_last=last
            )
            s = '%s%s' % (s, line)

        # 最后处理文件
        for i, f in enumerate(files):
            # 判断是否为最后一个
            if len(files) == i+1:
                last = True
            else:
                last = False
            if root in self._exclude_load_dirs or\
                    os.path.join(root, f) in self._exclude_load_files:
                # 不加载
                load = False
            else:
                load = True
            line = self.generate_line(
                os.path.join(root, f),
                indentation=indentation+extra_indentation,
                is_last=last,
                load=load
            )
            s = '%s%s' % (s, line)

        return s


def main():
    exclude_load_files = [
        './app.py', './run.py', './sock_400.py', './wiki.py',
        './wiki_plus.py'
    ]
    exclude_load_dirs = [
        './scripts', './tracing', './tests', './static', './docs', './configs',
        './general_user_stats'
    ]
    exclude_files = [
        './alispeech.log',
    ]
    exclude_dirs = [
        './logs', './account_model'
    ]
    parser = TreeParser(
        'apps/',
        exclude_dirs=exclude_dirs,
        exclude_files=exclude_files,
        exclude_load_dirs=exclude_load_dirs,
        exclude_load_files=exclude_load_files
    )
    s = parser.generate_root_tree()
    with open('tree.txt', 'w') as f:
        f.write(s)


if __name__ == '__main__':
    main()
