camel_tools.morphology.analyzer
================================

.. automodule:: camel_tools.morphology.analyzer

Globals
-------
.. autodata:: camel_tools.morphology.analyzer.DEFAULT_NORMALIZE_MAP
   :annotation:

Classes
-------

.. autoclass:: camel_tools.morphology.analyzer.AnalyzedWord
   :members:

.. autoclass:: camel_tools.morphology.analyzer.Analyzer
   :members:

Backoff modes
-------------

When a word has no entry in the morphology database, the analyzer can fall
back on analyses built from the database's unknown stem (``NOAN``) entries,
with the word's own stem substituted into them. A backoff mode is written as
``<CONDITION>_<ACTION>``: the condition decides when backoff analyses are
produced, and the action decides which backoff stems are used.

- ``NONE``: no backoff. This is the default.
- ``NOAN_ALL``: back off only when the word has no analysis, using every
  backoff stem category in the database.
- ``NOAN_PROP``: back off only when the word has no analysis, using proper
  noun stems only (``NOUN_PROP``).
- ``ADD_ALL``: always add backoff analyses to the regular ones, using every
  backoff stem category in the database.
- ``ADD_PROP``: always add backoff analyses to the regular ones, using proper
  noun stems only (``NOUN_PROP``).

Backoff analyses set ``source`` and ``pattern`` to ``'backoff'``, so they can
be told apart from analyses that come from the database.

Examples
--------

.. code-block:: python

   from camel_tools.morphology.database import MorphologyDB
   from camel_tools.morphology.analyzer import Analyzer

   db = MorphologyDB.builtin_db()

   # Create analyzer with no backoff
   analyzer = Analyzer(db)


   # Create analyzer with NOAN_PROP backoff
   analyzer = Analyzer(db, 'NOAN_PROP')

   # or
   analyzer = Analyzer(db, backoff='NOAN_PROP')


   # To analyze a word, we can use the analyze() method
   analyses = analyzer.analyze('شارع')
