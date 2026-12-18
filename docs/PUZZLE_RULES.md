# Cryptogram Puzzle Rules

## Creating a puzzle

A puzzle creator enters a title, a plaintext message, and a complete symbol-to-letter mapping. The application uses the mapping to replace each letter with its symbol. Spaces and basic punctuation remain visible.

The stored solution and mapping are private application data. The normal solver view shows only the title, encoded text, and symbol frequencies.

## Solving a puzzle

A solver studies the encoded text and symbol frequencies. Repeated symbols, short words, and common letter patterns can provide hypotheses. A solver should test a hypothesis against the full message instead of assuming that the most frequent symbol always means a particular letter.

## Frequency clues

Frequency counts show how often each symbol appears. They are calculated from the encoded message and exclude spaces. A frequency clue can suggest a likely pattern, but it does not reveal the full mapping or answer.
