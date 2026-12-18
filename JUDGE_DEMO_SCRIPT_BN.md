# ৩ মিনিটের Judge Demo Script — SignalMine X

## 0:00–0:25 — Problem

"Startup team customer feedback পড়ে, কিন্তু positive quote বেশি চোখে পড়লে ভুল feature তৈরি করতে পারে। SignalMine X শুধু sentiment summary দেয় না; এটি quote-level evidence trace করে, contradictory signals খোঁজে এবং researcher-এর প্রশ্নের bias-ও পরীক্ষা করে।"

## 0:25–0:50 — Input

`signalmine_demo_dataset.csv` load করুন। বলে দিন: "এখানে ২৪টি synthetic record আছে—interview, survey, community-style post এবং support ticket। এগুলো demonstration data, real customer data নয়।"

## 0:50–1:25 — Evidence Extraction

Theme cluster ও evidence graph দেখান। SMX-022-এর repeat-use signal এবং SMX-021-এর trial cancellation খুলে exact quote ও source ID দেখান। বোঝান যে একই product category-তে positive ও negative দুই ধরনের evidence আছে।

## 1:25–1:55 — Anti-bias + Contradiction

SMX-003 দেখান। এর interviewer question ছিল solution-leading। "Sounds useful"-কে high-confidence demand হিসেবে না ধরে weak signal করার কারণ দেখান। তারপর adaptive quiz preference বনাম generic quiz cancellation-এর tension দেখান।

## 1:55–2:35 — Human Judgment Gate

Agent-এর তিনটি finding সামনে আনুন। Founder হিসেবে একটি finding Accept, একটি Revise এবং একটি Reject/Defer করুন। প্রতিটি সিদ্ধান্তের rationale দিন। Graph pause/resume বাস্তব হলে pause state এবং resume-এর পর final synthesis দেখান।

## 2:35–3:00 — Outcome + Frugality

Final report, citations, unresolved evidence gaps এবং runtime/token/model-tier telemetry দেখান। শেষ করুন: "SignalMine X founder-এর হয়ে সিদ্ধান্ত নেয় না; founder-কে better evidence দিয়ে সিদ্ধান্ত নিতে সাহায্য করে।"

## রেকর্ডিংয়ের সময়

- কোনো metric মাপা না হলে তা measured হিসেবে বলবেন না।
- Runtime-এ paid API/credit ব্যবহার করবেন না যদি challenge rules তা নিষিদ্ধ করে।
- Synthetic data স্পষ্টভাবে disclose করবেন।
- Human checkpoint বাস্তবে কাজ না করলে UI mock-কে functional interrupt বলে দেখাবেন না।
