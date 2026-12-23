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

"""Helpers for the optional deep learning dependencies of CAMeL Tools."""


DL_EXTRA = 'dl'

# The top level modules that the extra installs. One of these missing
# altogether means the extra is not installed; a submodule missing from an
# installed package was raised inside that package and is left alone.
DL_MODULES = frozenset([
    'dill',
    'kenlm',
    'numpy',
    'pandas',
    'scipy',
    'sklearn',
    'torch',
    'transformers',
])

_INSTALL_HINT = (
    '{component} requires the deep learning dependencies, which are not '
    'installed. Install them with:\n\n'
    '    pip install "camel-tools[{extra}]"\n'
)


def raise_dl_import_error(component, error):
    """Raise the error for a failed import of a deep learning dependency.

    A dependency that is not installed is reported with the install hint for
    the extra. Any other failure, such as a wheel built against the wrong ABI
    or a module missing from an installed dependency, is raised unchanged, so
    that a broken install is not reported as a missing extra.

    Args:
        component (:obj:`str`): Name of the component being imported, for
            example ``'camel_tools.ner'``.
        error (:obj:`ModuleNotFoundError`): The error raised by the import of
            the dependencies.

    Raises:
        :obj:`ModuleNotFoundError`: The given error, unchanged, when the
            module it names is not one that the extra installs.
        :obj:`ImportError`: An error that explains how to install the missing
            dependencies.
    """

    if error.name not in DL_MODULES:
        raise error

    raise ImportError(_INSTALL_HINT.format(component=component,
                                           extra=DL_EXTRA)) from error
