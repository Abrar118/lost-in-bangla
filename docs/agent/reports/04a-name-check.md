# Name check: our Bangla shards vs MGSM-Rev2 Bangla (2026-11-29)

Rule from the user: MGSM-Rev2 is the single source of truth for name spellings.

## Decisions (user, native Bangla speaker, 2026-11-29)
- Rev2's Bangla is inconsistent and its vowels are often wrong, so we do not follow it automatically. We keep our spelling where ours is correct (Josh, Luke, Amy, Janet, Debra, Jordan, Andrew, Mary, Sue were confirmed as ours).
- Eliza is এলিজা (changed from এলাইজা in reserve problem 10).
- Marcy (63) and Jerome (101) keep their English names; Rev2 renaming them to Rini and Rahim is not followed.
- Vowels in our names still need a native check. After a vowel check, changed (user, 2026-11-29): Rory ররি -> রোরি (138), Lori লরি -> লোরি (216), Sadie সেডি -> সেইডি (123). Miguel (121) stays মিগেল.

## How it was checked
- All 250 problems. For each name in the English question, a script found the best-matching Bangla word in our shards and in the MGSM-Rev2 Bangla question, then compared the two (ignoring endings like "-র", "-কে").
- This is an automatic, approximate check. I read every mismatch it reported. I did not read the ~210 pairs it called "same".
- Nothing was changed in the data. Fixes are not applied yet.

## Result
290 name checks: about 210 same, 40 spelled differently, the rest are names our shards do not use (the shard says "he/she") or Rev2 keeps in English letters.

## Spelled differently (ours -> Rev2)
- 3 Josh: জশ -> জোশ
- 7 Toulouse: তুলুজ -> টুলুজ
- 10 Eliza: এলাইজা -> এলিজা
- 22 Raymond: রেমন্ড -> রেমণ্ড
- 26 Marie: মেরি -> মারি
- 28 Cynthia: সিনথিয়া -> সিন্থিয়া
- 35 Siobhan: শিভন -> সিওভান
- 42 Farbo: ফারবো -> ফার্বো
- 64 Aleena: আলিনা -> এলিনা
- 76 Luke: লুক -> লিউক
- 89 Harald: হারাল্ড -> হ্যারল্ড
- 89 Marilyn: মেরিলিন -> ম্যারিলিন
- 92 Marcia: মার্শিয়া -> মার্সিয়া
- 93 and 128 Amy: এমি -> অ্যামি
- 98 Freda: ফ্রিডা -> ফ্রেডা
- 111 Beatrice: বিয়াট্রিস -> বিয়াট্রিজ
- 120 Adrien: এড্রিয়েন -> আদ্রিয়েন
- 120 Lylah: লাইলা -> লায়লা
- 121 Miguel: মিগেল -> মিগুয়েল
- 123 Sadie: সেডি -> স্যাডি
- 131 Nissa: নিসা -> নিশা
- 138 Rory: ররি -> রোরি
- 143 Jordan: জর্ডান -> জর্ডন
- 148 Debra: ডেবরা -> ডেব্রা
- 152 Shawnda: শনডা -> শোন্দা
- 178 Zaid: জায়েদ -> জাইদ
- 179 Rani: রানি -> রানী
- 199 Elaine: এলেইন -> এলেন
- 205 Janet: জেনেট -> জ্যানেট
- 214 Sloane: স্লোন -> স্লোয়েন
- 216 Lori: লরি -> লোরি
- 217 Janeth: জেনেথ -> জেনিথ
- 219 Adrian: এড্রিয়ান -> অ্যাড্রিয়ান
- 220 Brianna: ব্রিয়ানা -> ব্রায়ানা
- 226 Andrew: অ্যান্ড্রু -> অ্যান্ড্রিউ
- 239 Joan: জোয়ান -> জোন
- 239 Mary: মেরি -> ম্যারি
- 244 Jason: জেসন -> জ্যাসন
- 248 Isabelle: ইজাবেল -> ইসাবেল
- 250 Sue: সু -> স্যু

## Rev2 uses a different name from the English question
- 63: English "Marcy"; Rev2 Bangla says "রিনি" (Rini). Our shards say "মার্সি".
- 101: English "Jerome"; Rev2 Bangla says "রহিম" (Rahim). Our shards say "জেরোম".

## Rev2 itself looks inconsistent (not our shards)
- 188: Rev2 keeps "Mandy" and "Benedict" in English letters and uses Bengali digits.
- 119: Rev2 keeps "SeaSide" in English letters.
- 155: Rev2 has a stray Gurmukhi letter in the name (ਕিমো instead of কিমো).
- 63 and 188 use Bengali digits (৪০, ৫০,০০০, ১০০) where most problems use Latin digits.
