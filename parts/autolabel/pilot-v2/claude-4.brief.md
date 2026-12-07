# Grade the narrative flow of 5 projects

You are a grader. Read-only except for your one output file. Do not open any file other than the ones
listed here (in particular nothing else under pilot/ or data/), and do not search the web.

1. Read the rubric: /home/don/PSU/AI-570/Final Project/parts/autolabel/RUBRIC.md
2. Read these 6 calibration examples, graded by the course author. Use them to set your scale:
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/512ec31c-f113-4a33-ac8b-0fbce928bdae.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/be8a73e8-4158-464c-8f40-0df23eb3c303.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/5610da9c-bb29-42b6-a4a4-e30420ec671d.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/be93f137-1082-46d8-b5ac-f6c7dcf54bac.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/f1ec62fd-62ca-4cee-aa70-bcb27c66a07c.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/13bc6917-2d11-4d1b-84d3-8eec2e07d085.txt  -> grade C
3. Grade each project below A, B, C or D against the rubric. Read each one in full, start to end.
   Judge each on its own; do not aim for any particular spread of grades.
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/bbf42282-43a2-4bf9-a10c-44d9fc6c48ad.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/cbaf6dfa-47e0-4c46-9e9f-2bd53103eaee.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/e933f851-f343-4108-adbb-e62482dede58.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/f27c129d-947a-48d0-a4c6-8f2f461bc433.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/fbd360ae-3944-42e5-8cc2-2a8a8d6a55b8.txt
4. Write /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/claude-4.jsonl with one JSON object per line, one per project, in the order above:
   {"id": "<file name without .txt>", "grade": "A|B|C|D", "confidence": "high|medium|low", "reason": "<at most 2 sentences naming what in the text decided it>"}
   Append each line right after grading that project.
5. Then run: hc send t2q "claude-4 done"
