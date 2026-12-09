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
Tests for camel_tools.disambig.bert
"""

import pytest
import torch
from transformers import BertConfig, BertForTokenClassification

from camel_tools.disambig.bert.unfactored import _BERTFeatureTagger


VOCAB = ['[PAD]', '[UNK]', '[CLS]', '[SEP]', '[MASK]', 'a', 'b', 'c', 'd']
SENTENCES = [['a'],
             ['a', 'b', 'c'],
             ['a', 'b', 'c', 'd', 'a', 'b'],
             ['a', 'b', 'c', 'd', 'a', 'b', 'c', 'd', 'a', 'b', 'c', 'd']]


@pytest.fixture(scope='module')
def tagger(tmp_path_factory):
    """A feature tagger over a small randomly initialized model, so that no
    pretrained model is needed.
    """

    model_path = tmp_path_factory.mktemp('bert_feature_tagger')
    with open(model_path / 'vocab.txt', 'w', encoding='utf-8') as vocab_fp:
        vocab_fp.write('\n'.join(VOCAB) + '\n')

    torch.manual_seed(0)
    config = BertConfig(vocab_size=len(VOCAB),
                        hidden_size=16,
                        num_hidden_layers=1,
                        num_attention_heads=2,
                        intermediate_size=16,
                        max_position_embeddings=32,
                        num_labels=3)
    BertForTokenClassification(config).save_pretrained(model_path)

    return _BERTFeatureTagger(str(model_path), use_gpu=False)


class TestBERTFeatureTaggerPredict(object):
    """Test class for testing the predict method of the BERT feature tagger.
    """

    def test_predict_single_batch(self, tagger):
        """Test that sentences in one batch get one label per word.
        """

        predictions = tagger.predict(SENTENCES, batch_size=len(SENTENCES))

        assert ([len(p) for p in predictions] ==
                [len(s) for s in SENTENCES])

    def test_predict_multiple_batches(self, tagger):
        """Test that sentences of different lengths spread over more than
        one batch get the same labels as in a single batch.
        """

        expected = tagger.predict(SENTENCES, batch_size=len(SENTENCES))

        assert tagger.predict(SENTENCES, batch_size=1) == expected
        assert tagger.predict(SENTENCES, batch_size=3) == expected

    def test_predict_long_sentence_over_batches(self, tagger):
        """Test that a sentence longer than max_seq_length, whose segments
        are in different batches, gets one label per word and that the
        sentences after it are not affected.
        """

        sentences = [SENTENCES[3], SENTENCES[1]]
        expected = tagger.predict(sentences, batch_size=8, max_seq_length=6)

        assert [len(p) for p in expected] == [len(s) for s in sentences]
        assert tagger.predict(sentences,
                              batch_size=1,
                              max_seq_length=6) == expected
        assert tagger.predict(sentences,
                              batch_size=2,
                              max_seq_length=6) == expected
