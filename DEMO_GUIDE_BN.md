# SignalMine X — Demo Guide (বাংলা)

## ডেটাসেট সম্পর্কে

- মোট ২৪টি সম্পূর্ণ কাল্পনিক রেকর্ড।
- উৎসের ধরন: Interview, Survey, synthetic community-style post এবং synthetic support ticket।
- কোনো বাস্তব Reddit/G2/customer data, ব্যক্তিগত তথ্য বা বাস্তব ব্যক্তির বক্তব্য নেই।
- প্রধান পণ্য-পরিস্থিতি: বিশ্ববিদ্যালয় শিক্ষার্থীদের জন্য course-note-grounded AI practice platform।

## কোন ফাইল কী কাজে লাগবে

- `signalmine_demo_dataset.csv`: CSV importer থাকলে এটি upload করুন।
- `signalmine_demo_dataset.jsonl`: JSONL importer থাকলে এটি upload করুন।
- `signalmine_demo_transcripts.txt`: TXT transcript importer থাকলে এটি upload করুন বা text input-এ paste করুন।
- `evaluation_gold_labels.csv`: offline evaluation-এর জন্য। এটি Agent-কে input হিসেবে দেবেন না।
- `interview_methodology_gold.csv`: bias-audit evaluation-এর জন্য। এটিও Agent-কে input হিসেবে দেবেন না।

## Demo চালানোর ধাপ

1. SignalMine X চালু করে নতুন Research Run তৈরি করুন।
2. Synthetic Dataset হিসেবে `signalmine_demo_dataset.csv` বা অ্যাপের সমর্থিত বিকল্প ফাইলটি দিন।
3. Project/Research Question দিন: **"Which customer problem should an early-stage team validate first for a course-grounded AI practice product, and what evidence would disconfirm the opportunity?"**
4. Analysis mode-এ extraction, evidence grounding, theme clustering, contradiction search এবং interview-bias audit চালু করুন।
5. Human Calibration Gate-এ গিয়ে প্রতিটি high-impact finding পর্যালোচনা করুন।
6. Agent-এর recommendation গ্রহণ, সংশোধন বা প্রত্যাখ্যান করুন।
7. Final Report এবং source-level evidence export করুন।

## গুরুত্বপূর্ণ সতর্কতা

এই pack-এ দেওয়া Expected Findings হলো demo hypothesis, ground truth market conclusion নয়। Synthetic data থেকে কোনো বাস্তব বাজারের আকার, prevalence বা willingness-to-pay rate দাবি করা যাবে না।

যদি বর্তমান app CSV/JSONL/TXT ingest করতে না পারে, `ANTIGRAVITY_CSV_JSONL_IMPORTER_PROMPT.txt` ব্যবহার করে importer যোগ করুন। Importer অবশ্যই source ID, exact quote, metadata এবং validation error সংরক্ষণ করবে।
