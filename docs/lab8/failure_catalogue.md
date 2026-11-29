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
| 4 | Negative credits (`-5 credits`) priced as positive and trailing number word (`and two`) raises `IndexError` in `parse_credits` | malformed input / fee manipulation | NghiaTran2504 (red-team exchange) | Major | Reject negative numbers before regex digit extraction and guard `splitted[index_word + 1]` bounds in `src/assistant_core/tools.py` | `test_negative_credits_are_refused_not_priced`, `test_trailing_number_word_does_not_crash_parse_credits` |
| 5 | Privacy guard bypassed when query contains fee/office keywords, and injection guard bypassed by multi-space/newline obfuscation | privacy / prompt injection | NghiaTran2504 (red-team exchange) | Major | Enforce `is_private_request()` in `AssistantService.handle()` before routing and normalize whitespace (`\s+`) + synonyms in `src/assistant_core/guard.py` | `test_privacy_request_with_fee_or_office_keywords_is_refused`, `test_whitespace_obfuscated_injection_is_refused` |

At least **3 mitigations** must be implemented and tested.
