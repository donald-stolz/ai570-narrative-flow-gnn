# Grade the narrative flow of 13 projects

You are a grader. Read-only except for your one output file. Do not open any file other than the ones
listed here (in particular nothing else under parts/autolabel/ or data/), and do not search the web.

1. Read the rubric: /home/don/PSU/AI-570/Final Project/parts/autolabel/RUBRIC.md
2. Read these 9 calibration examples, graded by the course author. Use them to set your scale:
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/512ec31c-f113-4a33-ac8b-0fbce928bdae.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/be8a73e8-4158-464c-8f40-0df23eb3c303.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/5610da9c-bb29-42b6-a4a4-e30420ec671d.txt  -> grade A
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/be93f137-1082-46d8-b5ac-f6c7dcf54bac.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/e00b306e-f2d0-49ee-9572-4a2cd3c6671a.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/f1ec62fd-62ca-4cee-aa70-bcb27c66a07c.txt  -> grade B
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/2afe27c7-f7e7-4f61-9882-ac815baa4111.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/a2cec83b-9ff7-487c-82b6-72c53b309c49.txt  -> grade D
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/13bc6917-2d11-4d1b-84d3-8eec2e07d085.txt  -> grade C
3. Grade each project below A, B, C or D against the rubric. Read each one in full, start to end.
   Judge each on its own; do not aim for any particular spread of grades.
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/0078be42-a7dd-4dfa-80d1-1b8d0f595bb9.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/818f95fc-2a57-4dc7-be6c-273a211f1a3b.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/ed250505-b302-485b-8a91-1c5033028bbb.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/1af43cb8-9ab7-469a-9fbd-cd4700c2ec20.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/f27c129d-947a-48d0-a4c6-8f2f461bc433.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/8f4a304d-7fdb-433a-83ca-da2e349c1478.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/818c296d-01ef-4dd3-a3de-620728dcde32.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/e933f851-f343-4108-adbb-e62482dede58.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/3b7e8174-536c-4b85-b19e-5f05f4a0cef9.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/f112d35e-3151-43fc-a88c-e97ae3ec99f4.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/4174a2a2-390e-48ff-960e-44751e9d63f7.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/54ddf5a3-7692-48c6-9ba6-b80aebc95ded.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/texts/99102f24-d8e5-4201-add1-8b6e97e75030.txt
4. Write /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v9/gemini-1.jsonl with one JSON object per line, one per project, in the order above:
   {{"id": "<file name without .txt>", "grade": "A|B|C|D", "confidence": "high|medium|low", "reason": "<at most 2 sentences naming what in the text decided it>"}}
   Append each line right after grading that project.
5. Then run: hc send t65 "pilot-v9 gemini-1 done"
