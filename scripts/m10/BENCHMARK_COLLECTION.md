# M10 benchmark collection setup

**Draft v0.2 for optional future writer collection.** The [comparison protocol](INFORMAL_COMPARISON_PROTOCOL.md) describes the experiment. The [Bangla prompts](BENCHMARK_WRITING_PROMPTS.md) supply the exact participant copy and stable prompt IDs. A draft form with dummy responses can be checked before recruitment.

## Consent and setup

If recruiting writers, the project owner should first check the intended venue’s human-participant requirements and document the collection tool, storage, access, retention and withdrawal dates, eligibility, and permitted uses. The public-data comparison can proceed independently of this form. The following participant notice is draft copy. Fill in each bracketed item using the approved details.

> এই কাজে অংশ নেওয়া সম্পূর্ণ ঐচ্ছিক। আপনার লেখা বাংলা মেসেজগুলো বর্ণমালা কিবোর্ডের শব্দ-পরামর্শ পরীক্ষায় ব্যবহার করা হবে। গবেষণার প্রতিবেদনে আমরা সম্মিলিত ফলাফল তুলে ধরব। আপনার লেখা মেসেজ প্রকাশের জন্য আলাদা অনুমতি নেওয়া হবে। [কারা উত্তর দেখতে পারবেন] উত্তরগুলো দেখতে পারবেন এবং [সংরক্ষণের সময়সীমা] পর্যন্ত সেগুলো সংরক্ষণ করা হবে। জমা দেওয়ার আগে যেকোনো সময় থামতে পারেন। জমা দেওয়ার পর [শেষ তারিখ] পর্যন্ত [যোগাযোগের মাধ্যম]-এ আপনার দেওয়া writer code জানিয়ে উত্তর সরানোর অনুরোধ করতে পারেন।

Use two forms with identical introduction and consent copy. Use an assigned writer code such as `W001`. Keep any contact list apart from the response export. In Google Forms, turn off email collection and **View results summary**. Leave **Limit to 1 response** off if the plan is to avoid requiring a Google sign-in, and check duplicate submissions using writer codes. Keep form-editor and response-sheet access limited to the approved team. [Google Forms settings help](https://support.google.com/docs/answer/2839588)

| Form | First writing section | Second writing section |
|---|---|---|
| A | Prompts A01–A10 with everyday Bangla instructions | Prompts B01–B10 with mixed Bangla–English instructions |
| B | Prompts A01–A10 with mixed Bangla–English instructions | Prompts B01–B10 with everyday Bangla instructions |

Alternate assignment using consecutive writer codes. Odd-numbered codes get Form A and even-numbered codes get Form B. Each person receives one form. The rotation lets each situation appear in both language conditions across writers and varies which language condition comes first.

| Order | Form field | Type and handling |
|---|---|---|
| 1 | `আমি সম্মতি দিচ্ছি` | Required choice with affirmative and decline options. Route decline to an end section with no writing questions. Honor approved eligibility in the consent section. |
| 2 | `Writer code` | Required short answer. Use the assigned code only. |
| 3 | `A01` through `A10` | Optional paragraph answers. Put the corresponding Bangla situation in each field description. |
| 4 | `B01` through `B10` | Optional paragraph answers. Put the corresponding Bangla situation in each field description. |

Use the approved form visibility before inviting participants. Preview each form. Submit one dummy affirmative response for each form and one decline. Check the condition labels, consent routing, optional questions, and what identifying information the export includes. Mark dummy records as test data and keep them out of the research dataset.

## Private export format

Convert the form export from one row per writer to one row per submitted message. Keep the raw form export under the agreed access rules. The scoring dataset needs these columns in UTF-8 CSV.

```csv
writer_id,form_version,prompt_id,section_order,requested_mode,observed_mode,message_text
```

| Field | Expected values |
|---|---|
| `writer_id` | Pseudonymous assigned code |
| `form_version` | `A` or `B` |
| `prompt_id` | `A01`–`A10` or `B01`–`B10` |
| `section_order` | `1` for prompt set A or `2` for prompt set B |
| `requested_mode` | `everyday` or `mixed`, derived from the form and section |
| `observed_mode` | `everyday`, `mixed_english`, `latin_non_english_or_ambiguous`, or initially blank pending review |
| `message_text` | Exact text as submitted, with ordinary CSV quoting for punctuation and line breaks |

Keep requested mode and observed mode distinct. Review ambiguous Latin words, names, and Romanized Bangla before including them in the mixed-English analysis. Record missed questions, duplicate codes, eligibility exclusions, and privacy-related removals by count. Resolve duplicate submissions per writer and prompt before freezing the dataset and document the rule used. Keep original wording for accepted rows. If a message contains identifying details, omit it from the scoring copy and record the exclusion category without the details.

Record the final writer count, message counts by mode, prompt coverage, exclusions, and SHA-256 in the research log. Keep participant text and identity records outside public Git. Confirm that any future hosted execution with those texts is covered by the agreed consent and access plan. Public experiment outputs can use aggregate counts and suitably scoped metrics.
