# Grade the narrative flow of 9 projects

You are a grader. Read-only except for your one output file. Do not open any file other than the ones
listed here (in particular nothing else under pilot-v3/, pilot/, pilot-v2/ or data/), and do not search the web.

1. Read the rubric: /home/don/PSU/AI-570/Final Project/parts/autolabel/RUBRIC.md
2. Read these 6 calibration examples, graded by the course author. Use them to set your scale:
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/512ec31c-f113-4a33-ac8b-0fbce928bdae.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/be8a73e8-4158-464c-8f40-0df23eb3c303.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/5610da9c-bb29-42b6-a4a4-e30420ec671d.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/be93f137-1082-46d8-b5ac-f6c7dcf54bac.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/f1ec62fd-62ca-4cee-aa70-bcb27c66a07c.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/13bc6917-2d11-4d1b-84d3-8eec2e07d085.txt  -> grade C
3. Grade each project below A, B, C or D against the rubric. Read each one in full, start to end.
   Judge each on its own; do not aim for any particular spread of grades.
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/9dc8053e-07e2-4a55-ac13-b90e9520d20b.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/ed250505-b302-485b-8a91-1c5033028bbb.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/d75664cc-224e-4f51-b7e5-17f46f30261a.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/1af43cb8-9ab7-469a-9fbd-cd4700c2ec20.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/2afe27c7-f7e7-4f61-9882-ac815baa4111.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/2809a136-d624-46c6-b147-51938941751a.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/3b7e8174-536c-4b85-b19e-5f05f4a0cef9.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/4449cd97-20f2-4765-9bc1-cc513039b388.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/texts/b43499ad-db8d-4590-954e-38be555c6f48.txt
4. Write /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v3/gemini-2.jsonl with one JSON object per line, one per project, in the order above:
   {"id": "<file name without .txt>", "grade": "A|B|C|D", "confidence": "high|medium|low", "reason": "<at most 2 sentences naming what in the text decided it>"}
   Append each line right after grading that project.
5. Then run: hc send t2q "v3 gemini-2 done"
