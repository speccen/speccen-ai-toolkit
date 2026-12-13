# Vendored Apache Ossie schema

`ossie-schema.json` is a byte-for-byte copy of `core-spec/ossie-schema.json` from
[apache/ossie](https://github.com/apache/ossie) at commit `fe77cfa`, the core specification
version `0.3.0.dev0` that `skills/arch/arch-ontology-data-store/scripts/ossie_export.py` writes.

Licence: Apache License 2.0 (Apache Software Foundation).

The tests in `tests/arch-ontology/test_ossie_export.py` check the export against it with the
standard library only. Do not edit it: replace it, and update `OSSIE_VERSION` and the commit
above together, when the export moves to another Ossie version.
