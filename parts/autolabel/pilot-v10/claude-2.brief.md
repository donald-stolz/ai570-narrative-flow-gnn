# Grade the narrative flow of 18 projects

You are a grader. Read-only except for your one output file. Do not open any file other than the ones
listed here (in particular nothing else under parts/autolabel/ or data/), and do not search the web.

1. Read the rubric: /home/don/PSU/AI-570/Final Project/parts/autolabel/RUBRIC-v2.md
2. Read these 9 calibration examples, graded by the course author. Use them to set your scale:
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/512ec31c-f113-4a33-ac8b-0fbce928bdae.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/be8a73e8-4158-464c-8f40-0df23eb3c303.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/5610da9c-bb29-42b6-a4a4-e30420ec671d.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/be93f137-1082-46d8-b5ac-f6c7dcf54bac.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/e00b306e-f2d0-49ee-9572-4a2cd3c6671a.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/f1ec62fd-62ca-4cee-aa70-bcb27c66a07c.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/2afe27c7-f7e7-4f61-9882-ac815baa4111.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/a2cec83b-9ff7-487c-82b6-72c53b309c49.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/13bc6917-2d11-4d1b-84d3-8eec2e07d085.txt  -> grade C
3. Grade each project below A, B, C or D against the rubric. Read each one in full, start to end.
   Judge each on its own; do not aim for any particular spread of grades.
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/292ae7a1-55bb-4ab4-911c-ab1f55b31b90.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/8f4a304d-7fdb-433a-83ca-da2e349c1478.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/bbf42282-43a2-4bf9-a10c-44d9fc6c48ad.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/99102f24-d8e5-4201-add1-8b6e97e75030.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/a976392c-7469-4f3f-8262-2f1f0b0527bc.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/fbd360ae-3944-42e5-8cc2-2a8a8d6a55b8.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/ce0e34e1-0fd5-4781-a855-52bc5aec75e6.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/0ceabd7e-f1f0-450d-88d7-9de669cd2f04.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/2679f81c-5571-453a-8c13-e708ce6b1799.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/7875daf4-9861-471c-8809-470672fc72ad.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/9dc8053e-07e2-4a55-ac13-b90e9520d20b.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/f27c129d-947a-48d0-a4c6-8f2f461bc433.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/4449cd97-20f2-4765-9bc1-cc513039b388.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/31843a09-0c8f-4859-ae85-7163087378ef.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/818c296d-01ef-4dd3-a3de-620728dcde32.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/818f95fc-2a57-4dc7-be6c-273a211f1a3b.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/0660a79f-6254-41d5-84d8-5ab4eb9e17d1.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/54ddf5a3-7692-48c6-9ba6-b80aebc95ded.txt
4. Write /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/claude-2.jsonl with one JSON object per line, one per project, in the order above:
   {{"id": "<file name without .txt>", "grade": "A|B|C|D", "confidence": "high|medium|low", "reason": "<at most 2 sentences naming what in the text decided it>"}}
   Append each line right after grading that project.
5. Then run: hc send t6n "pilot-v10 claude-2 done"
