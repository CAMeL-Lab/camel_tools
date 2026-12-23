# -*- coding: utf-8 -*-

# MIT License
#
# Copyright 2018-2026 New York University Abu Dhabi
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Tests for the optional deep learning dependencies extra."""

from __future__ import absolute_import, print_function

import ast
import os
import shutil
import subprocess
import sys
import tempfile

import camel_tools


PACKAGE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(
    camel_tools.__file__)))

# Modules that only the deep learning components depend on.
DL_MODULES = ['torch', 'transformers', 'sklearn', 'scipy', 'pandas', 'kenlm',
              'numpy']


def _run_without_modules(blocked, code):
    """Run code in a new interpreter where the given modules can't be imported.

    Args:
        blocked (:obj:`list` of :obj:`str`): Top level module names to block.
        code (:obj:`str`): Code to run in the new interpreter.

    Returns:
        :obj:`subprocess.CompletedProcess`: The finished process.
    """

    prelude = 'import sys\n'
    for module in blocked:
        prelude += 'sys.modules[{!r}] = None\n'.format(module)

    env = dict(os.environ)
    env['PYTHONPATH'] = os.pathsep.join(
        [PACKAGE_ROOT] + ([env['PYTHONPATH']] if env.get('PYTHONPATH') else []))

    return subprocess.run([sys.executable, '-c', prelude + code],
                          cwd=PACKAGE_ROOT, env=env, capture_output=True,
                          universal_newlines=True)


def _run_with_broken_module(name, body, code):
    """Run code with a module that fails while it is being imported.

    Args:
        name (:obj:`str`): Top level module name to shadow.
        body (:obj:`str`): Source of the shadowing module.
        code (:obj:`str`): Code to run in the new interpreter.

    Returns:
        :obj:`subprocess.CompletedProcess`: The finished process.
    """

    directory = tempfile.mkdtemp()
    try:
        os.mkdir(os.path.join(directory, name))
        with open(os.path.join(directory, name, '__init__.py'), 'w',
                  encoding='utf-8') as fp:
            fp.write(body)

        env = dict(os.environ)
        env['PYTHONPATH'] = os.pathsep.join(
            [directory, PACKAGE_ROOT] +
            ([env['PYTHONPATH']] if env.get('PYTHONPATH') else []))

        return subprocess.run([sys.executable, '-c', code], cwd=PACKAGE_ROOT,
                              env=env, capture_output=True,
                              universal_newlines=True)
    finally:
        shutil.rmtree(directory)


def _setup_list(name):
    """Read a top level list of strings from setup.py."""

    with open(os.path.join(PACKAGE_ROOT, 'setup.py'), encoding='utf-8') as fp:
        tree = ast.parse(fp.read())

    for node in tree.body:
        if not isinstance(node, ast.Assign) or not isinstance(node.value,
                                                              ast.List):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id == name:
                return [ast.literal_eval(element) for element in node.value.elts]

    raise AssertionError('{} is not defined in setup.py'.format(name))


def test_utils_import_without_deep_learning_dependencies():
    result = _run_without_modules(
        DL_MODULES,
        'from camel_tools.utils.dediac import dediac_ar\n'
        'from camel_tools.utils.normalize import normalize_alef_ar\n'
        'assert dediac_ar("\u0643\u0650\u062a\u064e\u0627\u0628") == '
        '"\u0643\u062a\u0627\u0628"\n'
        'assert normalize_alef_ar("\u0623\u0645\u0644") == "\u0627\u0645\u0644"\n')

    assert result.returncode == 0, result.stderr


def test_ner_reports_missing_deep_learning_dependencies():
    result = _run_without_modules(['torch'], 'import camel_tools.ner\n')

    assert result.returncode != 0
    assert 'camel_tools.ner requires the deep learning dependencies' \
        in result.stderr
    assert 'camel-tools[dl]' in result.stderr


def test_sentiment_reports_missing_deep_learning_dependencies():
    result = _run_without_modules(['torch'], 'import camel_tools.sentiment\n')

    assert result.returncode != 0
    assert 'camel-tools[dl]' in result.stderr


def test_bert_disambiguation_reports_missing_deep_learning_dependencies():
    result = _run_without_modules(['transformers'],
                                  'import camel_tools.disambig.bert\n')

    assert result.returncode != 0
    assert 'camel-tools[dl]' in result.stderr


def test_dialectid_reports_missing_deep_learning_dependencies():
    if sys.platform == 'win32':
        return

    result = _run_without_modules(['sklearn'],
                                  'import camel_tools.dialectid\n')

    assert result.returncode != 0
    assert 'camel-tools[dl]' in result.stderr


def test_broken_dependency_keeps_its_own_error():
    result = _run_with_broken_module('numpy', 'import numpy._core_missing\n',
                                     'import camel_tools.ner\n')

    assert result.returncode != 0
    assert 'numpy._core_missing' in result.stderr
    assert 'camel-tools[dl]' not in result.stderr


def test_deep_learning_dependencies_are_not_installed_by_default():
    install_requires = ' '.join(_setup_list('INSTALL_REQUIRES')).lower()
    dl_install_requires = ' '.join(_setup_list('DL_INSTALL_REQUIRES')).lower()

    for dependency in ['torch', 'transformers', 'scikit-learn', 'scipy',
                       'pandas', 'camel-kenlm', 'numpy']:
        assert dependency not in install_requires
        assert dependency in dl_install_requires
