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
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/7fbf7294-6243-48f1-af0f-1ecee1172930.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/c48ef06e-1c18-4062-ab08-57bbca559108.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/1a0e3e39-39fa-438f-9779-74c3269e95ba.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/f112d35e-3151-43fc-a88c-e97ae3ec99f4.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/0e371b77-1f06-485c-a1cf-2fa4e7411443.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/32d49c96-6e27-4d44-b337-c40e59c0b214.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/d75664cc-224e-4f51-b7e5-17f46f30261a.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/2809a136-d624-46c6-b147-51938941751a.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/354625dc-f56c-4fd5-a225-b577c8b19422.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/6841e6ce-90fd-416a-9231-5bc7b6e2aa11.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/53f70c86-6bbf-4995-9301-e4a9e5d1cdbe.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/23834f87-a4d1-4585-b76e-53e9ae6912ed.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/b43499ad-db8d-4590-954e-38be555c6f48.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/de0a1789-8572-4961-b6df-b9022ecef113.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/51f3ac74-2bfc-4668-bf6f-c80b0afaa150.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/56330f0f-e0c6-474e-bda9-d625ff412ba0.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/3b7e8174-536c-4b85-b19e-5f05f4a0cef9.txt
- /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/texts/e933f851-f343-4108-adbb-e62482dede58.txt
4. Write /home/don/PSU/AI-570/Final Project/parts/autolabel/pilot-v10/gemini-1.jsonl with one JSON object per line, one per project, in the order above:
   {{"id": "<file name without .txt>", "grade": "A|B|C|D", "confidence": "high|medium|low", "reason": "<at most 2 sentences naming what in the text decided it>"}}
   Append each line right after grading that project.
5. Then run: hc send t6n "pilot-v10 gemini-1 done"
