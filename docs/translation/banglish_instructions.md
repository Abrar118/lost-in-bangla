# Banglish (Romanized Bangla) instructions — math main set

Same method as the Actions Banglish (2026-12-06): made from the **final, reviewed Bangla**, not from the English.

Each input item has `id`, `en` (English, for meaning only) and `bn` (the final Bangla). Write `bl`: the Bangla text written in Latin letters the way Bangladeshi people type Bangla in chat.

Rules
1. Follow the Bangla. Same meaning, same order, same register (tumi/apni, informal/formal) as the Bangla. Do not add, drop or explain anything. Use the English only to understand the meaning.
2. Phonetic spelling as commonly typed in Bangladesh, no diacritics: ami, tumi, apni, korun, koro, ebong, protidin, hishab, taka, dim, shokal. Use sh for শ/ষ, ch for চ, chh for ছ, j for জ/য, o for অ where it is said "o", a for আ, i for ই/ঈ, u for উ/ঊ, oi for ঐ, ou for ঔ, ng for ং. Be consistent within a problem (one spelling per word).
3. Words that are English words in the Bangla (or written in English inside the Bangla) stay normal English spelling: dollar, minute, meter, Spotify, muffin, $, %. Names of people and places: use the usual English spelling of the name (Janet, not Jenet).
4. Numbers: every digit as an ASCII digit, exactly the same numbers as the Bangla (convert Bangla digits ০-৯ to 0-9; never write a number as a word if the Bangla wrote it as digits, and never turn a number word into digits). Keep $, %, decimal points and thousands separators as in the Bangla.
5. Keep placeholders such as [[QUESTION]] and line breaks (\n) exactly. Keep labels: "প্রশ্ন:" -> "Proshno:", "উত্তর:" -> "Uttor:".
6. No Bangla letters at all in the output.

Examples (from the Actions Banglish):
- "চারটি আলাদা DNA সিকোয়েন্স তৈরি করুন" -> "Charti alada DNA sequence toiri korun"
- "2015 সালের ডেটা কি দিতে পারবেন?" -> "2015 saler data ki dite parben?"
- "প্রতিটি সংখ্যার সেটের গড় হিসাব করুন" -> "Protiti shonkhar setter gor hisab korun"

Output: a JSON list `[{"id": ..., "bl": ...}]`, one entry per input item, same ids, same order.
