# Symbol-to-Letter Mappings

## Mapping format

A mapping is a JSON object that connects one symbol to one ASCII letter. Each symbol key must contain exactly one non-space character. Each value must contain exactly one letter.

The mapping must be complete for every letter used in the puzzle message. A mapping with duplicate letter values is rejected because it would make decoding ambiguous.

## Sample mapping

This public classroom example uses symbols for a few letters:

```json
{
  "△": "M",
  "○": "E",
  "□": "T",
  "◇": "A",
  "☆": "N",
  "☼": "O"
}
```

## Validation rules

The application rejects an empty mapping, a multi-character symbol key, a space key, a multi-character value, a non-letter value, and duplicate letter values. Users should use synthetic puzzle text only.
