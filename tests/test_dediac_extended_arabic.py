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
Tests for dediacritization of the Arabic Extended-A vowel signs.

These marks are used in Uthmani Quranic text, and dediac_ar used to leave
them in place because AR_DIAC_CHARSET only listed the basic U+064B-U+0652
diacritics and U+0670.
"""

from camel_tools.utils.charsets import (
    AR_CHARSET, AR_DIAC_CHARSET, AR_LETTERS_CHARSET)
from camel_tools.utils.dediac import dediac_ar, dediac_bw


# U+08E3 ARABIC TURNED DAMMA BELOW through U+08F2 ARABIC OPEN KASRATAN.
EXTENDED_A_VOWEL_SIGNS = [chr(cp) for cp in range(0x08E3, 0x08F3)]


class TestExtendedArabicVowelSigns(object):
    """Test class for the Arabic Extended-A vowel signs.
    """

    def test_extended_vowel_signs_are_in_charset(self):
        """Test that every extended vowel sign is a recognized diacritic.
        """

        for mark in EXTENDED_A_VOWEL_SIGNS:
            assert mark in AR_DIAC_CHARSET

    def test_dediac_ar_strips_each_extended_vowel_sign(self):
        """Test that dediac_ar removes each extended vowel sign on its own.
        """

        for mark in EXTENDED_A_VOWEL_SIGNS:
            assert dediac_ar(u'\u0628' + mark) == u'\u0628'

    def test_dediac_ar_strips_extended_vowel_signs_in_a_word(self):
        """Test dediac_ar on words carrying these marks.

        Both words carry the Extended-A mark in place of, or in addition to,
        the basic diacritic that a non-Uthmani spelling would use.
        """

        # كِتَابً followed by U+08F0 ARABIC OPEN FATHATAN.
        assert dediac_ar(
            u'\u0643\u0650\u062a\u064e\u0627\u0628\u064b\u08f0'
        ) == u'\u0643\u062a\u0627\u0628'

        # نُوحِيهَا followed by U+08E7 ARABIC CURLY FATHATAN.
        assert dediac_ar(
            u'\u0646\u064f\u0648\u062d\u0650\u064a\u0647\u064e'
            u'\u0627\u08e7'
        ) == u'\u0646\u0648\u062d\u064a\u0647\u0627'

    def test_dediac_ar_leaves_marks_outside_scope(self):
        """Test that signs which are not vowel diacritics are left alone.

        U+0611 and U+0612 are honorific signs, U+06D6 and U+06E1 are Quranic
        annotation marks, and U+06E5 is small high waw. None of them are
        diacritics, so dediac_ar keeps them.
        """

        for mark in (u'\u0611', u'\u0612', u'\u06d6', u'\u06e1', u'\u06e5'):
            assert dediac_ar(u'\u0628' + mark) == u'\u0628' + mark

    def test_letters_in_the_same_block_are_left_intact(self):
        """Test that the letters of Arabic Extended-A survive dediac_ar.

        U+08A0 to U+08B4 are letters, not marks. Widening AR_DIAC_CHARSET to
        the whole block instead of the vowel-sign range would strip them
        silently, so this pins the boundary.
        """

        letters = [chr(cp) for cp in range(0x08A0, 0x08B5)]
        for letter in letters:
            assert dediac_ar(u'\u0628' + letter) == u'\u0628' + letter
        assert dediac_ar(u''.join(letters)) == u''.join(letters)

    def test_the_analyzer_sees_the_widened_charset(self):
        """Test that adding the signs to AR_DIAC_CHARSET widens AR_CHARSET.

        AR_CHARSET is the union of the letters and the diacritics, and the
        analyzer builds its Arabic-token regex from it, so a token carrying
        one of these signs now takes the Arabic path instead of the foreign
        fallback. That is the intended behaviour, and this pins it rather
        than leaving it as a side effect.
        """

        from camel_tools.morphology.analyzer import _is_ar

        assert AR_DIAC_CHARSET <= AR_CHARSET
        assert AR_LETTERS_CHARSET <= AR_CHARSET
        for cp in range(0x08E3, 0x08F3):
            assert _is_ar(chr(cp)) is True, hex(cp)

        # The range stops at U+08F2: U+08F3 is a Quranic annotation mark and
        # is not in the charset.
        assert _is_ar(u'\u08f3') is False

    def test_dediac_bw_is_unaffected(self):
        """Test that the Buckwalter dediacritizer still behaves as before.
        """

        assert dediac_bw(u'Al') == u'Al'
        assert dediac_bw(u'Al~') == u'Al'
