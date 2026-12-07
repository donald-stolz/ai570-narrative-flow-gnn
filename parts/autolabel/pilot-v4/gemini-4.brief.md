# Grade the narrative flow of 9 projects

You are a grader. Read-only except for your one output file. Do not open any file other than the ones
listed here (in particular nothing else under parts/autolabel/ or data/), and do not search the web.

1. Read the rubric: /home/don/PSU/AI-570/Final Project/parts/autolabel/RUBRIC.md
2. Read these 9 calibration examples, graded by the course author. Use them to set your scale:
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/512ec31c-f113-4a33-ac8b-0fbce928bdae.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/be8a73e8-4158-464c-8f40-0df23eb3c303.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/5610da9c-bb29-42b6-a4a4-e30420ec671d.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/be93f137-1082-46d8-b5ac-f6c7dcf54bac.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/e00b306e-f2d0-49ee-9572-4a2cd3c6671a.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/f1ec62fd-62ca-4cee-aa70-bcb27c66a07c.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/2afe27c7-f7e7-4f61-9882-ac815baa4111.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/a2cec83b-9ff7-487c-82b6-72c53b309c49.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/13bc6917-2d11-4d1b-84d3-8eec2e07d085.txt  -> grade C
3. Grade each project below A, B, C or D against the rubric. Read each one in full, start to end.
   Judge each on its own; do not aim for any particular spread of grades.
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/d75664cc-224e-4f51-b7e5-17f46f30261a.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/3b7e8174-536c-4b85-b19e-5f05f4a0cef9.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/1af43cb8-9ab7-469a-9fbd-cd4700c2ec20.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/6841e6ce-90fd-416a-9231-5bc7b6e2aa11.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/2679f81c-5571-453a-8c13-e708ce6b1799.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/2809a136-d624-46c6-b147-51938941751a.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/51f3ac74-2bfc-4668-bf6f-c80b0afaa150.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/54ddf5a3-7692-48c6-9ba6-b80aebc95ded.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/texts/471a4e8b-17f3-4917-a64a-731588fd6561.txt
4. Write /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v4/gemini-4.jsonl with one JSON object per line, one per project, in the order above:
   {{"id": "<file name without .txt>", "grade": "A|B|C|D", "confidence": "high|medium|low", "reason": "<at most 2 sentences naming what in the text decided it>"}}
   Append each line right after grading that project.
5. Then run: hc send t2q "pilot-v4 gemini-4 done"
