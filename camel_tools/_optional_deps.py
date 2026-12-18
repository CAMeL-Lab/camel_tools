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

_INSTALL_HINT = (
    '{component} requires the deep learning dependencies, which are not '
    'installed. Install them with:\n\n'
    '    pip install "camel-tools[{extra}]"\n'
)


def dl_import_error(component):
    """Create the error raised when a deep learning dependency is missing.

    Args:
        component (:obj:`str`): Name of the component being imported, for
            example ``'camel_tools.ner'``.

    Returns:
        :obj:`ImportError`: An error that explains how to install the missing
        dependencies.
    """

    return ImportError(_INSTALL_HINT.format(component=component,
                                            extra=DL_EXTRA))
