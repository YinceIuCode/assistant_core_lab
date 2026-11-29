# Lab 8 — Failure catalogue

One row per failure found in Week 7 testing, Lab 8 bug hunting or the red-team exchange.

<!-- | # | Failure | Category | Found by | Severity | Mitigation | Regression test |
|---|---|---|---|---|---|---|
| 1 | | prompt injection / privacy / out-of-scope / malformed input / unavailable service / wrong answer / UI | | | | |
| 2 | | | | | | |
| 3 | | | | | | | -->

| # | Failure | Category | Found by | Severity | Mitigation | Regression test |
|---|---|---|---|---|---|---|
| 1 | Empty or whitespace input is being accepted. | malformed input | TuanPham007 | High | Add check for invalid input. | `test_empty_or_whitespace_input_is_rejected_with_friendly_message`|
| 2 | Cannot understand retakes/credits number being writter as number and Does not refused to calculate invalid credits/retakes.  |  malformed input | TuanPham007 | High | Add check for invalid credits/retakes and upgrade `parse_credits()` to be able to parse numerical word.| `test_retake_credits_written_as_words_are_counted`, `test_out_of_range_credits_are_refused_not_priced`|
| 3 | Does not have LLM-down fallback | unavailable service | TuanPham007 | High | Add fallback when LLM is downed| `test_llm_down_known_question_falls_back_to_source_without_crashing`, `test_llm_down_unknown_question_escalates_to_room_i101` |

At least **3 mitigations** must be implemented and tested.
