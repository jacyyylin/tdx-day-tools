# Contributing to TDX Day Tools

The priority is reliable, reproducible ingestion. Improvements to documentation, file-format compatibility, and tests are welcome.

## Report a problem

Open an issue with the Python version, the relevant filename pattern, expected behavior, and observed error. Prefer a minimal **synthetic** binary fixture created from a documented record layout. Do not attach private or licensed market-data files, account details, access tokens, or trading strategy information.

For format questions, state what is evidenced by the sample and what is merely hypothesized. Preserve raw values when their units are unclear.

## Propose a change

1. Explain the bug or interoperability problem.
2. Add or update synthetic tests.
3. Run `python3 -m unittest discover -s tests -v`.
4. Open a pull request with the behavior change, affected format, and tests.

Keep the core parser dependency-free and offline. Avoid adding network access or embedding dataset-specific assumptions in the decoder. Larger changes should be discussed first.

By contributing, you agree that your contributions are provided under the repository's [MIT License](LICENSE).
