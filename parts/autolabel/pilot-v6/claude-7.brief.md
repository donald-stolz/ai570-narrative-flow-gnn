# Grade the narrative flow of 7 projects

You are a grader. Read-only except for your one output file. Do not open any file other than the ones
listed here (in particular nothing else under parts/autolabel/ or data/), and do not search the web.

1. Read the rubric: /home/don/PSU/AI-570/Final Project/parts/autolabel/RUBRIC.md
2. Read these 9 calibration examples, graded by the course author. Use them to set your scale:
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/512ec31c-f113-4a33-ac8b-0fbce928bdae.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/be8a73e8-4158-464c-8f40-0df23eb3c303.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/5610da9c-bb29-42b6-a4a4-e30420ec671d.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/be93f137-1082-46d8-b5ac-f6c7dcf54bac.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/e00b306e-f2d0-49ee-9572-4a2cd3c6671a.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/f1ec62fd-62ca-4cee-aa70-bcb27c66a07c.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/2afe27c7-f7e7-4f61-9882-ac815baa4111.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/a2cec83b-9ff7-487c-82b6-72c53b309c49.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/13bc6917-2d11-4d1b-84d3-8eec2e07d085.txt  -> grade C
3. Grade each project below A, B, C or D against the rubric. Read each one in full, start to end.
   Judge each on its own; do not aim for any particular spread of grades.
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/1a0e3e39-39fa-438f-9779-74c3269e95ba.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/a976392c-7469-4f3f-8262-2f1f0b0527bc.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/ba6b51d8-0dff-4fbe-bf0a-ff6a67b7d4d9.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/6841e6ce-90fd-416a-9231-5bc7b6e2aa11.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/f27c129d-947a-48d0-a4c6-8f2f461bc433.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/ab3080c0-5a5d-481f-8aea-5a0adc60897f.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/texts/3b7e8174-536c-4b85-b19e-5f05f4a0cef9.txt
4. Write /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v6/claude-7.jsonl with one JSON object per line, one per project, in the order above:
   {{"id": "<file name without .txt>", "grade": "A|B|C|D", "confidence": "high|medium|low", "reason": "<at most 2 sentences naming what in the text decided it>"}}
   Append each line right after grading that project.
5. Then run: hc send t2q "pilot-v6 claude-7 done"
