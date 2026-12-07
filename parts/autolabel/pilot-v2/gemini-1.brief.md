# Grade the narrative flow of 12 projects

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
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/02a35a5b-1d8b-43ee-9982-6ceef44145e5.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/0660a79f-6254-41d5-84d8-5ab4eb9e17d1.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/0ceabd7e-f1f0-450d-88d7-9de669cd2f04.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/23834f87-a4d1-4585-b76e-53e9ae6912ed.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/2679f81c-5571-453a-8c13-e708ce6b1799.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/292ae7a1-55bb-4ab4-911c-ab1f55b31b90.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/31843a09-0c8f-4859-ae85-7163087378ef.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/354625dc-f56c-4fd5-a225-b577c8b19422.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/471a4e8b-17f3-4917-a64a-731588fd6561.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/500af6ec-a904-4057-9002-1b1351d973de.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/51f3ac74-2bfc-4668-bf6f-c80b0afaa150.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/texts/5af15a1f-39bc-4e78-a881-bd5576183eeb.txt
4. Write /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v2/gemini-1.jsonl with one JSON object per line, one per project, in the order above:
   {"id": "<file name without .txt>", "grade": "A|B|C|D", "confidence": "high|medium|low", "reason": "<at most 2 sentences naming what in the text decided it>"}
   Append each line right after grading that project.
5. Then run: hc send t2q "gemini-1 done"
