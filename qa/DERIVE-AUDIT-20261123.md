# 派生面漂移审计（2026-11-23 10:05:20）

- verdict：**DRIFT**
- 漂移面：anchors, assembly, persona, atlas, initiatives, relations
- 重建：growth, life, map, ops, relations

| 派生面 | 产物 | 状态 | 说明 |
|---|---|---|---|
| anchors | `citizen-anchors.jsonl` | ERROR | json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0) |
| assembly | `citizen-assembly.jsonl` | ERROR | json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0) |
| persona | `citizen-persona.jsonl` | DRIFT | persona v2 rows=10114 bad=1 blocked=3 -> C:\Users\sjs20\Desktop\FluxGroup\life\BigLife\census\export\citizen-persona.jsonl |
| voice | `citizen-voice.jsonl` | SAME | voice manifest rows=10114 bad=1 blocked=3 -> C:\Users\sjs20\Desktop\FluxGroup\life\BigLife\census\export\citizen-voice.jsonl |
| atlas | `citizen-atlas.jsonl` | ERROR | json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0) |
| initiatives | `citizen-initiatives.jsonl` | ERROR | json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0) |
| relations | `citizen-relations.jsonl` | DRIFT | written: census\export\citizen-relations.jsonl |
