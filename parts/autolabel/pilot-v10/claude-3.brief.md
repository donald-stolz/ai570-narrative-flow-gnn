# Grade the narrative flow of 17 projects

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
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/b5c583b1-6aa9-45ca-876b-d155a6a7b2b6.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/1cc05384-bbc2-4114-a1f1-09d0451837a3.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/02a35a5b-1d8b-43ee-9982-6ceef44145e5.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/0078be42-a7dd-4dfa-80d1-1b8d0f595bb9.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/471a4e8b-17f3-4917-a64a-731588fd6561.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/c966d269-7dad-46fa-ab2b-68c770da4de1.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/ba6b51d8-0dff-4fbe-bf0a-ff6a67b7d4d9.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/4174a2a2-390e-48ff-960e-44751e9d63f7.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/500af6ec-a904-4057-9002-1b1351d973de.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/ed250505-b302-485b-8a91-1c5033028bbb.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/cbaf6dfa-47e0-4c46-9e9f-2bd53103eaee.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/1af43cb8-9ab7-469a-9fbd-cd4700c2ec20.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/232a7945-12ac-4b7a-b53b-4751eea3fb29.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/ab3080c0-5a5d-481f-8aea-5a0adc60897f.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/444fbbc5-2a12-47bf-b3da-b9c571181a7a.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/8f437714-0223-4f44-8b12-5b717b58a3d8.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/5af15a1f-39bc-4e78-a881-bd5576183eeb.txt
4. Write /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/claude-3.jsonl with one JSON object per line, one per project, in the order above:
   {{"id": "<file name without .txt>", "grade": "A|B|C|D", "confidence": "high|medium|low", "reason": "<at most 2 sentences naming what in the text decided it>"}}
   Append each line right after grading that project.
5. Then run: hc send t6n "pilot-v10 claude-3 done"
