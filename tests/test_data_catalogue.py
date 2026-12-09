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

"""
Tests for camel_tools.data.catalogue
"""

import json
import os
import subprocess
import sys


CATALOGUE_JSON = json.dumps({'version': '0.0.0',
                             'packages': {},
                             'components': {}})

# Imports camel_tools.data with catalogue downloads served from memory and
# reports the state of the data directories.
IMPORT_SCRIPT = """
import json
from unittest import mock

class _Response:
    headers = {{'content-length': '{size}'}}

    def iter_content(self, chunk_size):
        yield {catalogue!r}.encode('utf-8')

with mock.patch('requests.Session.get', return_value=_Response()) as get:
    from camel_tools.data.catalogue import CT_DATA_DIR, CT_DATA_PATH_DEFAULT

    import camel_tools.data

    print(json.dumps({{'data_dir': str(CT_DATA_DIR),
                      'default_dir': str(CT_DATA_PATH_DEFAULT),
                      'default_dir_exists': CT_DATA_PATH_DEFAULT.exists(),
                      'downloads': get.call_count}}))
""".format(size=len(CATALOGUE_JSON.encode('utf-8')), catalogue=CATALOGUE_JSON)


def _import_data(home_dir, data_dir=None):
    """Import camel_tools.data in a new interpreter with a given home
    directory and, optionally, a given CAMELTOOLS_DATA value.
    """

    env = dict(os.environ)
    env['HOME'] = str(home_dir)
    env['USERPROFILE'] = str(home_dir)
    env.pop('CAMELTOOLS_DATA', None)
    if data_dir is not None:
        env['CAMELTOOLS_DATA'] = str(data_dir)

    result = subprocess.run([sys.executable, '-c', IMPORT_SCRIPT],
                            env=env,
                            capture_output=True,
                            encoding='utf-8')
    assert result.returncode == 0, result.stderr

    return json.loads(result.stdout.strip().splitlines()[-1])


class TestDataDirectory(object):
    """Test class for testing which data directory is created on import.
    """

    def test_env_dir_default_dir_not_created(self, tmp_path):
        """Test that the default data directory is not created when
        CAMELTOOLS_DATA points to a directory that has a catalogue.
        """

        home_dir = tmp_path / 'home'
        home_dir.mkdir()
        data_dir = tmp_path / 'data'
        data_dir.mkdir()
        (data_dir / 'catalogue.json').write_text(CATALOGUE_JSON,
                                                 encoding='utf-8')

        state = _import_data(home_dir, data_dir)

        assert state['data_dir'] == str(data_dir)
        assert state['default_dir'].startswith(str(home_dir))
        assert not state['default_dir_exists']
        assert state['downloads'] == 0
        assert list(home_dir.iterdir()) == []

    def test_env_dir_created_on_catalogue_download(self, tmp_path):
        """Test that a CAMELTOOLS_DATA directory that does not exist is
        created when the catalogue is downloaded to it.
        """

        home_dir = tmp_path / 'home'
        home_dir.mkdir()
        data_dir = tmp_path / 'missing' / 'data'

        state = _import_data(home_dir, data_dir)

        assert state['downloads'] == 1
        assert (data_dir / 'catalogue.json').read_text(
            encoding='utf-8') == CATALOGUE_JSON
        assert not state['default_dir_exists']
        assert list(home_dir.iterdir()) == []

    def test_default_dir_created_on_catalogue_download(self, tmp_path):
        """Test that the default data directory is still created when the
        catalogue is downloaded to it.
        """

        home_dir = tmp_path / 'home'
        home_dir.mkdir()

        state = _import_data(home_dir)

        assert state['data_dir'] == state['default_dir']
        assert state['default_dir'].startswith(str(home_dir))
        assert state['default_dir_exists']
        assert state['downloads'] == 1
