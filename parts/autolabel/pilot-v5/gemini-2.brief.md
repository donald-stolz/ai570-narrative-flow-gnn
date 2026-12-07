# Grade the narrative flow of 10 projects

You are a grader. Read-only except for your one output file. Do not open any file other than the ones
listed here (in particular nothing else under parts/autolabel/ or data/), and do not search the web.

1. Read the rubric: /home/don/PSU/AI-570/Final Project/parts/autolabel/RUBRIC.md
2. Read these 9 calibration examples, graded by the course author. Use them to set your scale:
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/512ec31c-f113-4a33-ac8b-0fbce928bdae.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/be8a73e8-4158-464c-8f40-0df23eb3c303.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/5610da9c-bb29-42b6-a4a4-e30420ec671d.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/be93f137-1082-46d8-b5ac-f6c7dcf54bac.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/e00b306e-f2d0-49ee-9572-4a2cd3c6671a.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/f1ec62fd-62ca-4cee-aa70-bcb27c66a07c.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/2afe27c7-f7e7-4f61-9882-ac815baa4111.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/a2cec83b-9ff7-487c-82b6-72c53b309c49.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/13bc6917-2d11-4d1b-84d3-8eec2e07d085.txt  -> grade C
3. Grade each project below A, B, C or D against the rubric. Read each one in full, start to end.
   Judge each on its own; do not aim for any particular spread of grades.
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/f27c129d-947a-48d0-a4c6-8f2f461bc433.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/ed250505-b302-485b-8a91-1c5033028bbb.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/5af15a1f-39bc-4e78-a881-bd5576183eeb.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/0660a79f-6254-41d5-84d8-5ab4eb9e17d1.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/7fbf7294-6243-48f1-af0f-1ecee1172930.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/0e371b77-1f06-485c-a1cf-2fa4e7411443.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/e933f851-f343-4108-adbb-e62482dede58.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/4449cd97-20f2-4765-9bc1-cc513039b388.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/bbf42282-43a2-4bf9-a10c-44d9fc6c48ad.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/texts/99102f24-d8e5-4201-add1-8b6e97e75030.txt
4. Write /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v5/gemini-2.jsonl with one JSON object per line, one per project, in the order above:
   {{"id": "<file name without .txt>", "grade": "A|B|C|D", "confidence": "high|medium|low", "reason": "<at most 2 sentences naming what in the text decided it>"}}
   Append each line right after grading that project.
5. Then run: hc send t2q "pilot-v5 gemini-2 done"
